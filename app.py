"""
Cầu nối WSGI ở thư mục gốc repo.

Render (và nhiều hướng dẫn) mặc định dùng: gunicorn app:app
Flask thực tế nằm trong backend/app.py — file này nạp module đó và gán biến `app`.

Khuyến nghị vẫn có thể dùng: gunicorn wsgi:app (xem Procfile).
"""
from __future__ import annotations

import importlib.util
import os
import sys


def _load_flask_application():
    root = os.path.dirname(os.path.abspath(__file__))
    backend = os.path.join(root, 'backend')
    if backend not in sys.path:
        sys.path.insert(0, backend)
    path = os.path.join(backend, 'app.py')
    spec = importlib.util.spec_from_file_location('_demo_duan_backend_app', path)
    if spec is None or spec.loader is None:
        raise RuntimeError('Không đọc được backend/app.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app


app = _load_flask_application()
