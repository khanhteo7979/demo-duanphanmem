"""
Chạy ứng dụng Flask ở môi trường local (development).
Production (Render): dùng `gunicorn wsgi:app` — xem README.
"""
import os
import sys

backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

from app import app  # noqa: E402


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print('\n' + '=' * 50)
    print('Flask đang chạy tại:', f'http://127.0.0.1:{port}/')
    print('=' * 50 + '\n')
    app.run(debug=True, host='127.0.0.1', port=port)
