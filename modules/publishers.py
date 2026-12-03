"""Module Nhà xuất bản - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/publishers/ của mình."""
from flask import Blueprint

publishers_bp = Blueprint("publishers", __name__, url_prefix="/publishers")


@publishers_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (truy vấn DB + render_template("publishers/list.html", ...))
    return "Module Nhà xuất bản - đang xây dựng"
