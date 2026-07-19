(() => {
  const pivotIndentStyles = document.createElement('style');
  pivotIndentStyles.textContent = `
      .pivot-level-statement { padding-right: 0; }
      .pivot-level-main { padding-right: 1rem; }
      .pivot-level-sub { padding-right: 2rem; }
      .pivot-level-detail { padding-right: 3rem; }
  `;
  document.head.appendChild(pivotIndentStyles);

  const urlParams = new URLSearchParams(window.location.search);
  const scrollTarget = urlParams.get('scroll_to');
  if (scrollTarget) {
    const targetEl = document.getElementById(scrollTarget);
    if (targetEl) targetEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  const structureForm = document.querySelector('[data-structure-form]');
  if (structureForm) {
    const sheetSelector = structureForm.querySelector('[data-sheet-selector]');
    const refreshButton = structureForm.querySelector('[data-refresh-button]');
    const headerRowInput = structureForm.querySelector('[data-header-row-input]');
    sheetSelector?.addEventListener('change', () => {
      if (headerRowInput) headerRowInput.value = '';
      if (refreshButton) refreshButton.click();
      else if (typeof structureForm.requestSubmit === 'function') structureForm.requestSubmit();
      else structureForm.submit();
    });
  }
})();
