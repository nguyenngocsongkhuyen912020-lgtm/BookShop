# UNIT TEST – QUẢN LÝ PHIẾU NHẬP (US06)

- Thành viên: Lê Thị A Na
- Ngày: 16/12/2026
- Nhánh: `test/imports-na`
- Đối tượng: `doc_form()` trong `modules/imports.py`
- Môi trường: Python 3.11.3, unittest, Werkzeug MultiDict

## Dữ liệu cơ sở

`mancc="1", makho="1", ngaynhap="2026-12-16T14:24", masach="1", soluong="10", dongianhap="60000"`

Mỗi ca sử dụng dữ liệu cơ sở và chỉ thay đổi trường được mô tả.

## Bảng kiểm thử

| Mã TC | Nội dung | Đầu vào | Đầu ra mong đợi | Đầu ra thực tế (qua assert) | Kết quả |
|---|---|---|---|---|---|
| UT01 | Phiếu nhập hợp lệ | Giữ nguyên dữ liệu cơ sở | (1, 1, datetime(2026, 12, 16, 14, 24), [{masach: 1, soluong: 10, dongianhap: Decimal('60000')}]) | (1, 1, datetime(2026, 12, 16, 14, 24), [{masach: 1, soluong: 10, dongianhap: Decimal('60000')}]) | PASS |
| UT02 | Thiếu nhà cung cấp | mancc="" | ValueError: Vui lòng chọn nhà cung cấp. | ValueError: Vui lòng chọn nhà cung cấp. | PASS |
| UT03 | Thiếu kho nhận | makho="" | ValueError: Vui lòng chọn kho nhận. | ValueError: Vui lòng chọn kho nhận. | PASS |
| UT04 | Không có dòng sách | Bỏ 3 khóa masach, soluong, dongianhap | ValueError: Phiếu nhập phải có ít nhất một dòng sách. | ValueError: Phiếu nhập phải có ít nhất một dòng sách. | PASS |
| UT05 | Chưa chọn sách | masach="" | ValueError: Dòng 1: Chưa chọn sách. | ValueError: Dòng 1: Chưa chọn sách. | PASS |
| UT06 | Số lượng bằng 0 | soluong="0" | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | PASS |
| UT07 | Số lượng âm | soluong="-5" | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | PASS |
| UT08 | Số lượng thập phân | soluong="1.5" | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | PASS |
| UT09 | Số lượng là chữ | soluong="abc" | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | ValueError: Dòng 1: Số lượng phải là số nguyên dương. | PASS |
| UT10 | Đơn giá bằng 0 | dongianhap="0" | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | PASS |
| UT11 | Đơn giá âm | dongianhap="-50000" | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | PASS |
| UT12 | Đơn giá là chữ | dongianhap="abc" | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | PASS |
| UT13 | Ngày nhập sai định dạng | ngaynhap="abc" | ValueError: Ngày nhập không hợp lệ. | ValueError: Ngày nhập không hợp lệ. | PASS |
| UT14 | Trùng sách | Thêm dòng: masach="1", soluong="5", dongianhap="40000" | ValueError: Không được chọn trùng sách trong một phiếu. | ValueError: Không được chọn trùng sách trong một phiếu. | PASS |
| UT15 | Nhiều dòng sách hợp lệ | Thêm dòng: masach="4", soluong="5", dongianhap="40000" | (1, 1, datetime(2026, 12, 16, 14, 24), [{masach: 1, soluong: 10, dongianhap: Decimal('60000')}, {masach: 4, soluong: 5, dongianhap: Decimal('40000')}]) | (1, 1, datetime(2026, 12, 16, 14, 24), [{masach: 1, soluong: 10, dongianhap: Decimal('60000')}, {masach: 4, soluong: 5, dongianhap: Decimal('40000')}]) | PASS |
| UT16 | Đơn giá quá hai chữ số thập phân | dongianhap="100.123" | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | ValueError: Dòng 1: Đơn giá nhập không hợp lệ. | PASS |
| UT17 | Số trường chi tiết không đồng nhất | Thêm masach="4", dongianhap="40000"; không thêm soluong | ValueError: Dữ liệu chi tiết không hợp lệ. | ValueError: Dữ liệu chi tiết không hợp lệ. | PASS |

## Chạy kiểm thử

```bash
python -m unittest discover -s tests -p "test_imports_unit.py" -v
```

## Kết quả thực tế

```text
Ran 17 tests in 0.065s

OK
```

17/17 PASS. Giá trị trả về và thông báo ValueError được xác nhận bằng assert, không được in riêng trong log. Các ca hợp lệ cũng kiểm tra kiểu Decimal.

Phạm vi: kiểm thử đơn vị hàm doc_form(), không kết nối PostgreSQL; không thay thế kiểm thử tích hợp lưu phiếu, tồn kho và rollback. Không sửa mã nguồn nghiệp vụ.
