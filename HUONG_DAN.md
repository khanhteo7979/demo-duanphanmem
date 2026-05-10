# Hướng dẫn sử dụng Website Đăng ký Hoạt động Ngoại khóa UDCK

## Luồng hoạt động của hệ thống

### 1. Luồng Admin (Website Admin)

```
Bắt đầu
  ↓
Màn hình đăng nhập
  ↓ (Xác thực thành công)
Dashboard Admin
  ↓
├─→ Quản lý người dùng
│   ├─→ Mở tài khoản sinh viên
│   └─→ Danh sách sinh viên
│
└─→ Quản lý hoạt động ngoại khóa
    ├─→ Tạo mới hoạt động
    ├─→ Thêm, sửa, xóa
    └─→ Xem danh sách SV tham gia
```

**Các chức năng Admin:**
1. Đăng nhập với tài khoản admin
2. Xem Dashboard với thống kê tổng quan
3. Quản lý người dùng:
   - Tạo tài khoản sinh viên mới
   - Xem danh sách tất cả sinh viên
4. Quản lý hoạt động:
   - Tạo hoạt động mới
   - Sửa thông tin hoạt động
   - Xóa hoạt động
   - Xem danh sách sinh viên đã đăng ký từng hoạt động

### 2. Luồng Sinh viên (Website Sinh viên)

```
Bắt đầu
  ↓
Màn hình trang chủ SV
  ↓
Màn hình chi tiết hoạt động
  ↓
Màn hình form đăng nhập (nếu chưa đăng nhập)
  ↓
Màn hình form đăng ký
  ↓
Màn hình thông báo đăng ký thành công
  ↓
├─→ Màn hình lịch sử đăng ký → Kết thúc
│
└─→ Màn hình form hủy đăng ký (nếu SV muốn hủy)
    ↓
    Màn hình thông báo hủy đăng ký thành công
    ↓
    Kết thúc
```

**Các chức năng Sinh viên:**
1. Xem trang chủ với danh sách tất cả hoạt động
2. Xem chi tiết từng hoạt động
3. Đăng nhập (bắt buộc để đăng ký)
4. Đăng ký tham gia hoạt động
5. Hủy đăng ký (phải nhập lý do)
6. Xem lịch sử đăng ký của mình

## Cấu trúc code

### Backend (Python/Flask)
- `app.py`: File chính khởi chạy ứng dụng
- `models.py`: Định nghĩa các bảng dữ liệu (User, Activity, Registration)
- `routes/`: Chứa các route xử lý request
  - `admin_routes.py`: Routes cho Admin
  - `student_routes.py`: Routes cho Sinh viên

### Frontend (HTML/CSS/Bootstrap)
- `templates/`: Các file HTML template
  - `base.html`: Template cơ bản dùng chung
  - `admin/`: Templates cho Admin
  - `student/`: Templates cho Sinh viên
- `static/css/`: File CSS tùy chỉnh

## Database

Hệ thống sử dụng SQLite với 3 bảng chính:

1. **User**: Lưu thông tin người dùng (admin và sinh viên)
2. **Activity**: Lưu thông tin các hoạt động ngoại khóa
3. **Registration**: Lưu thông tin đăng ký của sinh viên

## Lưu ý khi code

- Code được viết đơn giản, dễ hiểu cho sinh viên
- Sử dụng các câu lệnh Python cơ bản
- Không sử dụng các thư viện phức tạp
- Tuân thủ mô hình MVC (Model-View-Controller)
- Mỗi chức năng tương ứng với một route riêng
