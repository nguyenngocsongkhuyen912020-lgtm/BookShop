"""Unit test module Sách (modules/books.py).

Nhóm 1: TC01 - TC04, xem danh sách và tìm kiếm (chỉ đọc dữ liệu).
Nhóm 2: TC05 - TC12, thêm sách và sửa sách (có ghi vào CSDL, test tự dọn sau khi chạy).
Nhóm 3: TC13 - TC15, xem chi tiết và xóa sách.
"""
import os
import sys
from decimal import Decimal

# Cho phép import app.py, database.py ở thư mục gốc dự án
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from flask import template_rendered

from app import app
from database import execute, query_all, query_one

app.config["TESTING"] = True
client = app.test_client()

CAC_COT_HIEN_THI = (
    "masach", "tensach", "tentacgia", "tentheloai", "tennxb", "giaban", "trangthai",
)


def goi(url, method="get", **kwargs):
    """Gọi một trang, trả về (response, dữ liệu route đã truyền vào template)."""
    ghi = []

    def luu(sender, template, context, **extra):
        ghi.append(dict(context))

    template_rendered.connect(luu, app)
    try:
        res = getattr(client, method)(url, **kwargs)
    finally:
        template_rendered.disconnect(luu, app)
    return res, (ghi[-1] if ghi else {})


def sach_mau(ten_sach):
    """Lấy một dòng sách trong dữ liệu mẫu theo tên."""
    row = query_one(
        """SELECT MaSach, TenSach, MaTacGia, MaTheLoai, MaNXB, GiaBan, TrangThai
           FROM Sach WHERE TenSach = %s""", (ten_sach,))
    assert row is not None, f"Không tìm thấy sách '{ten_sach}' trong CSDL mẫu"
    return row


def lay_ma_sach(ten_sach):
    return sach_mau(ten_sach)["masach"]


def dem_sach():
    return query_one("SELECT COUNT(*) AS n FROM Sach")["n"]


def du_lieu_form(**thay_doi):
    """Dữ liệu form thêm sách hợp lệ (tác giả Nam Cao), có thể ghi đè từng ô."""
    mau = sach_mau("Chí Phèo")
    form = {
        "tensach": "Sách Test 01",
        "matacgia": str(mau["matacgia"]),
        "matheloai": str(mau["matheloai"]),
        "manxb": str(mau["manxb"]),
        "giaban": "50000",
    }
    form.update(thay_doi)
    return form


@pytest.fixture(autouse=True)
def don_sach_test():
    """Xóa các sách 'Sách Test...' trước và sau mỗi test để không làm bẩn CSDL."""
    execute("DELETE FROM Sach WHERE TenSach LIKE 'Sách Test%'")
    yield
    execute("DELETE FROM Sach WHERE TenSach LIKE 'Sách Test%'")


# ---------------------------------------------------------------- Nhóm 1

def test_tc01_xem_danh_sach():
    """TC01 - Xem danh sách: lấy toàn bộ sách."""
    res, ctx = goi("/books/")
    sach = ctx["books"]

    assert res.status_code == 200
    assert len(sach) == dem_sach()
    for s in sach:
        for cot in CAC_COT_HIEN_THI:
            assert s[cot] is not None, f"Sách mã {s['masach']} thiếu cột {cot}"


def test_tc02_tim_theo_ten_sach():
    """TC02 - Tìm kiếm: tìm theo tên sách, từ khóa "đời thừa"."""
    res, ctx = goi("/books/", query_string={"q": "đời thừa"})
    sach = ctx["books"]

    assert res.status_code == 200
    assert len(sach) == 1
    assert sach[0]["tensach"] == "Đời Thừa"
    assert sach[0]["masach"] == lay_ma_sach("Đời Thừa")


def test_tc03_tim_theo_ma_sach():
    """TC03 - Tìm kiếm: tìm theo mã sách, từ khóa là mã của sách Đời Thừa."""
    ma = lay_ma_sach("Đời Thừa")
    res, ctx = goi("/books/", query_string={"q": str(ma)})
    sach = ctx["books"]

    assert res.status_code == 200
    assert len(sach) == 1
    assert sach[0]["masach"] == ma


def test_tc04_tim_theo_ten_tac_gia():
    """TC04 - Tìm kiếm: tìm theo tên tác giả, từ khóa "lý thường kiệt"."""
    res, ctx = goi("/books/", query_string={"q": "lý thường kiệt"})
    sach = ctx["books"]

    assert res.status_code == 200
    assert len(sach) == 1
    assert sach[0]["tentacgia"] == "Lý Thường Kiệt"
    assert sach[0]["masach"] == lay_ma_sach("Đường Kách Mệnh")


# ---------------------------------------------------------------- Nhóm 2

def test_tc05_them_sach_hop_le():
    """TC05 - Thêm sách: dữ liệu hợp lệ, lưu thành công."""
    truoc = dem_sach()
    res, _ = goi("/books/add", method="post", data=du_lieu_form())

    assert res.status_code == 302
    assert res.headers["Location"].endswith("/books/")
    assert dem_sach() == truoc + 1

    moi = query_one("SELECT GiaBan FROM Sach WHERE TenSach = %s", ("Sách Test 01",))
    assert moi is not None
    assert moi["giaban"] == Decimal("50000")

    # Tìm lại được sách vừa thêm trong danh sách
    _, ctx = goi("/books/", query_string={"q": "Sách Test 01"})
    assert len(ctx["books"]) == 1


def test_tc06_them_sach_thieu_ten():
    """TC06 - Thêm sách: thiếu tên sách, báo lỗi và không lưu."""
    truoc = dem_sach()
    res, ctx = goi("/books/add", method="post", data=du_lieu_form(tensach=""))

    assert res.status_code == 200
    assert ctx["loi"] == "Vui lòng nhập tên sách."
    assert dem_sach() == truoc


def test_tc07_them_sach_chua_chon_tac_gia():
    """TC07 - Thêm sách: chưa chọn tác giả, báo lỗi và không lưu."""
    truoc = dem_sach()
    res, ctx = goi("/books/add", method="post",
                   data=du_lieu_form(tensach="Sách Test 02", matacgia=""))

    assert res.status_code == 200
    assert ctx["loi"] == "Vui lòng chọn đầy đủ tác giả, thể loại và nhà xuất bản."
    assert dem_sach() == truoc


def test_tc08_them_sach_gia_bang_0():
    """TC08 - Thêm sách: giá bán bằng 0, không cho lưu."""
    truoc = dem_sach()
    res, ctx = goi("/books/add", method="post",
                   data=du_lieu_form(tensach="Sách Test 03", giaban="0"))

    assert res.status_code == 200
    assert ctx["loi"] == "Giá bán phải là số lớn hơn 0."
    assert dem_sach() == truoc


def test_tc09_them_sach_gia_am():
    """TC09 - Thêm sách: giá bán âm, không cho lưu."""
    truoc = dem_sach()
    res, ctx = goi("/books/add", method="post",
                   data=du_lieu_form(tensach="Sách Test 04", giaban="-1000"))

    assert res.status_code == 200
    assert ctx["loi"] == "Giá bán phải là số lớn hơn 0."
    assert dem_sach() == truoc


def test_tc10_them_sach_trung_ten_va_tac_gia():
    """TC10 - Thêm sách: trùng tên và tác giả với sách đã có, báo đã tồn tại."""
    truoc = dem_sach()
    res, ctx = goi("/books/add", method="post", data=du_lieu_form(tensach="Chí Phèo"))

    assert res.status_code == 200
    assert ctx["loi"] == "Sách này đã có trong hệ thống."
    assert ctx["sach_da_co"] is True
    assert dem_sach() == truoc


def test_tc11_sua_thong_tin_sach():
    """TC11 - Sửa sách: đổi giá bán của Chí Phèo thành 60000, cập nhật đúng."""
    sach = sach_mau("Chí Phèo")
    ma = sach["masach"]
    form = {
        "tensach": sach["tensach"],
        "matacgia": str(sach["matacgia"]),
        "matheloai": str(sach["matheloai"]),
        "manxb": str(sach["manxb"]),
        "giaban": "60000",
        "trangthai": "1" if sach["trangthai"] else "0",
    }
    try:
        res, _ = goi(f"/books/edit/{ma}", method="post", data=form)

        assert res.status_code == 302
        moi = query_one("SELECT GiaBan FROM Sach WHERE MaSach = %s", (ma,))
        assert moi["giaban"] == Decimal("60000")
    finally:
        # Trả giá về như cũ để không ảnh hưởng dữ liệu mẫu
        execute("UPDATE Sach SET GiaBan = %s WHERE MaSach = %s", (sach["giaban"], ma))


def test_tc12_sua_thanh_trung_ten_va_tac_gia_cua_sach_khac():
    """TC12 - Sửa sách: sửa Đời Thừa thành Chí Phèo của Nam Cao, không cho lưu."""
    chi_pheo = sach_mau("Chí Phèo")
    doi_thua = sach_mau("Đời Thừa")
    form = {
        "tensach": "Chí Phèo",
        "matacgia": str(chi_pheo["matacgia"]),
        "matheloai": str(doi_thua["matheloai"]),
        "manxb": str(doi_thua["manxb"]),
        "giaban": "40000",
        "trangthai": "1",
    }
    res, ctx = goi(f"/books/edit/{doi_thua['masach']}", method="post", data=form)

    assert res.status_code == 200
    assert ctx["loi"] == "Đã có một cuốn sách khác cùng tên và tác giả trong hệ thống."
    # Sách Đời Thừa vẫn giữ nguyên dữ liệu cũ
    assert sach_mau("Đời Thừa") == doi_thua


# ---------------------------------------------------------------- Nhóm 3

def test_tc13_xem_chi_tiet_sach_kem_ton_kho():
    """TC13 - Xem chi tiết: sách Chí Phèo, hiển thị thông tin và tồn kho theo từng kho."""
    sach = sach_mau("Chí Phèo")
    ma = sach["masach"]
    res, ctx = goi(f"/books/view/{ma}")

    assert res.status_code == 200
    assert ctx["sach"]["masach"] == ma
    assert ctx["sach"]["tensach"] == "Chí Phèo"

    mong_doi = query_all(
        """SELECT k.TenKho, c.SoLuongTon FROM ChiTietKho c
           JOIN Kho k ON c.MaKho = k.MaKho
           WHERE c.MaSach = %s ORDER BY k.TenKho""", (ma,))
    assert len(mong_doi) > 0, "Chí Phèo chưa có tồn kho nào, cần chọn sách có tồn kho"
    thuc_te = [(r["tenkho"], r["soluongton"]) for r in ctx["ton_kho"]]
    assert thuc_te == [(r["tenkho"], r["soluongton"]) for r in mong_doi]


def test_tc14_xoa_sach_chua_phat_sinh_giao_dich():
    """TC14 - Xóa sách: sách chưa có trong phiếu nhập, phiếu xuất, kho thì xóa hẳn."""
    f = du_lieu_form()
    execute(
        """INSERT INTO Sach (TenSach, MaTacGia, MaTheLoai, MaNXB, GiaBan)
           VALUES (%s, %s, %s, %s, %s)""",
        (f["tensach"], f["matacgia"], f["matheloai"], f["manxb"], f["giaban"]))
    ma = lay_ma_sach("Sách Test 01")
    truoc = dem_sach()

    res, _ = goi(f"/books/delete/{ma}", method="post")

    assert res.status_code == 302
    assert dem_sach() == truoc - 1
    assert query_one("SELECT MaSach FROM Sach WHERE MaSach = %s", (ma,)) is None


def test_tc15_xoa_sach_da_phat_sinh_giao_dich():
    """TC15 - Xóa sách: Mắt biếc đã có trong phiếu hoặc kho, không xóa mà chuyển ngừng bán."""
    ma = lay_ma_sach("Mắt biếc")
    ban_dau = sach_mau("Mắt biếc")["trangthai"]

    # Điều kiện: sách thật sự đã phát sinh giao dịch
    dang_dung = query_one(
        """SELECT 1 AS x WHERE EXISTS (SELECT 1 FROM CTPhieuNhap WHERE MaSach = %s)
              OR EXISTS (SELECT 1 FROM CTPhieuXuat WHERE MaSach = %s)
              OR EXISTS (SELECT 1 FROM ChiTietKho WHERE MaSach = %s)""",
        (ma, ma, ma))
    assert dang_dung is not None, "Mắt biếc chưa có trong phiếu nhập, phiếu xuất hay kho"

    try:
        # Đặt về đang bán trước để thấy rõ việc chuyển sang ngừng bán
        execute("UPDATE Sach SET TrangThai = TRUE WHERE MaSach = %s", (ma,))
        truoc = dem_sach()

        res, _ = goi(f"/books/delete/{ma}", method="post")

        assert res.status_code == 302
        assert dem_sach() == truoc
        sau = query_one("SELECT TrangThai FROM Sach WHERE MaSach = %s", (ma,))
        assert sau is not None
        assert sau["trangthai"] is False
    finally:
        # Trả trạng thái về như lúc đầu để dữ liệu mẫu không bị đổi
        execute("UPDATE Sach SET TrangThai = %s WHERE MaSach = %s", (ban_dau, ma))
