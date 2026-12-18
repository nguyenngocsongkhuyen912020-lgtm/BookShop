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
   - OK       : Ca kiểm thử đạt yêu cầu.
   - FAIL     : Ca kiểm thử không đạt yêu cầu.
   - ERROR    : Lỗi xảy ra trong quá trình thực thi.

4. LƯU Ý
   - Thực hiện lệnh tại thư mục gốc BookShop.
   - Sử dụng unittest (thư viện có sẵn trong Python) và Flask.
   - Sử dụng unittest.mock.patch để giả lập các thao tác
     truy vấn và cập nhật dữ liệu.
   - Không thao tác trực tiếp trên PostgreSQL.
   - Kết quả kiểm thử được xác định dựa trên các assertion
     trong từng phương thức kiểm thử.

5. CÀI ĐẶT MÔI TRƯỜNG KIỂM THỬ
   - unittest: Có sẵn trong Python, không cần cài đặt.
   - Nếu chưa cài Flask:
       python -m pip install Flask

6. CÁCH THỰC HIỆN KIỂM THỬ
a. Chạy toàn bộ các file kiểm thử trong thư mục tests:

    python -m unittest discover -s tests -p "test_*.py" -v

b. Chạy riêng file kiểm thử nhà cung cấp và nhà xuất bản:

    python -m unittest tests.test_suppliers_publishers -v

Hoặc sử dụng cơ chế discover:

    python -m unittest discover -s tests -p "test_suppliers_publishers.py" -v
=========================================================
"""

import unittest
from unittest.mock import patch

from flask import Flask

from modules import suppliers as sup
from modules import publishers as pub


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
# LỚP CẤU HÌNH DÙNG CHUNG CHO KIỂM THỬ
# =========================================================

class BaseTestCase(unittest.TestCase):
    """Thiết lập Flask test client dùng chung cho các ca kiểm thử."""

    def setUp(self):
        self.app = Flask(__name__)
        self.app.secret_key = "test-secret"

        self.app.register_blueprint(sup.suppliers_bp)
        self.app.register_blueprint(pub.publishers_bp)

        # Không render template thật trong quá trình kiểm thử.
        self.render_supplier_patcher = patch.object(
            sup, "render_template", return_value="OK"
        )
        self.render_publisher_patcher = patch.object(
            pub, "render_template", return_value="OK"
        )

        self.render_supplier_patcher.start()
        self.render_publisher_patcher.start()

        self.addCleanup(self.render_supplier_patcher.stop)
        self.addCleanup(self.render_publisher_patcher.stop)

        self.client = self.app.test_client()


# =========================================================
# 1. UNIT TEST NHÀ CUNG CẤP - US04
# =========================================================

class TestSuppliers(BaseTestCase):

    # NCC01 - Tên nhà cung cấp để trống
    def test_NCC01_empty_name(self):
        data = {"TenNCC": ""}
        self.assertIsNotNone(sup.validate_supplier(data))

    # NCC02 - Tên chỉ chứa số
    def test_NCC02_name_only_numbers(self):
        data = {"TenNCC": "123456"}
        self.assertIsNotNone(sup.validate_supplier(data))

    # NCC03 - Số điện thoại sai định dạng
    def test_NCC03_invalid_phone(self):
        data = {
            "TenNCC": "Công ty ABC",
            "SoDienThoai": "abc123"
        }
        self.assertIsNotNone(sup.validate_supplier(data))

    # NCC04 - Email sai định dạng
    def test_NCC04_invalid_email(self):
        data = {
            "TenNCC": "Công ty ABC",
            "Email": "abc@gmail"
        }
        self.assertIsNotNone(sup.validate_supplier(data))

    # NCC05 - Thông tin hợp lệ
    def test_NCC05_valid_supplier(self):
        data = {
            "TenNCC": "Công ty ABC",
            "SoDienThoai": "0912345678",
            "Email": "abc@gmail.com",
            "DiaChi": "Huế"
        }
        self.assertIsNone(sup.validate_supplier(data))

    # NCC06 - Kiểm tra tên nhà cung cấp bị trùng
    @patch.object(sup, "query_one", return_value={"mancc": 2})
    def test_NCC06_duplicate_supplier(self, mock_query_one):
        self.assertTrue(sup.supplier_name_exists("Công ty ABC"))

    # NCC07 - Tìm kiếm nhà cung cấp
    @patch.object(sup, "query_all", return_value=[])
    def test_NCC07_search_supplier(self, mock_query_all):
        response = self.client.get("/suppliers/?keyword=ABC")
        self.assertEqual(response.status_code, 200)

    # NCC08 - Thêm nhà cung cấp hợp lệ
    @patch.object(sup, "execute")
    @patch.object(sup, "supplier_name_exists", return_value=False)
    def test_NCC08_add_supplier(self, mock_name_exists, mock_execute):
        response = self.client.post(
            "/suppliers/add",
            data={
                "TenNCC": "Công ty ABC",
                "SoDienThoai": "0912345678",
                "Email": "abc@gmail.com",
                "DiaChi": "Huế"
            }
        )

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()

    # NCC09 - Cập nhật nhà cung cấp hợp lệ
    @patch.object(sup, "execute")
    @patch.object(sup, "supplier_name_exists", return_value=False)
    @patch.object(sup, "get_supplier", return_value=SUPPLIER)
    def test_NCC09_edit_supplier(
        self, mock_get_supplier, mock_name_exists, mock_execute
    ):
        response = self.client.post(
            "/suppliers/edit/1",
            data={
                "TenNCC": "Công ty ABC mới",
                "SoDienThoai": "0912345678",
                "Email": "abc@gmail.com",
                "DiaChi": "Đà Nẵng"
            }
        )

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()

    # NCC10 - Cập nhật tên bị trùng
    @patch.object(sup, "execute")
    @patch.object(sup, "supplier_name_exists", return_value=True)
    @patch.object(sup, "get_supplier", return_value=SUPPLIER)
    def test_NCC10_duplicate_name_when_editing(
        self, mock_get_supplier, mock_name_exists, mock_execute
    ):
        response = self.client.post(
            "/suppliers/edit/1",
            data={
                "TenNCC": "Công ty khác",
                "SoDienThoai": "0912345678"
            }
        )

        self.assertEqual(response.status_code, 200)
        mock_execute.assert_not_called()

    # NCC11 - Xem chi tiết nhà cung cấp
    @patch.object(sup, "query_all", return_value=[])
    @patch.object(
        sup, "query_one",
        return_value={**SUPPLIER, "sophieunhap": 0}
    )
    def test_NCC11_supplier_detail(self, mock_query_one, mock_query_all):
        response = self.client.get("/suppliers/detail/1")
        self.assertEqual(response.status_code, 200)

    # NCC12 - Xóa nhà cung cấp chưa có phiếu nhập
    @patch.object(sup, "execute")
    @patch.object(sup, "query_one", return_value={"total": 0})
    @patch.object(sup, "get_supplier", return_value=SUPPLIER)
    def test_NCC12_delete_supplier_without_receipts(
        self, mock_get_supplier, mock_query_one, mock_execute
    ):
        response = self.client.post("/suppliers/delete/1")

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()
        self.assertIn("DELETE", mock_execute.call_args.args[0].upper())

    # NCC13 - Ngừng hoạt động nhà cung cấp đã có phiếu nhập
    @patch.object(sup, "execute")
    @patch.object(sup, "query_one", return_value={"total": 2})
    @patch.object(sup, "get_supplier", return_value=SUPPLIER)
    def test_NCC13_deactivate_supplier_with_receipts(
        self, mock_get_supplier, mock_query_one, mock_execute
    ):
        response = self.client.post("/suppliers/delete/1")

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()
        self.assertIn("FALSE", mock_execute.call_args.args[0].upper())

    # NCC14 - Khôi phục nhà cung cấp
    @patch.object(sup, "execute")
    @patch.object(
        sup, "get_supplier",
        return_value={**SUPPLIER, "trangthai": False}
    )
    def test_NCC14_restore_supplier(self, mock_get_supplier, mock_execute):
        response = self.client.post("/suppliers/restore/1")

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()
        self.assertIn("TRUE", mock_execute.call_args.args[0].upper())

    # NCC15 - Truy cập nhà cung cấp không tồn tại
    @patch.object(sup, "get_supplier", return_value=None)
    def test_NCC15_supplier_not_found(self, mock_get_supplier):
        response = self.client.post("/suppliers/delete/9999")
        self.assertEqual(response.status_code, 302)


# =========================================================
# 2. UNIT TEST NHÀ XUẤT BẢN - US05
# =========================================================

class TestPublishers(BaseTestCase):

    # NXB01 - Tên nhà xuất bản để trống
    def test_NXB01_empty_name(self):
        self.assertIsNotNone(
            pub.validate_publisher({"TenNXB": ""})
        )

    # NXB02 - Tên nhà xuất bản chỉ chứa số
    def test_NXB02_name_only_numbers(self):
        self.assertIsNotNone(
            pub.validate_publisher({"TenNXB": "123456"})
        )

    # NXB03 - Số điện thoại sai định dạng
    def test_NXB03_invalid_phone(self):
        data = {
            "TenNXB": "NXB Kim Đồng",
            "SoDienThoai": "abc123"
        }
        self.assertIsNotNone(pub.validate_publisher(data))

    # NXB04 - Thông tin nhà xuất bản hợp lệ
    @patch.object(pub, "query_one", return_value=None)
    def test_NXB04_valid_publisher(self, mock_query_one):
        data = {
            "TenNXB": "NXB Kim Đồng",
            "SoDienThoai": "0912345678",
            "DiaChi": "Hà Nội"
        }
        self.assertIsNone(pub.validate_publisher(data))

    # NXB05 - Tên nhà xuất bản bị trùng
    @patch.object(pub, "query_one", return_value={"manxb": 2})
    def test_NXB05_duplicate_publisher(self, mock_query_one):
        data = {"TenNXB": "NXB Kim Đồng"}
        self.assertIsNotNone(pub.validate_publisher(data))

    # NXB06 - Tìm kiếm nhà xuất bản
    @patch.object(pub, "query_all", return_value=[])
    def test_NXB06_search_publisher(self, mock_query_all):
        response = self.client.get("/publishers/?keyword=Kim")
        self.assertEqual(response.status_code, 200)

    # NXB07 - Thêm nhà xuất bản hợp lệ
    @patch.object(pub, "execute")
    @patch.object(pub, "query_one", return_value=None)
    def test_NXB07_add_publisher(self, mock_query_one, mock_execute):
        response = self.client.post(
            "/publishers/add",
            data={
                "TenNXB": "NXB Kim Đồng",
                "SoDienThoai": "0912345678",
                "DiaChi": "Hà Nội"
            }
        )

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()

    # NXB08 - Cập nhật nhà xuất bản
    @patch.object(pub, "execute")
    @patch.object(pub, "query_one", return_value=None)
    @patch.object(pub, "get_publisher", return_value=PUBLISHER)
    def test_NXB08_edit_publisher(
        self, mock_get_publisher, mock_query_one, mock_execute
    ):
        response = self.client.post(
            "/publishers/edit/1",
            data={
                "TenNXB": "NXB Kim Đồng mới",
                "SoDienThoai": "0912345678",
                "DiaChi": "Đà Nẵng"
            }
        )

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()

    # NXB09 - Cập nhật tên trùng nhà xuất bản khác
    @patch.object(pub, "execute")
    @patch.object(pub, "query_one", return_value={"manxb": 2})
    @patch.object(pub, "get_publisher", return_value=PUBLISHER)
    def test_NXB09_duplicate_name_when_editing(
        self, mock_get_publisher, mock_query_one, mock_execute
    ):
        response = self.client.post(
            "/publishers/edit/1",
            data={"TenNXB": "NXB khác"}
        )

        self.assertEqual(response.status_code, 200)
        mock_execute.assert_not_called()

    # NXB10 - Giữ nguyên tên khi cập nhật
    @patch.object(pub, "execute")
    @patch.object(pub, "query_one", return_value=None)
    @patch.object(pub, "get_publisher", return_value=PUBLISHER)
    def test_NXB10_keep_old_publisher_name(
        self, mock_get_publisher, mock_query_one, mock_execute
    ):
        response = self.client.post(
            "/publishers/edit/1",
            data={
                "TenNXB": "NXB Kim Đồng",
                "SoDienThoai": "0912345678",
                "DiaChi": "Địa chỉ mới"
            }
        )

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()

    # NXB11 - Xem chi tiết nhà xuất bản
    @patch.object(pub, "query_all", return_value=[])
    @patch.object(pub, "query_one", return_value=dict(PUBLISHER))
    def test_NXB11_publisher_detail(self, mock_query_one, mock_query_all):
        response = self.client.get("/publishers/detail/1")
        self.assertEqual(response.status_code, 200)

    # NXB12 - Xóa nhà xuất bản chưa có sách
    @patch.object(pub, "execute")
    @patch.object(pub, "query_one", return_value={"has_books": False})
    @patch.object(pub, "get_publisher", return_value=PUBLISHER)
    def test_NXB12_delete_publisher_without_books(
        self, mock_get_publisher, mock_query_one, mock_execute
    ):
        response = self.client.post("/publishers/delete/1")

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()
        self.assertIn("DELETE", mock_execute.call_args.args[0].upper())

    # NXB13 - Ngừng hoạt động nhà xuất bản đã có sách
    @patch.object(pub, "execute")
    @patch.object(pub, "query_one", return_value={"has_books": True})
    @patch.object(pub, "get_publisher", return_value=PUBLISHER)
    def test_NXB13_deactivate_publisher_with_books(
        self, mock_get_publisher, mock_query_one, mock_execute
    ):
        response = self.client.post("/publishers/delete/1")

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()
        self.assertIn("FALSE", mock_execute.call_args.args[0].upper())

    # NXB14 - Khôi phục nhà xuất bản
    @patch.object(pub, "execute")
    @patch.object(
        pub, "get_publisher",
        return_value={**PUBLISHER, "trangthai": False}
    )
    def test_NXB14_restore_publisher(
        self, mock_get_publisher, mock_execute
    ):
        response = self.client.post("/publishers/restore/1")

        self.assertEqual(response.status_code, 302)
        mock_execute.assert_called_once()
        self.assertIn("TRUE", mock_execute.call_args.args[0].upper())


if __name__ == "__main__":
    unittest.main(verbosity=2)
