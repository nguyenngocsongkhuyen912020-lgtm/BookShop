"""Module Quản lý thể loại - Nguyễn Hồng Gia Bảo (US03).
Chỉ sửa file này và thư mục templates/categories/."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from database import execute, query_all, query_one

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


def _doc_form(form):
    """Đọc và kiểm tra dữ liệu form thể loại. Trả về (loi, du_lieu)."""
    tentheloai = form.get("tentheloai", "").strip()
    if not tentheloai:
        return "Tên thể loại không được để trống.", None
    if len(tentheloai) > 200:
        return "Tên thể loại tối đa 200 ký tự.", None

    return None, {
        "tentheloai": tentheloai,
        "trangthai": form.get("trangthai", "1") == "1",
    }


@categories_bp.route("/")
def list_page():
    categories = query_all("""
        SELECT tl.MaTheLoai, tl.TenTheLoai, tl.TrangThai,
               EXISTS (SELECT 1 FROM Sach s WHERE s.MaTheLoai = tl.MaTheLoai) AS DangDung,
               (SELECT COUNT(*) FROM Sach s WHERE s.MaTheLoai = tl.MaTheLoai) AS SoSach
        FROM TheLoai tl
        ORDER BY tl.MaTheLoai
    """)
    return render_template("categories/list.html", categories=categories)


@categories_bp.route("/add", methods=["GET", "POST"])
def add_page():
    loi = None
    form = {}

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)
        if loi is None:
            trung = query_one(
                "SELECT MaTheLoai FROM TheLoai WHERE LOWER(TenTheLoai) = LOWER(%s)",
                (dl["tentheloai"],),
            )
            if trung:
                loi = f'Thể loại "{dl["tentheloai"]}" đã tồn tại trong hệ thống.'
            else:
                execute(
                    "INSERT INTO TheLoai (TenTheLoai) VALUES (%s)",
                    (dl["tentheloai"],),
                )
                flash(f'Đã thêm thể loại "{dl["tentheloai"]}" thành công.', "success")
                return redirect(url_for("categories.list_page"))

    return render_template(
        "categories/form.html",
        che_do_sua=False,
        form_action=url_for("categories.add_page"),
        form=form,
        loi=loi,
    )


@categories_bp.route("/edit/<int:matheloai>", methods=["GET", "POST"])
def edit_page(matheloai):
    the_loai = query_one(
        "SELECT MaTheLoai, TenTheLoai, TrangThai FROM TheLoai WHERE MaTheLoai = %s",
        (matheloai,),
    )
    if the_loai is None:
        abort(404)

    loi = None

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)
        if loi is None:
            trung = query_one(
                """SELECT MaTheLoai FROM TheLoai
                   WHERE LOWER(TenTheLoai) = LOWER(%s) AND MaTheLoai <> %s""",
                (dl["tentheloai"], matheloai),
            )
            if trung:
                loi = f'Đã có thể loại khác tên "{dl["tentheloai"]}" trong hệ thống.'
            else:
                execute(
                    """UPDATE TheLoai
                       SET TenTheLoai = %s, TrangThai = %s
                       WHERE MaTheLoai = %s""",
                    (dl["tentheloai"], dl["trangthai"], matheloai),
                )
                flash(f'Đã cập nhật thể loại "{dl["tentheloai"]}" thành công.', "success")
                return redirect(url_for("categories.list_page"))
    else:
        form = {
            "tentheloai": the_loai["tentheloai"],
            "trangthai": "1" if the_loai["trangthai"] else "0",
        }

    return render_template(
        "categories/form.html",
        che_do_sua=True,
        form_action=url_for("categories.edit_page", matheloai=matheloai),
        form=form,
        loi=loi,
    )


@categories_bp.route("/view/<int:matheloai>")
def view_page(matheloai):
    the_loai = query_one(
        """SELECT tl.MaTheLoai, tl.TenTheLoai, tl.TrangThai,
                  EXISTS (SELECT 1 FROM Sach s WHERE s.MaTheLoai = tl.MaTheLoai) AS DangDung
           FROM TheLoai tl
           WHERE tl.MaTheLoai = %s""",
        (matheloai,),
    )
    if the_loai is None:
        abort(404)

    sach_list = query_all(
        """SELECT s.MaSach, s.TenSach, tg.TenTacGia, nxb.TenNXB, s.GiaBan, s.TrangThai
           FROM Sach s
           JOIN TacGia tg ON s.MaTacGia = tg.MaTacGia
           JOIN NhaXuatBan nxb ON s.MaNXB = nxb.MaNXB
           WHERE s.MaTheLoai = %s
           ORDER BY s.MaSach""",
        (matheloai,),
    )
    return render_template("categories/detail.html", the_loai=the_loai, sach_list=sach_list)


@categories_bp.route("/delete/<int:matheloai>", methods=["POST"])
def delete_page(matheloai):
    the_loai = query_one(
        "SELECT MaTheLoai, TenTheLoai FROM TheLoai WHERE MaTheLoai = %s",
        (matheloai,),
    )
    if the_loai is None:
        abort(404)

    dang_dung = query_one(
        "SELECT 1 AS x FROM Sach WHERE MaTheLoai = %s LIMIT 1",
        (matheloai,),
    )

    if dang_dung:
        execute("UPDATE TheLoai SET TrangThai = FALSE WHERE MaTheLoai = %s", (matheloai,))
        flash(
            f'Thể loại "{the_loai["tentheloai"]}" đang được sách tham chiếu nên đã chuyển sang ngừng hoạt động.',
            "success",
        )
    else:
        execute("DELETE FROM TheLoai WHERE MaTheLoai = %s", (matheloai,))
        flash(f'Đã xóa thể loại "{the_loai["tentheloai"]}" thành công.', "success")

    return redirect(url_for("categories.list_page"))
