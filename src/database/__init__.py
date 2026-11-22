import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    """
    Khởi tạo các bảng, cột và nạp dữ liệu mẫu ban đầu khi ứng dụng khởi chạy.
    """
    with app.app_context():
        # Tạo toàn bộ các bảng và cột theo models
        db.create_all()

        from .models import (
            User, Campaign, Contact, ContactGroup, EmailTemplate,
            SendLog, SmtpSetting, QuotaSetting, Blacklist
        )

        # 1. Khởi tạo tài khoản quản trị mặc định (admin / 123)
        if not User.query.filter_by(username='admin').first():
            admin_user = User(
                username='admin',
                email='admin@domain.com',
                role='admin'
            )
            admin_user.set_password('123')
            db.session.add(admin_user)

        # 2. Khởi tạo cấu hình SMTP mặc định
        if not SmtpSetting.query.first():
            smtp_config = SmtpSetting(
                host='smtp.gmail.com',
                port=587,
                encryption='STARTTLS',
                username='marketing@domain.com',
                password='abcd efgh ijkl mnop',
                from_name='Bộ phận Chăm sóc Khách hàng',
                reply_to='support@domain.com',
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

        # 4. Nạp dữ liệu mẫu Mẫu email (Templates)
        if not EmailTemplate.query.first():
            t1 = EmailTemplate(
                name='Khuyến mãi mùa hè 2025',
                format_type='html',
                subject='[Ưu đãi] Giảm giá 30% dành riêng cho {{fullname}}',
                content='<p>Chào {{fullname}},</p><p>Đừng bỏ lỡ ưu đãi lớn nhất mùa hè này...</p>'
            )
            t2 = EmailTemplate(
                name='Bản tin thông báo nội bộ',
                format_type='text',
                subject='[Nội bộ] Bản tin cập nhật tháng 4',
                content='Kính gửi toàn thể Cán bộ nhân viên {{fullname}}, Ban giám đốc xin gửi...'
            )
            t3 = EmailTemplate(
                name='Thư tri ân khách hàng thân thiết',
                format_type='html',
                subject='[VIP] Quà tặng đặc quyền từ Ban Quản Trị',
                content='<p>Kính gửi Quý khách {{fullname}},</p><p>Cảm ơn Quý khách đã luôn đồng hành...</p>'
            )
            db.session.add_all([t1, t2, t3])

        # 5. Nạp dữ liệu mẫu Chiến dịch (Campaigns)
        if not Campaign.query.first():
            c1 = Campaign(
                code='CAMP-2025-SUMMER-01',
                name='Khuyến mãi mùa hè 2025',
                subject='Khuyến mãi mùa hè 2025',
                group_name='Toàn bộ khách hàng',
                total_recipients=12500,
                sent_count=8500,
                open_count=3077,
                click_count=799,
                status='Đang gửi',
                delay_seconds=5
            )
            c2 = Campaign(
                code='CAMP-2025-NEWS-04',
                name='Bản tin nội bộ tháng 4',
                subject='Bản tin nội bộ tháng 4',
                group_name='Nhân sự nội bộ',
                total_recipients=5200,
                sent_count=1664,
                open_count=900,
                click_count=236,
                status='Đang gửi',
                delay_seconds=5
            )
            c3 = Campaign(
                code='CAMP-2025-LOYAL-VIP',
                name='Ưu đãi khách hàng thân thiết',
                subject='Ưu đãi khách hàng thân thiết',
                group_name='Khách hàng thân thiết',
                total_recipients=3800,
                sent_count=3800,
                open_count=1615,
                click_count=448,
                status='Hoàn thành',
                delay_seconds=5
            )
            db.session.add_all([c1, c2, c3])

        # 6. Nạp dữ liệu mẫu Người nhận (Contacts)
        if not Contact.query.first():
            contacts = [
                Contact(fullname='Nguyễn Văn An', email='nguyen.van.a@example.com', group_name='Khách hàng thân thiết', status='active'),
                Contact(fullname='Trần Thị Bích', email='tran.thi.b@example.com', group_name='Nhân sự nội bộ', status='active'),
                Contact(fullname='Lê Minh Cường', email='le.c@example.com', group_name='Toàn bộ khách hàng', status='active'),
                Contact(fullname='Phạm Đức Dũng', email='pham.d@example.com', group_name='Khách hàng thân thiết', status='active'),
                Contact(fullname='Hoàng Thị Mai Em', email='hoang.e@example.com', group_name='Toàn bộ khách hàng', status='bounced'),
                Contact(fullname='Vũ Hải Phong', email='vu.f@example.com', group_name='Khách hàng thân thiết', status='unsubscribed'),
            ]
            db.session.add_all(contacts)

        # 7. Nạp dữ liệu mẫu Nhật ký gửi (SendLog)
        if not SendLog.query.first():
            logs = [
                SendLog(campaign_name='Khuyến mãi mùa hè', recipient_email='nguyen.van.a@example.com', smtp_code='250 2.0.0 OK', status='success', notes='—'),
                SendLog(campaign_name='Bản tin nội bộ', recipient_email='tran.thi.b@example.com', smtp_code='250 2.0.0 OK', status='success', notes='—'),
                SendLog(campaign_name='Khuyến mãi mùa hè', recipient_email='le.c@example.com', smtp_code='Queue pending', status='pending', notes='Hàng đợi'),
                SendLog(campaign_name='Ưu đãi thân thiết', recipient_email='pham.d@example.com', smtp_code='250 2.0.0 OK', status='success', notes='Mở email'),
                SendLog(campaign_name='Bản tin nội bộ', recipient_email='hoang.e@example.com', smtp_code='552 Mailbox full', status='failed', notes='Hộp thư đầy'),
                SendLog(campaign_name='Khuyến mãi mùa hè', recipient_email='vu.f@example.com', smtp_code='250 2.0.0 OK', status='success', notes='Click link'),
            ]
            db.session.add_all(logs)

        # 8. Nạp dữ liệu mẫu Danh sách chặn (Blacklist)
        if not Blacklist.query.first():
            bls = [
                Blacklist(email_or_domain='vu.f@example.com', reason='Người dùng bấm Hủy nhận tin', source='Khuyến mãi mùa hè'),
                Blacklist(email_or_domain='hoang.e@example.com', reason='Hộp thư đầy (Quota Exceeded)', source='Bản tin nội bộ'),
                Blacklist(email_or_domain='bad-user@fake-domain.xyz', reason='Địa chỉ không tồn tại (550 User unknown)', source='Khuyến mãi mùa hè'),
                Blacklist(email_or_domain='*@disposablemail.org', reason='Chặn tên miền email rác (Thủ công)', source='Quản trị viên'),
            ]
            db.session.add_all(bls)

        # 9. Khởi tạo nhóm danh bạ mặc định
        if not ContactGroup.query.first():
            groups = [
                ContactGroup(name='Toàn bộ khách hàng', description='Tất cả người nhận trong hệ thống'),
                ContactGroup(name='Khách hàng thân thiết', description='Khách hàng VIP thường xuyên tương tác'),
                ContactGroup(name='Nhân sự nội bộ', description='Danh sách nhân viên công ty')
            ]
            db.session.add_all(groups)

        db.session.commit()
