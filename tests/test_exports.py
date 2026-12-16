"""Unit Test cho module Quản lý phiếu xuất (PhieuXuat, CTPhieuXuat, ChiTietKho)."""

import unittest
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from flask import Flask

import modules.exports as exports_mod


class _DummyCursor:
    """Con trỏ giả lập cho `with transaction() as cur:`."""

    def __init__(self, stock_map, fail_on_insert_detail=False, fail_on_update_stock=False):
        self.stock_map = dict(stock_map)
        self.fail_on_insert_detail = fail_on_insert_detail
        self.fail_on_update_stock = fail_on_update_stock
        self.executed = []
        self._last_fetchone = None
        self._next_px_id = 101

    def execute(self, sql, params=None):
        normalized = " ".join(sql.split()).upper()
        self.executed.append((normalized, params))

        if normalized.startswith("INSERT INTO PHIEUXUAT"):
            self._last_fetchone = {"maphieuxuat": self._next_px_id}
            self._next_px_id += 1
        elif normalized.startswith("SELECT SOLUONGTON FROM CHITIETKHO"):
            makho, masach = params
            val = self.stock_map.get((makho, masach))
            self._last_fetchone = {"soluongton": val} if val is not None else None
        elif normalized.startswith("INSERT INTO CTPHIEUXUAT"):
            if self.fail_on_insert_detail:
                raise RuntimeError("Lỗi chèn CTPhieuXuat")
        elif normalized.startswith("UPDATE CHITIETKHO"):
            if self.fail_on_update_stock:
                raise RuntimeError("Lỗi cập nhật tồn kho")
            soluong, makho, masach = params
            current = self.stock_map.get((makho, masach), 0)
            self.stock_map[(makho, masach)] = current - soluong

    def fetchone(self):
        return self._last_fetchone


class _DummyTransaction:
    """Context manager giả lập `transaction()` và ghi nhận commit/rollback."""

    def __init__(self, cursor):
        self.cursor = cursor
        self.committed = False
        self.rolled_back = False

    def __enter__(self):
        return self.cursor

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.rolled_back = True
            return False
        self.committed = True
        return False


class TestExportsModule(unittest.TestCase):
    def setUp(self):
        project_root = Path(__file__).resolve().parents[1]
        self.app = Flask(
            __name__,
            template_folder=str(project_root / "templates"),
            static_folder=str(project_root / "static"),
        )
        self.app.config["SECRET_KEY"] = "unit-test-secret"
        self.app.config["TESTING"] = True
        self.app.register_blueprint(exports_mod.exports_bp)
        self.client = self.app.test_client()

        self.warehouses = [
            {"makho": 1, "tenkho": "Kho A", "diachi": "Đà Nẵng", "trangthai": True},
            {"makho": 2, "tenkho": "Kho B", "diachi": "Huế", "trangthai": True},
            {"makho": 3, "tenkho": "Kho C", "diachi": "Quảng Nam", "trangthai": False},
        ]
        self.books = [
            {"masach": 10, "tensach": "Lập trình Python", "giaban": Decimal("120000"), "trangthai": True},
            {"masach": 20, "tensach": "Cơ sở dữ liệu", "giaban": Decimal("150000"), "trangthai": True},
            {"masach": 30, "tensach": "Mạng máy tính", "giaban": Decimal("180000"), "trangthai": True},
        ]
        self.stocks = [
            {"makho": 1, "masach": 10, "soluongton": 50},
            {"makho": 1, "masach": 20, "soluongton": 30},
            {"makho": 2, "masach": 10, "soluongton": 100},
        ]

    def _mock_query_one(self, sql, params=None):
        normalized = " ".join(sql.split()).upper()
        if "FROM KHO" in normalized and params:
            return next((w for w in self.warehouses if w["makho"] == params[0]), None)
        if "FROM PHIEUXUAT PX" in normalized and params:
            if params[0] == 1:
                return {
                    "maphieuxuat": 1,
                    "ngayxuat": datetime(2026, 12, 16, 10, 0, 0),
                    "lydo": "Xuất bán lẻ",
                    "makho": 1,
                    "tenkho": "Kho A",
                    "diachi": "Đà Nẵng",
                }
            return None
        return None

    def _mock_query_all(self, sql, params=None):
        normalized = " ".join(sql.split()).upper()
        if "FROM KHO" in normalized:
            return [w for w in self.warehouses if w.get("trangthai", True)]
        if "FROM SACH" in normalized:
            return self.books
        if "WHERE MAKHO = %S" in normalized and "FROM CHITIETKHO" in normalized and params:
            return [s for s in self.stocks if s["makho"] == params[0]]
        if "FROM CHITIETKHO" in normalized:
            return self.stocks
        if "FROM PHIEUXUAT PX" in normalized:
            return [
                {
                    "maphieuxuat": 1,
                    "ngayxuat": datetime(2026, 12, 16, 10, 0, 0),
                    "lydo": "Xuất bán lẻ",
                    "makho": 1,
                    "tenkho": "Kho A",
                    "tong_so_luong": 5,
                    "tong_tien": Decimal("600000"),
                    "so_dau_sach": 1,
                }
            ]
        if "FROM CTPHIEUXUAT CT" in normalized and params:
            if params[0] == 1:
                return [
                    {
                        "masach": 10,
                        "tensach": "Lập trình Python",
                        "soluong": 5,
                        "dongiaxuat": Decimal("120000"),
                        "thanh_tien": Decimal("600000"),
                    }
                ]
            return []
        return []

    def _patch_db(self, stock_map=None, fail_detail=False, fail_update=False):
        initial_stock = (
            stock_map
            if stock_map is not None
            else {(s["makho"], s["masach"]): s["soluongton"] for s in self.stocks}
        )
        cursor = _DummyCursor(
            initial_stock,
            fail_on_insert_detail=fail_detail,
            fail_on_update_stock=fail_update,
        )
        tx = _DummyTransaction(cursor)
        return (
            patch.object(exports_mod, "query_one", side_effect=self._mock_query_one),
            patch.object(exports_mod, "query_all", side_effect=self._mock_query_all),
            patch.object(exports_mod, "transaction", return_value=tx),
            cursor,
            tx,
        )

    def test_px01_xem_danh_sach_phieu_xuat(self):
        p1, p2, p3, _, _ = self._patch_db()
        with p1, p2, p3:
            res = self.client.get("/exports/")
            self.assertEqual(res.status_code, 200)
            self.assertIn(b"PX001", res.data)
            self.assertIn("Kho A".encode("utf-8"), res.data)

    def test_px02_tao_phieu_xuat_hop_le(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "lydo": "Xuất bán lẻ",
                    "masach[]": ["10"],
                    "soluong[]": ["5"],
                    "dongiaxuat[]": ["120000"],
                },
                follow_redirects=False,
            )
            self.assertEqual(res.status_code, 302)
            self.assertTrue(res.location.endswith("/exports/"))
            self.assertTrue(tx.committed)

    def test_px03_khong_chon_kho(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "",
                    "masach[]": ["10"],
                    "soluong[]": ["2"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 50)

    def test_px04_khong_chon_sach(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": [""],
                    "soluong[]": ["2"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 50)

    def test_px05_so_luong_bang_0(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["0"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 50)

    def test_px06_so_luong_am(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["-2"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 50)

    def test_px07_don_gia_bang_0(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["2"],
                    "dongiaxuat[]": ["0"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 50)

    def test_px08_xuat_sach_du_ton_kho(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["5"],
                    "dongiaxuat[]": ["120000"],
                },
                follow_redirects=False,
            )
            self.assertEqual(res.status_code, 302)
            self.assertTrue(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 45)

    def test_px09_xuat_vuot_ton_kho(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["999"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 50)

    def test_px10_sach_khong_ton_tai_trong_kho(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["30"],
                    "soluong[]": ["1"],
                    "dongiaxuat[]": ["180000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)

    def test_px11_xuat_nhieu_loai_sach(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10", "20"],
                    "soluong[]": ["4", "6"],
                    "dongiaxuat[]": ["120000", "150000"],
                },
                follow_redirects=False,
            )
            self.assertEqual(res.status_code, 302)
            self.assertTrue(tx.committed)
            detail_inserts = [
                sql for sql, _ in cursor.executed if sql.startswith("INSERT INTO CTPHIEUXUAT")
            ]
            self.assertEqual(len(detail_inserts), 2)
            self.assertEqual(cursor.stock_map[(1, 10)], 46)
            self.assertEqual(cursor.stock_map[(1, 20)], 24)

    def test_px12_xuat_tai_kho_a_chi_giam_kho_a(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["10"],
                    "dongiaxuat[]": ["120000"],
                },
                follow_redirects=False,
            )
            self.assertEqual(res.status_code, 302)
            self.assertTrue(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 40)
            self.assertEqual(cursor.stock_map[(2, 10)], 100)

    def test_px13_xem_chi_tiet_phieu_xuat(self):
        p1, p2, p3, _, _ = self._patch_db()
        with p1, p2, p3:
            res = self.client.get("/exports/1")
            self.assertEqual(res.status_code, 200)
            self.assertIn(b"PX001", res.data)
            self.assertIn("Lập trình Python".encode("utf-8"), res.data)

    def test_px14_kho_ngung_hoat_dong(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "3",
                    "masach[]": ["10"],
                    "soluong[]": ["1"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)

    def test_px15_phieu_xuat_khong_ton_tai(self):
        p1, p2, p3, _, _ = self._patch_db()
        with p1, p2, p3:
            res = self.client.get("/exports/9999", follow_redirects=False)
            self.assertEqual(res.status_code, 302)
            self.assertTrue(res.location.endswith("/exports/"))

    def test_px16_rollback_khi_loi_transaction(self):
        p1, p2, p3, _, tx = self._patch_db(fail_update=True)
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["5"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertTrue(tx.rolled_back)

    def test_px17_so_luong_dang_chu(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["abc"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)

    def test_px18_so_luong_thap_phan(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["2.5"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)

    def test_px19_don_gia_am(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["2"],
                    "dongiaxuat[]": ["-50000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)

    def test_px20_don_gia_dang_chu(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["2"],
                    "dongiaxuat[]": ["xyz"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)

    def test_px21_ngay_xuat_sai_dinh_dang(self):
        p1, p2, p3, _, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "ngayxuat": "31/02/2026",
                    "masach[]": ["10"],
                    "soluong[]": ["2"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)

    def test_px22_gop_dong_trung_ma_sach(self):
        p1, p2, p3, cursor, tx = self._patch_db()
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10", "10"],
                    "soluong[]": ["3", "4"],
                    "dongiaxuat[]": ["120000", "120000"],
                },
                follow_redirects=False,
            )
            self.assertEqual(res.status_code, 302)
            self.assertTrue(tx.committed)
            self.assertEqual(cursor.stock_map[(1, 10)], 43)

    def test_px23_rollback_khi_loi_chen_chi_tiet(self):
        p1, p2, p3, _, tx = self._patch_db(fail_detail=True)
        with p1, p2, p3:
            res = self.client.post(
                "/exports/add",
                data={
                    "makho": "1",
                    "masach[]": ["10"],
                    "soluong[]": ["5"],
                    "dongiaxuat[]": ["120000"],
                },
            )
            self.assertEqual(res.status_code, 200)
            self.assertFalse(tx.committed)
            self.assertTrue(tx.rolled_back)


if __name__ == "__main__":
    unittest.main()