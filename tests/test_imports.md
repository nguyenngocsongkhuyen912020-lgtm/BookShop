

\# KIỂM THỬ MODULE QUẢN LÝ PHIẾU NHẬP



\## 1. Thông tin chung



\- Dự án: BookShop.

\- Thành viên: Lê Thị A Na.

\- Module: Quản lý phiếu nhập.

\- User Story: US06.

\- Nhánh Git: feature/imports-na.

\- Ngày kiểm thử: 15/12/2026.



\## 2. Môi trường kiểm thử



\- Python 3.11.3.

\- Flask 3.1.3.

\- PostgreSQL 18.6.

\- Cơ sở dữ liệu: BookShop.

\- Công cụ: Git Bash, pgAdmin 4, Google Chrome.



\## 3. Phạm vi chức năng



\- Hiển thị danh sách phiếu nhập.

\- Lập phiếu nhập nhiều dòng sách.

\- Chọn nhà cung cấp, kho và ngày nhập.

\- Tính thành tiền và tổng tiền.

\- Kiểm tra dữ liệu đầu vào.

\- Lưu PhieuNhap và CTPhieuNhap.

\- Cập nhật tồn kho ChiTietKho.

\- Xử lý Transaction và Rollback.

\- Xem chi tiết phiếu nhập.



\## 4. Các đường dẫn



\- GET /imports/: Danh sách phiếu nhập.

\- GET /imports/add: Form lập phiếu nhập.

\- POST /imports/add: Xử lý lưu phiếu nhập.

\- GET /imports/view/<maphieunhap>: Xem chi tiết.



\## 5. Kiểm thử lập phiếu nhập hợp lệ



Nhà cung cấp: Công ty Phát hành sách Fahasa.



Kho nhận: Kho trung tâm.



| Sách | Số lượng | Đơn giá | Thành tiền |

|---|---:|---:|---:|

| Dế Mèn phiêu lưu ký | 10 | 50000 | 500000 |

| Đắc nhân tâm | 5 | 80000 | 400000 |



Kết quả thực tế:



\- Mã phiếu nhập: PN004.

\- Số mặt sách: 2.

\- Tổng số lượng: 15.

\- Tổng tiền: 900000 đồng.

\- Lưu thành công vào PhieuNhap và CTPhieuNhap.

\- Kết quả: PASS.



\## 6. Kiểm thử cập nhật tồn kho



| Mã kho | Mã sách | Tồn trước | Tồn sau |

|---|---|---|---|

| 1 | 3 | NULL | 10 |

| 1 | 6 | 50 | 55 |



\- Sách mã 3: tạo mới bản ghi tồn kho.

\- Sách mã 6: tăng tồn kho hiện có.

\- Kết quả: PASS.



\## 7. Kiểm thử dữ liệu không hợp lệ



| Mã TC | Nội dung | Kết quả |

|---|---|---|

| TC01 | Thiếu nhà cung cấp | PASS |

| TC02 | Thiếu kho | PASS |

| TC03 | Chưa chọn sách | PASS |

| TC04 | Số lượng bằng 0 | PASS |

| TC05 | Số lượng âm | PASS |

| TC06 | Số lượng thập phân | PASS |

| TC07 | Đơn giá bằng 0 | PASS |

| TC08 | Đơn giá âm | PASS |

| TC09 | Ngày nhập sai | PASS |



Tổng kết: 9/9 PASS.



Các yêu cầu không hợp lệ không làm thay đổi

số phiếu nhập, số chi tiết hoặc dữ liệu tồn kho.



Kiểm thử bổ sung:



\- Trùng sách trong một phiếu: PASS.

\- Chặn số lượng bằng 0 trên giao diện: PASS.



\## 8. Kiểm thử Transaction và Rollback



Tạo yêu cầu lập phiếu gồm một sách hợp lệ

và một sách không tồn tại.



| Nội dung | Trước | Sau |

|---|---:|---:|

| Số phiếu nhập | 4 | 4 |

| Số chi tiết phiếu nhập | 10 | 10 |

| Tồn kho sách mã 3 tại kho 1 | 10 | 10 |



Hệ thống trả về thông báo lỗi chính xác.



Không lưu phiếu nhập dang dở.

Không thay đổi tồn kho được kiểm tra.



Kết quả: PASS.



\## 9. Kiểm thử đường dẫn



| Đường dẫn | Kết quả |

|---|---|

| /imports/ | 200 OK |

| /imports/add | 200 OK |

| /imports/view/4 | 200 OK |

| /imports/view/2147483647 | 404 Not Found |



Kết quả: PASS.



\## 10. Các file bàn giao



\- modules/imports.py

\- templates/imports/list.html

\- templates/imports/form.html

\- templates/imports/detail.html

\- tests/test\_imports.md



\## 11. Hướng dẫn chạy



\- Cấu hình kết nối PostgreSQL trong .env.

\- Cài đặt thư viện từ requirements.txt.

\- Chạy python app.py.

\- Truy cập http://127.0.0.1:5000/imports/.



\## 12. Kết luận



Module Quản lý phiếu nhập đã đáp ứng các

nghiệp vụ chính được phân công.



Chức năng lưu phiếu nhập và cập nhật tồn kho

được thực hiện trong cùng một transaction.



Các trường hợp kiểm thử đã thực hiện đều đạt.



Lưu ý: Form chưa giữ lại dữ liệu đã nhập khi

xảy ra lỗi. Cần kiểm tra tích hợp với các module

liên quan và đối chiếu Figma cuối cùng khi ghép.



