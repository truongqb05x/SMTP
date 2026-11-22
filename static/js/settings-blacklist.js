/**
 * Settings Blacklist JS - Xử lý logic thực tế
 */

// 1. Thêm vào danh sách chặn
async function submitAddBlacklist() {
  const targetInput = document.getElementById('blacklistTarget');
  const reasonSelect = document.getElementById('blacklistReason');

  const email_or_domain = targetInput ? targetInput.value.trim() : '';
  const reason = reasonSelect ? reasonSelect.value : 'Thủ công';

  if (!email_or_domain) {
    alert('Vui lòng nhập địa chỉ email hoặc tên miền cần chặn!');
    if (targetInput) targetInput.focus();
    return;
  }

  try {
    const res = await fetch('/settings/blacklist/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email_or_domain, reason })
    });
    const data = await res.json();

    if (data.success) {
      const modalEl = document.getElementById('addBlacklistModal');
      const modal = bootstrap.Modal.getInstance(modalEl);
      if (modal) modal.hide();

      showToast(data.message, 'danger');
      setTimeout(() => location.reload(), 600);
    } else {
      alert('Lỗi: ' + data.message);
    }
  } catch (err) {
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// 2. Mở khóa / gỡ khỏi danh sách chặn
async function deleteBlacklistItem(id, target) {
  if (!confirm(`Bạn có chắc chắn muốn mở khóa và gỡ địa chỉ "${target}" khỏi danh sách chặn?`)) {
    return;
  }

  try {
    const res = await fetch(`/settings/blacklist/${id}/delete`, { method: 'POST' });
    const data = await res.json();

    if (data.success) {
      showToast(data.message, 'success');
      const row = document.getElementById(`blacklist-row-${id}`);
      if (row) row.remove();
      setTimeout(() => location.reload(), 500);
    } else {
      showToast(data.message || 'Lỗi khi gỡ chặn', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối máy chủ: ' + err.message, 'danger');
  }
}

// 3. Bộ lọc tìm kiếm
document.addEventListener('DOMContentLoaded', function() {
  const searchInput = document.getElementById('blacklistSearchInput');
  const rows = document.querySelectorAll('#blacklistTable tbody tr[id^="blacklist-row-"]');

  if (searchInput) {
    searchInput.addEventListener('input', function() {
      const query = this.value.toLowerCase().trim();
      rows.forEach(row => {
        const text = row.innerText.toLowerCase();
        row.style.display = !query || text.includes(query) ? '' : 'none';
      });
    });
  }
});
