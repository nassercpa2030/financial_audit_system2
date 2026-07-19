(function () {
  const areaFilter = document.querySelector('[data-audit-filter="area"]');
  const actionFilter = document.querySelector('[data-audit-filter="action"]');
  const searchFilter = document.querySelector('[data-audit-filter="search"]');
  const rows = Array.from(document.querySelectorAll('[data-audit-row]'));
  if (!rows.length) return;

  function applyFilters() {
    const area = (areaFilter && areaFilter.value) || '';
    const action = (actionFilter && actionFilter.value) || '';
    const search = ((searchFilter && searchFilter.value) || '').trim().toLowerCase();
    rows.forEach((row) => {
      const rowArea = row.getAttribute('data-audit-area') || '';
      const rowAction = row.getAttribute('data-audit-action') || '';
      const haystack = row.getAttribute('data-audit-search') || '';
      const matchesArea = !area || rowArea === area;
      const matchesAction = !action || rowAction === action;
      const matchesSearch = !search || haystack.includes(search);
      row.classList.toggle('d-none', !(matchesArea && matchesAction && matchesSearch));
    });
  }

  [areaFilter, actionFilter, searchFilter].forEach((el) => {
    if (!el) return;
    el.addEventListener(el.tagName === 'INPUT' ? 'input' : 'change', applyFilters);
  });
})();
