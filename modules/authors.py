"""Module Tác giả - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/authors/ của mình."""
from flask import Blueprint

authors_bp = Blueprint("authors", __name__, url_prefix="/authors")


@authors_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (truy vấn DB + render_template("authors/list.html", ...))
    return "Module Tác giả - đang xây dựng"
