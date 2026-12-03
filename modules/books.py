"""Module Quản lý sách - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/books/ của mình."""
from flask import Blueprint, render_template

from database import query_all

books_bp = Blueprint("books", __name__, url_prefix="/books")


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