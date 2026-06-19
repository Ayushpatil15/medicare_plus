/* MediCare+ — JavaScript utilities */

// ── Active nav link highlighting ──
(function () {
  const links = document.querySelectorAll('.sidebar-nav .nav-link');
  const path = window.location.pathname;
  links.forEach(link => {
    if (link.getAttribute('href') === path || path.startsWith(link.getAttribute('href')) && link.getAttribute('href') !== '/') {
      link.classList.add('active');
    }
  });
})();

// ── Auto-dismiss alerts ──
document.querySelectorAll('.alert[data-auto-dismiss]').forEach(el => {
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transition = 'opacity 0.5s';
    setTimeout(() => el.remove(), 500);
  }, 4000);
});

// ── Appointment date → available slots (AJAX) ──
const dateInput = document.getElementById('id_date');
const slotSelect = document.getElementById('id_time_slot');

if (dateInput && slotSelect) {
  const doctorPk = document.body.dataset.doctorPk;

  dateInput.addEventListener('change', function () {
    const date = this.value;
    if (!date || !doctorPk) return;

    slotSelect.innerHTML = '<option>Loading slots...</option>';
    slotSelect.disabled = true;

    fetch(`/api/doctors/${doctorPk}/slots/?date=${date}`, {
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
      credentials: 'same-origin',
    })
      .then(r => r.json())
      .then(data => {
        slotSelect.innerHTML = '';
        slotSelect.disabled = false;
        if (data.slots && data.slots.length > 0) {
          data.slots.forEach(slot => {
            const opt = document.createElement('option');
            opt.value = slot + ':00'; // Convert HH:MM → HH:MM:SS for TimeField
            opt.textContent = slot;
            slotSelect.appendChild(opt);
          });
        } else {
          const opt = document.createElement('option');
          opt.value = '';
          opt.textContent = data.message || 'No slots available for this date';
          slotSelect.appendChild(opt);
        }
      })
      .catch(() => {
        slotSelect.innerHTML = '<option>Error loading slots</option>';
        slotSelect.disabled = false;
      });
  });
}

// ── Confirm before cancel ──
document.querySelectorAll('[data-confirm]').forEach(btn => {
  btn.addEventListener('click', function (e) {
    if (!confirm(this.dataset.confirm)) {
      e.preventDefault();
    }
  });
});

// ── Sidebar toggle for mobile ──
const toggleBtn = document.getElementById('sidebar-toggle');
const sidebar = document.querySelector('.sidebar');
if (toggleBtn && sidebar) {
  toggleBtn.addEventListener('click', () => sidebar.classList.toggle('open'));
}
