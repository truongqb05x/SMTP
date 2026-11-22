/**
 * Email Templates JS - Xử lý logic thực tế
 */

function insertTag(tag) {
  const textarea = document.getElementById('tplContent');
  if (!textarea) return;
  const start = textarea.selectionStart;
  const end = textarea.selectionEnd;
  const text = textarea.value;
  textarea.value = text.substring(0, start) + tag + text.substring(end);
  textarea.focus();
  textarea.selectionStart = textarea.selectionEnd = start + tag.length;
}

// 1. Tạo mẫu email thực tế
async function submitCreateTemplate() {
  const nameInput = document.getElementById('tplName');
  const formatSelect = document.getElementById('tplFormat');
  const subjectInput = document.getElementById('tplSubject');
  const contentInput = document.getElementById('tplContent');

  const name = nameInput ? nameInput.value.trim() : '';
  const format_type = formatSelect ? formatSelect.value : 'html';
  const subject = subjectInput ? subjectInput.value.trim() : '';
  const content = contentInput ? contentInput.value.trim() : '';

  if (!name) {
    alert('Vui lòng nhập tên mẫu thư!');
    if (nameInput) nameInput.focus();
    return;
  }
  if (!content) {
    alert('Vui lòng nhập nội dung mẫu thư!');
    if (contentInput) contentInput.focus();
    return;
  }

  try {
    const res = await fetch('/email-templates/create', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, format_type, subject, content })
    });
    const data = await res.json();

    if (data.success) {
      const modalEl = document.getElementById('newTemplateModal');
      const modal = bootstrap.Modal.getInstance(modalEl);
      if (modal) modal.hide();

      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 600);
    } else {
      alert('Lỗi: ' + data.message);
    }
  } catch (err) {
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// 2. Xem trước mẫu email với dữ liệu thử nghiệm thực tế
async function previewTemplate(tplId) {
  try {
    const res = await fetch(`/email-templates/${tplId}/preview`);
    const data = await res.json();

    if (data.success) {
      document.getElementById('previewTplName').textContent = data.name;
      document.getElementById('previewTplSubject').textContent = data.subject || '—';
      const bodyEl = document.getElementById('previewTplBody');
      if (data.format_type === 'html') {
        bodyEl.innerHTML = data.content;
      } else {
        bodyEl.innerHTML = `<pre style="white-space: pre-wrap; font-family: inherit;">${data.content}</pre>`;
      }

      const modalEl = document.getElementById('previewModal');
      const modal = new bootstrap.Modal(modalEl);
      modal.show();
    } else {
      showToast('Không thể tải bản xem trước', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}

// 3. Xóa mẫu email
async function deleteTemplate(tplId, tplName) {
  if (!confirm(`Bạn có chắc chắn muốn xóa mẫu email "${tplName}" khỏi hệ thống?`)) {
    return;
  }

  try {
    const res = await fetch(`/email-templates/${tplId}/delete`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message, 'danger');
      const card = document.getElementById(`tpl-card-${tplId}`);
      if (card) card.remove();
      setTimeout(() => location.reload(), 500);
    } else {
      showToast(data.message || 'Lỗi khi xóa mẫu email', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}
