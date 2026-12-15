"""Module Quản lý kho."""
from flask import (
    Blueprint, abort, flash, redirect,
    render_template, request, url_for
)

from database import execute, query_all, query_one

warehouses_bp = Blueprint("warehouses", __name__, url_prefix="/warehouses")


def _doc_form(form):
    """Kiểm tra dữ liệu kho."""
    tenkho = form.get("tenkho", "").strip()
    diachi = form.get("diachi", "").strip()

    if not tenkho:
        return "Vui lòng nhập tên kho.", None

    if len(tenkho) > 200:
        return "Tên kho không được vượt quá 200 ký tự.", None

    if not diachi:
        return "Vui lòng nhập địa chỉ kho.", None

    if len(diachi) > 200:
        return "Địa chỉ kho không được vượt quá 200 ký tự.", None

    return None, {
        "tenkho": tenkho,
        "diachi": diachi,
        "trangthai": form.get("trangthai", "1") == "1",
    }


def _lay_form_kho(kho=None):
    if kho:
        return {
            "tenkho": kho["tenkho"],
            "diachi": kho["diachi"],
            "trangthai": "1" if kho["trangthai"] else "0",
        }

    return {"tenkho": "", "diachi": "", "trangthai": "1"}


@warehouses_bp.route("/")
def list_page():
    """Danh sách kho."""
    warehouses = query_all("""
        SELECT k.MaKho, k.TenKho, k.DiaChi, k.TrangThai,
               COUNT(c.MaSach) AS SoDauSach,
               COALESCE(SUM(c.SoLuongTon), 0) AS TongSoLuong
        FROM Kho k
        LEFT JOIN ChiTietKho c ON c.MaKho = k.MaKho
        GROUP BY k.MaKho, k.TenKho, k.DiaChi, k.TrangThai
        ORDER BY k.MaKho
    """)

    return render_template(
        "warehouses/list.html",
        warehouses=warehouses
    )


@warehouses_bp.route("/add", methods=["GET", "POST"])
def add_page():
    """Thêm kho."""
    loi = None
    form = _lay_form_kho()

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)

        if loi is None:
            execute("""
                INSERT INTO Kho (TenKho, DiaChi, TrangThai)
                VALUES (%s, %s, %s)
            """, (dl["tenkho"], dl["diachi"], dl["trangthai"]))

            flash("Thêm kho thành công.", "success")
            return redirect(url_for("warehouses.list_page"))

    return render_template(
        "warehouses/form.html",
        che_do_sua=False,
        form=form,
        loi=loi
    )


@warehouses_bp.route("/edit/<int:makho>", methods=["GET", "POST"])
def edit_page(makho):
    """Sửa thông tin kho."""
    kho = query_one("""
        SELECT MaKho, TenKho, DiaChi, TrangThai
        FROM Kho
        WHERE MaKho = %s
    """, (makho,))

    if kho is None:
        abort(404)

    loi = None

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)

        if loi is None:
            execute("""
                UPDATE Kho
                SET TenKho = %s, DiaChi = %s, TrangThai = %s
                WHERE MaKho = %s
            """, (
                dl["tenkho"],
                dl["diachi"],
                dl["trangthai"],
                makho
            ))

            flash("Cập nhật thông tin kho thành công.", "success")
            return redirect(url_for("warehouses.list_page"))
    else:
        form = _lay_form_kho(kho)

    return render_template(
        "warehouses/form.html",
        che_do_sua=True,
        form=form,
        loi=loi,
        makho=makho
    )


@warehouses_bp.route("/view/<int:makho>")
def view_page(makho):
    """Chi tiết kho và danh sách sách đang lưu."""
    kho = query_one("""
        SELECT MaKho, TenKho, DiaChi, TrangThai
        FROM Kho
        WHERE MaKho = %s
    """, (makho,))

    if kho is None:
        abort(404)

    books = query_all("""
        SELECT s.MaSach, s.TenSach, c.SoLuongTon
        FROM ChiTietKho c
        JOIN Sach s ON s.MaSach = c.MaSach
        WHERE c.MaKho = %s
        ORDER BY s.MaSach
    """, (makho,))

    return render_template(
        "warehouses/detail.html",
        kho=kho,
        books=books
    )


@warehouses_bp.route("/inventory")
def inventory():
    """Danh sách tồn kho, có thể lọc theo kho."""
    warehouses = query_all("""
        SELECT MaKho, TenKho
        FROM Kho
        ORDER BY TenKho
    """)

    ma_kho = request.args.get("makho", "").strip()

    if ma_kho:
        try:
            ma_kho = int(ma_kho)
            if ma_kho <= 0:
                raise ValueError
        except ValueError:
            abort(400)
    else:
        ma_kho = None

    inventory_rows = query_all("""
        SELECT k.MaKho, k.TenKho,
               s.MaSach, s.TenSach,
               c.SoLuongTon
        FROM ChiTietKho c
        JOIN Kho k ON k.MaKho = c.MaKho
        JOIN Sach s ON s.MaSach = c.MaSach
        WHERE (%s IS NULL OR k.MaKho = %s)
        ORDER BY k.TenKho, s.TenSach
    """, (ma_kho, ma_kho))

    return render_template(
        "warehouses/inventory.html",
        warehouses=warehouses,
        inventory_rows=inventory_rows,
        ma_kho=ma_kho
    )


@warehouses_bp.route(
    "/inventory/adjust/<int:makho>/<int:masach>",
    methods=["POST"]
)
def adjust_inventory(makho, masach):
    """Điều chỉnh số lượng tồn theo kết quả kiểm kê."""
    gia_tri = request.form.get("soluongton", "").strip()

    try:
        so_luong = int(gia_tri)
        if so_luong < 0:
            raise ValueError
    except (ValueError, TypeError):
        flash("Số lượng tồn phải là số nguyên không âm.", "error")
        return redirect(url_for(
            "warehouses.inventory",
            makho=makho
        ))

    kho = query_one(
        "SELECT MaKho FROM Kho WHERE MaKho = %s",
        (makho,)
    )
    sach = query_one(
        "SELECT MaSach FROM Sach WHERE MaSach = %s",
        (masach,)
    )

    if kho is None or sach is None:
        abort(404)

    # Cập nhật số lượng kiểm kê; nếu chưa có dòng tồn kho thì tạo mới.
    execute("""
        INSERT INTO ChiTietKho (MaKho, MaSach, SoLuongTon)
        VALUES (%s, %s, %s)
        ON CONFLICT (MaKho, MaSach)
        DO UPDATE SET SoLuongTon = EXCLUDED.SoLuongTon
    """, (makho, masach, so_luong))

    flash("Điều chỉnh tồn kho thành công.", "success")
    return redirect(url_for(
        "warehouses.inventory",
        makho=makho
    ))