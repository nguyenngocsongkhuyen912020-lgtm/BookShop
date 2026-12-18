"""Unit Test cho module Quản lý kho bằng unittest và Mock."""

import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask

from modules import warehouses


def kho_mau():
    return {
        "makho": 1,
        "tenkho": "Kho kiểm thử",
        "diachi": "Đà Nẵng",
        "trangthai": True,
    }


class TestQuanLyKho(unittest.TestCase):

    def setUp(self):
        """Khởi tạo Flask test client trước mỗi test case."""
        template_dir = Path(__file__).resolve().parents[1] / "templates"

        app = Flask(
            __name__,
            template_folder=str(template_dir)
        )
        app.secret_key = "unit-test-secret"
        app.config["TESTING"] = True
        app.register_blueprint(warehouses.warehouses_bp)

        self.client = app.test_client()

    # 1. Kiểm tra hàm xử lý dữ liệu kho

    def test_doc_form_hop_le(self):
        loi, data = warehouses._doc_form({
            "tenkho": " Kho mới ",
            "diachi": " Đà Nẵng ",
            "trangthai": "1",
        })

        self.assertIsNone(loi)
        self.assertEqual(data, {
            "tenkho": "Kho mới",
            "diachi": "Đà Nẵng",
            "trangthai": True,
        })

    def test_doc_form_thieu_ten_kho(self):
        loi, data = warehouses._doc_form({
            "tenkho": " ",
            "diachi": "Đà Nẵng",
        })

        self.assertEqual(loi, "Vui lòng nhập tên kho.")
        self.assertIsNone(data)

    def test_doc_form_thieu_dia_chi(self):
        loi, data = warehouses._doc_form({
            "tenkho": "Kho mới",
            "diachi": " ",
        })

        self.assertEqual(loi, "Vui lòng nhập địa chỉ kho.")
        self.assertIsNone(data)

    def test_doc_form_ten_kho_qua_200_ky_tu(self):
        loi, data = warehouses._doc_form({
            "tenkho": "A" * 201,
            "diachi": "Đà Nẵng",
        })

        self.assertEqual(
            loi,
            "Tên kho không được vượt quá 200 ký tự."
        )
        self.assertIsNone(data)

    def test_doc_form_dia_chi_qua_200_ky_tu(self):
        loi, data = warehouses._doc_form({
            "tenkho": "Kho mới",
            "diachi": "A" * 201,
        })

        self.assertEqual(
            loi,
            "Địa chỉ kho không được vượt quá 200 ký tự."
        )
        self.assertIsNone(data)

    # 2. Kiểm tra chức năng danh sách kho

    @patch.object(warehouses, "query_all", return_value=[kho_mau()])
    def test_danh_sach_kho_hien_thi_thanh_cong(self, mock_query):
        response = self.client.get("/warehouses/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Kho ki", response.data)
        mock_query.assert_called_once()

    # 3. Kiểm tra chức năng thêm kho

    def test_hien_thi_form_them_kho(self):
        response = self.client.get("/warehouses/add")

        self.assertEqual(response.status_code, 200)

    @patch.object(warehouses, "execute")
    def test_them_kho_hop_le(self, mock_execute):
        response = self.client.post("/warehouses/add", data={
            "tenkho": "Kho mới",
            "diachi": "Đà Nẵng",
            "trangthai": "1",
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/warehouses/"))
        mock_execute.assert_called_once()
        self.assertEqual(
            mock_execute.call_args.args[1],
            ("Kho mới", "Đà Nẵng", True)
        )

    @patch.object(warehouses, "execute")
    def test_them_kho_thieu_ten(self, mock_execute):
        response = self.client.post("/warehouses/add", data={
            "tenkho": "",
            "diachi": "Đà Nẵng",
        })

        self.assertEqual(response.status_code, 200)
        mock_execute.assert_not_called()

    @patch.object(warehouses, "execute")
    def test_them_kho_thieu_dia_chi(self, mock_execute):
        response = self.client.post("/warehouses/add", data={
            "tenkho": "Kho mới",
            "diachi": "",
        })

        self.assertEqual(response.status_code, 200)
        mock_execute.assert_not_called()

    # 4. Kiểm tra chức năng sửa kho

    @patch.object(warehouses, "query_one", return_value=kho_mau())
    def test_hien_thi_form_sua_kho(self, mock_query):
        response = self.client.get("/warehouses/edit/1")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Kho ki", response.data)
        mock_query.assert_called_once()

    @patch.object(warehouses, "execute")
    @patch.object(warehouses, "query_one", return_value=kho_mau())
    def test_sua_kho_hop_le(self, mock_query, mock_execute):
        response = self.client.post("/warehouses/edit/1", data={
            "tenkho": "Kho đã cập nhật",
            "diachi": "Hồ Chí Minh",
            "trangthai": "0",
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/warehouses/"))
        mock_execute.assert_called_once()
        self.assertEqual(
            mock_execute.call_args.args[1],
            ("Kho đã cập nhật", "Hồ Chí Minh", False, 1)
        )

    @patch.object(warehouses, "query_one", return_value=None)
    def test_sua_kho_khong_ton_tai(self, mock_query):
        response = self.client.get("/warehouses/edit/999")

        self.assertEqual(response.status_code, 404)
        mock_query.assert_called_once()

    # 5. Kiểm tra chức năng xem chi tiết kho

    @patch.object(
        warehouses,
        "query_all",
        return_value=[{
            "masach": 1,
            "tensach": "Sách kiểm thử",
            "soluongton": 30,
        }]
    )
    @patch.object(warehouses, "query_one", return_value=kho_mau())
    def test_xem_chi_tiet_kho(self, mock_query_one, mock_query_all):
        response = self.client.get("/warehouses/view/1")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Sách kiểm thử".encode(), response.data)
        mock_query_one.assert_called_once()
        mock_query_all.assert_called_once()

    @patch.object(warehouses, "query_one", return_value=None)
    def test_xem_chi_tiet_kho_khong_ton_tai(self, mock_query):
        response = self.client.get("/warehouses/view/999")

        self.assertEqual(response.status_code, 404)
        mock_query.assert_called_once()

    # 6. Kiểm tra chức năng xem tồn kho

    @patch.object(
        warehouses,
        "query_all",
        side_effect=[
            [{"makho": 1, "tenkho": "Kho kiểm thử"}],
            [{
                "makho": 1,
                "tenkho": "Kho kiểm thử",
                "masach": 1,
                "tensach": "Sách kiểm thử",
                "soluongton": 30,
            }],
        ]
    )
    def test_xem_danh_sach_ton_kho(self, mock_query):
        response = self.client.get("/warehouses/inventory?makho=1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            mock_query.call_args_list[1].args[1],
            (1, 1)
        )
        self.assertIn("Sách kiểm thử".encode(), response.data)

    @patch.object(warehouses, "query_all", return_value=[])
    def test_loc_ton_kho_bang_ma_kho_khong_hop_le(self, mock_query):
        response = self.client.get("/warehouses/inventory?makho=abc")

        self.assertEqual(response.status_code, 400)
        mock_query.assert_called_once()

    # 7. Kiểm tra chức năng điều chỉnh tồn kho

    @patch.object(warehouses, "execute")
    @patch.object(
        warehouses,
        "query_one",
        side_effect=[{"makho": 1}, {"masach": 2}]
    )
    def test_dieu_chinh_ton_kho_hop_le(
        self, mock_query, mock_execute
    ):
        response = self.client.post(
            "/warehouses/inventory/adjust/1/2",
            data={"soluongton": "40"}
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(mock_query.call_count, 2)
        mock_execute.assert_called_once()
        self.assertEqual(
            mock_execute.call_args.args[1],
            (1, 2, 40)
        )

    @patch.object(warehouses, "execute")
    @patch.object(warehouses, "query_one")
    def test_dieu_chinh_ton_kho_bang_so_am(
        self, mock_query, mock_execute
    ):
        response = self.client.post(
            "/warehouses/inventory/adjust/1/2",
            data={"soluongton": "-1"}
        )

        self.assertEqual(response.status_code, 302)
        mock_query.assert_not_called()
        mock_execute.assert_not_called()

    @patch.object(warehouses, "execute")
    def test_dieu_chinh_ton_kho_bang_du_lieu_khong_phai_so(
        self, mock_execute
    ):
        response = self.client.post(
            "/warehouses/inventory/adjust/1/2",
            data={"soluongton": "abc"}
        )

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_not_called()

    @patch.object(warehouses, "execute")
    @patch.object(
        warehouses,
        "query_one",
        side_effect=[None, {"masach": 2}]
    )
    def test_dieu_chinh_ton_kho_khi_kho_khong_ton_tai(
        self, mock_query, mock_execute
    ):
        response = self.client.post(
            "/warehouses/inventory/adjust/1/2",
            data={"soluongton": "40"}
        )

        self.assertEqual(response.status_code, 404)
        mock_execute.assert_not_called()

    @patch.object(warehouses, "execute")
    @patch.object(
        warehouses,
        "query_one",
        side_effect=[{"makho": 1}, None]
    )
    def test_dieu_chinh_ton_kho_khi_sach_khong_ton_tai(
        self, mock_query, mock_execute
    ):
        response = self.client.post(
            "/warehouses/inventory/adjust/1/2",
            data={"soluongton": "40"}
        )

        self.assertEqual(response.status_code, 404)
        mock_execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
