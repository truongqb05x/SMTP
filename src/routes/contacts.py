import re
from flask import Blueprint, render_template, request, jsonify
from .auth import login_required
from ..database import db
from ..database.models import Contact, ContactGroup, Campaign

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

    # Đảm bảo có nhóm danh bạ trong database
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

    # Thống kê số lượng người nhận theo từng nhóm
    groups_data = []
    for g in group_objs:
        cnt = Contact.query.filter_by(group_name=g.name).count()
        groups_data.append({
            'id': g.id,
            'name': g.name,
            'description': g.description or '',
            'count': cnt
        })

    group_list = [g['name'] for g in groups_data]

    return render_template(
        'contacts.html',
        contacts=contacts,
        total=total,
        active_count=active_count,
        unsub_count=unsub_count,
        bounced_count=bounced_count,
        groups=groups_data,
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
        
        email = None
        fullname = ""
        phone = ""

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

# ================= QUẢN LÝ NHÓM DANH BẠ =================

@contacts_bp.route('/groups/add', methods=['POST'])
@login_required
def add_group():
    data = request.get_json() or request.form
    name = data.get('name', '').strip()
    description = data.get('description', '').strip()

    if not name:
        return jsonify({'success': False, 'message': 'Tên nhóm không được để trống!'}), 400

    existing = ContactGroup.query.filter_by(name=name).first()
    if existing:
        return jsonify({'success': False, 'message': f'Nhóm "{name}" đã tồn tại!'}), 400

    new_group = ContactGroup(name=name, description=description)
    db.session.add(new_group)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Đã thêm nhóm "{name}" thành công!',
        'group': {
            'id': new_group.id,
            'name': new_group.name,
            'description': new_group.description or '',
            'count': 0
        }
    })

@contacts_bp.route('/groups/<int:group_id>/update', methods=['POST', 'PUT'])
@login_required
def update_group(group_id):
    group = ContactGroup.query.get_or_404(group_id)
    data = request.get_json() or request.form
    new_name = data.get('name', '').strip()
    new_desc = data.get('description', group.description)

    if not new_name:
        return jsonify({'success': False, 'message': 'Tên nhóm không được để trống!'}), 400

    if new_name != group.name:
        conflict = ContactGroup.query.filter(ContactGroup.name == new_name, ContactGroup.id != group_id).first()
        if conflict:
            return jsonify({'success': False, 'message': f'Tên nhóm "{new_name}" đã tồn tại!'}), 400

        old_name = group.name
        # Tự động cập nhật tên nhóm cho toàn bộ liên hệ thuộc nhóm này
        Contact.query.filter_by(group_name=old_name).update({'group_name': new_name})
        # Tự động cập nhật tên nhóm trong các chiến dịch liên quan
        Campaign.query.filter_by(group_name=old_name).update({'group_name': new_name})
        group.name = new_name

    group.description = new_desc
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Đã cập nhật thông tin nhóm thành công!',
        'group': {
            'id': group.id,
            'name': group.name,
            'description': group.description or ''
        }
    })

@contacts_bp.route('/groups/<int:group_id>/delete', methods=['POST', 'DELETE'])
@login_required
def delete_group(group_id):
    group = ContactGroup.query.get_or_404(group_id)
    if group.name == 'Toàn bộ khách hàng':
        return jsonify({'success': False, 'message': 'Không thể xóa nhóm mặc định của hệ thống!'}), 400

    group_name = group.name
    # Chuyển tất cả liên hệ trong nhóm này về nhóm mặc định "Toàn bộ khách hàng"
    Contact.query.filter_by(group_name=group_name).update({'group_name': 'Toàn bộ khách hàng'})
    db.session.delete(group)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Đã xóa nhóm "{group_name}" thành công! Các liên hệ đã được đưa về nhóm "Toàn bộ khách hàng".'
    })
