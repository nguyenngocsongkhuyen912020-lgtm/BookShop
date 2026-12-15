
"""Module quản lý phiếu nhập - Lê Thị A Na."""

from datetime import datetime
from decimal import Decimal, InvalidOperation

import psycopg2

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, current_app
)

from database import query_all, transaction

imports_bp = Blueprint(
    "imports", __name__, url_prefix="/imports"
)


# 1. Danh sách phiếu nhập
@imports_bp.route("/")
def list_page():
    sql = """
        SELECT pn.MaPhieuNhap, pn.NgayNhap,
               ncc.TenNCC, k.TenKho,
               COUNT(ct.MaSach) AS SoMatSach,
               COALESCE(SUM(ct.SoLuong), 0) AS TongSoLuong,
               COALESCE(SUM(ct.SoLuong * ct.DonGiaNhap), 0)
                   AS TongTien
        FROM PhieuNhap pn
        JOIN NhaCungCap ncc ON pn.MaNCC = ncc.MaNCC
        JOIN Kho k ON pn.MaKho = k.MaKho
        LEFT JOIN CTPhieuNhap ct
            ON pn.MaPhieuNhap = ct.MaPhieuNhap
        GROUP BY pn.MaPhieuNhap, pn.NgayNhap,
                 ncc.TenNCC, k.TenKho
        ORDER BY pn.MaPhieuNhap DESC
    """

    return render_template(
        "imports/list.html",
        imports=query_all(sql)
    )


# 2. Lấy dữ liệu cho form
def lay_danh_muc():
    return {
        "suppliers": query_all("""
            SELECT MaNCC, TenNCC
            FROM NhaCungCap
            WHERE TrangThai = TRUE
            ORDER BY TenNCC
        """),

        "warehouses": query_all("""
            SELECT MaKho, TenKho
            FROM Kho
            WHERE TrangThai = TRUE
            ORDER BY TenKho
        """),

        "books": query_all("""
            SELECT MaSach, TenSach
            FROM Sach
            WHERE TrangThai = TRUE
            ORDER BY TenSach
        """)
    }


# 3. Kiểm tra số nguyên dương
def so_nguyen_duong(value):
    try:
        number = int(value)
    except (ValueError, TypeError):
        return None

    if not 0 < number <= 2147483647:
        return None

    return number


# 4. Kiểm tra dữ liệu phiếu nhập
def doc_form(form):
    mancc = so_nguyen_duong(form.get("mancc"))
    makho = so_nguyen_duong(form.get("makho"))

    if mancc is None:
        raise ValueError("Vui lòng chọn nhà cung cấp.")

    if makho is None:
        raise ValueError("Vui lòng chọn kho nhận.")

    try:
        ngaynhap = datetime.strptime(
            form.get("ngaynhap", ""),
            "%Y-%m-%dT%H:%M"
        )
    except ValueError:
        raise ValueError("Ngày nhập không hợp lệ.")

    masach_list = form.getlist("masach")
    soluong_list = form.getlist("soluong")
    dongia_list = form.getlist("dongianhap")

    if not masach_list:
        raise ValueError(
            "Phiếu nhập phải có ít nhất một dòng sách."
        )

    if not (
        len(masach_list) == len(soluong_list)
        == len(dongia_list)
    ):
        raise ValueError("Dữ liệu chi tiết không hợp lệ.")

    details = []
    selected_books = set()

    for i in range(len(masach_list)):
        masach = so_nguyen_duong(masach_list[i])
        soluong = so_nguyen_duong(soluong_list[i])

        if masach is None:
            raise ValueError(f"Dòng {i + 1}: Chưa chọn sách.")

        if masach in selected_books:
            raise ValueError(
                "Không được chọn trùng sách trong một phiếu."
            )

        if soluong is None:
            raise ValueError(
                f"Dòng {i + 1}: Số lượng phải là số nguyên dương."
            )

        try:
            dongia = Decimal(dongia_list[i])

            if (
                not dongia.is_finite()
                or dongia <= 0
                or dongia > Decimal("9999999999999999.99")
                or dongia != dongia.quantize(Decimal("0.01"))
            ):
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            raise ValueError(
                f"Dòng {i + 1}: Đơn giá nhập không hợp lệ."
            )

        selected_books.add(masach)

        details.append({
            "masach": masach,
            "soluong": soluong,
            "dongianhap": dongia
        })

    return mancc, makho, ngaynhap, details


# 5. Lập và lưu phiếu nhập
@imports_bp.route("/add", methods=["GET", "POST"])
def add_page():
    loi = None

    if request.method == "POST":
        try:
            mancc, makho, ngaynhap, details = doc_form(
                request.form
            )

            # Tất cả thao tác lưu trong một transaction
            with transaction() as cur:

                # Kiểm tra nhà cung cấp
                cur.execute("""
                    SELECT MaNCC
                    FROM NhaCungCap
                    WHERE MaNCC = %s AND TrangThai = TRUE
                """, (mancc,))

                if cur.fetchone() is None:
                    raise ValueError(
                        "Nhà cung cấp không hợp lệ."
                    )

                # Kiểm tra kho
                cur.execute("""
                    SELECT MaKho
                    FROM Kho
                    WHERE MaKho = %s AND TrangThai = TRUE
                """, (makho,))

                if cur.fetchone() is None:
                    raise ValueError("Kho nhận không hợp lệ.")

                # Lưu thông tin phiếu nhập
                cur.execute("""
                    INSERT INTO PhieuNhap
                        (NgayNhap, MaNCC, MaKho)
                    VALUES (%s, %s, %s)
                    RETURNING MaPhieuNhap
                """, (ngaynhap, mancc, makho))

                maphieunhap = cur.fetchone()["maphieunhap"]

                # Lưu từng dòng sách
                for item in sorted(
                    details, key=lambda x: x["masach"]
                ):
                    masach = item["masach"]
                    soluong = item["soluong"]
                    dongia = item["dongianhap"]

                    # Kiểm tra sách
                    cur.execute("""
                        SELECT MaSach
                        FROM Sach
                        WHERE MaSach = %s
                          AND TrangThai = TRUE
                    """, (masach,))

                    if cur.fetchone() is None:
                        raise ValueError(
                            "Sách không hợp lệ hoặc đã ngừng bán."
                        )

                    # Lưu chi tiết phiếu nhập
                    cur.execute("""
                        INSERT INTO CTPhieuNhap
                            (MaPhieuNhap, MaSach,
                             SoLuong, DonGiaNhap)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        maphieunhap, masach,
                        soluong, dongia
                    ))

                    # Thêm mới hoặc tăng tồn kho
                    cur.execute("""
                        INSERT INTO ChiTietKho
                            (MaKho, MaSach, SoLuongTon)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (MaKho, MaSach)
                        DO UPDATE SET SoLuongTon =
                            ChiTietKho.SoLuongTon
                            + EXCLUDED.SoLuongTon
                    """, (makho, masach, soluong))

            flash("Lập phiếu nhập thành công.", "success")

            return redirect(url_for("imports.list_page"))

        except ValueError as e:
            loi = str(e)

        except psycopg2.Error:
            current_app.logger.exception(
                "Lỗi lưu phiếu nhập"
            )
            loi = (
                "Không thể lưu phiếu nhập. "
                "Giao dịch đã được hoàn tác."
            )

    return render_template(
        "imports/form.html",
        loi=loi,
        ngaynhap=datetime.now().strftime(
            "%Y-%m-%dT%H:%M"
        ),
        **lay_danh_muc()
    )


@imports_bp.route("/view/<int:maphieunhap>")
def view_page(maphieunhap):
    from flask import abort
    from database import query_one

    phieu = query_one("""
        SELECT pn.MaPhieuNhap, pn.NgayNhap,
               ncc.TenNCC, k.TenKho
        FROM PhieuNhap pn
        JOIN NhaCungCap ncc ON pn.MaNCC = ncc.MaNCC
        JOIN Kho k ON pn.MaKho = k.MaKho
        WHERE pn.MaPhieuNhap = %s
    """, (maphieunhap,))

    if phieu is None:
        abort(404)

    chitiet = query_all("""
        SELECT ct.MaSach, s.TenSach,
               ct.SoLuong, ct.DonGiaNhap,
               ct.SoLuong * ct.DonGiaNhap AS ThanhTien
        FROM CTPhieuNhap ct
        JOIN Sach s ON ct.MaSach = s.MaSach
        WHERE ct.MaPhieuNhap = %s
        ORDER BY ct.MaSach
    """, (maphieunhap,))

    tongsoluong = sum(row["soluong"] for row in chitiet)
    tongtien = sum(row["thanhtien"] for row in chitiet)

    return render_template(
        "imports/detail.html",
        phieu=phieu,
        chitiet=chitiet,
        tongsoluong=tongsoluong,
        tongtien=tongtien
    )
