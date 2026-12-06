"""Module Tác giả - người phụ trách tự viết code trong file này.
Chỉ sửa file này và thư mục templates/authors/ của mình."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from database import execute, query_all, query_one

authors_bp = Blueprint("authors", __name__, url_prefix="/authors")


def _doc_form(form):
    """Đọc và kiểm tra dữ liệu form tác giả. Trả về (loi, du_lieu)."""
    tentacgia = form.get("tentacgia", "").strip()
    if not tentacgia:
        return "Tên tác giả không được để trống.", None
    if len(tentacgia) > 200:
        return "Tên tác giả tối đa 200 ký tự.", None

    return None, {
        "tentacgia": tentacgia,
        "trangthai": form.get("trangthai", "1") == "1",
    }


@authors_bp.route("/")
def list_page():
    authors = query_all("""
        SELECT tg.MaTacGia, tg.TenTacGia, tg.TrangThai,
               EXISTS (SELECT 1 FROM Sach s WHERE s.MaTacGia = tg.MaTacGia) AS DangDung,
               (SELECT COUNT(*) FROM Sach s WHERE s.MaTacGia = tg.MaTacGia) AS SoSach
        FROM TacGia tg
        ORDER BY tg.MaTacGia
    """)
    return render_template("authors/list.html", authors=authors)


@authors_bp.route("/add", methods=["GET", "POST"])
def add_page():
    loi = None
    form = {}

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)
        if loi is None:
            trung = query_one(
                "SELECT MaTacGia FROM TacGia WHERE LOWER(TenTacGia) = LOWER(%s)",
                (dl["tentacgia"],),
            )
            if trung:
                loi = f'Tác giả "{dl["tentacgia"]}" đã tồn tại trong hệ thống.'
            else:
                execute(
                    "INSERT INTO TacGia (TenTacGia) VALUES (%s)",
                    (dl["tentacgia"],),
                )
                flash(f'Đã thêm tác giả "{dl["tentacgia"]}" thành công.', "success")
                return redirect(url_for("authors.list_page"))

    return render_template(
        "authors/form.html",
        che_do_sua=False,
        form_action=url_for("authors.add_page"),
        form=form,
        loi=loi,
    )


@authors_bp.route("/edit/<int:matacgia>", methods=["GET", "POST"])
def edit_page(matacgia):
    tac_gia = query_one(
        "SELECT MaTacGia, TenTacGia, TrangThai FROM TacGia WHERE MaTacGia = %s",
        (matacgia,),
    )
    if tac_gia is None:
        abort(404)

    loi = None

    if request.method == "POST":
        form = request.form
        loi, dl = _doc_form(form)
        if loi is None:
            trung = query_one(
                """SELECT MaTacGia FROM TacGia
                   WHERE LOWER(TenTacGia) = LOWER(%s) AND MaTacGia <> %s""",
                (dl["tentacgia"], matacgia),
            )
            if trung:
                loi = f'Đã có tác giả khác tên "{dl["tentacgia"]}" trong hệ thống.'
            else:
                execute(
                    """UPDATE TacGia
                       SET TenTacGia = %s, TrangThai = %s
                       WHERE MaTacGia = %s""",
                    (dl["tentacgia"], dl["trangthai"], matacgia),
                )
                flash(f'Đã cập nhật tác giả "{dl["tentacgia"]}" thành công.', "success")
                return redirect(url_for("authors.list_page"))
    else:
        form = {
            "tentacgia": tac_gia["tentacgia"],
            "trangthai": "1" if tac_gia["trangthai"] else "0",
        }

    return render_template(
        "authors/form.html",
        che_do_sua=True,
        form_action=url_for("authors.edit_page", matacgia=matacgia),
        form=form,
        loi=loi,
    )


@authors_bp.route("/view/<int:matacgia>")
def view_page(matacgia):
    tac_gia = query_one(
        """SELECT tg.MaTacGia, tg.TenTacGia, tg.TrangThai,
                  EXISTS (SELECT 1 FROM Sach s WHERE s.MaTacGia = tg.MaTacGia) AS DangDung
           FROM TacGia tg
           WHERE tg.MaTacGia = %s""",
        (matacgia,),
    )
    if tac_gia is None:
        abort(404)

    sach_list = query_all(
        """SELECT s.MaSach, s.TenSach, tl.TenTheLoai, nxb.TenNXB, s.GiaBan, s.TrangThai
           FROM Sach s
           JOIN TheLoai tl ON s.MaTheLoai = tl.MaTheLoai
           JOIN NhaXuatBan nxb ON s.MaNXB = nxb.MaNXB
           WHERE s.MaTacGia = %s
           ORDER BY s.MaSach""",
        (matacgia,),
    )
    return render_template("authors/detail.html", tac_gia=tac_gia, sach_list=sach_list)


@authors_bp.route("/delete/<int:matacgia>", methods=["POST"])
def delete_page(matacgia):
    tac_gia = query_one(
        "SELECT MaTacGia, TenTacGia FROM TacGia WHERE MaTacGia = %s",
        (matacgia,),
    )
    if tac_gia is None:
        abort(404)

    dang_dung = query_one(
        "SELECT 1 AS x FROM Sach WHERE MaTacGia = %s LIMIT 1",
        (matacgia,),
    )

    if dang_dung:
        execute("UPDATE TacGia SET TrangThai = FALSE WHERE MaTacGia = %s", (matacgia,))
        flash(
            f'Tác giả "{tac_gia["tentacgia"]}" đang được sách tham chiếu nên đã chuyển sang ngừng hoạt động.',
            "success",
        )
    else:
        execute("DELETE FROM TacGia WHERE MaTacGia = %s", (matacgia,))
        flash(f'Đã xóa tác giả "{tac_gia["tentacgia"]}" thành công.', "success")

    return redirect(url_for("authors.list_page"))
