"""Unit Test cho module Quản lý kho."""

from pathlib import Path

import pytest
from flask import Flask

from modules import warehouses


@pytest.fixture
def client():
    """Tạo Flask test client, không kết nối database thật."""
    template_dir = Path(__file__).resolve().parents[1] / "templates"

    app = Flask(
        __name__,
        template_folder=str(template_dir)
    )
    app.secret_key = "unit-test-secret"
    app.config["TESTING"] = True
    app.register_blueprint(warehouses.warehouses_bp)

    return app.test_client()


def kho_mau():
    return {
        "makho": 1,
        "tenkho": "Kho kiểm thử",
        "diachi": "Đà Nẵng",
        "trangthai": True,
    }


# 1. Kiểm tra hàm xử lý dữ liệu kho

def test_doc_form_hop_le():
    loi, data = warehouses._doc_form({
        "tenkho": " Kho mới ",
        "diachi": " Đà Nẵng ",
        "trangthai": "1",
    })

    assert loi is None
    assert data == {
        "tenkho": "Kho mới",
        "diachi": "Đà Nẵng",
        "trangthai": True,
    }


def test_doc_form_thieu_ten_kho():
    loi, data = warehouses._doc_form({
        "tenkho": " ",
        "diachi": "Đà Nẵng",
    })

    assert loi == "Vui lòng nhập tên kho."
    assert data is None


def test_doc_form_thieu_dia_chi():
    loi, data = warehouses._doc_form({
        "tenkho": "Kho mới",
        "diachi": " ",
    })

    assert loi == "Vui lòng nhập địa chỉ kho."
    assert data is None


def test_doc_form_ten_kho_qua_200_ky_tu():
    loi, data = warehouses._doc_form({
        "tenkho": "A" * 201,
        "diachi": "Đà Nẵng",
    })

    assert loi == "Tên kho không được vượt quá 200 ký tự."
    assert data is None


def test_doc_form_dia_chi_qua_200_ky_tu():
    loi, data = warehouses._doc_form({
        "tenkho": "Kho mới",
        "diachi": "A" * 201,
    })

    assert loi == "Địa chỉ kho không được vượt quá 200 ký tự."
    assert data is None


# 2. Kiểm tra chức năng danh sách kho

def test_danh_sach_kho_hien_thi_thanh_cong(client, monkeypatch):
    monkeypatch.setattr(
        warehouses,
        "query_all",
        lambda *args: [kho_mau()]
    )

    response = client.get("/warehouses/")

    assert response.status_code == 200
    assert b"Kho ki" in response.data


# 3. Kiểm tra chức năng thêm kho

def test_hien_thi_form_them_kho(client):
    response = client.get("/warehouses/add")

    assert response.status_code == 200


def test_them_kho_hop_le(client, monkeypatch):
    calls = []

    def fake_execute(sql, params=None):
        calls.append((sql, params))

    monkeypatch.setattr(warehouses, "execute", fake_execute)

    response = client.post("/warehouses/add", data={
        "tenkho": "Kho mới",
        "diachi": "Đà Nẵng",
        "trangthai": "1",
    })

    assert response.status_code == 302
    assert response.location.endswith("/warehouses/")
    assert len(calls) == 1
    assert calls[0][1] == ("Kho mới", "Đà Nẵng", True)


def test_them_kho_thieu_ten(client, monkeypatch):
    calls = []
    monkeypatch.setattr(
        warehouses,
        "execute",
        lambda *args: calls.append(args)
    )

    response = client.post("/warehouses/add", data={
        "tenkho": "",
        "diachi": "Đà Nẵng",
    })

    assert response.status_code == 200
    assert len(calls) == 0


def test_them_kho_thieu_dia_chi(client, monkeypatch):
    calls = []
    monkeypatch.setattr(
        warehouses,
        "execute",
        lambda *args: calls.append(args)
    )

    response = client.post("/warehouses/add", data={
        "tenkho": "Kho mới",
        "diachi": "",
    })

    assert response.status_code == 200
    assert len(calls) == 0


# 4. Kiểm tra chức năng sửa kho

def test_hien_thi_form_sua_kho(client, monkeypatch):
    monkeypatch.setattr(
        warehouses,
        "query_one",
        lambda *args: kho_mau()
    )

    response = client.get("/warehouses/edit/1")

    assert response.status_code == 200
    assert b"Kho ki" in response.data


def test_sua_kho_hop_le(client, monkeypatch):
    calls = []

    monkeypatch.setattr(
        warehouses,
        "query_one",
        lambda *args: kho_mau()
    )
    monkeypatch.setattr(
        warehouses,
        "execute",
        lambda sql, params=None: calls.append((sql, params))
    )

    response = client.post("/warehouses/edit/1", data={
        "tenkho": "Kho đã cập nhật",
        "diachi": "Hồ Chí Minh",
        "trangthai": "0",
    })

    assert response.status_code == 302
    assert response.location.endswith("/warehouses/")
    assert len(calls) == 1
    assert calls[0][1] == (
        "Kho đã cập nhật",
        "Hồ Chí Minh",
        False,
        1,
    )


def test_sua_kho_khong_ton_tai(client, monkeypatch):
    monkeypatch.setattr(
        warehouses,
        "query_one",
        lambda *args: None
    )

    response = client.get("/warehouses/edit/999")

    assert response.status_code == 404


# 5. Kiểm tra chức năng xem chi tiết kho

def test_xem_chi_tiet_kho(client, monkeypatch):
    monkeypatch.setattr(
        warehouses,
        "query_one",
        lambda *args: kho_mau()
    )
    monkeypatch.setattr(
        warehouses,
        "query_all",
        lambda *args: [{
            "masach": 1,
            "tensach": "Sách kiểm thử",
            "soluongton": 30,
        }]
    )

    response = client.get("/warehouses/view/1")

    assert response.status_code == 200
    assert "Sách kiểm thử".encode() in response.data


def test_xem_chi_tiet_kho_khong_ton_tai(client, monkeypatch):
    monkeypatch.setattr(
        warehouses,
        "query_one",
        lambda *args: None
    )

    response = client.get("/warehouses/view/999")

    assert response.status_code == 404


# 6. Kiểm tra chức năng xem tồn kho

def test_xem_danh_sach_ton_kho(client, monkeypatch):
    calls = []

    def fake_query_all(sql, params=None):
        calls.append((sql, params))

        if len(calls) == 1:
            return [{"makho": 1, "tenkho": "Kho kiểm thử"}]

        return [{
            "makho": 1,
            "tenkho": "Kho kiểm thử",
            "masach": 1,
            "tensach": "Sách kiểm thử",
            "soluongton": 30,
        }]

    monkeypatch.setattr(warehouses, "query_all", fake_query_all)

    response = client.get("/warehouses/inventory?makho=1")

    assert response.status_code == 200
    assert calls[1][1] == (1, 1)
    assert "Sách kiểm thử".encode() in response.data


def test_loc_ton_kho_bang_ma_kho_khong_hop_le(client, monkeypatch):
    monkeypatch.setattr(
        warehouses,
        "query_all",
        lambda *args: []
    )

    response = client.get("/warehouses/inventory?makho=abc")

    assert response.status_code == 400


# 7. Kiểm tra chức năng điều chỉnh tồn kho

def test_dieu_chinh_ton_kho_hop_le(client, monkeypatch):
    query_calls = []
    execute_calls = []

    def fake_query_one(sql, params=None):
        query_calls.append(params)
        return {"makho": 1} if len(query_calls) == 1 else {"masach": 2}

    monkeypatch.setattr(warehouses, "query_one", fake_query_one)
    monkeypatch.setattr(
        warehouses,
        "execute",
        lambda sql, params=None: execute_calls.append(params)
    )

    response = client.post(
        "/warehouses/inventory/adjust/1/2",
        data={"soluongton": "40"}
    )

    assert response.status_code == 302
    assert len(query_calls) == 2
    assert execute_calls == [(1, 2, 40)]


def test_dieu_chinh_ton_kho_bang_so_am(client, monkeypatch):
    query_calls = []
    execute_calls = []

    monkeypatch.setattr(
        warehouses,
        "query_one",
        lambda *args: query_calls.append(args)
    )
    monkeypatch.setattr(
        warehouses,
        "execute",
        lambda *args: execute_calls.append(args)
    )

    response = client.post(
        "/warehouses/inventory/adjust/1/2",
        data={"soluongton": "-1"}
    )

    assert response.status_code == 302
    assert len(query_calls) == 0
    assert len(execute_calls) == 0


def test_dieu_chinh_ton_kho_bang_du_lieu_khong_phai_so(client, monkeypatch):
    execute_calls = []

    monkeypatch.setattr(
        warehouses,
        "execute",
        lambda *args: execute_calls.append(args)
    )

    response = client.post(
        "/warehouses/inventory/adjust/1/2",
        data={"soluongton": "abc"}
    )

    assert response.status_code == 302
    assert len(execute_calls) == 0


@pytest.mark.parametrize(
    "warehouse_result, book_result",
    [
        (None, {"masach": 2}),
        ({"makho": 1}, None),
    ],
)
def test_dieu_chinh_ton_kho_khi_kho_hoac_sach_khong_ton_tai(
    client,
    monkeypatch,
    warehouse_result,
    book_result,
):
    results = iter([warehouse_result, book_result])
    execute_calls = []

    monkeypatch.setattr(
        warehouses,
        "query_one",
        lambda *args: next(results)
    )
    monkeypatch.setattr(
        warehouses,
        "execute",
        lambda *args: execute_calls.append(args)
    )

    response = client.post(
        "/warehouses/inventory/adjust/1/2",
        data={"soluongton": "40"}
    )

    assert response.status_code == 404
    assert len(execute_calls) == 0
