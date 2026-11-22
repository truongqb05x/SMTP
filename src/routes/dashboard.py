from flask import Blueprint, render_template, request, jsonify, current_app
from .auth import login_required
from ..database import db
from ..database.models import Campaign, Contact, SendLog, SmtpSetting
from ..services.mail_service import send_real_email

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    campaigns = Campaign.query.order_by(Campaign.id.desc()).limit(5).all()
    recent_logs = SendLog.query.order_by(SendLog.id.desc()).limit(8).all()
    
    total_contacts = Contact.query.count()
    active_contacts = Contact.query.filter_by(status='active').count()
    
    # Thống kê thực tế từ DB
    total_logs = SendLog.query.count()
    success_logs = SendLog.query.filter_by(status='success').count()
    failed_logs = SendLog.query.filter_by(status='failed').count()
    
    total_sent = sum(c.sent_count for c in campaigns) if campaigns else success_logs
    if total_sent < success_logs:
        total_sent = success_logs

    success_rate = round((success_logs / total_logs * 100), 1) if total_logs > 0 else 100.0
    active_campaigns_count = Campaign.query.filter_by(status='Đang gửi').count()
    smtp_setting = SmtpSetting.query.first()
    smtp_ready = bool(smtp_setting and smtp_setting.username and smtp_setting.password)

    return render_template(
        'index.html',
        campaigns=campaigns,
        recent_logs=recent_logs,
        total_contacts=total_contacts,
        active_contacts=active_contacts,
        total_sent=total_sent,
        total_logs=total_logs,
        success_logs=success_logs,
        failed_logs=failed_logs,
        success_rate=success_rate,
        active_campaigns_count=active_campaigns_count,
        smtp_setting=smtp_setting,
        smtp_ready=smtp_ready
    )

@dashboard_bp.route('/dashboard/send-test', methods=['POST'])
@login_required
def send_test_email():
    """Gửi email test thực tế từ form Dashboard"""
    data = request.get_json() or request.form
    to_email = data.get('to_email', '').strip()
    subject = data.get('subject', '').strip() or 'Thư thử nghiệm từ Hệ thống Gmail Marketing'
    content = data.get('content', '').strip() or 'Đây là email kiểm tra kết nối và gửi thư thực tế.'

    if not to_email:
        return jsonify({'success': False, 'message': 'Vui lòng nhập địa chỉ email người nhận thử nghiệm!'}), 400

    smtp_setting = SmtpSetting.query.first()
    if not smtp_setting or not smtp_setting.username or not smtp_setting.password:
        return jsonify({
            'success': False,
            'message': 'Chưa cấu hình tài khoản SMTP hoặc mật khẩu ứng dụng! Vui lòng vào Cấu hình SMTP trước.'
        }), 400

    app = current_app._get_current_object()
    success, msg = send_real_email(
        app=app,
        smtp_setting=smtp_setting,
        to_email=to_email,
        subject=subject,
        body=content,
        campaign_name='[Test Nhanh] Dashboard',
        is_html=True
    )

    if success:
        return jsonify({'success': True, 'message': f'Đã gửi email thực tế thành công tới {to_email}!'})
    else:
        return jsonify({'success': False, 'message': f'Gửi thất bại: {msg}'}), 500
