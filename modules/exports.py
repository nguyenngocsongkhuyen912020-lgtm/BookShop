"""Module Quản lý phiếu xuất (PhieuXuat, CTPhieuXuat, ChiTietKho).
Chỉ sửa file này và thư mục templates/exports/ của mình."""
from datetime import datetime, time
from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, redirect, render_template, request, url_for

from database import query_all, query_one, transaction

exports_bp = Blueprint("exports", __name__, url_prefix="/exports")


def _parse_ngay_xuat(raw_value):
    """Chuyển ngày/giờ từ form sang datetime hoặc None để DB dùng CURRENT_TIMESTAMP."""
    cleaned = (raw_value or "").strip()
    if not cleaned:
        return None
    if len(cleaned) == 10:
        try:
            d = datetime.strptime(cleaned, "%Y-%m-%d").date()
            now_t = datetime.now().time().replace(microsecond=0)
            return datetime.combine(d, now_t)
        except ValueError:
            return "INVALID"
    for fmt in ("%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            parsed = datetime.strptime(cleaned, fmt)
            if fmt == "%Y-%m-%d":
                return datetime.combine(parsed.date(), time.min)
            return parsed
        except ValueError:
            continue
    return "INVALID"


def _parse_so_tien(raw_value):
    """Đọc số tiền linh hoạt (chấp nhận dấu phẩy thập phân nếu có)."""
    s = (raw_value or "").strip().replace(" ", "")
    if not s:
        return None
    if "," in s and "." not in s:
        parts = s.split(",")
        if len(parts) == 2 and len(parts[1]) == 3 and parts[1].isdigit():
            s = "".join(parts)
        else:
            s = s.replace(",", ".")
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


def _doc_form_xuat(form):
    """Đọc và kiểm tra dữ liệu tạo phiếu xuất. Trả về (loi, du_lieu)."""
    makho_raw = form.get("makho", "").strip()
    lydo = form.get("lydo", "").strip()
    ngayxuat_raw = form.get("ngayxuat", "").strip()

    try:
        makho = int(makho_raw)
    except ValueError:
        makho = None

    ngayxuat = _parse_ngay_xuat(ngayxuat_raw)
    if ngayxuat == "INVALID":
        return "Ngày xuất không đúng định dạng hợp lệ.", None

    kho = query_one(
        "SELECT MaKho, TenKho, TrangThai FROM Kho WHERE MaKho = %s",
        (makho,) if makho is not None else (0,),
    )
    if kho is None:
        return "Vui lòng chọn kho xuất hợp lệ.", None
    if not kho["trangthai"]:
        return f"Kho '{kho['tenkho']}' đang ngừng hoạt động, không thể xuất hàng.", None

    masach_list = form.getlist("masach[]")
    soluong_list = form.getlist("soluong[]")
    dongia_list = form.getlist("dongiaxuat[]")

    chi_tiet_gop = {}
    max_len = max(len(masach_list), len(soluong_list), len(dongia_list), 0)

    for i in range(max_len):
        ms_raw = masach_list[i].strip() if i < len(masach_list) else ""
        sl_raw = soluong_list[i].strip() if i < len(soluong_list) else ""
        dg_raw = dongia_list[i].strip() if i < len(dongia_list) else ""

        if not ms_raw and not sl_raw and not dg_raw:
            continue

        try:
            masach = int(ms_raw)
        except ValueError:
            return f"Dòng {i + 1}: vui lòng chọn sách hợp lệ.", None

        try:
            soluong = int(sl_raw)
        except ValueError:
            return f"Dòng {i + 1}: số lượng xuất phải là số nguyên lớn hơn 0.", None

        if soluong <= 0:
            return f"Dòng {i + 1}: số lượng xuất phải lớn hơn 0.", None

        dongiaxuat = _parse_so_tien(dg_raw)
        if dongiaxuat is None or not dongiaxuat.is_finite() or dongiaxuat <= 0:
            return f"Dòng {i + 1}: đơn giá xuất phải là số lớn hơn 0.", None

        if masach in chi_tiet_gop:
            chi_tiet_gop[masach]["soluong"] += soluong
            chi_tiet_gop[masach]["dongiaxuat"] = dongiaxuat
        else:
            chi_tiet_gop[masach] = {
                "masach": masach,
                "soluong": soluong,
                "dongiaxuat": dongiaxuat,
            }

    if not chi_tiet_gop:
        return "Vui lòng thêm ít nhất một dòng sách cần xuất.", None

    items = list(chi_tiet_gop.values())
    sach_map = {
        row["masach"]: row
        for row in query_all("SELECT MaSach, TenSach, GiaBan, TrangThai FROM Sach")
    }
    ton_map = {
        row["masach"]: int(row["soluongton"])
        for row in query_all(
            "SELECT MaSach, SoLuongTon FROM ChiTietKho WHERE MaKho = %s",
            (makho,),
        )
    }

    for idx, item in enumerate(items, start=1):
        sach = sach_map.get(item["masach"])
        if sach is None:
            return f"Dòng {idx}: sách không tồn tại trong hệ thống.", None
        ton_hien_tai = ton_map.get(item["masach"], 0)
        if item["soluong"] > ton_hien_tai:
            return (
                f"Dòng {idx} - '{sach['tensach']}': tồn kho tại '{kho['tenkho']}' "
                f"chỉ còn {ton_hien_tai}, không đủ để xuất {item['soluong']}."
            ), None
        item["tensach"] = sach["tensach"]
        item["ton_hien_tai"] = ton_hien_tai

    return None, {
        "makho": makho,
        "ngayxuat": ngayxuat,
        "lydo": lydo or None,
        "items": items,
    }


def _lay_du_lieu_form():
    """Lấy danh sách kho, sách và tồn kho để render form tạo phiếu xuất."""
    warehouses = query_all(
        "SELECT MaKho, TenKho FROM Kho WHERE TrangThai = TRUE ORDER BY MaKho"
    )
    books = query_all(
        "SELECT MaSach, TenSach, GiaBan, TrangThai FROM Sach ORDER BY MaSach"
    )
    stocks = query_all(
        "SELECT MaKho, MaSach, SoLuongTon FROM ChiTietKho"
    )
    return warehouses, books, stocks


@exports_bp.route("/")
def list_page():
    exports = query_all("""
        SELECT px.MaPhieuXuat,
               px.NgayXuat,
               px.LyDo,
               px.MaKho,
               k.TenKho,
               COALESCE(SUM(ct.SoLuong), 0) AS tong_so_luong,
               COALESCE(SUM(ct.SoLuong * ct.DonGiaXuat), 0) AS tong_tien,
               COUNT(ct.MaSach) AS so_dau_sach
        FROM PhieuXuat px
        JOIN Kho k ON px.MaKho = k.MaKho
        LEFT JOIN CTPhieuXuat ct ON px.MaPhieuXuat = ct.MaPhieuXuat
        GROUP BY px.MaPhieuXuat, px.NgayXuat, px.LyDo, px.MaKho, k.TenKho
        ORDER BY px.NgayXuat DESC, px.MaPhieuXuat DESC
    """)
    return render_template("exports/list.html", exports=exports)


@exports_bp.route("/add", methods=["GET", "POST"])
def add_page():
    warehouses, books, stocks = _lay_du_lieu_form()
    loi = None
    form_data = {
        "makho": request.form.get("makho", ""),
        "ngayxuat": request.form.get("ngayxuat", ""),
        "lydo": request.form.get("lydo", ""),
    }
    draft_items = []

    if request.method == "POST":
        loi, dl = _doc_form_xuat(request.form)
        ms_list = request.form.getlist("masach[]")
        sl_list = request.form.getlist("soluong[]")
        dg_list = request.form.getlist("dongiaxuat[]")
        for i in range(max(len(ms_list), len(sl_list), len(dg_list))):
            draft_items.append({
                "masach": ms_list[i] if i < len(ms_list) else "",
                "soluong": sl_list[i] if i < len(sl_list) else "",
                "dongiaxuat": dg_list[i] if i < len(dg_list) else "",
            })

        if loi is None:
            try:
                with transaction() as cur:
                    if dl["ngayxuat"] is not None:
                        cur.execute(
                            """INSERT INTO PhieuXuat (NgayXuat, LyDo, MaKho)
                               VALUES (%s, %s, %s)
                               RETURNING MaPhieuXuat""",
                            (dl["ngayxuat"], dl["lydo"], dl["makho"]),
                        )
                    else:
                        cur.execute(
                            """INSERT INTO PhieuXuat (LyDo, MaKho)
                               VALUES (%s, %s)
                               RETURNING MaPhieuXuat""",
                            (dl["lydo"], dl["makho"]),
                        )
                    ma_px = cur.fetchone()["maphieuxuat"]

                    for item in dl["items"]:
                        cur.execute(
                            """SELECT SoLuongTon
                               FROM ChiTietKho
                               WHERE MaKho = %s AND MaSach = %s
                               FOR UPDATE""",
                            (dl["makho"], item["masach"]),
                        )
                        ton_row = cur.fetchone()
                        ton_hien_tai = int(ton_row["soluongton"]) if ton_row else 0
                        if item["soluong"] > ton_hien_tai:
                            raise ValueError(
                                f"Sách '{item['tensach']}' chỉ còn {ton_hien_tai} cuốn trong kho."
                            )

                        cur.execute(
                            """INSERT INTO CTPhieuXuat (MaPhieuXuat, MaSach, SoLuong, DonGiaXuat)
                               VALUES (%s, %s, %s, %s)""",
                            (ma_px, item["masach"], item["soluong"], item["dongiaxuat"]),
                        )

                        cur.execute(
                            """UPDATE ChiTietKho
                               SET SoLuongTon = SoLuongTon - %s
                               WHERE MaKho = %s AND MaSach = %s""",
                            (item["soluong"], dl["makho"], item["masach"]),
                        )

                flash(f"Đã tạo phiếu xuất PX{ma_px:03d} và cập nhật tồn kho thành công.", "success")
                return redirect(url_for("exports.list_page"))
            except ValueError as exc:
                loi = str(exc)
            except Exception as exc:
                loi = f"Không thể lưu phiếu xuất: {exc}"

    return render_template(
        "exports/form.html",
        warehouses=warehouses,
        books=books,
        stocks=stocks,
        form_data=form_data,
        draft_items=draft_items,
        loi=loi,
    )


@exports_bp.route("/<int:ma_px>")
def detail_page(ma_px):
    header = query_one(
        """SELECT px.MaPhieuXuat, px.NgayXuat, px.LyDo, px.MaKho, k.TenKho, k.DiaChi
           FROM PhieuXuat px
           JOIN Kho k ON px.MaKho = k.MaKho
           WHERE px.MaPhieuXuat = %s""",
        (ma_px,),
    )
    if header is None:
        flash("Không tìm thấy phiếu xuất yêu cầu.", "error")
        return redirect(url_for("exports.list_page"))

    details = query_all(
        """SELECT ct.MaSach, s.TenSach, ct.SoLuong, ct.DonGiaXuat,
                  (ct.SoLuong * ct.DonGiaXuat) AS thanh_tien
           FROM CTPhieuXuat ct
           JOIN Sach s ON ct.MaSach = s.MaSach
           WHERE ct.MaPhieuXuat = %s
           ORDER BY ct.MaSach""",
        (ma_px,),
    )
    tong_so_luong = sum(int(d["soluong"]) for d in details)
    tong_tien = sum((Decimal(str(d["thanh_tien"])) for d in details), Decimal("0"))
    auto_print = request.args.get("print") == "1"

    return render_template(
        "exports/detail.html",
        header=header,
        details=details,
        tong_so_luong=tong_so_luong,
        tong_tien=tong_tien,
        auto_print=auto_print,
    )