import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from . import db

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='admin')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Campaign(db.Model):
    __tablename__ = 'campaigns'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    group_name = db.Column(db.String(100), default='Toàn bộ khách hàng')
    total_recipients = db.Column(db.Integer, default=0)
    sent_count = db.Column(db.Integer, default=0)
    open_count = db.Column(db.Integer, default=0)
    click_count = db.Column(db.Integer, default=0)
    status = db.Column(db.String(50), default='Đang gửi') # Đang gửi, Tạm dừng, Hoàn thành, Bản nháp
    delay_seconds = db.Column(db.Integer, default=5)
    scheduled_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Contact(db.Model):
    __tablename__ = 'contacts'
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(120), nullable=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    group_name = db.Column(db.String(100), default='Toàn bộ khách hàng')
    phone = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(30), default='active') # active, unsubscribed, bounced
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class ContactGroup(db.Model):
    __tablename__ = 'contact_groups'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class EmailTemplate(db.Model):
    __tablename__ = 'email_templates'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    format_type = db.Column(db.String(20), default='html') # html, text
    subject = db.Column(db.String(200), nullable=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class SendLog(db.Model):
    __tablename__ = 'send_logs'
    id = db.Column(db.Integer, primary_key=True)
    campaign_name = db.Column(db.String(150), nullable=False)
    recipient_email = db.Column(db.String(150), nullable=False)
    smtp_code = db.Column(db.String(50), default='250 2.0.0 OK')
    status = db.Column(db.String(30), default='success') # success, pending, failed
    notes = db.Column(db.String(200), default='—')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class SmtpSetting(db.Model):
    __tablename__ = 'smtp_settings'
    id = db.Column(db.Integer, primary_key=True)
    host = db.Column(db.String(120), default='smtp.gmail.com')
    port = db.Column(db.Integer, default=587)
    encryption = db.Column(db.String(20), default='STARTTLS')
    username = db.Column(db.String(120), nullable=False)
    password = db.Column(db.String(120), nullable=False)
    from_name = db.Column(db.String(120), default='Bộ phận Chăm sóc Khách hàng')
    reply_to = db.Column(db.String(120), nullable=True)
    timeout = db.Column(db.Integer, default=30)
    debug_mode = db.Column(db.String(30), default='error_only')

class QuotaSetting(db.Model):
    __tablename__ = 'quota_settings'
    id = db.Column(db.Integer, primary_key=True)
    daily_limit = db.Column(db.Integer, default=2000)
    hourly_limit = db.Column(db.Integer, default=200)
    delay_min = db.Column(db.Integer, default=3)
    delay_max = db.Column(db.Integer, default=8)
    threads = db.Column(db.Integer, default=1)
    time_limit = db.Column(db.String(20), default='work') # all, work
    auto_pause = db.Column(db.Boolean, default=True)

class Blacklist(db.Model):
    __tablename__ = 'blacklists'
    id = db.Column(db.Integer, primary_key=True)
    email_or_domain = db.Column(db.String(150), unique=True, nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    source = db.Column(db.String(100), default='Thủ công')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
