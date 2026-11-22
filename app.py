"""
Gmail Marketing - File khởi chạy ứng dụng (Entrypoint)
Chỉ chịu trách nhiệm nạp ứng dụng từ src và khởi chạy máy chủ.
"""

from src import create_app

app = create_app()

if __name__ == '__main__':
    # Khởi chạy server ở cổng 5000
    app.run(host='127.0.0.1', port=5000, debug=True)
