/**
 * Campaigns JS - Xử lý logic thực tế
 */

// 1. Tạm dừng / Tiếp tục gửi chiến dịch
async function toggleCampaign(campId) {
  try {
    const res = await fetch(`/campaigns/${campId}/toggle-status`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 600);
    } else {
      showToast(data.message || 'Lỗi khi cập nhật trạng thái', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}

// 2. Nhân bản chiến dịch (Clone)
async function cloneCampaign(campId) {
  try {
    const res = await fetch(`/campaigns/${campId}/clone`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 600);
    } else {
      showToast(data.message || 'Lỗi khi nhân bản chiến dịch', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}

// 3. Xóa chiến dịch
async function deleteCampaign(campId, campName) {
  if (!confirm(`Bạn có chắc chắn muốn xóa chiến dịch "${campName}" khỏi hệ thống?`)) {
    return;
  }
  try {
    const res = await fetch(`/campaigns/${campId}/delete`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message, 'danger');
      const row = document.getElementById(`camp-row-${campId}`);
      if (row) row.remove();
      setTimeout(() => location.reload(), 600);
    } else {
      showToast(data.message || 'Lỗi khi xóa chiến dịch', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}

// 4. Tạo chiến dịch mới (Thực tế)
async function submitCampaign(status) {
  const nameInput = document.getElementById('campName');
  const subjectInput = document.getElementById('campSubject');
  const groupSelect = document.getElementById('campGroup');
  const delayInput = document.getElementById('campDelay');

  const name = nameInput ? nameInput.value.trim() : '';
  const subject = subjectInput ? subjectInput.value.trim() : '';
  const group_name = groupSelect ? groupSelect.value : 'Toàn bộ khách hàng';
  const delay_seconds = delayInput ? parseInt(delayInput.value) || 5 : 5;

  if (!name) {
    alert('Vui lòng nhập tên chiến dịch!');
    if (nameInput) nameInput.focus();
    return;
  }
  if (!subject) {
    alert('Vui lòng nhập tiêu đề email!');
    if (subjectInput) subjectInput.focus();
    return;
  }

  try {
    const res = await fetch('/campaigns/create', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, subject, group_name, delay_seconds, status })
    });
    const data = await res.json();

    if (data.success) {
      const modalEl = document.getElementById('newCampaignModal');
      const modal = bootstrap.Modal.getInstance(modalEl);
      if (modal) modal.hide();

      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 700);
    } else {
      alert('Lỗi: ' + data.message);
    }
  } catch (err) {
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// 5. Bộ lọc tìm kiếm và trạng thái
document.addEventListener('DOMContentLoaded', function() {
  const searchInput = document.getElementById('campaignSearchInput');
  const statusFilter = document.getElementById('campaignStatusFilter');
  const groupFilter = document.getElementById('campaignGroupFilter');
  const table = document.getElementById('campaignsTable');

  function filterCampaigns() {
    if (!table) return;
    const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
    const statusVal = statusFilter ? statusFilter.value.toLowerCase() : '';
    const groupVal = groupFilter ? groupFilter.value.toLowerCase() : '';

    const rows = table.querySelectorAll('tbody tr[id^="camp-row-"]');
    rows.forEach(row => {
      const text = row.innerText.toLowerCase();
      const rowGroup = (row.getAttribute('data-group') || '').toLowerCase();
      
      const matchQuery = !query || text.includes(query);
      const matchGroup = !groupVal || rowGroup.includes(groupVal);
      
      let matchStatus = true;
      if (statusVal === 'running') matchStatus = text.includes('đang gửi');
      else if (statusVal === 'paused') matchStatus = text.includes('tạm dừng');
      else if (statusVal === 'completed') matchStatus = text.includes('hoàn thành');
      else if (statusVal === 'draft') matchStatus = text.includes('bản nháp');

      row.style.display = matchQuery && matchStatus && matchGroup ? '' : 'none';
    });
  }

  if (searchInput) searchInput.addEventListener('input', filterCampaigns);
  if (statusFilter) statusFilter.addEventListener('change', filterCampaigns);
  if (groupFilter) groupFilter.addEventListener('change', filterCampaigns);
});
