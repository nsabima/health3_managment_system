// HMS Main JS
document.addEventListener('DOMContentLoaded', function () {

  // ── Sidebar Toggle ──────────────────────────────────────────────
  const sidebar        = document.getElementById('hmsSidebar');
  const sidebarToggle  = document.getElementById('sidebarToggle');
  const sidebarOverlay = document.getElementById('sidebarOverlay');

  function openSidebar() {
    if (!sidebar) return;
    if (window.innerWidth <= 992) {
      sidebar.classList.add('mobile-open');
      sidebarOverlay && sidebarOverlay.classList.add('active');
      document.body.style.overflow = 'hidden';
    } else {
      sidebar.classList.toggle('collapsed');
      const content = document.querySelector('.hms-content');
      if (content) content.classList.toggle('sidebar-collapsed');
    }
  }
  sidebarToggle  && sidebarToggle.addEventListener('click', openSidebar);
  sidebarOverlay && sidebarOverlay.addEventListener('click', () => {
    sidebar.classList.remove('mobile-open');
    sidebarOverlay.classList.remove('active');
    document.body.style.overflow = '';
  });

  // ── Active sidebar link ─────────────────────────────────────────
  const currentPath = window.location.pathname;
  document.querySelectorAll('.sidebar-nav-link').forEach(link => {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // ── Flash auto-dismiss ──────────────────────────────────────────
  document.querySelectorAll('.flash-msg').forEach(msg => {
    setTimeout(() => {
      msg.style.opacity = '0';
      msg.style.transform = 'translateX(100%)';
      msg.style.transition = 'all .4s ease';
      setTimeout(() => msg.remove(), 400);
    }, 4500);
  });

  // ── DataTables init ─────────────────────────────────────────────
  if (typeof $.fn !== 'undefined' && typeof $.fn.DataTable !== 'undefined') {
    $('.hms-datatable').DataTable({
      responsive: true,
      pageLength: 10,
      language: {
        search: '',
        searchPlaceholder: 'Search records...',
        lengthMenu: 'Show _MENU_ entries',
        info:       'Showing _START_ to _END_ of _TOTAL_ records',
        paginate: { previous: '‹', next: '›' }
      },
      dom: "<'row align-items-center mb-3'<'col-sm-6'l><'col-sm-6 text-end'f>>t<'row align-items-center mt-3'<'col-sm-6'i><'col-sm-6 text-end'p>>",
    });
  }

  // ── Global Confirm Handler (Event Delegation) ──────────────────
  document.addEventListener('click', function (e) {
    const confirmBtn = e.target.closest('[data-confirm]');
    if (confirmBtn) {
      if (!confirm(confirmBtn.dataset.confirm || 'Are you sure?')) {
        e.preventDefault();
        e.stopImmediatePropagation();
      }
    }
  });

  // ── Animated counters ───────────────────────────────────────────
  document.querySelectorAll('.stat-value[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count, 10);
    let current  = 0;
    const step   = Math.max(1, Math.ceil(target / 40));
    const timer  = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString();
      if (current >= target) clearInterval(timer);
    }, 30);
  });

});
