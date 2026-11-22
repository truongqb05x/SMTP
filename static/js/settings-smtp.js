/**
 * Settings SMTP JS - Xử lý logic thực tế
 */

function togglePasswordVisibility() {
  const pwdInput = document.getElementById('smtpPassword');
  const eyeIcon = document.getElementById('eyeIcon');
  if (pwdInput.type === 'password') {
    pwdInput.type = 'text';
    if (eyeIcon) eyeIcon.className = 'bi bi-eye-slash';
  } else {
    pwdInput.type = 'password';
    if (eyeIcon) eyeIcon.className = 'bi bi-eye';
  }
}

// 1. Kiểm tra kết nối SMTP thực tế tới máy chủ
async function runDirectSmtpTest() {
  const host = document.getElementById('smtpHost').value.trim();
  const port = document.getElementById('smtpPort').value.trim();
  const encryption = document.getElementById('smtpEncryption').value;
  const username = document.getElementById('smtpUsername').value.trim();
  const password = document.getElementById('smtpPassword').value.trim();
  const timeout = document.getElementById('smtpTimeout').value.trim();

  const termModal = document.getElementById('testSmtpModal');
  const modal = bootstrap.Modal.getInstance(termModal) || new bootstrap.Modal(termModal);
  modal.show();

  const termContent = document.getElementById('smtpTermContent');
  const btnStart = document.getElementById('btnStartSmtpTest');
  
  if (btnStart) {
    btnStart.disabled = true;
    btnStart.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Đang kiểm tra...';
  }

  termContent.innerHTML = `<span class="text-info">&gt; Đang gửi yêu cầu kiểm tra socket tới ${host}:${port}...</span><br>`;

  try {
    const res = await fetch('/settings/smtp/test', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ host, port, encryption, username, password, timeout })
    });
    const data = await res.json();

    if (btnStart) {
      btnStart.disabled = false;
      btnStart.innerHTML = '<i class="bi bi-play-fill me-1"></i>Kiểm tra lại';
    }

    let outputHtml = '';
    if (data.transcript && data.transcript.length > 0) {
      data.transcript.forEach(line => {
        let color = '#ccc';
        if (line.includes('-->')) color = '#0dcaf0';
        else if (line.includes('<-- 250') || line.includes('<-- 220') || line.includes('<-- 235')) color = '#198754';
        else if (line.includes('LỖI') || line.includes('FAIL') || line.includes('Error')) color = '#dc3545';
        else if (line.includes('===>')) color = '#ffc107';

        outputHtml += `<div style="color: ${color};">${line}</div>`;
      });
    }

    if (data.success) {
      outputHtml += `<div class="mt-2 text-success fw-bold"><i class="bi bi-check-circle me-1"></i>${data.message}</div>`;
      showToast(data.message, 'success');
    } else {
      outputHtml += `<div class="mt-2 text-danger fw-bold"><i class="bi bi-exclamation-triangle me-1"></i>${data.message}</div>`;
      showToast(data.message, 'danger');
    }

    termContent.innerHTML = outputHtml;
  } catch (err) {
    if (btnStart) {
      btnStart.disabled = false;
      btnStart.innerHTML = '<i class="bi bi-play-fill me-1"></i>Kiểm tra lại';
    }
    termContent.innerHTML += `<div class="text-danger">&gt; Lỗi giao tiếp máy chủ: ${err.message}</div>`;
    showToast('Lỗi mạng: ' + err.message, 'danger');
  }
}

// 2. Lưu cấu hình SMTP vào cơ sở dữ liệu
document.addEventListener('DOMContentLoaded', function() {
  const form = document.getElementById('smtpConfigForm');
  if (form) {
    form.addEventListener('submit', async function(e) {
      e.preventDefault();

      const host = document.getElementById('smtpHost').value.trim();
      const port = document.getElementById('smtpPort').value.trim();
      const encryption = document.getElementById('smtpEncryption').value;
      const username = document.getElementById('smtpUsername').value.trim();
      const password = document.getElementById('smtpPassword').value.trim();
      const from_name = document.getElementById('smtpFromName').value.trim();
      const reply_to = document.getElementById('smtpReplyTo').value.trim();
      const timeout = document.getElementById('smtpTimeout').value.trim();

      try {
        const res = await fetch('/settings/smtp/save', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ host, port, encryption, username, password, from_name, reply_to, timeout })
        });
        const data = await res.json();

        if (data.success) {
          showToast(data.message, 'success');
        } else {
          showToast('Lỗi: ' + data.message, 'danger');
        }
      } catch (err) {
        showToast('Lỗi kết nối: ' + err.message, 'danger');
      }
    });
  }
});
