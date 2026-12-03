TRUNCATE TABLE CTPhieuXuat, PhieuXuat, CTPhieuNhap, PhieuNhap,
    ChiTietKho, Kho, Sach, NhaCungCap, NhaXuatBan, TheLoai, TacGia
    RESTART IDENTITY CASCADE;

-- Tác giả
INSERT INTO TacGia (TenTacGia) VALUES
    ('Nguyễn Nhật Ánh'),     -- 1
    ('Tô Hoài'),             -- 2
    ('Nam Cao'),             -- 3
    ('Vũ Trọng Phụng'),      -- 4
    ('Dale Carnegie'),       -- 5
    ('Paulo Coelho'),        -- 6
    ('Yuval Noah Harari');   -- 7

-- Thể loại
INSERT INTO TheLoai (TenTheLoai) VALUES
    ('Văn học Việt Nam'),    -- 1
    ('Văn học nước ngoài'),  -- 2
    ('Thiếu nhi'),           -- 3
    ('Kỹ năng sống'),        -- 4
    ('Khoa học - Lịch sử');  -- 5

-- Nhà xuất bản
INSERT INTO NhaXuatBan (TenNXB, DiaChi, SoDienThoai) VALUES
    ('NXB Trẻ',               'TP. Hồ Chí Minh', '02839316289'),  -- 1
    ('NXB Kim Đồng',          'Hà Nội',          '02439434730'),  -- 2
    ('NXB Văn học',           'Hà Nội',          '02438222135'),  -- 3
    ('NXB Hội Nhà văn',       'Hà Nội',          '02438227577'),  -- 4
    ('NXB Tổng hợp TP.HCM',   'TP. Hồ Chí Minh', '02838225340'),  -- 5
    ('NXB Tri Thức',          'Hà Nội',          '02437161008');  -- 6

-- Nhà cung cấp
INSERT INTO NhaCungCap (TenNCC, SoDienThoai, Email, DiaChi) VALUES
    ('Công ty Phát hành sách Fahasa',   '0901234561', 'lienhe@fahasa.example.com',    'TP. Hồ Chí Minh'),  -- 1
    ('Công ty Sách Phương Nam',         '0901234562', 'lienhe@phuongnam.example.com', 'TP. Hồ Chí Minh'),  -- 2
    ('Công ty Nhã Nam',                 '0901234563', 'lienhe@nhanam.example.com',    'Hà Nội'),           -- 3
    ('Công ty Sách Tân Việt',           '0901234564', 'lienhe@tanviet.example.com',   'Đà Nẵng');          -- 4

-- Kho
INSERT INTO Kho (TenKho, DiaChi) VALUES
    ('Kho trung tâm',   '25 Hải Phòng, Hải Châu, Đà Nẵng'),   -- 1
    ('Kho chi nhánh',   '120 Nguyễn Văn Linh, Thanh Khê, Đà Nẵng');  -- 2

-- Sách
INSERT INTO Sach (TenSach, MaTacGia, MaTheLoai, MaNXB, GiaBan) VALUES
    ('Mắt biếc',                              1, 1, 1,  99000),  -- 1
    ('Cho tôi xin một vé đi tuổi thơ',        1, 1, 1,  85000),  -- 2
    ('Dế Mèn phiêu lưu ký',                   2, 3, 2,  65000),  -- 3
    ('Chí Phèo',                              3, 1, 3,  45000),  -- 4
    ('Số đỏ',                                 4, 1, 3,  70000),  -- 5
    ('Đắc nhân tâm',                          5, 4, 5,  86000),  -- 6
    ('Nhà giả kim',                           6, 2, 4,  79000),  -- 7
    ('Sapiens: Lược sử loài người',           7, 5, 6, 189000);  -- 8

-- Phiếu nhập
INSERT INTO PhieuNhap (NgayNhap, MaNCC, MaKho) VALUES
    ('2026-11-02 09:00:00', 1, 1),   -- phiếu 1: Fahasa -> Kho trung tâm
    ('2026-11-05 14:30:00', 3, 1),   -- phiếu 2: Nhã Nam -> Kho trung tâm
    ('2026-11-10 10:15:00', 2, 2);   -- phiếu 3: Phương Nam -> Kho chi nhánh

-- Chi tiết phiếu nhập
INSERT INTO CTPhieuNhap (MaPhieuNhap, MaSach, SoLuong, DonGiaNhap) VALUES
    (1, 1, 50,  72000),
    (1, 2, 40,  60000),
    (1, 6, 60,  62000),
    (2, 7, 40,  55000),
    (2, 8, 20, 135000),
    (3, 3, 50,  45000),
    (3, 4, 30,  31000),
    (3, 5, 30,  49000);

-- Phiếu xuất
INSERT INTO PhieuXuat (NgayXuat, LyDo, MaKho) VALUES
    ('2026-11-20 16:00:00', 'Bán lẻ tại quầy', 1),   -- phiếu 1: Kho trung tâm
    ('2026-11-22 11:20:00', 'Bán lẻ tại quầy', 2);   -- phiếu 2: Kho chi nhánh

-- Chi tiết phiếu xuất
INSERT INTO CTPhieuXuat (MaPhieuXuat, MaSach, SoLuong, DonGiaXuat) VALUES
    (1, 1,  5, 99000),
    (1, 6, 10, 86000),
    (1, 7,  4, 79000),
    (2, 3,  8, 65000),
    (2, 4,  3, 45000);

-- Tồn kho = tổng nhập - tổng xuất (theo từng kho)
INSERT INTO ChiTietKho (MaKho, MaSach, SoLuongTon) VALUES
    (1, 1, 45),   -- 50 - 5
    (1, 2, 40),   -- 40 - 0
    (1, 6, 50),   -- 60 - 10
    (1, 7, 36),   -- 40 - 4
    (1, 8, 20),   -- 20 - 0
    (2, 3, 42),   -- 50 - 8
    (2, 4, 27),   -- 30 - 3
    (2, 5, 30);   -- 30 - 0