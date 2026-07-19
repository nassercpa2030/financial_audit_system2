(function () {
  const root = document.querySelector('[data-standardized-validation-root]');
  if (!root) return;

  const allRows = [...document.querySelectorAll('[data-row-container]')];
  let activeStatus = '';
  let activeSource = '';

  const normalizeSource = (value) => {
    const clean = String(value || '').trim().toLowerCase();
    if (!clean) return '';
    if (['system', 'system_memory', 'classification_memory', 'rule_based', 'suggested_system'].includes(clean)) return 'system';
    if (['imported', 'imported_new', 'imported_excel', 'excel_roundtrip'].includes(clean)) return 'imported';
    if (['manual', 'manual_include', 'manual_exclude'].includes(clean)) return 'manual';
    return clean;
  };

  const applyFilters = () => {
    allRows.forEach((row) => {
      const statusValue = row.dataset.classificationStatus || '';
      const sourceValue = normalizeSource(row.dataset.classificationFilterSource || row.dataset.classificationOrigin || '');
      const matchesStatus = !activeStatus || statusValue === activeStatus;
      const matchesSource = !activeSource || sourceValue === activeSource;
      row.classList.toggle('hidden', !(matchesStatus && matchesSource));
    });
    document.querySelectorAll('[data-standardized-filter-button]').forEach((button) => {
      const type = button.dataset.filterType || '';
      const value = button.dataset.filterValue || '';
      const isActive = (type === 'status' && value === activeStatus) || (type === 'source' && value === activeSource);
      button.classList.toggle('active', isActive);
    });
  };

  document.querySelectorAll('[data-standardized-filter-button]').forEach((button) => {
    button.addEventListener('click', () => {
      const type = button.dataset.filterType || '';
      const value = button.dataset.filterValue || '';
      if (type === 'status') activeStatus = activeStatus === value ? '' : value;
      if (type === 'source') activeSource = activeSource === value ? '' : value;
      applyFilters();
    });
  });

  document.querySelector('[data-standardized-clear-filters]')?.addEventListener('click', () => {
    activeStatus = '';
    activeSource = '';
    applyFilters();
  });

  applyFilters();
})();
