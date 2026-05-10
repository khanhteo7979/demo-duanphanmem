"""Điểm vào WSGI cho Gunicorn (triển khai Render/production)."""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'backend'))

from app import app  # noqa: E402
