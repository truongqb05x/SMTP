/**
 * Gmail Marketing - Layout JS dùng chung
 */

// Hàm tạo thông báo Toast Bootstrap
function showToast(message, type = 'success') {
  let toastContainer = document.getElementById('toastContainer');
  if (!toastContainer) {
    toastContainer = document.createElement('div');
    toastContainer.id = 'toastContainer';
    toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
    toastContainer.style.zIndex = '9999';
    document.body.appendChild(toastContainer);
  }

  const bgClass = type === 'success' ? 'bg-success text-white' :
                  type === 'danger' ? 'bg-danger text-white' :
                  type === 'warning' ? 'bg-warning text-dark' : 'bg-primary text-white';

  const icon = type === 'success' ? 'bi-check-circle-fill' :
               type === 'danger' ? 'bi-exclamation-triangle-fill' :
               type === 'warning' ? 'bi-exclamation-circle-fill' : 'bi-info-circle-fill';

  const toastId = 'toast_' + Date.now();
  const toastHtml = `
    <div id="${toastId}" class="toast align-items-center ${bgClass} border-0 shadow" role="alert" aria-live="assertive" aria-atomic="true">
      <div class="d-flex">
        <div class="toast-body d-flex align-items-center gap-2">
          <i class="bi ${icon} fs-5"></i>
          <div>${message}</div>
        </div>
        <button type="button" class="btn-close ${type === 'warning' ? '' : 'btn-close-white'} me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
      </div>
    </div>
  `;

  toastContainer.insertAdjacentHTML('beforeend', toastHtml);
  const toastEl = document.getElementById(toastId);
  if (window.bootstrap && bootstrap.Toast) {
    const toast = new bootstrap.Toast(toastEl, { delay: 4000 });
    toast.show();
    toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
  }
}

// Xử lý đăng xuất
function logout() {
  fetch('/auth/logout', { method: 'POST' })
    .then(() => {
      sessionStorage.removeItem('isLoggedIn');
      sessionStorage.removeItem('currentUser');
      window.location.href = '/login';
    })
    .catch(() => {
      sessionStorage.removeItem('isLoggedIn');
      window.location.href = '/login';
    });
}

document.addEventListener('DOMContentLoaded', function() {
  // Gắn sự kiện cho các nút Đăng xuất
  document.querySelectorAll('a[href*="logout"], .btn-logout, .dropdown-item.text-danger').forEach(el => {
    if (el.textContent.includes('Đăng xuất')) {
      el.addEventListener('click', function(e) {
        e.preventDefault();
        logout();
      });
    }
  });
});
