(function () {
  const parts = window.FDSStandardizedChartParts = window.FDSStandardizedChartParts || {};

  parts.initBulkActions = function initBulkActions() {
    if (parts._bulkActionsInitialized) return;
    const shared = window.FDSStandardizedChart;
    if (!shared) return;
    const bulkScopes = ['accounts', 'exceptions'];

    const clearScopeSelection = (scope) => {
      document.querySelectorAll(`.js-row-selector[data-bulk-scope="${scope}"]`).forEach((item) => {
        item.checked = false;
      });
      const selectAll = document.querySelector(`.js-select-all-rows[data-bulk-scope="${scope}"]`);
      if (selectAll) selectAll.checked = false;
    };

    const refreshBulkOptionsForScope = (scope) => {
      const statementSelect = document.querySelector(`.js-bulk-statement-tab[data-bulk-scope="${scope}"]`);
      const mainSelect = document.querySelector(`.js-bulk-main-tab[data-bulk-scope="${scope}"]`);
      const subSelect = document.querySelector(`.js-bulk-sub-tab[data-bulk-scope="${scope}"]`);
      const detailSelect = document.querySelector(`.js-bulk-detail-tab[data-bulk-scope="${scope}"]`);
      if (!statementSelect || !mainSelect || !subSelect) return;
      const statementValue = statementSelect.value || '';
      const mainOptions = statementValue ? (shared.accountMainTabMap[statementValue] || ['غير مبوب']) : [];
      shared.refillSelect(mainSelect, ['', ...mainOptions], mainSelect.value, '');
      const mainValue = mainSelect.value || '';
      const subOptions = mainValue ? (shared.accountSubTabMap[mainValue] || ['غير محدد']) : [];
      shared.refillSelect(subSelect, ['', ...subOptions], subSelect.value, '');
      if (detailSelect) {
        const subValue = subSelect.value || '';
        const detailOptions = (mainValue && subValue) ? (shared.accountDetailTabMap[shared.buildDetailKey(mainValue, subValue)] || ['غير محدد']) : [];
        shared.refillSelect(detailSelect, ['', ...detailOptions], detailSelect.value, '');
      }
    };

    bulkScopes.forEach((scope) => {
      document.querySelector(`.js-bulk-statement-tab[data-bulk-scope="${scope}"]`)?.addEventListener('change', () => refreshBulkOptionsForScope(scope));
      document.querySelector(`.js-bulk-main-tab[data-bulk-scope="${scope}"]`)?.addEventListener('change', () => refreshBulkOptionsForScope(scope));
      document.querySelector(`.js-bulk-sub-tab[data-bulk-scope="${scope}"]`)?.addEventListener('change', () => refreshBulkOptionsForScope(scope));
      refreshBulkOptionsForScope(scope);
    });

    document.querySelectorAll('.js-select-all-rows').forEach((checkbox) => {
      checkbox.checked = false;
      checkbox.addEventListener('change', () => {
        const scope = checkbox.dataset.bulkScope;
        document.querySelectorAll(`.js-row-selector[data-bulk-scope="${scope}"]`).forEach((item) => {
          item.checked = checkbox.checked;
        });
      });
    });
    document.querySelectorAll('.js-row-selector').forEach((checkbox) => { checkbox.checked = false; });

    document.querySelectorAll('.js-apply-bulk-tabs').forEach((button) => {
      button.addEventListener('click', () => {
        const scope = button.dataset.bulkScope;
        const statementValue = document.querySelector(`.js-bulk-statement-tab[data-bulk-scope="${scope}"]`)?.value || '';
        const mainValue = document.querySelector(`.js-bulk-main-tab[data-bulk-scope="${scope}"]`)?.value || '';
        const subValue = document.querySelector(`.js-bulk-sub-tab[data-bulk-scope="${scope}"]`)?.value || '';
        const detailValue = document.querySelector(`.js-bulk-detail-tab[data-bulk-scope="${scope}"]`)?.value || '';
        const checkedSelectors = [...document.querySelectorAll(`.js-row-selector[data-bulk-scope="${scope}"]:checked`)];
        const targetSelectors = checkedSelectors.length ? checkedSelectors : [...document.querySelectorAll(`.js-row-selector[data-bulk-scope="${scope}"]`)];
        if (!statementValue && !mainValue && !subValue && !detailValue) {
          window.alert('اختر تبويبًا واحدًا على الأقل قبل تنفيذ التطبيق الجماعي.');
          return;
        }
        if (!targetSelectors.length) {
          window.alert('لا توجد صفوف متاحة لتطبيق التبويب عليها.');
          return;
        }
        targetSelectors.forEach((selector) => {
          const rowUid = selector.dataset.rowUid;
          const statementSelect = document.querySelector(`.standardized-statement-tab[data-row-uid="${rowUid}"]`);
          const mainSelect = document.querySelector(`.standardized-main-tab[data-row-uid="${rowUid}"]`);
          const subSelect = document.querySelector(`.standardized-sub-tab[data-row-uid="${rowUid}"]`);
          const detailSelect = document.querySelector(`.standardized-detail-tab[data-row-uid="${rowUid}"]`);
          const row = document.querySelector(`[data-row-container][data-row-uid="${rowUid}"]`);
          if (!statementSelect || !mainSelect || !subSelect || !detailSelect) return;
          if (statementValue) statementSelect.value = statementValue;
          shared.refreshRowTabs(rowUid);
          if (mainValue) mainSelect.value = mainValue;
          shared.refreshRowTabs(rowUid);
          if (subValue) subSelect.value = subValue;
          shared.refreshRowTabs(rowUid);
          if (detailValue) detailSelect.value = detailValue;
          if (row && (statementValue || mainValue || subValue || detailValue)) row.dataset.classificationOrigin = 'manual';
          shared.updateRowClassificationAppearance(rowUid);
          selector.checked = false;
        });
        clearScopeSelection(scope);
      });
    });

    parts._bulkActionsInitialized = true;
  };
})();
