# BookShop - Hệ thống quản lý nhà sách

Công nghệ: Python, Flask, HTML/CSS, Jinja2, PostgreSQL 18.

Ứng dụng không có phần đăng nhập hay đăng ký. Chạy xong, mở trình duyệt là vào thẳng trang tổng quan của hệ thống.

# Release Notes

## 1. Thông tin nhóm

| Thành viên | Phụ trách | File unit test | Đóng góp |
|---|---|---|---|
| Nguyễn Ngọc Song Khuyên (nhóm trưởng) | Module Sách, khung dự án, quản lý GitHub | `tests/test_books.py` | ...% |
| Nguyễn Hồng Gia Bảo | Module Tác giả, Thể loại | `tests/test_authors_categories.py` | ...% |
| (họ tên) | Module Nhà cung cấp, Nhà xuất bản | `tests/test_suppliers_publishers.py` | ...% |
| (họ tên) | Module Kho và tồn kho | `tests/test_warehouses.py` | ...% |
| (họ tên) | Module Phiếu nhập | `tests/test_imports.py` | ...% |
| (họ tên) | Module Phiếu xuất | `tests/test_exports.py` | ...% |

Mỗi thành viên tự viết unit test cho module của mình. Bảng test case của cả nhóm nằm trong file `docs/Unit_Test_TongHop.md` (122 test case, đều đạt).

## 2. Hướng dẫn chạy source code

### Cần cài sẵn

Python 3.11 trở lên, PostgreSQL 18 (kèm pgAdmin), VS Code, Git.

### Cài đặt (làm 1 lần sau khi clone)

1. Mở thư mục dự án bằng VS Code, rồi mở terminal.
2. Cài thư viện:
   ```
   pip install -r requirements.txt
   ```
3. Copy file `.env.example` thành `.env`, mở `.env` và sửa `DB_PASSWORD` thành mật khẩu PostgreSQL trên máy bạn. Nếu PostgreSQL của bạn không dùng user `postgres` hoặc cổng `5432` thì sửa luôn `DB_USER`, `DB_PORT`. Các biến còn lại giữ nguyên:
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=bookshop
   DB_USER=postgres
   DB_PASSWORD=mật_khẩu_của_bạn
   SECRET_KEY=change-me
   ```
   **Không push file `.env` lên GitHub.**
4. Tạo database tên `bookshop`: trong pgAdmin, bấm chuột phải vào **Databases**, chọn **Create > Database**, đặt tên `bookshop`.
5. Tạo bảng và nạp dữ liệu mẫu. Hai file `schema.sql` và `seed_data.sql` nằm cùng thư mục với `app.py`, phải chạy theo đúng thứ tự này:
   1. Bấm chuột phải vào database `bookshop`, chọn **Query Tool**, mở file `schema.sql` (biểu tượng thư mục) rồi bấm Run (F5).
   2. Làm tương tự với `seed_data.sql`.

   Nếu quen dùng dòng lệnh thì có thể thay bằng:
   ```
   psql -U postgres -d bookshop -f schema.sql
   psql -U postgres -d bookshop -f seed_data.sql
   ```
   Lưu ý: `seed_data.sql` bắt đầu bằng lệnh xóa sạch dữ liệu cũ rồi nạp lại từ đầu, nên chạy lần nữa sẽ đưa dữ liệu về đúng bản mẫu.

### Chạy website

```
python app.py
```

Mở trình duyệt vào http://127.0.0.1:5000. Trang đầu tiên là trang tổng quan, thanh menu phía trên dẫn tới các module Sách, Tác giả, Thể loại, Nhà cung cấp, Nhà xuất bản, Kho, Phiếu nhập, Phiếu xuất.

### Chạy unit test

Đứng ở thư mục gốc của dự án (nơi có `app.py`). Chạy toàn bộ test:

```
python -m unittest discover -s tests -v
```

Hoặc chạy riêng từng module:

| Module | Lệnh |
|---|---|
| Sách | `python -m unittest tests.test_books -v` |
| Tác giả, Thể loại | `python -m unittest tests.test_authors_categories -v` |
| Nhà cung cấp, Nhà xuất bản | `python -m unittest tests.test_suppliers_publishers -v` |
| Kho | `python -m unittest tests.test_warehouses -v` |
| Phiếu nhập | `python -m unittest tests.test_imports -v` |
| Phiếu xuất | `python -m unittest tests.test_exports -v` |

Các test dùng dữ liệu giả thay cho database, nên chạy được mà không cần bật PostgreSQL. Dòng cuối của mỗi lần chạy cho biết số test đã qua.

# Hướng dẫn cho thành viên nhóm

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

**Không tự sửa:** `app.py`, `database.py`, `config.py`, `templates/base.html`, `static/css/style.css`, `schema.sql`. Cần thay đổi thì báo nhóm trưởng.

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
