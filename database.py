"""
Kết nối PostgreSQL dùng chung cho mọi module.
Các module chỉ import từ file này, KHÔNG tự kết nối riêng:

    from database import query_all, query_one, execute, transaction

LƯU Ý: PostgreSQL tự đổi tên cột không có dấu ngoặc kép thành chữ thường,
nên kết quả trả về có key dạng 'matheloai', 'tentheloai'... (không phải 'MaTheLoai').
Trong template dùng:  {{ row.matheloai }}
"""
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor

from config import Config


def get_connection():
    return psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        dbname=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
    )


def query_all(sql, params=None):
    """SELECT nhiều dòng -> list[dict]."""
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def query_one(sql, params=None):
    """SELECT một dòng -> dict (hoặc None nếu không có)."""
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchone()
    finally:
        conn.close()


def execute(sql, params=None):
    """INSERT / UPDATE / DELETE một câu lệnh. Tự commit, lỗi thì rollback. Trả về số dòng bị ảnh hưởng."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rowcount = cur.rowcount
        conn.commit()
        return rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@contextmanager
def transaction():
    """
    Dùng khi cần nhiều câu lệnh phải thành công cùng nhau
    (vd: lưu phiếu nhập + cập nhật tồn kho). Lỗi ở bất kỳ bước nào thì rollback tất cả.

        with transaction() as cur:
            cur.execute("INSERT INTO PhieuNhap ...", (...))
            cur.execute("UPDATE ChiTietKho SET ...", (...))
    """
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    # Chạy: python database.py  -> in phiên bản PostgreSQL nếu kết nối thành công
    print(query_one("SELECT version() AS version")["version"])
