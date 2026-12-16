# KIỂM THỬ MODULE QUẢN LÝ TÁC GIẢ VÀ THỂ LOẠI

## 1. Thông tin chung

- Dự án: BookShop.
- Thành viên: Nguyễn Hồng Gia Bảo.
- Module: Quản lý tác giả (`US02`), Quản lý thể loại (`US03`).
- Nhánh Git: `feature/authors-gia-bao`, `feature/categories-gia-bao` (đã tích hợp vào `main`).
- Ngày kiểm thử: 16/12/2026.

## 2. Môi trường kiểm thử

- Python 3.14.
- Flask 3.1.3.
- PostgreSQL 18.6.
- Cơ sở dữ liệu: `bookshop`.
- Công cụ: Terminal, pgAdmin 4, Google Chrome, `unittest`.

## 3. Phạm vi chức năng

- Xem danh sách, thêm mới, sửa, xem chi tiết và xóa/đổi trạng thái Tác giả (`TacGia`: `MaTacGia`, `TenTacGia`, `TrangThai`).
- Xem danh sách, thêm mới, sửa, xem chi tiết và xóa/đổi trạng thái Thể loại (`TheLoai`: `MaTheLoai`, `TenTheLoai`, `TrangThai`).
- Kiểm tra dữ liệu đầu vào: không được để trống tên, không trùng tên (không phân biệt hoa thường), tối đa 200 ký tự.
- Kiểm tra ràng buộc khi xóa: nếu đã được bảng `Sach` tham chiếu thì chuyển `TrangThai = FALSE` (ngừng hoạt động); nếu chưa được tham chiếu thì xóa hẳn (`DELETE`).
- Kiểm tra tích hợp với module Sách (`books`): sách cũ vẫn hiển thị tên tác giả/thể loại khi tác giả/thể loại đó chuyển sang ngừng hoạt động.

## 4. Các đường dẫn

- `GET /authors/`: Danh sách tác giả.
- `GET, POST /authors/add`: Thêm tác giả mới.
- `GET, POST /authors/edit/<matacgia>`: Sửa thông tin tác giả.
- `GET /authors/view/<matacgia>`: Xem chi tiết tác giả và danh sách sách thuộc tác giả.
- `POST /authors/delete/<matacgia>`: Xóa hoặc chuyển ngừng hoạt động tác giả.
- `GET /categories/`: Danh sách thể loại.
- `GET, POST /categories/add`: Thêm thể loại mới.
- `GET, POST /categories/edit/<matheloai>`: Sửa thông tin thể loại.
- `GET /categories/view/<matheloai>`: Xem chi tiết thể loại và danh sách sách thuộc thể loại.
- `POST /categories/delete/<matheloai>`: Xóa hoặc chuyển ngừng hoạt động thể loại.

## 5. Kịch bản kiểm thử Quản lý tác giả (`US02`)

| STT | Thao tác | Kết quả mong đợi | Kết quả |
|---|---|---|---|
| 1 | Xem danh sách tác giả (`GET /authors/`) | Hiển thị danh sách tác giả, số sách, trạng thái | PASS |
| 2 | Thêm tác giả mới hợp lệ (`POST /authors/add`) | Lưu thành công, chuyển về danh sách kèm thông báo | PASS |
| 3 | Thêm tên tác giả trùng (`POST /authors/add`) | Báo lỗi trùng tên, không lưu vào CSDL | PASS |
| 4 | Để trống tên tác giả (`POST /authors/add`) | Báo lỗi không được để trống, không lưu vào CSDL | PASS |
| 5 | Sửa tên / trạng thái tác giả (`POST /authors/edit/<id>`) | Cập nhật thành công, hiện thông báo | PASS |
| 6 | Xem chi tiết tác giả (`GET /authors/view/<id>`) | Hiển thị thông tin tác giả và sách thuộc tác giả | PASS |
| 7 | Xóa tác giả chưa có sách (`POST /authors/delete/<id>`) | Hỏi xác nhận rồi xóa hoàn toàn khỏi bảng `TacGia` | PASS |
| 8 | Xóa tác giả đã có sách (`POST /authors/delete/<id>`) | Không xóa cứng; chuyển `TrangThai = FALSE` (Ngừng hoạt động) | PASS |

## 6. Kịch bản kiểm thử Quản lý thể loại (`US03`)

| STT | Thao tác | Kết quả mong đợi | Kết quả |
|---|---|---|---|
| 1 | Xem danh sách thể loại (`GET /categories/`) | Hiển thị đầy đủ thể loại, số sách, trạng thái | PASS |
| 2 | Thêm thể loại mới hợp lệ (`POST /categories/add`) | Lưu thành công, chuyển về danh sách kèm thông báo | PASS |
| 3 | Thêm thể loại trùng tên (`POST /categories/add`) | Báo lỗi trùng tên, không lưu vào CSDL | PASS |
| 4 | Thêm thể loại bỏ trống (`POST /categories/add`) | Báo lỗi không được để trống, không lưu vào CSDL | PASS |
| 5 | Sửa tên / trạng thái thể loại (`POST /categories/edit/<id>`) | Cập nhật thành công, hiện thông báo | PASS |
| 6 | Xem chi tiết thể loại (`GET /categories/view/<id>`) | Hiển thị thông tin thể loại và sách thuộc thể loại | PASS |
| 7 | Xóa thể loại chưa có sách (`POST /categories/delete/<id>`) | Hỏi xác nhận rồi xóa hoàn toàn khỏi bảng `TheLoai` | PASS |
| 8 | Xóa thể loại đã có sách (`POST /categories/delete/<id>`) | Không xóa cứng; chuyển `TrangThai = FALSE` (Ngừng hoạt động) | PASS |

## 7. Kiểm thử tích hợp với module Sách (`books`)

- Khi tác giả hoặc thể loại chuyển sang trạng thái **Ngừng hoạt động** (`TrangThai = FALSE`):
  - Danh sách sách (`/books/`) và chi tiết sách (`/books/view/<masach>`) vẫn hiển thị đầy đủ tên tác giả, tên thể loại của các cuốn sách cũ (`JOIN` không lọc `TrangThai`).
  - Form sửa sách cũ (`/books/edit/<masach>`) vẫn giữ được tác giả/thể loại hiện tại của cuốn sách (`WHERE TrangThai = TRUE OR MaTacGia = %s`).
  - Form thêm sách mới (`/books/add`) chỉ hiển thị các tác giả/thể loại đang `Hoạt động` (`TrangThai = TRUE`).
- Kết quả: PASS.

## 8. Các file bàn giao

- `modules/authors.py`, `templates/authors/list.html`, `templates/authors/form.html`, `templates/authors/detail.html`
- `modules/categories.py`, `templates/categories/list.html`, `templates/categories/form.html`, `templates/categories/detail.html`
- `tests/test_authors_categories.md`
- `tests/test_authors_categories_unit.py`

## 9. Hướng dẫn chạy kiểm thử tự động

```bash
venv/bin/python -m unittest tests/test_authors_categories_unit.py -v
```
