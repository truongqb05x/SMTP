from flask import Blueprint, render_template, request, jsonify
from .auth import login_required
from ..database import db
from ..database.models import SmtpSetting, QuotaSetting, Blacklist
from ..services.mail_service import test_smtp_connection

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/smtp', methods=['GET'])
@login_required
def smtp_settings():
    setting = SmtpSetting.query.first()
    return render_template('settings-smtp.html', setting=setting)

@settings_bp.route('/smtp/save', methods=['POST'])
@login_required
def save_smtp():
    data = request.get_json() or request.form
    setting = SmtpSetting.query.first()
    if not setting:
        setting = SmtpSetting(username='marketing@gmail.com', password='')
        db.session.add(setting)

    setting.host = data.get('host', 'smtp.gmail.com').strip()
    setting.port = int(data.get('port', 587))
    setting.encryption = data.get('encryption', 'STARTTLS').strip()
    setting.username = data.get('username', '').strip()
    
    # Chỉ cập nhật mật khẩu nếu người dùng nhập mới
    password = data.get('password', '').strip()
    if password:
        setting.password = password

    setting.from_name = data.get('from_name', '').strip() or 'Hệ thống Gửi Email'
    setting.reply_to = data.get('reply_to', '').strip()
    setting.timeout = int(data.get('timeout', 30))
    
    db.session.commit()
    return jsonify({'success': True, 'message': 'Đã lưu cấu hình máy chủ SMTP thành công!'})

@settings_bp.route('/smtp/test', methods=['POST'])
@login_required
def test_smtp():
    """Kiểm tra kết nối và đăng nhập thực tế tới máy chủ SMTP"""
    data = request.get_json() or request.form
    host = data.get('host', 'smtp.gmail.com').strip()
    port = int(data.get('port', 587))
    encryption = data.get('encryption', 'STARTTLS').strip()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    # Nếu không nhập pass trong form, lấy từ setting DB
    if not password:
        existing = SmtpSetting.query.first()
        if existing and existing.password:
            password = existing.password

    if not username or not password:
        return jsonify({
            'success': False,
            'transcript': ['[LỖI] Thiếu tên đăng nhập (Gmail) hoặc Mật khẩu ứng dụng (App Password).'],
            'message': 'Vui lòng nhập tên tài khoản và mật khẩu ứng dụng để kiểm tra!'
        }), 400

    success, transcript, message = test_smtp_connection(
        host=host,
        port=port,
        encryption=encryption,
        username=username,
        password=password,
        timeout=15
    )

    return jsonify({
        'success': success,
        'transcript': transcript,
        'message': message
    })

@settings_bp.route('/quota', methods=['GET'])
@login_required
def quota_settings():
    setting = QuotaSetting.query.first()
    return render_template('settings-quota.html', setting=setting)

@settings_bp.route('/quota/save', methods=['POST'])
@login_required
def save_quota():
    data = request.get_json() or request.form
    setting = QuotaSetting.query.first()
    if not setting:
        setting = QuotaSetting()
        db.session.add(setting)

    setting.daily_limit = int(data.get('daily_limit', 2000))
    setting.hourly_limit = int(data.get('hourly_limit', 200))
    setting.delay_min = int(data.get('delay_min', 3))
    setting.delay_max = int(data.get('delay_max', 8))
    setting.threads = int(data.get('threads', 1))
    setting.time_limit = data.get('time_limit', 'work')
    setting.auto_pause = bool(data.get('auto_pause', True))

    db.session.commit()
    return jsonify({'success': True, 'message': 'Đã lưu cấu hình hạn ngạch gửi thành công!'})

@settings_bp.route('/blacklist', methods=['GET'])
@login_required
def blacklist_view():
    items = Blacklist.query.order_by(Blacklist.id.desc()).all()
    total = len(items)
    return render_template('settings-blacklist.html', items=items, total=total)

@settings_bp.route('/blacklist/add', methods=['POST'])
@login_required
def add_blacklist():
    data = request.get_json() or request.form
    target = data.get('email_or_domain', '').strip().lower()
    reason = data.get('reason', 'Thủ công')

    if not target:
        return jsonify({'success': False, 'message': 'Vui lòng nhập địa chỉ cần chặn'}), 400

    existing = Blacklist.query.filter_by(email_or_domain=target).first()
    if existing:
        return jsonify({'success': False, 'message': 'Địa chỉ này đã có trong danh sách chặn'}), 400

    item = Blacklist(email_or_domain=target, reason=reason, source='Quản trị viên')
    db.session.add(item)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Đã thêm {target} vào danh sách chặn', 'item_id': item.id})

@settings_bp.route('/blacklist/<int:item_id>/delete', methods=['POST', 'DELETE'])
@login_required
def delete_blacklist(item_id):
    item = Blacklist.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Đã gỡ chặn địa chỉ thành công!'})
