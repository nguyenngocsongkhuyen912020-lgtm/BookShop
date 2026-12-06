"""Khởi tạo Flask và đăng ký các module. Chỉ nhóm trưởng sửa file này."""
from flask import Flask, render_template

from config import Config
from database import query_all, query_one
from modules.books import books_bp
from modules.authors import authors_bp
from modules.categories import categories_bp
from modules.suppliers import suppliers_bp
from modules.publishers import publishers_bp
from modules.warehouses import warehouses_bp
from modules.imports import imports_bp
from modules.exports import exports_bp

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

for bp in (books_bp, authors_bp, categories_bp, suppliers_bp,
           publishers_bp, warehouses_bp, imports_bp, exports_bp):
    app.register_blueprint(bp)


def _dem(sql):
    """Chạy một câu đếm. Lỗi (vd: chưa tạo bảng) thì trả về 0 để trang chủ không bị sập."""
    try:
        row = query_one(sql)
        return int(row["n"])
    except Exception as e:
        print("Lỗi đọc số liệu trang chủ:", e)
        return 0


def _phieu_gan_day():
    """5 phiếu nhập/xuất mới nhất, gộp chung theo ngày."""
    try:
        rows = query_all("""
            SELECT * FROM (
                SELECT 'PN' || LPAD(pn.MaPhieuNhap::text, 3, '0') AS code,
                       'import' AS type, pn.NgayNhap AS ngay,
                       k.TenKho AS warehouse, ncc.TenNCC AS partner
                FROM PhieuNhap pn
                JOIN Kho k ON pn.MaKho = k.MaKho
                JOIN NhaCungCap ncc ON pn.MaNCC = ncc.MaNCC
                UNION ALL
                SELECT 'PX' || LPAD(px.MaPhieuXuat::text, 3, '0'),
                       'export', px.NgayXuat,
                       k.TenKho, COALESCE(px.LyDo, '')
                FROM PhieuXuat px
                JOIN Kho k ON px.MaKho = k.MaKho
            ) t
            ORDER BY ngay DESC
            LIMIT 5
        """)
        for r in rows:
            r["date"] = r["ngay"].strftime("%d/%m/%Y")
        return rows
    except Exception as e:
        print("Lỗi đọc phiếu gần đây:", e)
        return []


@app.route("/")
def dashboard():
    stats = {
        "books": _dem("SELECT COUNT(*) AS n FROM Sach WHERE TrangThai = TRUE"),
        "authors": _dem("SELECT COUNT(*) AS n FROM TacGia WHERE TrangThai = TRUE"),
        "categories": _dem("SELECT COUNT(*) AS n FROM TheLoai WHERE TrangThai = TRUE"),
        "stock": _dem("SELECT COALESCE(SUM(SoLuongTon), 0) AS n FROM ChiTietKho"),
    }
    return render_template("dashboard.html", stats=stats,
                           recent_receipts=_phieu_gan_day())


if __name__ == "__main__":
    app.run(debug=True)