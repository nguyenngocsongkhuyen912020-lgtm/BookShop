# BookShop - Hệ thống quản lý nhà sách

Công nghệ: Python, Flask, HTML/CSS, Jinja2, PostgreSQL.

## 1. Cài đặt (làm 1 lần sau khi clone)

1. Mở thư mục dự án bằng VS Code.
2. Mở terminal (`Ctrl+``) và cài thư viện:
   ```
   pip install -r requirements.txt
   ```
3. Copy file `.env.example` thành `.env`, rồi mở `.env` sửa `DB_PASSWORD` thành mật khẩu PostgreSQL trên máy bạn.
   **Không push file `.env` lên GitHub.**
4. Tạo database tên `bookshop` trong pgAdmin, sau đó chạy `sql/schema.sql` và `sql/seed_data.sql` (khi nhóm trưởng đã cập nhật hai file này).

## 2. Chạy website

```
python app.py
```
Mở trình duyệt vào http://127.0.0.1:5000

## 3. Phân công file

Mỗi người chỉ sửa file thuộc module của mình:

| Phần | File Python | Thư mục giao diện |
|---|---|---|
| Sách | `modules/books.py` | `templates/books/` |
| Tác giả | `modules/authors.py` | `templates/authors/` |
| Thể loại | `modules/categories.py` | `templates/categories/` |
| Nhà cung cấp | `modules/suppliers.py` | `templates/suppliers/` |
| Nhà xuất bản | `modules/publishers.py` | `templates/publishers/` |
| Kho | `modules/warehouses.py` | `templates/warehouses/` |
| Phiếu nhập | `modules/imports.py` | `templates/imports/` |
| Phiếu xuất | `modules/exports.py` | `templates/exports/` |

**Không tự sửa:** `app.py`, `database.py`, `config.py`, `templates/base.html`, `static/css/style.css`, `sql/schema.sql`. Cần thay đổi thì báo nhóm trưởng.

## 4. Quy tắc làm việc với GitHub

1. **Không push thẳng lên `main`.**
2. Tạo nhánh riêng theo module, ví dụ `feature-categories`.
3. Làm xong, commit và push nhánh của bạn, rồi bấm **Create Pull Request**.
4. Nhóm trưởng xem và ghép vào `main`.
5. Trước khi bắt đầu làm mỗi ngày, bấm **Fetch origin** rồi **Pull** để lấy bản mới nhất.

## 5. Cách viết một trang

Trong template của module, kế thừa `base.html`:

```html
{% extends "base.html" %}
{% set active_menu = "categories" %}
{% block title %}Thể loại{% endblock %}
{% block page_title %}Danh sách thể loại{% endblock %}
{% block content %}
  ...
{% endblock %}
```
Xem hướng dẫn đầy đủ trong phần chú thích ở đầu file `templates/base.html`.

## 6. Dùng database

Chỉ dùng các hàm trong `database.py`, không tự kết nối riêng:

```python
from database import query_all, query_one, execute, transaction
```

**Lưu ý:** PostgreSQL đổi tên cột thành chữ thường, nên trong template viết `{{ row.matheloai }}`, không phải `{{ row.MaTheLoai }}`.
