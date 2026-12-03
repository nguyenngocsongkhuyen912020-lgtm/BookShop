"""Module Phiếu xuất - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/exports/ của mình."""
from flask import Blueprint

exports_bp = Blueprint("exports", __name__, url_prefix="/exports")


@exports_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (truy vấn DB + render_template("exports/list.html", ...))
    return "Module Phiếu xuất - đang xây dựng"
