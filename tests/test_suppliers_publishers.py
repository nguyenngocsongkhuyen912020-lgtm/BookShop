
"""
=========================================================
FILE KIỂM THỬ: test_suppliers_publishers.py
CHỨC NĂNG: QUẢN LÝ NHÀ CUNG CẤP VÀ NHÀ XUẤT BẢN
=========================================================

1. MỤC ĐÍCH
   - Kiểm thử chức năng quản lý nhà cung cấp (US04).
   - Kiểm thử chức năng quản lý nhà xuất bản (US05).
   - Kiểm tra tính hợp lệ của dữ liệu đầu vào.
   - Kiểm tra các chức năng thêm, sửa, xóa, tìm kiếm,
     xem chi tiết và khôi phục dữ liệu.

2. DANH SÁCH CA KIỂM THỬ
   - NCC01 đến NCC15: Kiểm thử nhà cung cấp.
   - NXB01 đến NXB14: Kiểm thử nhà xuất bản.
   - Tổng cộng: 29 ca kiểm thử.

3. Ý NGHĨA KẾT QUẢ
   - PASSED : Ca kiểm thử đạt yêu cầu.
   - FAILED : Ca kiểm thử không đạt yêu cầu.
   - ERROR  : Lỗi xảy ra trong quá trình thực thi.
   - SKIPPED: Ca kiểm thử được bỏ qua.

4. LƯU Ý
   - Thực hiện lệnh tại thư mục gốc BookShop.
   - Sử dụng pytest và Flask để thực hiện kiểm thử.
   - Sử dụng Mock để giả lập các thao tác truy vấn
     và cập nhật dữ liệu.
   - Không thao tác trực tiếp trên PostgreSQL.
   - Kết quả kiểm thử được xác định dựa trên các
     câu lệnh assert trong từng hàm kiểm thử.

5. CÀI ĐẶT MÔI TRƯỜNG KIỂM THỬ

   Trường hợp 1: Máy chưa cài pytest

       python -m pip install pytest

   Trường hợp 2: Chưa cài Flask

       python -m pip install Flask

6. CÁCH THỰC HIỆN KIỂM THỬ

   a. Chạy toàn bộ 29 ca trong file:

       python -m pytest tests/test_suppliers_publishers.py -v

   b. Chạy riêng các ca nhà cung cấp:

       python -m pytest tests/test_suppliers_publishers.py -v -k "NCC"

   c. Chạy riêng các ca nhà xuất bản:

       python -m pytest tests/test_suppliers_publishers.py -v -k "NXB"

   d. Chạy một ca kiểm thử cụ thể:

       python -m pytest tests/test_suppliers_publishers.py -v -k "NCC08"

   e. Chạy tất cả file kiểm thử trong dự án:

       python -m pytest -v
=========================================================
"""

import pytest
from flask import Flask

from modules import suppliers as sup
from modules import publishers as pub


# =========================================================
# CẤU HÌNH FLASK DÙNG CHO KIỂM THỬ
# =========================================================

@pytest.fixture
def app(monkeypatch):
    app = Flask(__name__)
    app.secret_key = "test-secret"

    app.register_blueprint(sup.suppliers_bp)
    app.register_blueprint(pub.publishers_bp)

    # Không render template thật trong quá trình test
    monkeypatch.setattr(sup, "render_template", lambda *a, **k: "OK")
    monkeypatch.setattr(pub, "render_template", lambda *a, **k: "OK")

    return app


@pytest.fixture
def client(app):
    return app.test_client()


# =========================================================
# DỮ LIỆU MẪU
# =========================================================

SUPPLIER = {
    "mancc": 1,
    "tenncc": "Công ty ABC",
    "sodienthoai": "0912345678",
    "email": "abc@gmail.com",
    "diachi": "Huế",
    "trangthai": True
}

PUBLISHER = {
    "manxb": 1,
    "tennxb": "NXB Kim Đồng",
    "sodienthoai": "0912345678",
    "diachi": "Hà Nội",
    "trangthai": True
}


# =========================================================
# 1. UNIT TEST NHÀ CUNG CẤP - US04
# =========================================================

# NCC01 - Tên nhà cung cấp để trống
def test_NCC01_empty_name():
    data = {"TenNCC": ""}
    assert sup.validate_supplier(data) is not None


# NCC02 - Tên chỉ chứa số
def test_NCC02_name_only_numbers():
    data = {"TenNCC": "123456"}
    assert sup.validate_supplier(data) is not None


# NCC03 - Số điện thoại sai định dạng
def test_NCC03_invalid_phone():
    data = {
        "TenNCC": "Công ty ABC",
        "SoDienThoai": "abc123"
    }
    assert sup.validate_supplier(data) is not None


# NCC04 - Email sai định dạng
def test_NCC04_invalid_email():
    data = {
        "TenNCC": "Công ty ABC",
        "Email": "abc@gmail"
    }
    assert sup.validate_supplier(data) is not None


# NCC05 - Thông tin hợp lệ
def test_NCC05_valid_supplier():
    data = {
        "TenNCC": "Công ty ABC",
        "SoDienThoai": "0912345678",
        "Email": "abc@gmail.com",
        "DiaChi": "Huế"
    }
    assert sup.validate_supplier(data) is None


# NCC06 - Kiểm tra tên nhà cung cấp bị trùng
def test_NCC06_duplicate_supplier(monkeypatch):
    monkeypatch.setattr(
        sup,
        "query_one",
        lambda *a, **k: {"mancc": 2}
    )

    assert sup.supplier_name_exists("Công ty ABC") is True


# NCC07 - Tìm kiếm nhà cung cấp
def test_NCC07_search_supplier(client, monkeypatch):
    monkeypatch.setattr(sup, "query_all", lambda *a, **k: [])

    response = client.get("/suppliers/?keyword=ABC")

    assert response.status_code == 200


# NCC08 - Thêm nhà cung cấp hợp lệ
def test_NCC08_add_supplier(client, monkeypatch):
    monkeypatch.setattr(sup, "supplier_name_exists", lambda *a, **k: False)

    executed = []
    monkeypatch.setattr(
        sup,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/suppliers/add", data={
        "TenNCC": "Công ty ABC",
        "SoDienThoai": "0912345678",
        "Email": "abc@gmail.com",
        "DiaChi": "Huế"
    })

    assert response.status_code == 302
    assert len(executed) == 1


# NCC09 - Cập nhật nhà cung cấp hợp lệ
def test_NCC09_edit_supplier(client, monkeypatch):
    monkeypatch.setattr(sup, "get_supplier", lambda *a: SUPPLIER)
    monkeypatch.setattr(sup, "supplier_name_exists", lambda *a, **k: False)

    executed = []
    monkeypatch.setattr(
        sup,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/suppliers/edit/1", data={
        "TenNCC": "Công ty ABC mới",
        "SoDienThoai": "0912345678",
        "Email": "abc@gmail.com",
        "DiaChi": "Đà Nẵng"
    })

    assert response.status_code == 302
    assert len(executed) == 1


# NCC10 - Cập nhật tên bị trùng
def test_NCC10_duplicate_name_when_editing(client, monkeypatch):
    monkeypatch.setattr(sup, "get_supplier", lambda *a: SUPPLIER)
    monkeypatch.setattr(sup, "supplier_name_exists", lambda *a, **k: True)

    executed = []
    monkeypatch.setattr(
        sup,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/suppliers/edit/1", data={
        "TenNCC": "Công ty khác",
        "SoDienThoai": "0912345678"
    })

    assert response.status_code == 200
    assert len(executed) == 0


# NCC11 - Xem chi tiết nhà cung cấp
def test_NCC11_supplier_detail(client, monkeypatch):
    monkeypatch.setattr(
        sup,
        "query_one",
        lambda *a, **k: {**SUPPLIER, "sophieunhap": 0}
    )
    monkeypatch.setattr(sup, "query_all", lambda *a, **k: [])

    response = client.get("/suppliers/detail/1")

    assert response.status_code == 200


# NCC12 - Xóa nhà cung cấp chưa có phiếu nhập
def test_NCC12_delete_supplier_without_receipts(client, monkeypatch):
    monkeypatch.setattr(sup, "get_supplier", lambda *a: SUPPLIER)
    monkeypatch.setattr(
        sup,
        "query_one",
        lambda *a, **k: {"total": 0}
    )

    executed = []
    monkeypatch.setattr(
        sup,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/suppliers/delete/1")

    assert response.status_code == 302
    assert len(executed) == 1
    assert "DELETE" in executed[0][0]


# NCC13 - Ngừng hoạt động nhà cung cấp đã có phiếu nhập
def test_NCC13_deactivate_supplier_with_receipts(client, monkeypatch):
    monkeypatch.setattr(sup, "get_supplier", lambda *a: SUPPLIER)
    monkeypatch.setattr(
        sup,
        "query_one",
        lambda *a, **k: {"total": 2}
    )

    executed = []
    monkeypatch.setattr(
        sup,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/suppliers/delete/1")

    assert response.status_code == 302
    assert len(executed) == 1
    assert "FALSE" in executed[0][0]


# NCC14 - Khôi phục nhà cung cấp
def test_NCC14_restore_supplier(client, monkeypatch):
    inactive_supplier = {**SUPPLIER, "trangthai": False}

    monkeypatch.setattr(
        sup,
        "get_supplier",
        lambda *a: inactive_supplier
    )

    executed = []
    monkeypatch.setattr(
        sup,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/suppliers/restore/1")

    assert response.status_code == 302
    assert len(executed) == 1
    assert "TRUE" in executed[0][0]


# NCC15 - Truy cập nhà cung cấp không tồn tại
def test_NCC15_supplier_not_found(client, monkeypatch):
    monkeypatch.setattr(sup, "get_supplier", lambda *a: None)

    response = client.post("/suppliers/delete/9999")

    assert response.status_code == 302


# =========================================================
# 2. UNIT TEST NHÀ XUẤT BẢN - US05
# =========================================================

# NXB01 - Tên nhà xuất bản để trống
def test_NXB01_empty_name(monkeypatch):
    assert pub.validate_publisher({"TenNXB": ""}) is not None


# NXB02 - Tên nhà xuất bản chỉ chứa số
def test_NXB02_name_only_numbers(monkeypatch):
    assert pub.validate_publisher({"TenNXB": "123456"}) is not None


# NXB03 - Số điện thoại sai định dạng
def test_NXB03_invalid_phone(monkeypatch):
    data = {
        "TenNXB": "NXB Kim Đồng",
        "SoDienThoai": "abc123"
    }

    assert pub.validate_publisher(data) is not None


# NXB04 - Thông tin nhà xuất bản hợp lệ
def test_NXB04_valid_publisher(monkeypatch):
    monkeypatch.setattr(pub, "query_one", lambda *a, **k: None)

    data = {
        "TenNXB": "NXB Kim Đồng",
        "SoDienThoai": "0912345678",
        "DiaChi": "Hà Nội"
    }

    assert pub.validate_publisher(data) is None


# NXB05 - Tên nhà xuất bản bị trùng
def test_NXB05_duplicate_publisher(monkeypatch):
    monkeypatch.setattr(
        pub,
        "query_one",
        lambda *a, **k: {"manxb": 2}
    )

    data = {"TenNXB": "NXB Kim Đồng"}

    assert pub.validate_publisher(data) is not None


# NXB06 - Tìm kiếm nhà xuất bản
def test_NXB06_search_publisher(client, monkeypatch):
    monkeypatch.setattr(pub, "query_all", lambda *a, **k: [])

    response = client.get("/publishers/?keyword=Kim")

    assert response.status_code == 200


# NXB07 - Thêm nhà xuất bản hợp lệ
def test_NXB07_add_publisher(client, monkeypatch):
    monkeypatch.setattr(pub, "query_one", lambda *a, **k: None)

    executed = []
    monkeypatch.setattr(
        pub,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/publishers/add", data={
        "TenNXB": "NXB Kim Đồng",
        "SoDienThoai": "0912345678",
        "DiaChi": "Hà Nội"
    })

    assert response.status_code == 302
    assert len(executed) == 1


# NXB08 - Cập nhật nhà xuất bản
def test_NXB08_edit_publisher(client, monkeypatch):
    monkeypatch.setattr(pub, "get_publisher", lambda *a: PUBLISHER)
    monkeypatch.setattr(pub, "query_one", lambda *a, **k: None)

    executed = []
    monkeypatch.setattr(
        pub,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/publishers/edit/1", data={
        "TenNXB": "NXB Kim Đồng mới",
        "SoDienThoai": "0912345678",
        "DiaChi": "Đà Nẵng"
    })

    assert response.status_code == 302
    assert len(executed) == 1


# NXB09 - Cập nhật tên trùng nhà xuất bản khác
def test_NXB09_duplicate_name_when_editing(client, monkeypatch):
    monkeypatch.setattr(pub, "get_publisher", lambda *a: PUBLISHER)
    monkeypatch.setattr(
        pub,
        "query_one",
        lambda *a, **k: {"manxb": 2}
    )

    executed = []
    monkeypatch.setattr(
        pub,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/publishers/edit/1", data={
        "TenNXB": "NXB khác"
    })

    assert response.status_code == 200
    assert len(executed) == 0


# NXB10 - Giữ nguyên tên khi cập nhật
def test_NXB10_keep_old_publisher_name(client, monkeypatch):
    monkeypatch.setattr(pub, "get_publisher", lambda *a: PUBLISHER)
    monkeypatch.setattr(pub, "query_one", lambda *a, **k: None)

    executed = []
    monkeypatch.setattr(
        pub,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/publishers/edit/1", data={
        "TenNXB": "NXB Kim Đồng",
        "SoDienThoai": "0912345678",
        "DiaChi": "Địa chỉ mới"
    })

    assert response.status_code == 302
    assert len(executed) == 1


# NXB11 - Xem chi tiết nhà xuất bản
def test_NXB11_publisher_detail(client, monkeypatch):
    monkeypatch.setattr(
        pub,
        "query_one",
        lambda *a, **k: dict(PUBLISHER)
    )
    monkeypatch.setattr(pub, "query_all", lambda *a, **k: [])

    response = client.get("/publishers/detail/1")

    assert response.status_code == 200


# NXB12 - Xóa nhà xuất bản chưa có sách
def test_NXB12_delete_publisher_without_books(client, monkeypatch):
    monkeypatch.setattr(pub, "get_publisher", lambda *a: PUBLISHER)
    monkeypatch.setattr(
        pub,
        "query_one",
        lambda *a, **k: {"has_books": False}
    )

    executed = []
    monkeypatch.setattr(
        pub,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/publishers/delete/1")

    assert response.status_code == 302
    assert len(executed) == 1
    assert "DELETE" in executed[0][0]


# NXB13 - Ngừng hoạt động nhà xuất bản đã có sách
def test_NXB13_deactivate_publisher_with_books(client, monkeypatch):
    monkeypatch.setattr(pub, "get_publisher", lambda *a: PUBLISHER)
    monkeypatch.setattr(
        pub,
        "query_one",
        lambda *a, **k: {"has_books": True}
    )

    executed = []
    monkeypatch.setattr(
        pub,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/publishers/delete/1")

    assert response.status_code == 302
    assert len(executed) == 1
    assert "FALSE" in executed[0][0]


# NXB14 - Khôi phục nhà xuất bản
def test_NXB14_restore_publisher(client, monkeypatch):
    inactive_publisher = {**PUBLISHER, "trangthai": False}

    monkeypatch.setattr(
        pub,
        "get_publisher",
        lambda *a: inactive_publisher
    )

    executed = []
    monkeypatch.setattr(
        pub,
        "execute",
        lambda *a, **k: executed.append(a)
    )

    response = client.post("/publishers/restore/1")

    assert response.status_code == 302
    assert len(executed) == 1
    assert "TRUE" in executed[0][0]
