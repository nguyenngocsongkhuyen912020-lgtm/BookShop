"""Module Quản lý sách - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/books/ của mình."""
from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, redirect, render_template, request, url_for

from database import execute, query_all, query_one

books_bp = Blueprint("books", __name__, url_prefix="/books")


def _lay_danh_muc(matacgia=None, matheloai=None, manxb=None):
    """Lấy tác giả, thể loại, NXB đang hoạt động để đổ vào ô chọn.
    Khi sửa sách, vẫn giữ mục mà cuốn sách đang dùng dù nó đã ngừng hoạt động."""
    return {
        "authors": query_all(
            """SELECT MaTacGia, TenTacGia FROM TacGia
               WHERE TrangThai = TRUE OR MaTacGia = %s ORDER BY TenTacGia""",
            (matacgia or 0,)),
        "categories": query_all(
            """SELECT MaTheLoai, TenTheLoai FROM TheLoai
               WHERE TrangThai = TRUE OR MaTheLoai = %s ORDER BY TenTheLoai""",
            (matheloai or 0,)),
        "publishers": query_all(
            """SELECT MaNXB, TenNXB FROM NhaXuatBan
               WHERE TrangThai = TRUE OR MaNXB = %s ORDER BY TenNXB""",
            (manxb or 0,)),
    }


def _doc_form(form):
    """Đọc và kiểm tra dữ liệu form. Trả về (loi, du_lieu)."""
    tensach = form.get("tensach", "").strip()
    matacgia = form.get("matacgia", "")
    matheloai = form.get("matheloai", "")
    manxb = form.get("manxb", "")

    try:
        giaban = Decimal(form.get("giaban", "").strip())
    except InvalidOperation:
        giaban = None

    if not tensach:
        return "Vui lòng nhập tên sách.", None
    if not (matacgia and matheloai and manxb):
        return "Vui lòng chọn đầy đủ tác giả, thể loại và nhà xuất bản.", None
    if giaban is None or not giaban.is_finite() or giaban <= 0:
        return "Giá bán phải là số lớn hơn 0.", None

    return None, {
        "tensach": tensach,
        "matacgia": matacgia,
        "matheloai": matheloai,
        "manxb": manxb,
        "giaban": giaban,
        "trangthai": form.get("trangthai", "1") == "1",
    }


@books_bp.route("/")
def list_page():
    q = request.args.get("q", "").strip()

    sql = """
        SELECT s.MaSach, s.TenSach, tg.TenTacGia, tl.TenTheLoai,
               nxb.TenNXB, s.GiaBan, s.TrangThai,
               (EXISTS (SELECT 1 FROM CTPhieuNhap x WHERE x.MaSach = s.MaSach)
                OR EXISTS (SELECT 1 FROM CTPhieuXuat x WHERE x.MaSach = s.MaSach)
                OR EXISTS (SELECT 1 FROM ChiTietKho x WHERE x.MaSach = s.MaSach)
               ) AS DangDung
        FROM Sach s
        JOIN TacGia tg ON s.MaTacGia = tg.MaTacGia
        JOIN TheLoai tl ON s.MaTheLoai = tl.MaTheLoai
        JOIN NhaXuatBan nxb ON s.MaNXB = nxb.MaNXB
    """
    params = None

    if q:
        # Escape các ký tự đặc biệt của LIKE để người dùng gõ % hay _ vẫn tìm đúng
        mau = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        sql += """
            WHERE (s.TenSach ILIKE %s OR tg.TenTacGia ILIKE %s
                   OR tl.TenTheLoai ILIKE %s OR nxb.TenNXB ILIKE %s
                   OR s.MaSach::text = %s)
        """
        params = (mau, mau, mau, mau, q)

    sql += " ORDER BY s.MaSach"
    books = query_all(sql, params)
    return render_template("books/list.html", books=books, q=q)


@books_bp.route("/add", methods=["GET", "POST"])
def add_page():
    loi = None
    sach_da_co = False
    form = {}

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)
        if loi is None:
            # Kiểm tra sách đã có chưa (cùng tên + cùng tác giả)
            trung = query_one(
                "SELECT MaSach FROM Sach WHERE LOWER(TenSach) = LOWER(%s) AND MaTacGia = %s",
                (dl["tensach"], dl["matacgia"]))
            if trung:
                loi = "Sách này đã có trong hệ thống."
                sach_da_co = True
            else:
                execute(
                    """INSERT INTO Sach (TenSach, MaTacGia, MaTheLoai, MaNXB, GiaBan)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (dl["tensach"], dl["matacgia"], dl["matheloai"],
                     dl["manxb"], dl["giaban"]))
                return redirect(url_for("books.list_page"))

    return render_template("books/form.html", che_do_sua=False,
                           form_action=url_for("books.add_page"),
                           form=form, loi=loi, sach_da_co=sach_da_co,
                           **_lay_danh_muc())


@books_bp.route("/edit/<int:masach>", methods=["GET", "POST"])
def edit_page(masach):
    sach = query_one(
        """SELECT MaSach, TenSach, MaTacGia, MaTheLoai, MaNXB, GiaBan, TrangThai
           FROM Sach WHERE MaSach = %s""", (masach,))
    if sach is None:
        abort(404)

    loi = None

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)
        if loi is None:
            # Không được trùng với một cuốn KHÁC (cùng tên + cùng tác giả)
            trung = query_one(
                """SELECT MaSach FROM Sach
                   WHERE LOWER(TenSach) = LOWER(%s) AND MaTacGia = %s AND MaSach <> %s""",
                (dl["tensach"], dl["matacgia"], masach))
            if trung:
                loi = "Đã có một cuốn sách khác cùng tên và tác giả trong hệ thống."
            else:
                execute(
                    """UPDATE Sach
                       SET TenSach = %s, MaTacGia = %s, MaTheLoai = %s,
                           MaNXB = %s, GiaBan = %s, TrangThai = %s
                       WHERE MaSach = %s""",
                    (dl["tensach"], dl["matacgia"], dl["matheloai"],
                     dl["manxb"], dl["giaban"], dl["trangthai"], masach))
                return redirect(url_for("books.list_page"))
    else:
        # Lần đầu mở trang: điền sẵn thông tin hiện tại của cuốn sách
        form = {
            "tensach": sach["tensach"],
            "matacgia": str(sach["matacgia"]),
            "matheloai": str(sach["matheloai"]),
            "manxb": str(sach["manxb"]),
            "giaban": str(int(sach["giaban"])),
            "trangthai": "1" if sach["trangthai"] else "0",
        }

    return render_template("books/form.html", che_do_sua=True,
                           form_action=url_for("books.edit_page", masach=masach),
                           form=form, loi=loi, sach_da_co=False,
                           **_lay_danh_muc(sach["matacgia"], sach["matheloai"], sach["manxb"]))




@books_bp.route("/delete/<int:masach>", methods=["POST"])
def delete_page(masach):
    sach = query_one("SELECT MaSach FROM Sach WHERE MaSach = %s", (masach,))
    if sach is None:
        abort(404)

    dang_dung = query_one(
        """SELECT 1 AS x WHERE EXISTS (SELECT 1 FROM CTPhieuNhap WHERE MaSach = %s)
              OR EXISTS (SELECT 1 FROM CTPhieuXuat WHERE MaSach = %s)
              OR EXISTS (SELECT 1 FROM ChiTietKho WHERE MaSach = %s)""",
        (masach, masach, masach))

    if dang_dung:
        # TH1: đã được tham chiếu -> chuyển sang ngừng bán
        execute("UPDATE Sach SET TrangThai = FALSE WHERE MaSach = %s", (masach,))
    else:
        # TH2: chưa được tham chiếu -> xóa hẳn
        execute("DELETE FROM Sach WHERE MaSach = %s", (masach,))

    return redirect(url_for("books.list_page"))



@books_bp.route("/view/<int:masach>")
def view_page(masach):
    sach = query_one("""
        SELECT s.MaSach, s.TenSach, tg.TenTacGia, tl.TenTheLoai,
               nxb.TenNXB, s.GiaBan, s.TrangThai,
               (EXISTS (SELECT 1 FROM CTPhieuNhap x WHERE x.MaSach = s.MaSach)
                OR EXISTS (SELECT 1 FROM CTPhieuXuat x WHERE x.MaSach = s.MaSach)
                OR EXISTS (SELECT 1 FROM ChiTietKho x WHERE x.MaSach = s.MaSach)
               ) AS DangDung
        FROM Sach s
        JOIN TacGia tg ON s.MaTacGia = tg.MaTacGia
        JOIN TheLoai tl ON s.MaTheLoai = tl.MaTheLoai
        JOIN NhaXuatBan nxb ON s.MaNXB = nxb.MaNXB
        WHERE s.MaSach = %s
    """, (masach,))
    if sach is None:
        abort(404)

    ton_kho = query_all("""
        SELECT k.TenKho, c.SoLuongTon
        FROM ChiTietKho c
        JOIN Kho k ON c.MaKho = k.MaKho
        WHERE c.MaSach = %s
        ORDER BY k.TenKho
    """, (masach,))
    return render_template("books/detail.html", sach=sach, ton_kho=ton_kho)