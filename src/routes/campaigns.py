import uuid
import datetime
from flask import Blueprint, render_template, request, jsonify, current_app
from .auth import login_required
from ..database import db
from ..database.models import Campaign, Contact, ContactGroup, EmailTemplate
from ..services.mail_service import start_campaign_thread, stop_campaign_thread

campaigns_bp = Blueprint('campaigns', __name__)

@campaigns_bp.route('', methods=['GET'])
@campaigns_bp.route('/', methods=['GET'])
@login_required
def list_campaigns():
    campaigns = Campaign.query.order_by(Campaign.id.desc()).all()
    templates = EmailTemplate.query.all()
    
    # Lấy danh sách nhóm danh bạ chuẩn từ bảng ContactGroup trong CSDL
    group_objs = ContactGroup.query.order_by(ContactGroup.id.asc()).all()
    if not group_objs:
        default_groups = [
            ContactGroup(name='Toàn bộ khách hàng', description='Tất cả người nhận trong hệ thống'),
            ContactGroup(name='Khách hàng thân thiết', description='Khách hàng VIP thường xuyên tương tác'),
            ContactGroup(name='Nhân sự nội bộ', description='Danh sách nhân viên công ty')
        ]
        db.session.add_all(default_groups)
        db.session.commit()
        group_objs = ContactGroup.query.order_by(ContactGroup.id.asc()).all()

    groups_data = []
    for g in group_objs:
        count = Contact.query.filter_by(group_name=g.name).count()
        groups_data.append({
            'id': g.id,
            'name': g.name,
            'count': count
        })

    group_list = [g['name'] for g in groups_data]

    total_count = len(campaigns)
    running_count = sum(1 for c in campaigns if c.status == 'Đang gửi')

    return render_template(
        'campaigns.html',
        campaigns=campaigns,
        templates=templates,
        groups=groups_data,
        group_list=group_list,
        total_count=total_count,
        running_count=running_count
    )

@campaigns_bp.route('/create', methods=['POST'])
@login_required
def create_campaign():
    data = request.get_json() or request.form
    name = data.get('name', '').strip()
    subject = data.get('subject', '').strip() or name
    group_name = data.get('group_name', 'Toàn bộ khách hàng')
    delay_seconds = int(data.get('delay_seconds', 5))
    initial_status = data.get('status', 'Đang gửi')

    if not name:
        return jsonify({'success': False, 'message': 'Tên chiến dịch không được để trống'}), 400

    # Đếm số người nhận thực tế trong DB
    query = Contact.query.filter_by(status='active')
    if group_name and group_name != 'Toàn bộ khách hàng':
        query = query.filter_by(group_name=group_name)
    recipients_count = query.count()
    if recipients_count == 0:
        recipients_count = Contact.query.count() or 1

    code = f"CAMP-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
    new_camp = Campaign(
        code=code,
        name=name,
        subject=subject,
        group_name=group_name,
        total_recipients=recipients_count,
        sent_count=0,
        status=initial_status,
        delay_seconds=delay_seconds
    )
    db.session.add(new_camp)
    db.session.commit()

    # Nếu trạng thái là "Đang gửi", khởi chạy worker thread thực tế
    if initial_status == 'Đang gửi':
        app = current_app._get_current_object()
        start_campaign_thread(app, new_camp.id)

    return jsonify({
        'success': True,
        'message': f'Đã tạo chiến dịch "{name}" thành công!',
        'campaign': {
            'id': new_camp.id,
            'code': new_camp.code,
            'name': new_camp.name,
            'status': new_camp.status
        }
    })

@campaigns_bp.route('/<int:camp_id>/toggle-status', methods=['POST'])
@login_required
def toggle_status(camp_id):
    camp = Campaign.query.get_or_404(camp_id)
    app = current_app._get_current_object()

    if camp.status == 'Đang gửi':
        stop_campaign_thread(camp.id)
        camp.status = 'Tạm dừng'
        msg = f'Đã tạm dừng chiến dịch "{camp.name}".'
    else:
        camp.status = 'Đang gửi'
        start_campaign_thread(app, camp.id)
        msg = f'Đã tiếp tục gửi chiến dịch "{camp.name}".'

    db.session.commit()
    return jsonify({'success': True, 'status': camp.status, 'message': msg})

@campaigns_bp.route('/<int:camp_id>/clone', methods=['POST'])
@login_required
def clone_campaign(camp_id):
    original = Campaign.query.get_or_404(camp_id)
    new_code = f"CAMP-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
    cloned = Campaign(
        code=new_code,
        name=f"{original.name} (Bản sao)",
        subject=original.subject,
        group_name=original.group_name,
        total_recipients=original.total_recipients,
        sent_count=0,
        status='Bản nháp',
        delay_seconds=original.delay_seconds
    )
    db.session.add(cloned)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Đã sao chép chiến dịch thành công!', 'new_id': cloned.id})

@campaigns_bp.route('/<int:camp_id>/delete', methods=['POST', 'DELETE'])
@login_required
def delete_campaign(camp_id):
    camp = Campaign.query.get_or_404(camp_id)
    stop_campaign_thread(camp.id)
    db.session.delete(camp)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Đã xóa chiến dịch thành công!'})
