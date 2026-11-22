from io import StringIO
from flask import Blueprint, render_template, Response, jsonify
from .auth import login_required
from ..database import db
from ..database.models import SendLog

logs_bp = Blueprint('logs', __name__)

@logs_bp.route('', methods=['GET'])
@logs_bp.route('/', methods=['GET'])
@login_required
def list_logs():
    logs = SendLog.query.order_by(SendLog.id.desc()).all()
    total_logs = len(logs)
    success_count = sum(1 for l in logs if l.status == 'success')
    failed_count = sum(1 for l in logs if l.status == 'failed')
    pending_count = sum(1 for l in logs if l.status == 'pending')

    return render_template(
        'logs.html',
        logs=logs,
        total_logs=total_logs,
        success_count=success_count,
        failed_count=failed_count,
        pending_count=pending_count
    )

@logs_bp.route('/export', methods=['GET'])
@login_required
def export_csv():
    logs = SendLog.query.order_by(SendLog.id.desc()).all()
    si = StringIO()
    si.write('\uFEFF') # UTF-8 BOM cho Excel hiển thị đúng dấu tiếng Việt
    si.write('ID,Thời gian,Chiến dịch,Người nhận,Mã phản hồi SMTP,Trạng thái,Ghi chú\n')
    for log in logs:
        time_str = log.created_at.strftime('%Y-%m-%d %H:%M:%S') if log.created_at else ''
        status_text = 'Thành công' if log.status == 'success' else ('Thất bại' if log.status == 'failed' else 'Đang chờ')
        si.write(f'"{log.id}","{time_str}","{log.campaign_name}","{log.recipient_email}","{log.smtp_code}","{status_text}","{log.notes}"\n')

    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers["Content-Disposition"] = "attachment; filename=nhat_ky_gui_mail.csv"
    return output

@logs_bp.route('/clear', methods=['POST'])
@login_required
def clear_logs():
    """Xóa sạch nhật ký trong DB"""
    SendLog.query.delete()
    db.session.commit()
    return jsonify({'success': True, 'message': 'Đã xóa toàn bộ nhật ký gửi thư!'})
