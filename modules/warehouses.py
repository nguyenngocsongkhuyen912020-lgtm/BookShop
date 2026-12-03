"""Module Quản lý kho - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/warehouses/ của mình."""
from flask import Blueprint

warehouses_bp = Blueprint("warehouses", __name__, url_prefix="/warehouses")


@warehouses_bp.route("/")
def list_page():
    # TODO: thay đoạn này bằng code thật (render_template("warehouses/list.html", ...))
    return "Module Quản lý kho - đang xây dựng"


@warehouses_bp.route("/inventory")
def inventory():
    # TODO: trang tồn kho (render_template("warehouses/inventory.html", ...))
    return "Trang Tồn kho - đang xây dựng"
