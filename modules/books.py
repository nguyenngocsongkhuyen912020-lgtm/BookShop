"""Module Quản lý sách - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/books/ của mình."""
from decimal import Decimal, InvalidOperation

from flask import Blueprint, redirect, render_template, request, url_for

from database import execute, query_all, query_one

books_bp = Blueprint("books", __name__, url_prefix="/books")


def _lay_danh_muc():
    """Lấy danh sách tác giả, thể loại, NXB đang hoạt động để đổ vào ô chọn."""
    return {
        "authors": query_all(
            "SELECT MaTacGia, TenTacGia FROM TacGia WHERE TrangThai = TRUE ORDER BY TenTacGia"),
        "categories": query_all(
            "SELECT MaTheLoai, TenTheLoai FROM TheLoai WHERE TrangThai = TRUE ORDER BY TenTheLoai"),
        "publishers": query_all(
            "SELECT MaNXB, TenNXB FROM NhaXuatBan WHERE TrangThai = TRUE ORDER BY TenNXB"),
    }


@books_bp.route("/")
def list_page():
    books = query_all("""
        SELECT s.MaSach, s.TenSach, tg.TenTacGia, tl.TenTheLoai,
               nxb.TenNXB, s.GiaBan, s.TrangThai
        FROM Sach s
        JOIN TacGia tg ON s.MaTacGia = tg.MaTacGia
        JOIN TheLoai tl ON s.MaTheLoai = tl.MaTheLoai
        JOIN NhaXuatBan nxb ON s.MaNXB = nxb.MaNXB
        ORDER BY s.MaSach
    """)
    return render_template("books/list.html", books=books)


@books_bp.route("/add", methods=["GET", "POST"])
def add_page():
    loi = None
    sach_da_co = False
    form = {}

    if request.method == "POST":
        form = request.form
        tensach = form.get("tensach", "").strip()
        matacgia = form.get("matacgia", "")
        matheloai = form.get("matheloai", "")
        manxb = form.get("manxb", "")

        try:
            giaban = Decimal(form.get("giaban", "").strip())
        except InvalidOperation:
            giaban = None

        if not tensach:
            loi = "Vui lòng nhập tên sách."
        elif not (matacgia and matheloai and manxb):
            loi = "Vui lòng chọn đầy đủ tác giả, thể loại và nhà xuất bản."
        elif giaban is None or giaban <= 0:
            loi = "Giá bán phải là số lớn hơn 0."
        else:
            # Kiểm tra sách đã có chưa (cùng tên + cùng tác giả)
            trung = query_one(
                "SELECT MaSach FROM Sach WHERE LOWER(TenSach) = LOWER(%s) AND MaTacGia = %s",
                (tensach, matacgia))
            if trung:
                loi = "Sách này đã có trong hệ thống."
                sach_da_co = True
            else:
                execute(
                    """INSERT INTO Sach (TenSach, MaTacGia, MaTheLoai, MaNXB, GiaBan)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (tensach, matacgia, matheloai, manxb, giaban))
                return redirect(url_for("books.list_page"))

    return render_template("books/form.html", form=form, loi=loi,
                           sach_da_co=sach_da_co, **_lay_danh_muc())