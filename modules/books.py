"""Module Quản lý sách - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/books/ của mình."""
from flask import Blueprint, render_template

books_bp = Blueprint("books", __name__, url_prefix="/books")


@books_bp.route("/")
def list_page():
    # TODO: thay dữ liệu mẫu này bằng truy vấn thật, ví dụ:
    #   from database import query_all
    #   books = query_all("SELECT ... FROM Sach ...")
    books = [
        {"masach": "S001", "tensach": "Dế Mèn phiêu lưu ký", "tentacgia": "Tô Hoài",
         "tentheloai": "Văn học", "tennxb": "NXB Kim Đồng", "giaban": 65000, "trangthai": True},
        {"masach": "S002", "tensach": "Nhà giả kim", "tentacgia": "Paulo Coelho",
         "tentheloai": "Tiểu thuyết", "tennxb": "NXB Nhã Nam", "giaban": 79000, "trangthai": True},
        {"masach": "S003", "tensach": "Lập trình Python cơ bản", "tentacgia": "Nguyễn Văn A",
         "tentheloai": "Công nghệ", "tennxb": "NXB Giáo Dục", "giaban": 120000, "trangthai": False},
    ]
    return render_template("books/list.html", books=books)
