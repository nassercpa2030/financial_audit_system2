(() => {
  const pageLoadingOverlay = document.querySelector('[data-page-loading-overlay]');
  const showPageLoading = () => pageLoadingOverlay?.classList.remove('hidden');
  const hidePageLoading = () => pageLoadingOverlay?.classList.add('hidden');

  window.showPageLoading = showPageLoading;
  window.hidePageLoading = hidePageLoading;

  document.querySelectorAll('form').forEach((form) => {
    form.addEventListener('submit', () => {
      if (form.hasAttribute('data-skip-loading')) return;
      showPageLoading();
    });
  });

  document.querySelectorAll('a[href]').forEach((link) => {
    link.addEventListener('click', () => {
      const href = link.getAttribute('href') || '';
      if (!href || href.startsWith('#') || href.startsWith('javascript:') || link.hasAttribute('download')) return;
      if (href.includes('/download/')) return;
      if (href.endsWith('/download') || href.includes('/reports/docx/download') || href.includes('/reports/odt/download')) return;
      if (link.target && link.target !== '_self') return;
      showPageLoading();
    });
  });
})();
