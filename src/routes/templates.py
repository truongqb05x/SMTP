from flask import Blueprint, render_template, request, jsonify
from .auth import login_required
from ..database import db
from ..database.models import EmailTemplate, Contact
from ..services.mail_service import render_email_template

templates_bp = Blueprint('templates', __name__)

@templates_bp.route('', methods=['GET'])
@templates_bp.route('/', methods=['GET'])
@login_required
def list_templates():
    templates = EmailTemplate.query.order_by(EmailTemplate.id.desc()).all()
    return render_template('email-templates.html', templates=templates)

@templates_bp.route('/<int:tpl_id>', methods=['GET'])
@login_required
def get_template(tpl_id):
    tpl = EmailTemplate.query.get_or_404(tpl_id)
    return jsonify({
        'success': True,
        'template': {
            'id': tpl.id,
            'name': tpl.name,
            'format_type': tpl.format_type,
            'subject': tpl.subject or '',
            'content': tpl.content or ''
        }
    })

@templates_bp.route('/create', methods=['POST'])
@login_required
def create_template():
    data = request.get_json() or request.form
    name = data.get('name', '').strip()
    format_type = data.get('format_type', 'html')
    subject = data.get('subject', '').strip() or name
    content = data.get('content', '').strip()

    if not name:
        return jsonify({'success': False, 'message': 'Tên mẫu thư không được để trống'}), 400
    if not content:
        return jsonify({'success': False, 'message': 'Nội dung mẫu thư không được để trống'}), 400

    tpl = EmailTemplate(
        name=name,
        format_type=format_type,
        subject=subject,
        content=content
    )
    db.session.add(tpl)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Đã lưu mẫu thư "{name}" thành công!',
        'template': {
            'id': tpl.id,
            'name': tpl.name,
            'subject': tpl.subject,
            'format_type': tpl.format_type
        }
    })

@templates_bp.route('/<int:tpl_id>/update', methods=['POST', 'PUT'])
@login_required
def update_template(tpl_id):
    tpl = EmailTemplate.query.get_or_404(tpl_id)
    data = request.get_json() or request.form

    name = data.get('name', '').strip()
    content = data.get('content', '').strip()

    if not name:
        return jsonify({'success': False, 'message': 'Tên mẫu thư không được để trống'}), 400
    if not content:
        return jsonify({'success': False, 'message': 'Nội dung mẫu thư không được để trống'}), 400

    tpl.name = name
    tpl.subject = data.get('subject', tpl.subject).strip() or name
    tpl.format_type = data.get('format_type', tpl.format_type)
    tpl.content = content

    db.session.commit()
    return jsonify({'success': True, 'message': f'Đã cập nhật mẫu thư "{tpl.name}" thành công!'})

@templates_bp.route('/<int:tpl_id>/preview', methods=['GET'])
@login_required
def preview_template(tpl_id):
    tpl = EmailTemplate.query.get_or_404(tpl_id)
    demo_contact = Contact.query.first() or Contact(fullname='Nguyễn Văn Demo', email='demo@gmail.com', phone='0912345678')
    rendered_subject = render_email_template(tpl.subject, demo_contact)
    rendered_content = render_email_template(tpl.content, demo_contact)

    return jsonify({
        'success': True,
        'name': tpl.name,
        'subject': rendered_subject,
        'content': rendered_content,
        'format_type': tpl.format_type
    })

@templates_bp.route('/preview-content', methods=['POST'])
@login_required
def preview_content():
    """Xem trước nội dung đang soạn thảo trong editor với dữ liệu mẫu"""
    data = request.get_json() or request.form
    name = data.get('name', 'Xem trước mẫu thư').strip() or 'Xem trước mẫu thư'
    subject = data.get('subject', '').strip() or 'Tiêu đề thư'
    content = data.get('content', '').strip() or '<p>Nội dung trống</p>'
    format_type = data.get('format_type', 'html')

    demo_contact = Contact.query.first() or Contact(fullname='Nguyễn Văn Demo', email='demo@gmail.com', phone='0912345678')
    rendered_subject = render_email_template(subject, demo_contact)
    rendered_content = render_email_template(content, demo_contact)

    return jsonify({
        'success': True,
        'name': name,
        'subject': rendered_subject,
        'content': rendered_content,
        'format_type': format_type
    })

@templates_bp.route('/<int:tpl_id>/delete', methods=['POST', 'DELETE'])
@login_required
def delete_template(tpl_id):
    tpl = EmailTemplate.query.get_or_404(tpl_id)
    db.session.delete(tpl)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Đã xóa mẫu email thành công!'})
