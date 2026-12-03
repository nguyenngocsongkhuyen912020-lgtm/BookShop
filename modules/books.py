"""Module Quản lý sách - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/books/ của mình."""
from flask import Blueprint

books_bp = Blueprint("books", __name__, url_prefix="/books")


@books_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (truy vấn DB + render_template("books/list.html", ...))
    return "Module Quản lý sách - đang xây dựng"
