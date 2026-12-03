"""Module Thể loại - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/categories/ của mình."""
from flask import Blueprint

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


@categories_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (truy vấn DB + render_template("categories/list.html", ...))
    return "Module Thể loại - đang xây dựng"
