# Website Đăng ký Tham gia Hoạt động Ngoại khóa UDCK

## Mô tả
Website quản lý đăng ký tham gia hoạt động ngoại khóa tại UDCK, được xây dựng bằng Flask (Python).

## Cấu trúc thư mục

```
demo_duanphanmem/
├── backend/                 # Phần backend
│   ├── app.py              # File chính khởi chạy ứng dụng
│   ├── models.py           # Các model (User, Activity, Registration)
│   └── routes/             # Các route xử lý request
│       ├── admin_routes.py # Routes cho Admin
│       └── student_routes.py # Routes cho Sinh viên
│
├── frontend/               # Phần frontend
│   ├── templates/          # Các file HTML template
│   │   ├── base.html      # Template cơ bản
│   │   ├── admin/         # Templates cho Admin
│   │   └── student/       # Templates cho Sinh viên
│   └── static/            # Các file tĩnh (CSS, JS, images)
│       └── css/
│           └── style.css
│
├── requirements.txt        # Các thư viện cần thiết
└── README.md              # File hướng dẫn
```

## Cài đặt

1. Cài đặt Python (phiên bản 3.8 trở lên)

2. Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

## Chạy ứng dụng

**Cách 1: Chạy từ thư mục gốc (Khuyến nghị)**
```bash
python run.py
```

**Cách 2: Chạy từ thư mục backend**
```bash
cd backend
python app.py
```

Sau khi chạy, mở trình duyệt và truy cập:
- **Trang chủ:** http://127.0.0.1:5000/
- **Admin:** http://127.0.0.1:5000/admin/login
- **Sinh viên:** http://127.0.0.1:5000/student/

## Tài khoản mặc định

**Admin:**
- Tên đăng nhập: `admin`
- Mật khẩu: `admin123`

**Sinh viên:**
- Cần tạo tài khoản qua Admin (Quản lý người dùng → Mở tài khoản sinh viên)

## Chức năng

### Admin:
- Đăng nhập
- Dashboard (thống kê)
- Quản lý người dùng (Mở tài khoản sinh viên, Danh sách sinh viên)
- Quản lý hoạt động ngoại khóa (Tạo mới, Sửa, Xóa, Xem danh sách SV tham gia)

### Sinh viên:
- Xem trang chủ (danh sách hoạt động)
- Xem chi tiết hoạt động
- Đăng nhập
- Đăng ký tham gia hoạt động
- Hủy đăng ký (có lý do)
- Xem lịch sử đăng ký

## Deploy lên Render (từ GitHub)

Ở production không dùng `python run.py`; dùng **Gunicorn** với **`wsgi.py`** hoặc **`app.py`** (cả hai đều ở thư mục gốc repo). Lệnh kiểu `gunicorn app:app` chỉ hoạt động khi có [`app.py`](app.py) làm cầu nối tới `backend/app.py`.

### Chuẩn bị GitHub

1. Push toàn bộ project (bao gồm `requirements.txt`, `runtime.txt`, `wsgi.py`, `app.py` ở thư mục gốc, `Procfile`, `render.yaml`) lên một repository.

2. **Phiên bản Python:** trên Render vào **Environment** và đặt `PYTHON_VERSION` = `3.11.9` (hoặc ít nhất 3.11.x). Nếu bỏ qua, Render có thể chọn Python 3.14+; nên dùng phiên bản có `runtime.txt` để tránh lỗi tương thích.

### Cách A — Blueprint (nhanh)

1. Đăng nhập [Render](https://render.com) → **New** → **Blueprint**.
2. Chọn repo và file `render.yaml`.
3. Khi được hỏi **ADMIN_SEED_PASSWORD**, nhập mật khẩu tài khoản admin khởi tạo (hoặc bỏ trống sẽ dùng giá trị mặc định trong app — chỉ để demo, nên đặt mật khẩu mạnh).

Blueprint sẽ tạo Postgres + Web Service và nối sẵn biến `DATABASE_URL`.

### Cách B — Web Service thủ công

1. **New PostgreSQL** (Free): tạo xong và ghi nhớ.

2. **New Web Service** → chọn repo, cấu hình:
   - **Root Directory:** để trống (đỉnh repo chứa `wsgi.py`).
   - **Build Command:** `pip install --upgrade pip && pip install -r requirements.txt`
   - **Start Command** (chọn một trong hai, đều chạy được):
     - Khuyến nghị: `gunicorn --bind 0.0.0.0:$PORT --workers 1 wsgi:app`
     - Hoặc (mẫu Render thường gợi ý): `gunicorn --bind 0.0.0.0:$PORT --workers 1 app:app` — repo đã có `app.py` ở root nạp Flask từ `backend/app.py`, không còn lỗi `No module named 'app'`.

3. Trong **Environment** của Web Service:
   - **DATABASE_URL**: dùng *Internal Database URL* của Postgres (Render thường gán sẵn nếu bạn nhấn *Link Database*).
   - **SECRET_KEY**: chuỗi ngẫu nhiên dài (bắt buộc; Render không gán giúp trong flow thủ công).
   - **ADMIN_SEED_PASSWORD** *(khuyến nghị):* mật khẩu user `admin` lần tạo đầu tiên.

Biến môi trường và file mẫu: xem [.env.example](.env.example).

### Sau khi deploy

- Render tự có biến `RENDER`; app bật cookie bảo mật phù hợp HTTPS.
- Đăng nhập admin: `/admin/login` — tài khoản `admin` được tạo nếu chưa có admin nào.

### SQLite local và chuyển code mới

- SQLite mặc định lưu tại `instance/hoatdong.db` (thư mục repo).
- Bảng người dùng PostgreSQL có tên `users`. Nếu bạn có file SQLite cũ kiểu bảng `user`, xóa `*.db` cũ rồi chạy lại để tạo đúng schema.

## Công nghệ sử dụng

- **Backend:** Python, Flask, SQLAlchemy, Gunicorn (production)
- **Frontend:** HTML, CSS, Bootstrap 5
- **Database:** SQLite (local); PostgreSQL (Render)
- **Kiến trúc:** MVC (Model-View-Controller)
