
"""Module quản lý phiếu nhập - Lê Thị A Na."""

from flask import Blueprint, render_template
from database import query_all

imports_bp = Blueprint(
    "imports",
    __name__,
    url_prefix="/imports"
)


@imports_bp.route("/")
def list_page():
    sql = """
        SELECT
            pn.MaPhieuNhap,
            pn.NgayNhap,
            ncc.TenNCC,
            k.TenKho,
            COUNT(ct.MaSach) AS SoMatSach,
            COALESCE(SUM(ct.SoLuong), 0) AS TongSoLuong,
            COALESCE(
                SUM(ct.SoLuong * ct.DonGiaNhap), 0
            ) AS TongTien
        FROM PhieuNhap pn
        JOIN NhaCungCap ncc
            ON pn.MaNCC = ncc.MaNCC
        JOIN Kho k
            ON pn.MaKho = k.MaKho
        LEFT JOIN CTPhieuNhap ct
            ON pn.MaPhieuNhap = ct.MaPhieuNhap
        GROUP BY
            pn.MaPhieuNhap,
            pn.NgayNhap,
            ncc.TenNCC,
            k.TenKho
        ORDER BY pn.MaPhieuNhap DESC
    """

    imports = query_all(sql)

    return render_template(
        "imports/list.html",
        imports=imports
    )
