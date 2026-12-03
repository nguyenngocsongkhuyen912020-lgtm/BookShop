"""Module Phiếu nhập - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/imports/ của mình."""
from flask import Blueprint

imports_bp = Blueprint("imports", __name__, url_prefix="/imports")


@imports_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (truy vấn DB + render_template("imports/list.html", ...))
    return "Module Phiếu nhập - đang xây dựng"
