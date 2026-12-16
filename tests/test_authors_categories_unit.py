"""Unit test cho module Quản lý tác giả (US02) và Quản lý thể loại (US03)."""
import unittest
from unittest.mock import patch

from app import app


class TestAuthorsModule(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("modules.authors.query_all")
    def test_01_list_authors(self, mock_query_all):
        mock_query_all.return_value = [
            {"matacgia": 1, "tentacgia": "Nguyễn Nhật Ánh", "trangthai": True, "dangdung": True, "sosach": 2}
        ]
        res = self.client.get("/authors/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Nguyễn Nhật Ánh", res.get_data(as_text=True))

    @patch("modules.authors.execute")
    @patch("modules.authors.query_one", return_value=None)
    def test_02_add_author_success(self, mock_query_one, mock_execute):
        res = self.client.post("/authors/add", data={"tentacgia": "Nam Cao"})
        self.assertEqual(res.status_code, 302)
        self.assertIn("/authors/", res.location)
        mock_execute.assert_called_once_with(
            "INSERT INTO TacGia (TenTacGia) VALUES (%s)", ("Nam Cao",)
        )

    @patch("modules.authors.execute")
    @patch("modules.authors.query_one", return_value={"matacgia": 1})
    def test_03_add_author_duplicate(self, mock_query_one, mock_execute):
        res = self.client.post("/authors/add", data={"tentacgia": "Nguyễn Nhật Ánh"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("đã tồn tại", res.get_data(as_text=True))
        mock_execute.assert_not_called()

    @patch("modules.authors.execute")
    def test_04_add_author_empty(self, mock_execute):
        res = self.client.post("/authors/add", data={"tentacgia": "   "})
        self.assertEqual(res.status_code, 200)
        self.assertIn("không được để trống", res.get_data(as_text=True))
        mock_execute.assert_not_called()

    @patch("modules.authors.execute")
    @patch("modules.authors.query_one")
    def test_05_edit_author_success(self, mock_query_one, mock_execute):
        mock_query_one.side_effect = [
            {"matacgia": 1, "tentacgia": "Tô Hoài", "trangthai": True},
            None,
        ]
        res = self.client.post(
            "/authors/edit/1", data={"tentacgia": "Tô Hoài (Mới)", "trangthai": "1"}
        )
        self.assertEqual(res.status_code, 302)
        mock_execute.assert_called_once()

    @patch("modules.authors.query_all")
    @patch("modules.authors.query_one")
    def test_06_view_author_detail(self, mock_query_one, mock_query_all):
        mock_query_one.return_value = {
            "matacgia": 1, "tentacgia": "Tô Hoài", "trangthai": True, "dangdung": True
        }
        mock_query_all.return_value = [
            {"masach": 3, "tensach": "Dế Mèn phiêu lưu ký", "tentheloai": "Thiếu nhi",
             "tennxb": "NXB Kim Đồng", "giaban": 65000, "trangthai": True}
        ]
        res = self.client.get("/authors/view/1")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Dế Mèn phiêu lưu ký", res.get_data(as_text=True))

    @patch("modules.authors.execute")
    @patch("modules.authors.query_one")
    def test_07_delete_author_unreferenced(self, mock_query_one, mock_execute):
        mock_query_one.side_effect = [
            {"matacgia": 9, "tentacgia": "Tác giả tạm"},
            None,
        ]
        res = self.client.post("/authors/delete/9")
        self.assertEqual(res.status_code, 302)
        mock_execute.assert_called_once_with("DELETE FROM TacGia WHERE MaTacGia = %s", (9,))

    @patch("modules.authors.execute")
    @patch("modules.authors.query_one")
    def test_08_delete_author_referenced_deactivates(self, mock_query_one, mock_execute):
        mock_query_one.side_effect = [
            {"matacgia": 1, "tentacgia": "Nguyễn Nhật Ánh"},
            {"x": 1},
        ]
        res = self.client.post("/authors/delete/1")
        self.assertEqual(res.status_code, 302)
        mock_execute.assert_called_once_with(
            "UPDATE TacGia SET TrangThai = FALSE WHERE MaTacGia = %s", (1,)
        )


class TestCategoriesModule(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("modules.categories.query_all")
    def test_01_list_categories(self, mock_query_all):
        mock_query_all.return_value = [
            {"matheloai": 1, "tentheloai": "Văn học Việt Nam", "trangthai": True, "dangdung": True, "sosach": 3}
        ]
        res = self.client.get("/categories/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Văn học Việt Nam", res.get_data(as_text=True))

    @patch("modules.categories.execute")
    @patch("modules.categories.query_one", return_value=None)
    def test_02_add_category_success(self, mock_query_one, mock_execute):
        res = self.client.post("/categories/add", data={"tentheloai": "Khoa học"})
        self.assertEqual(res.status_code, 302)
        self.assertIn("/categories/", res.location)
        mock_execute.assert_called_once_with(
            "INSERT INTO TheLoai (TenTheLoai) VALUES (%s)", ("Khoa học",)
        )

    @patch("modules.categories.execute")
    @patch("modules.categories.query_one", return_value={"matheloai": 1})
    def test_03_add_category_duplicate(self, mock_query_one, mock_execute):
        res = self.client.post("/categories/add", data={"tentheloai": "Thiếu nhi"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("đã tồn tại", res.get_data(as_text=True))
        mock_execute.assert_not_called()

    @patch("modules.categories.execute")
    def test_04_add_category_empty(self, mock_execute):
        res = self.client.post("/categories/add", data={"tentheloai": "   "})
        self.assertEqual(res.status_code, 200)
        self.assertIn("không được để trống", res.get_data(as_text=True))
        mock_execute.assert_not_called()

    @patch("modules.categories.execute")
    @patch("modules.categories.query_one")
    def test_05_edit_category_success(self, mock_query_one, mock_execute):
        mock_query_one.side_effect = [
            {"matheloai": 2, "tentheloai": "Thiếu nhi", "trangthai": True},
            None,
        ]
        res = self.client.post(
            "/categories/edit/2", data={"tentheloai": "Sách thiếu nhi", "trangthai": "1"}
        )
        self.assertEqual(res.status_code, 302)
        mock_execute.assert_called_once()

    @patch("modules.categories.query_all")
    @patch("modules.categories.query_one")
    def test_06_view_category_detail(self, mock_query_one, mock_query_all):
        mock_query_one.return_value = {
            "matheloai": 2, "tentheloai": "Thiếu nhi", "trangthai": True, "dangdung": True
        }
        mock_query_all.return_value = [
            {"masach": 3, "tensach": "Dế Mèn phiêu lưu ký", "tentacgia": "Tô Hoài",
             "tennxb": "NXB Kim Đồng", "giaban": 65000, "trangthai": True}
        ]
        res = self.client.get("/categories/view/2")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Dế Mèn phiêu lưu ký", res.get_data(as_text=True))

    @patch("modules.categories.execute")
    @patch("modules.categories.query_one")
    def test_07_delete_category_unreferenced(self, mock_query_one, mock_execute):
        mock_query_one.side_effect = [
            {"matheloai": 9, "tentheloai": "Thể loại tạm"},
            None,
        ]
        res = self.client.post("/categories/delete/9")
        self.assertEqual(res.status_code, 302)
        mock_execute.assert_called_once_with("DELETE FROM TheLoai WHERE MaTheLoai = %s", (9,))

    @patch("modules.categories.execute")
    @patch("modules.categories.query_one")
    def test_08_delete_category_referenced_deactivates(self, mock_query_one, mock_execute):
        mock_query_one.side_effect = [
            {"matheloai": 2, "tentheloai": "Thiếu nhi"},
            {"x": 1},
        ]
        res = self.client.post("/categories/delete/2")
        self.assertEqual(res.status_code, 302)
        mock_execute.assert_called_once_with(
            "UPDATE TheLoai SET TrangThai = FALSE WHERE MaTheLoai = %s", (2,)
        )


if __name__ == "__main__":
    unittest.main()
