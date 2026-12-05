
"""Module quản lý nhà xuất bản - US05."""

import re

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from database import query_all, query_one, execute


publishers_bp = Blueprint(
    "publishers",
    __name__,
    url_prefix="/publishers"
)


def validate_publisher(data, publisher_id=None):
    """Kiểm tra dữ liệu nhà xuất bản."""

    name = data.get("TenNXB", "").strip()
    phone = data.get("SoDienThoai", "").strip()
    address = data.get("DiaChi", "").strip()

    if not name:
        return "Tên nhà xuất bản không được để trống."

    if len(name) > 200:
        return "Tên nhà xuất bản tối đa 200 ký tự."

    if len(phone) > 15:
        return "Số điện thoại tối đa 15 ký tự."

    if phone:
        digits = re.sub(r"\D", "", phone)

        if not re.fullmatch(r"[0-9+().\-\s]+", phone) or not 7 <= len(digits) <= 15:
            return "Số điện thoại không hợp lệ."

    if len(address) > 200:
        return "Địa chỉ tối đa 200 ký tự."

    # Kiểm tra tên nhà xuất bản không bị trùng.
    existing = query_one(
        """
        SELECT manxb
        FROM nhaxuatban
        WHERE LOWER(TRIM(tennxb)) = LOWER(TRIM(%s))
          AND (%s IS NULL OR manxb <> %s)
        """,
        (name, publisher_id, publisher_id)
    )

    if existing:
        return "Tên nhà xuất bản đã tồn tại."

    return None


def get_publisher(publisher_id):
    """Lấy thông tin nhà xuất bản theo mã."""

    return query_one(
        """
        SELECT manxb, tennxb, diachi, sodienthoai, trangthai
        FROM nhaxuatban
        WHERE manxb = %s
        """,
        (publisher_id,)
    )



@publishers_bp.route("/")
def list_page():
    """Hiển thị và tìm kiếm nhà xuất bản."""

    keyword = request.args.get("keyword", "").strip()
    print("KEYWORD NHẬN ĐƯỢC:", repr(keyword))

    if keyword:
        publishers = query_all(
            """
            SELECT
                n.manxb,
                n.tennxb,
                n.diachi,
                n.sodienthoai,
                n.trangthai,
                COUNT(s.masach) AS sosach
            FROM nhaxuatban n
            LEFT JOIN sach s ON n.manxb = s.manxb
            WHERE
                CAST(n.manxb AS TEXT) ILIKE %s
                OR n.tennxb ILIKE %s
                OR COALESCE(n.sodienthoai, '') ILIKE %s
            GROUP BY
                n.manxb, n.tennxb, n.diachi,
                n.sodienthoai, n.trangthai
            ORDER BY n.manxb
            """,
            (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")
        )
    else:
        publishers = query_all(
            """
            SELECT
                n.manxb,
                n.tennxb,
                n.diachi,
                n.sodienthoai,
                n.trangthai,
                COUNT(s.masach) AS sosach
            FROM nhaxuatban n
            LEFT JOIN sach s ON n.manxb = s.manxb
            GROUP BY
                n.manxb, n.tennxb, n.diachi,
                n.sodienthoai, n.trangthai
            ORDER BY n.manxb
            """
        )
    print("SỐ KẾT QUẢ:", len(publishers))
    return render_template(
        "publishers/list.html",
        publishers=publishers,
        keyword=keyword
    )


@publishers_bp.route("/add", methods=["GET", "POST"])
def add_page():
    """Thêm nhà xuất bản."""

    if request.method == "POST":
        data = request.form
        error = validate_publisher(data)

        if error:
            flash(error, "danger")
            return render_template(
                "publishers/form.html",
                publisher=data,
                action="add"
            )

        values = (
            data.get("TenNXB", "").strip(),
            data.get("DiaChi", "").strip() or None,
            data.get("SoDienThoai", "").strip() or None
        )

        try:
            execute(
                """
                INSERT INTO nhaxuatban
                    (tennxb, diachi, sodienthoai)
                VALUES (%s, %s, %s)
                """,
                values
            )

            flash("Thêm nhà xuất bản thành công.", "success")
            return redirect(url_for("publishers.list_page"))

        except Exception:
            flash("Có lỗi xảy ra khi thêm nhà xuất bản.", "danger")

    return render_template(
        "publishers/form.html",
        publisher=None,
        action="add"
    )


@publishers_bp.route("/edit/<int:publisher_id>", methods=["GET", "POST"])
def edit_page(publisher_id):
    """Cập nhật thông tin nhà xuất bản."""

    publisher = get_publisher(publisher_id)

    if publisher is None:
        flash("Không tìm thấy nhà xuất bản.", "danger")
        return redirect(url_for("publishers.list_page"))

    if request.method == "POST":
        data = request.form
        error = validate_publisher(data, publisher_id)

        if error:
            flash(error, "danger")
            return render_template(
                "publishers/form.html",
                publisher=data,
                action="edit"
            )

        values = (
            data.get("TenNXB", "").strip(),
            data.get("DiaChi", "").strip() or None,
            data.get("SoDienThoai", "").strip() or None,
            publisher_id
        )

        try:
            execute(
                """
                UPDATE nhaxuatban
                SET tennxb = %s,
                    diachi = %s,
                    sodienthoai = %s
                WHERE manxb = %s
                """,
                values
            )

            flash("Cập nhật nhà xuất bản thành công.", "success")
            return redirect(url_for("publishers.detail_page", publisher_id=publisher_id))

        except Exception:
            flash("Có lỗi xảy ra khi cập nhật nhà xuất bản.", "danger")

    return render_template(
        "publishers/form.html",
        publisher=publisher,
        action="edit"
    )





@publishers_bp.route("/detail/<int:publisher_id>")
def detail_page(publisher_id):
    """Xem chi tiết nhà xuất bản."""

    publisher = query_one(
        """
        SELECT
            manxb,
            tennxb,
            sodienthoai,
            diachi,
            trangthai
        FROM nhaxuatban
        WHERE manxb = %s
        """,
        (publisher_id,)
    )

    if not publisher:
        flash("Không tìm thấy nhà xuất bản.", "error")
        return redirect(url_for("publishers.list_page"))

    books = query_all(
        """
        SELECT
            s.masach,
            s.tensach,
            tg.tentacgia,
            tl.tentheloai,
            s.giaban,
            s.trangthai
        FROM sach s
        INNER JOIN tacgia tg
            ON s.matacgia = tg.matacgia
        INNER JOIN theloai tl
            ON s.matheloai = tl.matheloai
        WHERE s.manxb = %s
        ORDER BY s.masach
        """,
        (publisher_id,)
    )

    print("PUBLISHER:", publisher)
    print("BOOKS:", books)

    publisher["sosach"] = len(books)

    return render_template(
        "publishers/detail.html",
        publisher=publisher,
        books=books
    )


@publishers_bp.route("/delete/<int:publisher_id>", methods=["POST"])
def delete_page(publisher_id):
    """Xóa hoặc ngừng hoạt động nhà xuất bản."""

    publisher = get_publisher(publisher_id)

    if publisher is None:
        flash("Không tìm thấy nhà xuất bản.", "danger")
        return redirect(url_for("publishers.list_page"))

    if not publisher["trangthai"]:
        flash("Nhà xuất bản đã ngừng hoạt động.", "warning")
        return redirect(url_for("publishers.list_page"))

    try:
        # Kiểm tra nhà xuất bản đã liên kết với sách chưa
        result = query_one(
            """
            SELECT EXISTS (
                SELECT 1
                FROM sach
                WHERE manxb = %s
            ) AS has_books
            """,
            (publisher_id,)
        )

        if result["has_books"]:
            # Đã liên kết sách: chỉ ngừng hoạt động
            execute(
                """
                UPDATE nhaxuatban
                SET trangthai = FALSE
                WHERE manxb = %s
                """,
                (publisher_id,)
            )

            flash(
                f"Nhà xuất bản '{publisher['tennxb']}' "
                "đã có sách liên kết nên chỉ được ngừng hoạt động.",
                "warning"
            )

        else:
            # Chưa liên kết sách: xóa hoàn toàn
            execute(
                """
                DELETE FROM nhaxuatban
                WHERE manxb = %s
                """,
                (publisher_id,)
            )

            flash(
                f"Đã xóa nhà xuất bản '{publisher['tennxb']}' thành công.",
                "success"
            )

    except Exception:
        flash("Không thể thực hiện thao tác với nhà xuất bản.", "danger")

    return redirect(url_for("publishers.list_page"))

@publishers_bp.route("/restore/<int:publisher_id>", methods=["POST"])
def restore_page(publisher_id):
    """Kích hoạt lại nhà xuất bản."""

    publisher = get_publisher(publisher_id)

    if publisher is None:
        flash("Không tìm thấy nhà xuất bản.", "danger")

    elif publisher["trangthai"]:
        flash("Nhà xuất bản đang hoạt động.", "info")

    else:
        execute(
            """
            UPDATE nhaxuatban
            SET trangthai = TRUE
            WHERE manxb = %s
            """,
            (publisher_id,)
        )

        flash("Kích hoạt nhà xuất bản thành công.", "success")

    return redirect(url_for("publishers.list_page"))
