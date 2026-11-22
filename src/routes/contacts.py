import re
from flask import Blueprint, render_template, request, jsonify
from .auth import login_required
from ..database import db
from ..database.models import Contact

contacts_bp = Blueprint('contacts', __name__)

@contacts_bp.route('', methods=['GET'])
@contacts_bp.route('/', methods=['GET'])
@login_required
def list_contacts():
    contacts = Contact.query.order_by(Contact.id.desc()).all()
    total = len(contacts)
    active_count = sum(1 for c in contacts if c.status == 'active')
    unsub_count = sum(1 for c in contacts if c.status == 'unsubscribed')
    bounced_count = sum(1 for c in contacts if c.status == 'bounced')

    # Danh sách các nhóm thực tế
    groups = db.session.query(Contact.group_name).distinct().all()
    group_list = [g[0] for g in groups if g[0]]

    return render_template(
        'contacts.html',
        contacts=contacts,
        total=total,
        active_count=active_count,
        unsub_count=unsub_count,
        bounced_count=bounced_count,
        group_list=group_list
    )

@contacts_bp.route('/add', methods=['POST'])
@login_required
def add_contact():
    data = request.get_json() or request.form
    email = data.get('email', '').strip()
    fullname = data.get('fullname', '').strip()
    phone = data.get('phone', '').strip()
    group_name = data.get('group_name', 'Toàn bộ khách hàng').strip()

    if not email:
        return jsonify({'success': False, 'message': 'Địa chỉ email không được để trống!'}), 400

    existing = Contact.query.filter_by(email=email).first()
    if existing:
        return jsonify({'success': False, 'message': f'Email {email} đã tồn tại trong hệ thống!'}), 400

    contact = Contact(
        fullname=fullname or email.split('@')[0],
        email=email,
        phone=phone,
        group_name=group_name or 'Toàn bộ khách hàng',
        status='active'
    )
    db.session.add(contact)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Đã thêm liên hệ "{email}" vào hệ thống!',
        'contact': {
            'id': contact.id,
            'fullname': contact.fullname,
            'email': contact.email,
            'phone': contact.phone,
            'group_name': contact.group_name,
            'status': contact.status
        }
    })

@contacts_bp.route('/import', methods=['POST'])
@login_required
def import_contacts():
    """Nhập danh sách liên hệ thực tế từ nội dung văn bản (mỗi dòng một email hoặc email,họ tên)"""
    data = request.get_json() or request.form
    raw_text = data.get('raw_contacts', '').strip()
    target_group = data.get('group_name', 'Toàn bộ khách hàng').strip() or 'Toàn bộ khách hàng'

    if not raw_text:
        return jsonify({'success': False, 'message': 'Vui lòng nhập danh sách email cần nhập!'}), 400

    lines = raw_text.splitlines()
    added_count = 0
    duplicate_count = 0

    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Hỗ trợ dạng: email hoặc email,họ tên hoặc họ tên <email>
        email = None
        fullname = ""
        phone = ""

        # Tìm email bằng regex
        emails_found = re.findall(r'[\w\.-]+@[\w\.-]+', line)
        if emails_found:
            email = emails_found[0].lower()
            parts = line.replace(email, '').replace('<', '').replace('>', '').replace(',', ' ').strip()
            fullname = parts if parts else email.split('@')[0]
        else:
            continue

        if Contact.query.filter_by(email=email).first():
            duplicate_count += 1
            continue

        contact = Contact(
            fullname=fullname,
            email=email,
            phone=phone,
            group_name=target_group,
            status='active'
        )
        db.session.add(contact)
        added_count += 1

    db.session.commit()
    return jsonify({
        'success': True,
        'message': f'Đã nhập thành công {added_count} liên hệ mới (bỏ qua {duplicate_count} email trùng lặp).',
        'added_count': added_count,
        'duplicate_count': duplicate_count
    })

@contacts_bp.route('/<int:contact_id>/delete', methods=['POST', 'DELETE'])
@login_required
def delete_contact(contact_id):
    contact = Contact.query.get_or_404(contact_id)
    db.session.delete(contact)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Đã xóa người nhận khỏi danh sách!'})

@contacts_bp.route('/batch-delete', methods=['POST'])
@login_required
def batch_delete():
    data = request.get_json() or {}
    ids = data.get('ids', [])
    if not ids:
        return jsonify({'success': False, 'message': 'Không có liên hệ nào được chọn!'}), 400

    Contact.query.filter(Contact.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Đã xóa thành công {len(ids)} liên hệ!'})
