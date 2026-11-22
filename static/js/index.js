/**
 * Dashboard Overview JS - Xử lý logic thực tế
 */

// Bật / tạm dừng chiến dịch từ Dashboard
async function toggleCampaign(campId) {
  try {
    const res = await fetch(`/campaigns/${campId}/toggle-status`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message || 'Đã cập nhật trạng thái chiến dịch!', 'success');
      setTimeout(() => location.reload(), 800);
    } else {
      showToast(data.message || 'Lỗi khi cập nhật chiến dịch', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối máy chủ: ' + err.message, 'danger');
  }
}

document.addEventListener('DOMContentLoaded', function() {
  // Gửi email kiểm tra thực tế
  const btnSendTestMail = document.getElementById('btnSendTestMail');
  if (btnSendTestMail) {
    btnSendTestMail.addEventListener('click', async function() {
      const emailInput = document.getElementById('testEmailInput');
      const subjectInput = document.getElementById('testSubjectInput');
      const contentInput = document.getElementById('testContentInput');

      const to_email = emailInput ? emailInput.value.trim() : '';
      const subject = subjectInput ? subjectInput.value.trim() : '';
      const content = contentInput ? contentInput.value.trim() : '';

      if (!to_email) {
        alert('Vui lòng nhập địa chỉ email nhận thử nghiệm!');
        if (emailInput) emailInput.focus();
        return;
      }

      const statusBox = document.getElementById('testMailStatus');
      const statusText = document.getElementById('testMailStatusText');
      const spinner = document.getElementById('testMailSpinner');

      statusBox.className = 'alert alert-info small py-2 mb-0';
      statusBox.classList.remove('d-none');
      if (spinner) spinner.classList.remove('d-none');
      statusText.textContent = 'Đang kết nối SMTP và gửi email thực tế...';
      btnSendTestMail.disabled = true;
      btnSendTestMail.innerHTML = '<i class="bi bi-hourglass-split me-1"></i>Đang gửi...';

      try {
        const response = await fetch('/dashboard/send-test', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ to_email, subject, content })
        });
        const result = await response.json();

        btnSendTestMail.disabled = false;
        btnSendTestMail.innerHTML = '<i class="bi bi-send me-1"></i>Gửi ngay';
        statusBox.classList.add('d-none');

        if (result.success) {
          const modalEl = document.getElementById('testMailModal');
          const modal = bootstrap.Modal.getInstance(modalEl);
          if (modal) modal.hide();

          showToast(result.message, 'success');
          // Tự động tải lại trang sau 1.5s để cập nhật số liệu và nhật ký
          setTimeout(() => location.reload(), 1500);
        } else {
          statusBox.className = 'alert alert-danger small py-2 mb-0';
          statusBox.classList.remove('d-none');
          if (spinner) spinner.classList.add('d-none');
          statusText.innerHTML = `<i class="bi bi-exclamation-triangle me-1"></i>${result.message}`;
          showToast(result.message, 'danger');
        }
      } catch (err) {
        btnSendTestMail.disabled = false;
        btnSendTestMail.innerHTML = '<i class="bi bi-send me-1"></i>Gửi ngay';
        statusBox.className = 'alert alert-danger small py-2 mb-0';
        statusBox.classList.remove('d-none');
        if (spinner) spinner.classList.add('d-none');
        statusText.innerHTML = `<i class="bi bi-x-circle me-1"></i>Lỗi kết nối: ${err.message}`;
        showToast('Lỗi kết nối máy chủ: ' + err.message, 'danger');
      }
    });
  }
});
