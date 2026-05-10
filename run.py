"""
Chạy ứng dụng Flask ở môi trường local (development) và Production (Render).
"""
import os
import sys

backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

from app import app  # noqa: E402

if __name__ == '__main__':
    # Render cấp port qua biến môi trường, mặc định là 10000 nếu không tìm thấy
    port = int(os.environ.get('PORT', 10000))
    
    print('\n' + '=' * 50)
    print('Ứng dụng đang khởi chạy trên cổng:', port)
    print('=' * 50 + '\n')
    
    # QUAN TRỌNG: host phải là '0.0.0.0' để Render có thể kết nối được
    # debug=True chỉ nên dùng khi dev, nhưng để tạm ở đây cũng được
    app.run(debug=True, host='0.0.0.0', port=port)