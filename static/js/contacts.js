/**
 * Contacts JS - Xử lý logic thực tế
 */

// 1. Thêm người nhận mới vào DB
async function submitAddContact() {
  const fullnameInput = document.getElementById('contactFullname');
  const emailInput = document.getElementById('contactEmail');
  const groupSelect = document.getElementById('contactGroup');
  const phoneInput = document.getElementById('contactPhone');

  const fullname = fullnameInput ? fullnameInput.value.trim() : '';
  const email = emailInput ? emailInput.value.trim() : '';
  const group_name = groupSelect ? groupSelect.value : 'Toàn bộ khách hàng';
  const phone = phoneInput ? phoneInput.value.trim() : '';

  if (!email) {
    alert('Vui lòng nhập địa chỉ email!');
    if (emailInput) emailInput.focus();
    return;
  }

  try {
    const res = await fetch('/contacts/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fullname, email, group_name, phone })
    });
    const data = await res.json();

    if (data.success) {
      const modalEl = document.getElementById('addContactModal');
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

// 2. Nhập danh bạ (Import)
async function submitImportContacts() {
  const rawTextInput = document.getElementById('importRawText');
  const groupSelect = document.getElementById('importGroup');
  const btnStart = document.getElementById('btnStartImport');

  const raw_contacts = rawTextInput ? rawTextInput.value.trim() : '';
  const group_name = groupSelect ? groupSelect.value : 'Toàn bộ khách hàng';

  if (!raw_contacts) {
    alert('Vui lòng dán danh sách email cần nhập!');
    if (rawTextInput) rawTextInput.focus();
    return;
  }

  if (btnStart) {
    btnStart.disabled = true;
    btnStart.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Đang xử lý nạp...';
  }

  try {
    const res = await fetch('/contacts/import', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ raw_contacts, group_name })
    });
    const data = await res.json();

    if (btnStart) {
      btnStart.disabled = false;
      btnStart.innerHTML = '<i class="bi bi-upload me-1"></i>Bắt đầu nạp dữ liệu';
    }

    if (data.success) {
      const modalEl = document.getElementById('importModal');
      const modal = bootstrap.Modal.getInstance(modalEl);
      if (modal) modal.hide();

      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 1000);
    } else {
      alert('Lỗi: ' + data.message);
    }
  } catch (err) {
    if (btnStart) {
      btnStart.disabled = false;
      btnStart.innerHTML = '<i class="bi bi-upload me-1"></i>Bắt đầu nạp dữ liệu';
    }
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// 3. Xóa liên hệ
async function deleteContact(id, email) {
  if (!confirm(`Bạn có chắc chắn muốn xóa liên hệ "${email}"?`)) {
    return;
  }
  try {
    const res = await fetch(`/contacts/${id}/delete`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message, 'danger');
      const row = document.getElementById(`contact-row-${id}`);
      if (row) row.remove();
      setTimeout(() => location.reload(), 500);
    } else {
      showToast(data.message || 'Lỗi khi xóa', 'danger');
    }
  } catch (err) {
    showToast('Lỗi kết nối: ' + err.message, 'danger');
  }
}

// 4. Xóa hàng loạt
async function deleteSelectedContacts() {
  const checkboxes = document.querySelectorAll('.contact-select:checked');
  const ids = Array.from(checkboxes).map(cb => parseInt(cb.value));

  if (ids.length === 0) {
    alert('Chưa chọn liên hệ nào để xóa!');
    return;
  }

  if (!confirm(`Bạn có chắc muốn xóa vĩnh viễn ${ids.length} liên hệ đã chọn?`)) {
    return;
  }

  try {
    const res = await fetch('/contacts/batch-delete', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ids })
    });
    const data = await res.json();

    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 700);
    } else {
      alert('Lỗi: ' + data.message);
    }
  } catch (err) {
    alert('Lỗi kết nối: ' + err.message);
  }
}

// ================= 5. QUẢN LÝ NHÓM DANH BẠ =================

// Thêm nhóm mới
async function submitAddGroup() {
  const nameInput = document.getElementById('newGroupName');
  const descInput = document.getElementById('newGroupDesc');

  const name = nameInput ? nameInput.value.trim() : '';
  const description = descInput ? descInput.value.trim() : '';

  if (!name) {
    alert('Vui lòng nhập tên nhóm danh bạ mới!');
    if (nameInput) nameInput.focus();
    return;
  }

  try {
    const res = await fetch('/contacts/groups/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, description })
    });
    const data = await res.json();

    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 600);
    } else {
      alert(data.message || 'Lỗi khi thêm nhóm');
    }
  } catch (err) {
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// Bắt đầu chỉnh sửa tên nhóm (Inline Edit)
function startEditGroup(id) {
  const row = document.getElementById(`group-row-${id}`);
  if (!row) return;

  row.querySelector('.group-name-text').classList.add('d-none');
  row.querySelector('.group-name-input').classList.remove('d-none');
  row.querySelector('.group-desc-text').classList.add('d-none');
  row.querySelector('.group-desc-input').classList.remove('d-none');

  row.querySelector('.btn-edit-group').classList.add('d-none');
  row.querySelector('.btn-save-group').classList.remove('d-none');
  row.querySelector('.btn-cancel-group').classList.remove('d-none');
}

// Hủy chỉnh sửa tên nhóm
function cancelEditGroup(id, originalName, originalDesc) {
  const row = document.getElementById(`group-row-${id}`);
  if (!row) return;

  row.querySelector('.group-name-input').value = originalName;
  row.querySelector('.group-desc-input').value = originalDesc;

  row.querySelector('.group-name-text').classList.remove('d-none');
  row.querySelector('.group-name-input').classList.add('d-none');
  row.querySelector('.group-desc-text').classList.remove('d-none');
  row.querySelector('.group-desc-input').classList.add('d-none');

  row.querySelector('.btn-edit-group').classList.remove('d-none');
  row.querySelector('.btn-save-group').classList.add('d-none');
  row.querySelector('.btn-cancel-group').classList.add('d-none');
}

// Lưu chỉnh sửa tên nhóm
async function saveEditGroup(id) {
  const row = document.getElementById(`group-row-${id}`);
  if (!row) return;

  const name = row.querySelector('.group-name-input').value.trim();
  const description = row.querySelector('.group-desc-input').value.trim();

  if (!name) {
    alert('Tên nhóm không được để trống!');
    return;
  }

  try {
    const res = await fetch(`/contacts/groups/${id}/update`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, description })
    });
    const data = await res.json();

    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 600);
    } else {
      alert(data.message || 'Lỗi khi cập nhật nhóm');
    }
  } catch (err) {
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// Xóa nhóm danh bạ
async function deleteGroup(id, name) {
  if (!confirm(`Bạn có chắc chắn muốn xóa nhóm "${name}"?\nToàn bộ người nhận thuộc nhóm này sẽ tự động chuyển về nhóm "Toàn bộ khách hàng".`)) {
    return;
  }

  try {
    const res = await fetch(`/contacts/groups/${id}/delete`, { method: 'POST' });
    const data = await res.json();

    if (data.success) {
      showToast(data.message, 'danger');
      setTimeout(() => location.reload(), 600);
    } else {
      alert(data.message || 'Lỗi khi xóa nhóm');
    }
  } catch (err) {
    alert('Lỗi kết nối máy chủ: ' + err.message);
  }
}

// ================= 6. Quản lý chọn checkbox và lọc tìm kiếm =================
document.addEventListener('DOMContentLoaded', function() {
  const selectAll = document.getElementById('selectAllCheckbox');
  const batchBtn = document.getElementById('btnBatchDelete');
  const selectedCount = document.getElementById('selectedCount');
  const searchInput = document.getElementById('contactSearchInput');
  const table = document.getElementById('contactsTable');
  const groupBtns = document.querySelectorAll('.filter-group-btn');

  function updateSelectedUI() {
    const checked = document.querySelectorAll('.contact-select:checked');
    if (batchBtn && selectedCount) {
      if (checked.length > 0) {
        batchBtn.classList.remove('d-none');
        selectedCount.textContent = checked.length;
      } else {
        batchBtn.classList.add('d-none');
      }
    }
  }

  if (selectAll) {
    selectAll.addEventListener('change', function() {
      const visibleCheckboxes = document.querySelectorAll('#contactsTable tbody tr:not([style*="display: none"]) .contact-select');
      visibleCheckboxes.forEach(cb => { cb.checked = selectAll.checked; });
      updateSelectedUI();
    });
  }

  if (table) {
    table.addEventListener('change', function(e) {
      if (e.target.classList.contains('contact-select')) {
        updateSelectedUI();
      }
    });
  }

  // Bộ lọc nhóm
  let activeGroup = '';
  groupBtns.forEach(btn => {
    btn.addEventListener('click', function() {
      groupBtns.forEach(b => {
        b.className = 'btn btn-sm btn-outline-secondary filter-group-btn';
      });
      this.className = 'btn btn-sm btn-primary filter-group-btn';
      activeGroup = (this.getAttribute('data-group') || '').toLowerCase();
      filterContacts();
    });
  });

  // Tìm kiếm
  function filterContacts() {
    const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
    const rows = document.querySelectorAll('#contactsTable tbody tr[id^="contact-row-"]');

    rows.forEach(row => {
      const text = row.innerText.toLowerCase();
      const rowGroup = (row.getAttribute('data-group') || '').toLowerCase();

      const matchQuery = !query || text.includes(query);
      const matchGroup = !activeGroup || rowGroup.includes(activeGroup);

      row.style.display = matchQuery && matchGroup ? '' : 'none';
    });
  }

  if (searchInput) {
    searchInput.addEventListener('input', filterContacts);
  }
});
