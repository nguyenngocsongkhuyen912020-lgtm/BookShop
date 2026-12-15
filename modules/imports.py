
"""Module quan ly phieu nhap - Le Thi A Na."""

from datetime import datetime

from flask import Blueprint, render_template
from database import query_all

imports_bp = Blueprint(
    "imports",
    __name__,
    url_prefix="/imports"
)


# 1. Danh sach phieu nhap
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


# 2. Giao dien lap phieu nhap
@imports_bp.route("/add")
def add_page():
    suppliers = query_all("""
        SELECT MaNCC, TenNCC
        FROM NhaCungCap
        WHERE TrangThai = TRUE
        ORDER BY TenNCC
    """)

    warehouses = query_all("""
        SELECT MaKho, TenKho
        FROM Kho
        WHERE TrangThai = TRUE
        ORDER BY TenKho
    """)

    books = query_all("""
        SELECT MaSach, TenSach
        FROM Sach
        WHERE TrangThai = TRUE
        ORDER BY TenSach
    """)

    return render_template(
        "imports/form.html",
        suppliers=suppliers,
        warehouses=warehouses,
        books=books,
        ngaynhap=datetime.now().strftime("%Y-%m-%dT%H:%M")
    )
