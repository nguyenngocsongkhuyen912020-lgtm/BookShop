"""Module Nhà cung cấp - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/suppliers/ của mình."""
from flask import Blueprint

suppliers_bp = Blueprint("suppliers", __name__, url_prefix="/suppliers")


@suppliers_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (truy vấn DB + render_template("suppliers/list.html", ...))
    return "Module Nhà cung cấp - đang xây dựng"
