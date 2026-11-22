/**
 * Login page JS
 */
document.addEventListener('DOMContentLoaded', function() {
  const loginForm = document.getElementById('loginForm');
  const usernameInput = document.getElementById('usernameInput');
  const passwordInput = document.getElementById('passwordInput');
  const errorAlert = document.getElementById('errorAlert');
  const successAlert = document.getElementById('successAlert');
  const btnLogin = document.getElementById('btnLogin');
  const loginSpinner = document.getElementById('loginSpinner');
  const loginBtnText = document.getElementById('loginBtnText');
  const btnTogglePassword = document.getElementById('btnTogglePassword');

  // Ẩn / hiện mật khẩu
  if (btnTogglePassword) {
    btnTogglePassword.addEventListener('click', function() {
      const isPassword = passwordInput.type === 'password';
      passwordInput.type = isPassword ? 'text' : 'password';
      this.innerHTML = isPassword ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
    });
  }

  // Xử lý submit
  if (loginForm) {
    loginForm.addEventListener('submit', function(e) {
      e.preventDefault();

      const user = usernameInput.value.trim();
      const pass = passwordInput.value.trim();

      errorAlert.classList.add('d-none');
      successAlert.classList.add('d-none');

      btnLogin.disabled = true;
      loginSpinner.classList.remove('d-none');
      loginBtnText.textContent = 'Đang xác thực...';

      // Gọi API backend hoặc kiểm tra giả lập
      fetch('/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: user, password: pass })
      })
      .then(res => res.json())
      .then(data => {
        btnLogin.disabled = false;
        loginSpinner.classList.add('d-none');
        loginBtnText.innerHTML = '<i class="bi bi-box-arrow-in-right me-1"></i> Đăng nhập hệ thống';

        if (data.success) {
          sessionStorage.setItem('isLoggedIn', 'true');
          sessionStorage.setItem('currentUser', data.username || 'admin');
          successAlert.classList.remove('d-none');
          setTimeout(() => {
            window.location.href = data.redirect || '/';
          }, 500);
        } else {
          errorAlert.textContent = data.message || 'Tên đăng nhập hoặc mật khẩu không đúng!';
          errorAlert.classList.remove('d-none');
          passwordInput.focus();
        }
      })
      .catch(() => {
        // Fallback giả lập client nếu chạy standalone không qua backend server
        btnLogin.disabled = false;
        loginSpinner.classList.add('d-none');
        loginBtnText.innerHTML = '<i class="bi bi-box-arrow-in-right me-1"></i> Đăng nhập hệ thống';

        if (user === 'admin' && pass === '123') {
          sessionStorage.setItem('isLoggedIn', 'true');
          sessionStorage.setItem('currentUser', 'admin@domain.com');
          successAlert.classList.remove('d-none');
          setTimeout(() => { window.location.href = 'index.html'; }, 500);
        } else {
          errorAlert.classList.remove('d-none');
        }
      });
    });
  }
});
