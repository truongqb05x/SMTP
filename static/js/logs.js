/**
 * Logs JS - Xử lý logic thực tế
 */

// 1. Xóa toàn bộ nhật ký
async function clearAllLogs() {
  if (!confirm('Bạn có chắc chắn muốn xóa sạch toàn bộ lịch sử và nhật ký gửi thư? Hành động này không thể hoàn tác!')) {
    return;
  }

  try {
    const res = await fetch('/logs/clear', { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 600);
    } else {
      showToast('Lỗi khi xóa nhật ký', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối máy chủ: ' + err.message, 'danger');
  }
}

// 2. Bộ lọc tìm kiếm và lọc trạng thái
document.addEventListener('DOMContentLoaded', function() {
  const searchInput = document.getElementById('logSearchInput');
  const statusFilter = document.getElementById('logStatusFilter');
  const rows = document.querySelectorAll('#logsTable tbody tr.log-row');

  function filterLogs() {
    const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
    const statusVal = statusFilter ? statusFilter.value.toLowerCase() : '';

    rows.forEach(row => {
      const text = row.innerText.toLowerCase();
      const rowStatus = (row.getAttribute('data-status') || '').toLowerCase();

      const matchQuery = !query || text.includes(query);
      const matchStatus = !statusVal || rowStatus === statusVal;

      row.style.display = matchQuery && matchStatus ? '' : 'none';
    });
  }

  if (searchInput) searchInput.addEventListener('input', filterLogs);
  if (statusFilter) statusFilter.addEventListener('change', filterLogs);
});
