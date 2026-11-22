/**
 * Email Templates JS - Xử lý logic thực tế
 */

// Chèn nhanh các thẻ thay thế vào vị trí con trỏ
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

// 1. Mở modal tạo mẫu mới
function openCreateTemplateModal() {
  document.getElementById('tplId').value = '';
  document.getElementById('tplName').value = '';
  document.getElementById('tplFormat').value = 'html';
  document.getElementById('tplSubject').value = '';
  document.getElementById('tplContent').value = '';

  const titleEl = document.getElementById('templateModalTitle');
  if (titleEl) {
    titleEl.innerHTML = '<i class="bi bi-file-earmark-plus me-2 text-primary"></i>Soạn thảo mẫu email mới';
  }

  const modalEl = document.getElementById('templateModal');
  const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
  modal.show();
}

// 2. Mở modal chỉnh sửa mẫu hiện có
async function openEditTemplateModal(tplId) {
  try {
    const res = await fetch(`/email-templates/${tplId}`);
    const data = await res.json();

    if (data.success && data.template) {
      const tpl = data.template;
      document.getElementById('tplId').value = tpl.id;
      document.getElementById('tplName').value = tpl.name;
      document.getElementById('tplFormat').value = tpl.format_type;
      document.getElementById('tplSubject').value = tpl.subject || '';
      document.getElementById('tplContent').value = tpl.content || '';

      const titleEl = document.getElementById('templateModalTitle');
      if (titleEl) {
        titleEl.innerHTML = `<i class="bi bi-pencil-square me-2 text-primary"></i>Chỉnh sửa mẫu email: <span class="text-dark">${tpl.name}</span>`;
      }

      const modalEl = document.getElementById('templateModal');
      const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
      modal.show();
    } else {
      showToast('Không thể tải thông tin mẫu thư!', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối máy chủ: ' + err.message, 'danger');
  }
}

// 3. Lưu mẫu thư (Tạo mới hoặc Cập nhật)
async function saveTemplate() {
  const tplId = document.getElementById('tplId').value.trim();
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

  const url = tplId ? `/email-templates/${tplId}/update` : '/email-templates/create';
  const btnSave = document.getElementById('btnSaveTemplate');
  if (btnSave) {
    btnSave.disabled = true;
    btnSave.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Đang lưu...';
  }

  try {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, format_type, subject, content })
    });
    const data = await res.json();

    if (btnSave) {
      btnSave.disabled = false;
      btnSave.innerHTML = '<i class="bi bi-save me-1"></i>Lưu vào hệ thống';
    }

    if (data.success) {
      const modalEl = document.getElementById('templateModal');
      const modal = bootstrap.Modal.getInstance(modalEl);
      if (modal) modal.hide();

      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 600);
    } else {
      alert(data.message || 'Lỗi khi lưu mẫu email');
    }
  } catch (err) {
    if (btnSave) {
      btnSave.disabled = false;
      btnSave.innerHTML = '<i class="bi bi-save me-1"></i>Lưu vào hệ thống';
    }
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// 4. Xem trước trực tiếp nội dung đang soạn thảo trong modal
async function previewCurrentEditor() {
  const name = document.getElementById('tplName').value.trim() || 'Bản xem trước mẫu thư';
  const subject = document.getElementById('tplSubject').value.trim() || 'Tiêu đề thư';
  const content = document.getElementById('tplContent').value.trim();
  const format_type = document.getElementById('tplFormat').value;

  if (!content) {
    alert('Vui lòng nhập nội dung thư trước khi xem trước!');
    return;
  }

  try {
    const res = await fetch('/email-templates/preview-content', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, subject, content, format_type })
    });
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

      const previewModalEl = document.getElementById('previewModal');
      const previewModal = bootstrap.Modal.getInstance(previewModalEl) || new bootstrap.Modal(previewModalEl);
      previewModal.show();
    } else {
      showToast('Không thể tạo bản xem trước!', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}

// 5. Xem trước mẫu thư đã lưu trong danh sách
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
      const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
      modal.show();
    } else {
      showToast('Không thể tải bản xem trước', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}

// 6. Xóa mẫu email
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
