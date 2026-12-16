"""Unit tests for BookShop US06 - Le Thi A Na."""
import unittest
from datetime import datetime
from decimal import Decimal

from werkzeug.datastructures import MultiDict
from modules.imports import doc_form


class TestDocForm(unittest.TestCase):
    """Test the validation and conversion of receipt form data."""

    def setUp(self):
        self.form = MultiDict([
            ("mancc", "1"), ("makho", "1"),
            ("ngaynhap", "2026-12-16T14:24"),
            ("masach", "1"), ("soluong", "10"),
            ("dongianhap", "60000"),
        ])
        self.date = datetime(2026, 12, 16, 14, 24)

    def assert_form_error(self, expected):
        with self.assertRaises(ValueError) as ctx:
            doc_form(self.form)
        self.assertEqual(str(ctx.exception), expected)

    def add_book(self, masach, soluong, dongia):
        self.form.add("masach", masach)
        self.form.add("soluong", soluong)
        self.form.add("dongianhap", dongia)

    def test_ut01_valid_receipt(self):
        self.assertEqual(doc_form(self.form), (1, 1, self.date, [
            {"masach": 1, "soluong": 10, "dongianhap": Decimal("60000")}
        ]))
        self.assertIsInstance(doc_form(self.form)[3][0]["dongianhap"], Decimal)

    def test_ut02_missing_supplier(self):
        self.form["mancc"] = ""
        self.assert_form_error("Vui lòng chọn nhà cung cấp.")

    def test_ut03_missing_warehouse(self):
        self.form["makho"] = ""
        self.assert_form_error("Vui lòng chọn kho nhận.")

    def test_ut04_no_book_rows(self):
        for key in ("masach", "soluong", "dongianhap"):
            self.form.poplist(key)
        self.assert_form_error("Phiếu nhập phải có ít nhất một dòng sách.")

    def test_ut05_missing_book(self):
        self.form["masach"] = ""
        self.assert_form_error("Dòng 1: Chưa chọn sách.")

    def test_ut06_zero_quantity(self):
        self.form["soluong"] = "0"
        self.assert_form_error("Dòng 1: Số lượng phải là số nguyên dương.")

    def test_ut07_negative_quantity(self):
        self.form["soluong"] = "-5"
        self.assert_form_error("Dòng 1: Số lượng phải là số nguyên dương.")

    def test_ut08_fractional_quantity(self):
        self.form["soluong"] = "1.5"
        self.assert_form_error("Dòng 1: Số lượng phải là số nguyên dương.")

    def test_ut09_text_quantity(self):
        self.form["soluong"] = "abc"
        self.assert_form_error("Dòng 1: Số lượng phải là số nguyên dương.")

    def test_ut10_zero_price(self):
        self.form["dongianhap"] = "0"
        self.assert_form_error("Dòng 1: Đơn giá nhập không hợp lệ.")

    def test_ut11_negative_price(self):
        self.form["dongianhap"] = "-50000"
        self.assert_form_error("Dòng 1: Đơn giá nhập không hợp lệ.")

    def test_ut12_text_price(self):
        self.form["dongianhap"] = "abc"
        self.assert_form_error("Dòng 1: Đơn giá nhập không hợp lệ.")

    def test_ut13_invalid_date(self):
        self.form["ngaynhap"] = "abc"
        self.assert_form_error("Ngày nhập không hợp lệ.")

    def test_ut14_duplicate_book(self):
        self.add_book("1", "5", "40000")
        self.assert_form_error("Không được chọn trùng sách trong một phiếu.")

    def test_ut15_multiple_valid_books(self):
        self.add_book("4", "5", "40000")
        self.assertEqual(doc_form(self.form), (1, 1, self.date, [
            {"masach": 1, "soluong": 10, "dongianhap": Decimal("60000")},
            {"masach": 4, "soluong": 5, "dongianhap": Decimal("40000")},
        ]))
        self.assertTrue(all(isinstance(row["dongianhap"], Decimal)
                            for row in doc_form(self.form)[3]))

    def test_ut16_excess_price_precision(self):
        self.form["dongianhap"] = "100.123"
        self.assert_form_error("Dòng 1: Đơn giá nhập không hợp lệ.")

    def test_ut17_mismatched_detail_lengths(self):
        self.form.add("masach", "4")
        self.form.add("dongianhap", "40000")
        self.assert_form_error("Dữ liệu chi tiết không hợp lệ.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
