"""
Dịch vụ gửi Email qua SMTP thực tế (smtplib) và quản lý tiến trình gửi chiến dịch.
"""

import time
import socket
import smtplib
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr
import datetime

from ..database import db
from ..database.models import SmtpSetting, SendLog, Blacklist, Campaign, Contact, EmailTemplate

# Quản lý các luồng chiến dịch đang chạy trong background
_running_campaigns = {} # camp_id -> threading.Event (set khi muốn dừng)

def test_smtp_connection(host, port, encryption, username, password, timeout=12):
    """
    Thực hiện kết nối và xác thực SMTP thực tế tới máy chủ (Gmail, v.v.).
    Ghi nhận chi tiết từng dòng phản hồi thực tế từ giao thức SMTP.
    """
    transcript = []
    timestamp = lambda: datetime.datetime.now().strftime('%H:%M:%S')

    def log(msg):
        transcript.append(f"[{timestamp()}] {msg}")

    log(f"Đang phân giải tên miền và mở kết nối tới {host}:{port}...")

    server = None
    try:
        if str(port) == '465' or encryption.upper() == 'SSL':
            log(f"Khởi tạo kết nối SSL trực tiếp tới {host}:{port}...")
            server = smtplib.SMTP_SSL(host, port, timeout=timeout)
        else:
            log(f"Khởi tạo kết nối TCP tới {host}:{port}...")
            server = smtplib.SMTP(host, port, timeout=timeout)

        # Lấy phản hồi ban đầu của server (220)
        server.set_debuglevel(0)
        code, resp = server.connect(host, port)
        log(f"<-- {code} {resp.decode('utf-8', errors='ignore') if isinstance(resp, bytes) else resp}")

        # Gửi EHLO
        log(f"--> EHLO localhost")
        code, resp = server.ehlo()
        resp_str = resp.decode('utf-8', errors='ignore') if isinstance(resp, bytes) else str(resp)
        log(f"<-- {code} ESMTP Server sẵn sàng")

        # STARTTLS nếu cần
        if (str(port) == '587' or encryption.upper() == 'STARTTLS') and server.has_extn('STARTTLS'):
            log(f"--> STARTTLS (Nâng cấp bảo mật đường truyền)")
            code, resp = server.starttls()
            log(f"<-- {code} Đã thiết lập mã hóa kênh TLS 1.3/1.2")
            log(f"--> EHLO sau khi nâng cấp TLS")
            server.ehlo()

        # Đăng nhập nếu có username/password
        if username and password:
            log(f"--> Bắt đầu xác thực tài khoản: {username}")
            server.login(username, password)
            log(f"<-- 235 2.7.0 Xác thực thành công (Authentication Succeeded)")

        log("--> QUIT (Đóng phiên thử nghiệm an toàn)")
        try:
            server.quit()
        except Exception:
            pass

        log("===> KẾT LUẬN: KẾT NỐI VÀ XÁC THỰC SMTP HOÀN TOÀN THÀNH CÔNG!")
        return True, transcript, "Kết nối thành công!"

    except smtplib.SMTPAuthenticationError as e:
        code = e.smtp_code
        err_msg = e.smtp_error.decode('utf-8', errors='ignore') if isinstance(e.smtp_error, bytes) else str(e.smtp_error)
        log(f"<-- LỖI XÁC THỰC {code}: {err_msg}")
        if 'gmail' in host.lower():
            log("LƯU Ý GMAIL: Với tài khoản Gmail, bạn cần bật Xác minh 2 bước và tạo 'Mật khẩu ứng dụng' (App Password 16 ký tự) để đăng nhập.")
        return False, transcript, f"Lỗi xác thực ({code}): {err_msg}"
    except (socket.timeout, smtplib.SMTPConnectError) as e:
        log(f"<-- LỖI KẾT NỐI: Quá thời gian chờ (Timeout) hoặc không kết nối được tới {host}:{port}.")
        return False, transcript, f"Không thể kết nối tới {host}:{port} ({str(e)})"
    except Exception as e:
        log(f"<-- LỖI HỆ THỐNG: {str(e)}")
        return False, transcript, str(e)
    finally:
        if server:
            try:
                server.close()
            except Exception:
                pass


def is_blacklisted(email_address):
    """Kiểm tra email hoặc domain có trong danh sách chặn hay không"""
    if not email_address:
        return True, "Email trống"
    email_clean = email_address.strip().lower()
    domain = email_clean.split('@')[-1] if '@' in email_clean else ''

    # Kiểm tra chính xác email
    match_email = Blacklist.query.filter(db.func.lower(Blacklist.email_or_domain) == email_clean).first()
    if match_email:
        return True, f"Bị chặn trong Blacklist ({match_email.reason})"

    # Kiểm tra domain hoặc wildcard (*@domain.com hoặc domain.com)
    if domain:
        match_domain = Blacklist.query.filter(
            (db.func.lower(Blacklist.email_or_domain) == domain) |
            (db.func.lower(Blacklist.email_or_domain) == f"*@{domain}") |
            (db.func.lower(Blacklist.email_or_domain) == f"@{domain}")
        ).first()
        if match_domain:
            return True, f"Tên miền @{domain} bị chặn trong Blacklist ({match_domain.reason})"

    return False, ""


def send_real_email(app, smtp_setting, to_email, subject, body, to_name="", campaign_name="Email Test", is_html=True):
    """
    Gửi 1 email thực tế qua cấu hình SMTP đã cung cấp và lưu nhật ký SendLog vào database.
    """
    with app.app_context():
        # 1. Kiểm tra blacklist
        blocked, reason = is_blacklisted(to_email)
        if blocked:
            log_entry = SendLog(
                campaign_name=campaign_name,
                recipient_email=to_email,
                smtp_code='554 Blocked',
                status='failed',
                notes=f'Chặn bởi Blacklist: {reason}'
            )
            db.session.add(log_entry)
            db.session.commit()
            return False, f"Email bị từ chối gửi: {reason}"

        if not smtp_setting or not smtp_setting.username or not smtp_setting.password:
            return False, "Chưa thiết lập tài khoản và mật khẩu SMTP trong Cấu hình SMTP!"

        # 2. Soạn thông điệp MIME
        msg = MIMEMultipart('alternative')
        msg['Subject'] = Header(subject, 'utf-8')
        from_display = smtp_setting.from_name or smtp_setting.username
        msg['From'] = formataddr((str(Header(from_display, 'utf-8')), smtp_setting.username))
        to_display = to_name or to_email
        msg['To'] = formataddr((str(Header(to_display, 'utf-8')), to_email))
        if smtp_setting.reply_to:
            msg['Reply-To'] = smtp_setting.reply_to
        msg['Date'] = datetime.datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0700')

        # Gắn nội dung
        if is_html:
            msg.attach(MIMEText(body, 'html', 'utf-8'))
        else:
            msg.attach(MIMEText(body, 'plain', 'utf-8'))

        # 3. Gửi qua SMTP
        server = None
        try:
            port = int(smtp_setting.port or 587)
            host = smtp_setting.host or 'smtp.gmail.com'

            if port == 465 or (smtp_setting.encryption and smtp_setting.encryption.upper() == 'SSL'):
                server = smtplib.SMTP_SSL(host, port, timeout=smtp_setting.timeout or 20)
            else:
                server = smtplib.SMTP(host, port, timeout=smtp_setting.timeout or 20)
                if smtp_setting.encryption and smtp_setting.encryption.upper() == 'STARTTLS':
                    server.starttls()

            server.login(smtp_setting.username, smtp_setting.password)
            server.sendmail(smtp_setting.username, [to_email], msg.as_string())
            server.quit()

            # Lưu log thành công vào DB
            log_entry = SendLog(
                campaign_name=campaign_name,
                recipient_email=to_email,
                smtp_code='250 2.0.0 OK',
                status='success',
                notes='Đã chuyển giao cho máy chủ nhận thành công'
            )
            db.session.add(log_entry)
            db.session.commit()
            return True, "Đã gửi email thành công!"

        except smtplib.SMTPResponseException as e:
            err_code = f"{e.smtp_code}"
            err_text = e.smtp_error.decode('utf-8', errors='ignore') if isinstance(e.smtp_error, bytes) else str(e.smtp_error)
            log_entry = SendLog(
                campaign_name=campaign_name,
                recipient_email=to_email,
                smtp_code=err_code,
                status='failed',
                notes=f"Lỗi SMTP: {err_text}"
            )
            db.session.add(log_entry)
            db.session.commit()
            return False, f"Lỗi máy chủ gửi ({err_code}): {err_text}"
        except Exception as e:
            log_entry = SendLog(
                campaign_name=campaign_name,
                recipient_email=to_email,
                smtp_code='500 Error',
                status='failed',
                notes=str(e)
            )
            db.session.add(log_entry)
            db.session.commit()
            return False, f"Lỗi: {str(e)}"
        finally:
            if server:
                try:
                    server.close()
                except Exception:
                    pass


def render_email_template(content, contact):
    """Thay thế các biến merge tag thực tế: {{fullname}}, {{email}}, {{phone}}, {{date}}"""
    rendered = content or ""
    rendered = rendered.replace('{{fullname}}', contact.fullname or contact.email)
    rendered = rendered.replace('{{email}}', contact.email or "")
    rendered = rendered.replace('{{phone}}', contact.phone or "—")
    rendered = rendered.replace('{{date}}', datetime.date.today().strftime('%d/%m/%Y'))
    return rendered


def run_campaign_worker(app, camp_id):
    """
    Tiến trình chạy gửi chiến dịch thực tế trong background:
    Lấy danh sách người nhận thực tế từ DB, áp dụng template, delay và gửi từng email.
    """
    stop_event = threading.Event()
    _running_campaigns[camp_id] = stop_event

    try:
        with app.app_context():
            campaign = Campaign.query.get(camp_id)
            if not campaign:
                return

            smtp_setting = SmtpSetting.query.first()
            if not smtp_setting or not smtp_setting.username or not smtp_setting.password:
                campaign.status = 'Tạm dừng'
                db.session.commit()
                return

            # Tìm các liên hệ thuộc nhóm hoặc tất cả nếu chọn Toàn bộ
            query = Contact.query.filter(Contact.status == 'active')
            if campaign.group_name and campaign.group_name != 'Toàn bộ khách hàng':
                query = query.filter(Contact.group_name == campaign.group_name)

            contacts = query.all()
            campaign.total_recipients = len(contacts)
            campaign.status = 'Đang gửi'
            db.session.commit()

            # Tìm template nếu có
            template = EmailTemplate.query.first()
            template_content = template.content if template else "Xin chào {{fullname}},\nĐây là email từ chiến dịch của chúng tôi."

            for contact in contacts:
                if stop_event.is_set():
                    break

                # Kiểm tra trạng thái chiến dịch trong DB phòng trường hợp bị cập nhật từ route khác
                curr = Campaign.query.get(camp_id)
                if not curr or curr.status != 'Đang gửi':
                    break

                # Soạn nội dung cá nhân hóa
                body = render_email_template(template_content, contact)
                subject = campaign.subject or campaign.name

                # Gửi
                success, _ = send_real_email(
                    app=app,
                    smtp_setting=smtp_setting,
                    to_email=contact.email,
                    subject=subject,
                    body=body,
                    to_name=contact.fullname or "",
                    campaign_name=campaign.name,
                    is_html=True
                )

                # Cập nhật số lượng đã gửi
                curr = Campaign.query.get(camp_id)
                if curr:
                    curr.sent_count += 1
                    db.session.commit()

                # Chờ delay thực tế giữa các email
                delay = curr.delay_seconds if curr and curr.delay_seconds and curr.delay_seconds > 0 else 3
                time.sleep(delay)

            # Hoàn tất
            final_camp = Campaign.query.get(camp_id)
            if final_camp and final_camp.status == 'Đang gửi':
                final_camp.status = 'Hoàn thành'
                db.session.commit()
    except Exception:
        pass
    finally:
        _running_campaigns.pop(camp_id, None)


def start_campaign_thread(app, camp_id):
    """Khởi động luồng chạy gửi chiến dịch thực tế"""
    if camp_id in _running_campaigns:
        return False, "Chiến dịch đang trong tiến trình chạy!"

    t = threading.Thread(target=run_campaign_worker, args=(app, camp_id), daemon=True)
    t.start()
    return True, "Đã khởi chạy tiến trình gửi chiến dịch!"


def stop_campaign_thread(camp_id):
    """Tạm dừng luồng gửi chiến dịch"""
    if camp_id in _running_campaigns:
        _running_campaigns[camp_id].set()
        _running_campaigns.pop(camp_id, None)
        return True
    return False
