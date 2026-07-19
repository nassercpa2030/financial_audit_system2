(function () {
  const parts = window.FDSStandardizedChartParts = window.FDSStandardizedChartParts || {};

  parts.computeClassificationState = function computeClassificationState(rowUid) {
    const statementSelect = document.querySelector(`.standardized-statement-tab[data-row-uid="${rowUid}"]`);
    const mainSelect = document.querySelector(`.standardized-main-tab[data-row-uid="${rowUid}"]`);
    const subSelect = document.querySelector(`.standardized-sub-tab[data-row-uid="${rowUid}"]`);
    const detailSelect = document.querySelector(`.standardized-detail-tab[data-row-uid="${rowUid}"]`);
    const values = [statementSelect?.value, mainSelect?.value, subSelect?.value, detailSelect?.value];
    const filledCount = values.filter((value) => {
      const clean = String(value || '').trim();
      return clean && !['غير مبوب', 'غير محدد'].includes(clean);
    }).length;
    if (filledCount === 0) return { status: 'none', label: 'غير مبوب' };
    if (filledCount < 4) return { status: 'partial', label: 'مبوب جزئيًا' };
    return { status: 'full', label: 'مبوب كاملًا' };
  };

  parts.refreshRowTabs = function refreshRowTabs(rowUid) {
    const statementSelect = document.querySelector(`.standardized-statement-tab[data-row-uid="${rowUid}"]`);
    const mainSelect = document.querySelector(`.standardized-main-tab[data-row-uid="${rowUid}"]`);
    const subSelect = document.querySelector(`.standardized-sub-tab[data-row-uid="${rowUid}"]`);
    const detailSelect = document.querySelector(`.standardized-detail-tab[data-row-uid="${rowUid}"]`);
    if (!statementSelect || !mainSelect || !subSelect || !detailSelect) return;

    const maps = parts.getMaps();
    const statementValue = statementSelect.value || 'غير مبوب';
    parts.refillSelect(mainSelect, maps.accountMainTabMap[statementValue] || ['غير مبوب'], mainSelect.value, 'غير مبوب');
    const mainValue = mainSelect.value || 'غير مبوب';
    parts.refillSelect(subSelect, maps.accountSubTabMap[mainValue] || ['غير محدد'], subSelect.value, 'غير محدد');
    const subValue = subSelect.value || 'غير محدد';
    parts.refillSelect(detailSelect, maps.accountDetailTabMap[parts.buildDetailKey(mainValue, subValue)] || ['غير محدد'], detailSelect.value, 'غير محدد');
  };

  parts.updateRowClassificationAppearance = function updateRowClassificationAppearance(rowUid) {
    const state = parts.computeClassificationState(rowUid);
    document.querySelectorAll(`[data-row-container][data-row-uid="${rowUid}"]`).forEach((row) => {
      row.classList.remove('row-classification-missing', 'row-classification-partial', 'row-has-suggestion');
      row.dataset.classificationStatus = state.status;
      if (state.status === 'none') row.classList.add('row-classification-missing');
      else if (state.status === 'partial') row.classList.add('row-classification-partial');
    });
    document.querySelectorAll(`[data-row-status-badge][data-row-uid="${rowUid}"]`).forEach((badge) => {
      badge.classList.remove('bg-red-lt', 'text-red', 'bg-yellow-lt', 'text-yellow', 'bg-green-lt', 'text-green');
      if (state.status === 'none') badge.classList.add('bg-red-lt', 'text-red');
      else if (state.status === 'partial') badge.classList.add('bg-yellow-lt', 'text-yellow');
      else badge.classList.add('bg-green-lt', 'text-green');
      badge.textContent = state.label;
    });
    document.querySelectorAll(`[data-row-source-badge][data-row-uid="${rowUid}"]`).forEach((badge) => {
      const row = document.querySelector(`[data-row-container][data-row-uid="${rowUid}"]`);
      if (state.status !== 'none') {
        if (!badge.textContent || badge.textContent.trim() === '—') {
          badge.textContent = 'يدوي';
        }
        if (row) {
          row.dataset.classificationOrigin = 'manual';
          row.dataset.classificationFilterSource = 'manual';
        }
      }
    });
  };
})();
