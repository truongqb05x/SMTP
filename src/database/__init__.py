from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    """
    Khởi tạo các bảng và cột theo models.
    Chỉ khởi tạo tài khoản quản trị và cấu hình rỗng cần thiết,
    TUYỆT ĐỐI KHÔNG tự sinh dữ liệu mẫu (chiến dịch, người nhận, mẫu thư, nhật ký gửi, blacklist).
    Khi người dùng xóa sạch dữ liệu, hệ thống sẽ giữ nguyên trạng thái trống 100%.
    """
    with app.app_context():
        # Tạo toàn bộ các bảng và cột theo models nếu chưa tồn tại
        db.create_all()

        from .models import (
            User, SmtpSetting, QuotaSetting, ContactGroup
        )

        # 1. Khởi tạo tài khoản quản trị mặc định (admin / 123) nếu chưa có
        if not User.query.filter_by(username='admin').first():
            admin_user = User(
                username='admin',
                email='admin@domain.com',
                role='admin'
            )
            admin_user.set_password('123')
            db.session.add(admin_user)

        # 2. Khởi tạo cấu hình SMTP mặc định (chờ người dùng cấu hình tài khoản thực tế)
        if not SmtpSetting.query.first():
            smtp_config = SmtpSetting(
                host='smtp.gmail.com',
                port=587,
                encryption='STARTTLS',
                username='',
                password='',
                from_name='Bộ phận Chăm sóc Khách hàng',
                reply_to='',
                timeout=30,
                debug_mode='error_only'
            )
            db.session.add(smtp_config)

        # 3. Khởi tạo cấu hình Hạn mức Quota mặc định
        if not QuotaSetting.query.first():
            quota_config = QuotaSetting(
                daily_limit=2000,
                hourly_limit=200,
                delay_min=3,
                delay_max=8,
                threads=1,
                time_limit='work',
                auto_pause=True
            )
            db.session.add(quota_config)

        # 4. Chỉ đảm bảo có nhóm danh bạ gốc "Toàn bộ khách hàng"
        if not ContactGroup.query.filter_by(name='Toàn bộ khách hàng').first():
            default_group = ContactGroup(
                name='Toàn bộ khách hàng',
                description='Nhóm mặc định chứa tất cả người nhận'
            )
            db.session.add(default_group)

        db.session.commit()
