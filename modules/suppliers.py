
"""Module quản lý nhà cung cấp - US04."""

import re

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from database import query_all, query_one, execute


suppliers_bp = Blueprint("suppliers", __name__, url_prefix="/suppliers")


def validate_supplier(data):
    """Kiểm tra dữ liệu nhà cung cấp."""

    name = data.get("TenNCC", "").strip()
    phone = data.get("SoDienThoai", "").strip()
    email = data.get("Email", "").strip()
    address = data.get("DiaChi", "").strip()

    if not name:
        return "Tên nhà cung cấp không được để trống."

    if len(name) > 200:
        return "Tên nhà cung cấp tối đa 200 ký tự."

    if len(phone) > 15:
        return "Số điện thoại tối đa 15 ký tự."

    if phone:
        digits = re.sub(r"\D", "", phone)
        if not re.fullmatch(r"[0-9+().\-\s]+", phone) or not 7 <= len(digits) <= 15:
            return "Số điện thoại không hợp lệ."

    if len(email) > 100:
        return "Email tối đa 100 ký tự."

    if email and not re.fullmatch(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        email
    ):
        return "Email không đúng định dạng."

    if len(address) > 200:
        return "Địa chỉ tối đa 200 ký tự."

    if name.isdigit():
        return "Tên nhà cung cấp không được chỉ chứa chữ số."
    return None


def get_supplier(supplier_id):
    """Lấy một nhà cung cấp theo mã."""

    return query_one(
        """
        SELECT mancc, tenncc, sodienthoai, email, diachi, trangthai
        FROM nhacungcap
        WHERE mancc = %s
        """,
        (supplier_id,)
    )

def supplier_name_exists(name, exclude_id=None):
    """Kiểm tra tên nhà cung cấp đã tồn tại hay chưa."""

    if exclude_id is None:
        result = query_one(
            """
            SELECT mancc
            FROM nhacungcap
            WHERE LOWER(TRIM(tenncc)) = LOWER(TRIM(%s))
            LIMIT 1
            """,
            (name,)
        )
    else:
        result = query_one(
            """
            SELECT mancc
            FROM nhacungcap
            WHERE LOWER(TRIM(tenncc)) = LOWER(TRIM(%s))
              AND mancc <> %s
            LIMIT 1
            """,
            (name, exclude_id)
        )

    return result is not None

@suppliers_bp.route("/")
def list_page():
    """Hiển thị và tìm kiếm nhà cung cấp."""
    keyword = request.args.get("keyword", "").strip()

    if keyword:
        suppliers = query_all(
            """
            SELECT n.mancc, n.tenncc, n.sodienthoai,
                   n.email, n.diachi, n.trangthai,
                   COUNT(p.maphieunhap) AS sophieunhap
            FROM nhacungcap n
            LEFT JOIN phieunhap p ON n.mancc = p.mancc
            WHERE
                CAST(n.mancc AS TEXT) ILIKE %s
                OR n.tenncc ILIKE %s
                OR COALESCE(n.sodienthoai, '') ILIKE %s
            GROUP BY n.mancc, n.tenncc, n.sodienthoai,
                     n.email, n.diachi, n.trangthai
            ORDER BY n.mancc
            """,
            (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")
        )
    else:
        suppliers = query_all(
            """
            SELECT n.mancc, n.tenncc, n.sodienthoai,
                   n.email, n.diachi, n.trangthai,
                   COUNT(p.maphieunhap) AS sophieunhap
            FROM nhacungcap n
            LEFT JOIN phieunhap p ON n.mancc = p.mancc
            GROUP BY n.mancc, n.tenncc, n.sodienthoai,
                     n.email, n.diachi, n.trangthai
            ORDER BY n.mancc
            """
        )

    return render_template(
        "suppliers/list.html",
        suppliers=suppliers,
        keyword=keyword
    )


@suppliers_bp.route("/add", methods=["GET", "POST"])
def add_page():
    """Thêm nhà cung cấp."""

    if request.method == "POST":
        data = request.form
        error = validate_supplier(data)

        if error:
            flash(error, "danger")
            return render_template(
                "suppliers/form.html",
                supplier=data,
                action="add"
            )
        # Kiểm tra trùng tên nhà cung cấp
        if supplier_name_exists(data.get("TenNCC", "").strip()):
            flash("Tên nhà cung cấp đã tồn tại.", "danger")
            return render_template(
                "suppliers/form.html",
                supplier=data,
                action="add"
            )
        values = (
            data.get("TenNCC", "").strip(),
            data.get("SoDienThoai", "").strip() or None,
            data.get("Email", "").strip() or None,
            data.get("DiaChi", "").strip() or None
        )

        try:
            execute(
                """
                INSERT INTO nhacungcap
                    (tenncc, sodienthoai, email, diachi)
                VALUES (%s, %s, %s, %s)
                """,
                values
            )

            flash("Thêm nhà cung cấp thành công.", "success")
            return redirect(url_for("suppliers.list_page"))

        except Exception:
            flash("Có lỗi xảy ra khi thêm nhà cung cấp.", "danger")

    return render_template(
        "suppliers/form.html",
        supplier=None,
        action="add"
    )



@suppliers_bp.route("/edit/<int:supplier_id>", methods=["GET", "POST"])
def edit_page(supplier_id):
    """Sửa thông tin nhà cung cấp."""

    from_detail = request.args.get("from_detail") == "1"

    supplier = get_supplier(supplier_id)

    if supplier is None:
        flash("Không tìm thấy nhà cung cấp.", "danger")
        return redirect(url_for("suppliers.list_page"))

    if request.method == "POST":
        data = request.form
        error = validate_supplier(data)

        if error:
            flash(error, "danger")

            if from_detail:
                return redirect(
                    url_for(
                        "suppliers.detail_page",
                        supplier_id=supplier_id
                    )
                )

            return render_template(
                "suppliers/form.html",
                supplier=data,
                action="edit"
            )
        # Kiểm tra trùng tên, loại trừ chính nhà cung cấp đang cập nhật
        if supplier_name_exists(
            data.get("TenNCC", "").strip(),
            exclude_id=supplier_id
        ):
            flash("Tên nhà cung cấp đã tồn tại.", "danger")

            if from_detail:
                return redirect(
                    url_for(
                        "suppliers.detail_page",
                        supplier_id=supplier_id
                    )
                )

            return render_template(
                "suppliers/form.html",
                supplier=data,
                action="edit"
            )
        values = (
            data.get("TenNCC", "").strip(),
            data.get("SoDienThoai", "").strip() or None,
            data.get("Email", "").strip() or None,
            data.get("DiaChi", "").strip() or None,
            supplier_id
        )

        try:
            execute(
                """
                UPDATE nhacungcap
                SET tenncc = %s,
                    sodienthoai = %s,
                    email = %s,
                    diachi = %s
                WHERE mancc = %s
                """,
                values
            )

            flash("Cập nhật nhà cung cấp thành công.", "success")

            if from_detail:
                return redirect(
                    url_for(
                        "suppliers.detail_page",
                        supplier_id=supplier_id
                    )
                )

            return redirect(url_for("suppliers.list_page"))

        except Exception:
            flash("Có lỗi xảy ra khi cập nhật nhà cung cấp.", "danger")

            if from_detail:
                return redirect(
                    url_for(
                        "suppliers.detail_page",
                        supplier_id=supplier_id
                    )
                )

    return render_template(
        "suppliers/form.html",
        supplier=supplier,
        action="edit"
    )




@suppliers_bp.route("/detail/<int:supplier_id>")
def detail_page(supplier_id):
    """Xem chi tiết nhà cung cấp và lịch sử phiếu nhập."""

    supplier = query_one(
        """
        SELECT
            n.mancc,
            n.tenncc,
            n.sodienthoai,
            n.email,
            n.diachi,
            n.trangthai,
            COUNT(DISTINCT pn.maphieunhap) AS sophieunhap
        FROM nhacungcap n
        LEFT JOIN phieunhap pn ON n.mancc = pn.mancc
        WHERE n.mancc = %s
        GROUP BY
            n.mancc, n.tenncc, n.sodienthoai,
            n.email, n.diachi, n.trangthai
        """,
        (supplier_id,)
    )

    if supplier is None:
        flash("Không tìm thấy nhà cung cấp.", "danger")
        return redirect(url_for("suppliers.list_page"))

    # Lấy danh sách phiếu nhập và các sách thuộc từng phiếu
    rows = query_all(
        """
        SELECT
            pn.maphieunhap,
            pn.ngaynhap,
            k.tenkho,
            ct.masach,
            s.tensach,
            ct.soluong,
            ct.dongianhap
        FROM phieunhap pn
        JOIN kho k
            ON pn.makho = k.makho
        LEFT JOIN ctphieunhap ct
            ON pn.maphieunhap = ct.maphieunhap
        LEFT JOIN sach s
            ON ct.masach = s.masach
        WHERE pn.mancc = %s
        ORDER BY pn.ngaynhap DESC, pn.maphieunhap DESC
        """,
        (supplier_id,)
    )

    # Gom các sách theo từng phiếu nhập
    receipts = {}

    for row in rows:
        receipt_id = row["maphieunhap"]

        if receipt_id not in receipts:
            receipts[receipt_id] = {
                "maphieunhap": receipt_id,
                "ngaynhap": row["ngaynhap"],
                "tenkho": row["tenkho"],
                "sosach": 0,
                "tongsoluong": 0,
                "tongtien": 0,
                "sachs": []
            }

        # Phiếu nhập có thể chưa có sách chi tiết
        if row["masach"] is not None:
            thanhtien = row["soluong"] * row["dongianhap"]

            receipts[receipt_id]["sachs"].append({
                "masach": row["masach"],
                "tensach": row["tensach"],
                "soluong": row["soluong"],
                "dongianhap": row["dongianhap"],
                "thanhtien": thanhtien
            })

            receipts[receipt_id]["sosach"] += 1
            receipts[receipt_id]["tongsoluong"] += row["soluong"]
            receipts[receipt_id]["tongtien"] += thanhtien

    return render_template(
        "suppliers/detail.html",
        supplier=supplier,
        receipts=list(receipts.values())
    )


@suppliers_bp.route("/delete/<int:supplier_id>", methods=["POST"])
def delete_page(supplier_id):
    """Xóa hoặc ngừng hoạt động nhà cung cấp."""

    supplier = get_supplier(supplier_id)

    if supplier is None:
        flash("Không tìm thấy nhà cung cấp.", "danger")
        return redirect(url_for("suppliers.list_page"))

    if not supplier["trangthai"]:
        flash("Nhà cung cấp đã ngừng hoạt động.", "warning")
        return redirect(url_for("suppliers.list_page"))

    result = query_one(
        """
        SELECT COUNT(*) AS total
        FROM phieunhap
        WHERE mancc = %s
        """,
        (supplier_id,)
    )

    try:
        if result["total"] > 0:
            execute(
                """
                UPDATE nhacungcap
                SET trangthai = FALSE
                WHERE mancc = %s
                """,
                (supplier_id,)
            )
            flash(
                "Nhà cung cấp đã có phiếu nhập, "
                "đã chuyển sang trạng thái ngừng hoạt động.",
                "warning"
            )
        else:
            execute(
                "DELETE FROM nhacungcap WHERE mancc = %s",
                (supplier_id,)
            )
            flash("Xóa nhà cung cấp thành công.", "success")

    except Exception:
        flash("Không thể xóa nhà cung cấp.", "danger")

    return redirect(url_for("suppliers.list_page"))


@suppliers_bp.route("/restore/<int:supplier_id>", methods=["POST"])
def restore_page(supplier_id):
    """Kích hoạt lại nhà cung cấp."""

    supplier = get_supplier(supplier_id)

    if supplier is None:
        flash("Không tìm thấy nhà cung cấp.", "danger")
    elif supplier["trangthai"]:
        flash("Nhà cung cấp đang hoạt động.", "info")
    else:
        execute(
            """
            UPDATE nhacungcap
            SET trangthai = TRUE
            WHERE mancc = %s
            """,
            (supplier_id,)
        )
        flash("Kích hoạt nhà cung cấp thành công.", "success")

    return redirect(url_for("suppliers.list_page"))
