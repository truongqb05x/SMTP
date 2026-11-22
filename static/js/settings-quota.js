/**
 * Settings Quota JS - Xử lý logic thực tế
 */

document.addEventListener('DOMContentLoaded', function() {
  const form = document.getElementById('quotaForm');
  if (form) {
    form.addEventListener('submit', async function(e) {
      e.preventDefault();

      const daily_limit = document.getElementById('dailyLimit').value.trim();
      const hourly_limit = document.getElementById('hourlyLimit').value.trim();
      const delay_min = document.getElementById('delayMin').value.trim();
      const delay_max = document.getElementById('delayMax').value.trim();
      const threads = document.getElementById('threads').value;
      const time_limit = document.querySelector('input[name="timeLimit"]:checked').value;
      const auto_pause = document.getElementById('autoPause').checked;

      try {
        const res = await fetch('/settings/quota/save', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ daily_limit, hourly_limit, delay_min, delay_max, threads, time_limit, auto_pause })
        });
        const data = await res.json();

        if (data.success) {
          showToast(data.message, 'success');
        } else {
          showToast('Lỗi: ' + data.message, 'danger');
        }
      } catch (err) {
        showToast('Lỗi kết nối máy chủ: ' + err.message, 'danger');
      }
    });
  }
});
