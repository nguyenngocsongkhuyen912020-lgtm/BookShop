"""Unit test module Sách (modules/books.py), dùng unittest và mock.

Ba hàm truy vấn CSDL mà books.py gọi (query_all, query_one, execute) được giả lập
bằng unittest.mock, nên test không cần kết nối PostgreSQL và không đụng vào dữ liệu thật.
Mỗi test kiểm tra route trả về, chuyển hướng hoặc báo lỗi đúng không, và route có gọi
(hoặc không gọi) lệnh ghi CSDL với đúng tham số hay không.
"""
import os
import sys
import unittest
from decimal import Decimal
from unittest.mock import patch

# Cho phép import app.py ở thư mục gốc dự án
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import template_rendered

from app import app

app.config["TESTING"] = True
client = app.test_client()

# ---- Dữ liệu giả dùng chung ----

CHI_PHEO = {
    "masach": 4, "tensach": "Chí Phèo", "tentacgia": "Nam Cao",
    "tentheloai": "Văn học Việt Nam", "tennxb": "NXB Văn học",
    "giaban": Decimal("45000"), "trangthai": True, "dangdung": True,
}
DOI_THUA = {
    "masach": 13, "tensach": "Đời Thừa", "tentacgia": "Hồ Chí Minh",
    "tentheloai": "Kỹ năng sống", "tennxb": "NXB Kim Đồng",
    "giaban": Decimal("40000"), "trangthai": True, "dangdung": False,
}
DUONG_KACH_MENH = {
    "masach": 11, "tensach": "Đường Kách Mệnh", "tentacgia": "Lý Thường Kiệt",
    "tentheloai": "Chính trị", "tennxb": "NXB Hội Nhà văn",
    "giaban": Decimal("200000"), "trangthai": True, "dangdung": False,
}
TON_KHO_CHI_PHEO = [
    {"tenkho": "Kho Đà Nẵng", "soluongton": 35},
    {"tenkho": "Kho trung tâm", "soluongton": 120},
]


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


def dong_sach_trong_db(masach, tensach, matacgia):
    """Một dòng sách như câu SELECT của trang sửa trả về."""
    return {
        "masach": masach, "tensach": tensach, "matacgia": matacgia,
        "matheloai": 1, "manxb": 1, "giaban": Decimal("45000"), "trangthai": True,
    }


def form_them(**thay_doi):
    """Form thêm sách hợp lệ (tác giả Nam Cao), có thể ghi đè từng ô."""
    form = {
        "tensach": "Sách Test 01", "matacgia": "2",
        "matheloai": "1", "manxb": "1", "giaban": "50000",
    }
    form.update(thay_doi)
    return form


def form_sua(**thay_doi):
    """Form sửa sách, mặc định là dữ liệu hiện tại của Chí Phèo."""
    form = {
        "tensach": "Chí Phèo", "matacgia": "2", "matheloai": "1",
        "manxb": "1", "giaban": "45000", "trangthai": "1",
    }
    form.update(thay_doi)
    return form


class TestSach(unittest.TestCase):
    def setUp(self):
        self.query_all = self._gia_lap("modules.books.query_all", [])
        self.query_one = self._gia_lap("modules.books.query_one", None)
        self.execute = self._gia_lap("modules.books.execute", None)

    def _gia_lap(self, ten, gia_tri_tra_ve):
        p = patch(ten, return_value=gia_tri_tra_ve)
        mock = p.start()
        self.addCleanup(p.stop)
        return mock

    # ------------------------------------------------ Xem danh sách và tìm kiếm

    def test_tc01_xem_danh_sach(self):
        """TC01 - Xem danh sách: lấy toàn bộ sách."""
        ds = [CHI_PHEO, DOI_THUA, DUONG_KACH_MENH]
        self.query_all.return_value = ds

        res, ctx = goi("/books/")

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["books"], ds)
        sql, params = self.query_all.call_args.args
        self.assertIsNone(params)  # không có điều kiện lọc
        for cot in ("s.MaSach", "s.TenSach", "tg.TenTacGia", "tl.TenTheLoai",
                    "nxb.TenNXB", "s.GiaBan", "s.TrangThai"):
            self.assertIn(cot, sql)

    def test_tc02_tim_theo_ten_sach(self):
        """TC02 - Tìm kiếm: tìm theo tên sách, từ khóa "đời thừa"."""
        self.query_all.return_value = [DOI_THUA]

        res, ctx = goi("/books/", query_string={"q": "đời thừa"})

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["books"], [DOI_THUA])
        sql, params = self.query_all.call_args.args
        self.assertIn("s.TenSach ILIKE %s", sql)
        self.assertEqual(params, ("%đời thừa%",) * 4 + ("đời thừa",))

    def test_tc03_tim_theo_ma_sach(self):
        """TC03 - Tìm kiếm: tìm theo mã sách, từ khóa "13"."""
        self.query_all.return_value = [DOI_THUA]

        res, ctx = goi("/books/", query_string={"q": "13"})

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["books"], [DOI_THUA])
        sql, params = self.query_all.call_args.args
        self.assertIn("s.MaSach::text = %s", sql)  # mã khớp đúng hoàn toàn
        self.assertEqual(params[-1], "13")

    def test_tc04_tim_theo_ten_tac_gia(self):
        """TC04 - Tìm kiếm: tìm theo tên tác giả, từ khóa "lý thường kiệt"."""
        self.query_all.return_value = [DUONG_KACH_MENH]

        res, ctx = goi("/books/", query_string={"q": "lý thường kiệt"})

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["books"], [DUONG_KACH_MENH])
        sql, params = self.query_all.call_args.args
        self.assertIn("tg.TenTacGia ILIKE %s", sql)
        self.assertEqual(params, ("%lý thường kiệt%",) * 4 + ("lý thường kiệt",))

    # ------------------------------------------------ Thêm sách

    def test_tc05_them_sach_hop_le(self):
        """TC05 - Thêm sách: dữ liệu hợp lệ, lưu thành công."""
        res, _ = goi("/books/add", method="post", data=form_them())

        self.assertEqual(res.status_code, 302)
        self.assertTrue(res.headers["Location"].endswith("/books/"))
        self.execute.assert_called_once()
        sql, params = self.execute.call_args.args
        self.assertIn("INSERT INTO Sach", sql)
        self.assertEqual(params, ("Sách Test 01", "2", "1", "1", Decimal("50000")))

    def test_tc06_them_sach_thieu_ten(self):
        """TC06 - Thêm sách: thiếu tên sách, báo lỗi và không lưu."""
        res, ctx = goi("/books/add", method="post", data=form_them(tensach=""))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["loi"], "Vui lòng nhập tên sách.")
        self.execute.assert_not_called()

    def test_tc07_them_sach_chua_chon_tac_gia(self):
        """TC07 - Thêm sách: chưa chọn tác giả, báo lỗi và không lưu."""
        res, ctx = goi("/books/add", method="post",
                       data=form_them(tensach="Sách Test 02", matacgia=""))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            ctx["loi"], "Vui lòng chọn đầy đủ tác giả, thể loại và nhà xuất bản.")
        self.execute.assert_not_called()

    def test_tc08_them_sach_gia_bang_0(self):
        """TC08 - Thêm sách: giá bán bằng 0, không cho lưu."""
        res, ctx = goi("/books/add", method="post",
                       data=form_them(tensach="Sách Test 03", giaban="0"))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["loi"], "Giá bán phải là số lớn hơn 0.")
        self.execute.assert_not_called()

    def test_tc09_them_sach_gia_am(self):
        """TC09 - Thêm sách: giá bán âm, không cho lưu."""
        res, ctx = goi("/books/add", method="post",
                       data=form_them(tensach="Sách Test 04", giaban="-1000"))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["loi"], "Giá bán phải là số lớn hơn 0.")
        self.execute.assert_not_called()

    def test_tc10_them_sach_trung_ten_va_tac_gia(self):
        """TC10 - Thêm sách: trùng tên và tác giả với sách đã có, báo đã tồn tại."""
        self.query_one.return_value = {"masach": 4}  # CSDL báo đã có sách này

        res, ctx = goi("/books/add", method="post", data=form_them(tensach="Chí Phèo"))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["loi"], "Sách này đã có trong hệ thống.")
        self.assertTrue(ctx["sach_da_co"])
        self.assertEqual(self.query_one.call_args.args[1], ("Chí Phèo", "2"))
        self.execute.assert_not_called()

    # ------------------------------------------------ Sửa sách

    def test_tc11_sua_thong_tin_sach(self):
        """TC11 - Sửa sách: đổi giá bán của Chí Phèo thành 60000, cập nhật đúng."""
        # Lần 1: lấy sách đang sửa. Lần 2: kiểm tra trùng, không có sách khác trùng.
        self.query_one.side_effect = [dong_sach_trong_db(4, "Chí Phèo", 2), None]

        res, _ = goi("/books/edit/4", method="post", data=form_sua(giaban="60000"))

        self.assertEqual(res.status_code, 302)
        self.assertTrue(res.headers["Location"].endswith("/books/"))
        self.execute.assert_called_once()
        sql, params = self.execute.call_args.args
        self.assertIn("UPDATE Sach", sql)
        self.assertEqual(
            params, ("Chí Phèo", "2", "1", "1", Decimal("60000"), True, 4))

    def test_tc12_sua_thanh_trung_ten_va_tac_gia_cua_sach_khac(self):
        """TC12 - Sửa sách: sửa Đời Thừa thành Chí Phèo của Nam Cao, không cho lưu."""
        # Lần 1: lấy sách đang sửa (Đời Thừa). Lần 2: có một sách khác bị trùng.
        self.query_one.side_effect = [
            dong_sach_trong_db(13, "Đời Thừa", 5), {"masach": 4}]

        res, ctx = goi("/books/edit/13", method="post",
                       data=form_sua(tensach="Chí Phèo", matacgia="2"))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            ctx["loi"], "Đã có một cuốn sách khác cùng tên và tác giả trong hệ thống.")
        self.assertEqual(self.query_one.call_args.args[1], ("Chí Phèo", "2", 13))
        self.execute.assert_not_called()

    # ------------------------------------------------ Xem chi tiết

    def test_tc13_xem_chi_tiet_sach_kem_ton_kho(self):
        """TC13 - Xem chi tiết: sách Chí Phèo, hiển thị thông tin và tồn kho từng kho."""
        self.query_one.return_value = CHI_PHEO
        self.query_all.return_value = TON_KHO_CHI_PHEO

        res, ctx = goi("/books/view/4")

        self.assertEqual(res.status_code, 200)
        self.assertEqual(ctx["sach"], CHI_PHEO)
        self.assertEqual(ctx["ton_kho"], TON_KHO_CHI_PHEO)
        sql, params = self.query_all.call_args.args
        self.assertIn("ChiTietKho", sql)
        self.assertEqual(params, (4,))

    # ------------------------------------------------ Xóa sách

    def test_tc14_xoa_sach_chua_phat_sinh_giao_dich(self):
        """TC14 - Xóa sách: sách chưa có trong phiếu nhập, phiếu xuất, kho thì xóa hẳn."""
        # Lần 1: sách có tồn tại. Lần 2: không tìm thấy phiếu hay kho nào dùng sách này.
        self.query_one.side_effect = [{"masach": 14}, None]

        res, _ = goi("/books/delete/14", method="post")

        self.assertEqual(res.status_code, 302)
        self.assertTrue(res.headers["Location"].endswith("/books/"))
        self.execute.assert_called_once()
        sql, params = self.execute.call_args.args
        self.assertIn("DELETE FROM Sach", sql)
        self.assertEqual(params, (14,))

    def test_tc15_xoa_sach_da_phat_sinh_giao_dich(self):
        """TC15 - Xóa sách: sách đã có trong phiếu hoặc kho, chuyển sang ngừng bán."""
        # Lần 1: sách có tồn tại. Lần 2: sách đang được phiếu hoặc kho tham chiếu.
        self.query_one.side_effect = [{"masach": 1}, {"x": 1}]

        res, _ = goi("/books/delete/1", method="post")

        self.assertEqual(res.status_code, 302)
        self.execute.assert_called_once()
        sql, params = self.execute.call_args.args
        self.assertIn("UPDATE Sach SET TrangThai = FALSE", sql)
        self.assertNotIn("DELETE", sql)
        self.assertEqual(params, (1,))


if __name__ == "__main__":
    unittest.main()
