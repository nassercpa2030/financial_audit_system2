(() => {
  const sidebarPanel = document.querySelector('[data-sidebar-panel]');
  const sidebarHoverZone = document.querySelector('[data-sidebar-hover-zone]');
  const desktopSidebar = () => window.matchMedia('(min-width: 1101px)').matches;
  let sidebarCloseTimer = null;

  const openSidebar = () => {
    if (!sidebarPanel || !desktopSidebar()) return;
    window.clearTimeout(sidebarCloseTimer);
    sidebarPanel.classList.remove('sidebar-collapsed');
    sidebarPanel.classList.add('sidebar-expanded');
  };

  const closeSidebar = () => {
    if (!sidebarPanel || !desktopSidebar()) return;
    window.clearTimeout(sidebarCloseTimer);
    sidebarCloseTimer = window.setTimeout(() => {
      sidebarPanel.classList.add('sidebar-collapsed');
      sidebarPanel.classList.remove('sidebar-expanded');
    }, 120);
  };

  const syncSidebarMode = () => {
    if (!sidebarPanel) return;
    window.clearTimeout(sidebarCloseTimer);
    if (desktopSidebar()) {
      sidebarPanel.classList.add('sidebar-collapsed');
      sidebarPanel.classList.remove('sidebar-expanded');
    } else {
      sidebarPanel.classList.remove('sidebar-collapsed');
      sidebarPanel.classList.add('sidebar-expanded');
    }
  };

  syncSidebarMode();
  sidebarPanel?.addEventListener('mouseenter', openSidebar);
  sidebarPanel?.addEventListener('mouseleave', closeSidebar);
  sidebarHoverZone?.addEventListener('mouseenter', openSidebar);
  window.addEventListener('resize', syncSidebarMode);

  document.querySelectorAll('[data-sidebar-link]').forEach((link) => {
    link.addEventListener('click', () => {
      if (!desktopSidebar()) return;
      sidebarPanel?.classList.add('sidebar-collapsed');
      sidebarPanel?.classList.remove('sidebar-expanded');
    });
  });

  document.querySelectorAll('[data-sidebar-toggle]').forEach((toggle) => {
    toggle.addEventListener('click', () => {
      const group = toggle.closest('[data-sidebar-group]');
      const isOpen = group?.classList.contains('active');
      document.querySelectorAll('[data-sidebar-group]').forEach((item) => {
        item.classList.remove('active');
        item.querySelector('[data-sidebar-submenu]')?.classList.add('hidden');
        item.querySelector('[data-sidebar-toggle]')?.setAttribute('aria-expanded', 'false');
      });
      if (!isOpen && group) {
        group.classList.add('active');
        group.querySelector('[data-sidebar-submenu]')?.classList.remove('hidden');
        group.querySelector('[data-sidebar-toggle]')?.setAttribute('aria-expanded', 'true');
      }
    });
  });
})();
