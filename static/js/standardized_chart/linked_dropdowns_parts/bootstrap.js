(function () {
  const parts = window.FDSStandardizedChartParts = window.FDSStandardizedChartParts || {};

  parts.initLinkedDropdowns = function initLinkedDropdowns() {
    if (parts._linkedDropdownsInitialized) return;

    const groupedRowUids = new Set();
    document.querySelectorAll('.standardized-statement-tab, .standardized-main-tab, .standardized-sub-tab, .standardized-detail-tab').forEach((select) => {
      const rowUid = select.dataset.rowUid;
      if (!rowUid || groupedRowUids.has(rowUid)) return;
      groupedRowUids.add(rowUid);
      const statementSelect = document.querySelector(`.standardized-statement-tab[data-row-uid="${rowUid}"]`);
      const mainSelect = document.querySelector(`.standardized-main-tab[data-row-uid="${rowUid}"]`);
      const subSelect = document.querySelector(`.standardized-sub-tab[data-row-uid="${rowUid}"]`);
      const detailSelect = document.querySelector(`.standardized-detail-tab[data-row-uid="${rowUid}"]`);
      statementSelect?.addEventListener('change', () => { parts.refreshRowTabs(rowUid); parts.updateRowClassificationAppearance(rowUid); });
      mainSelect?.addEventListener('change', () => { parts.refreshRowTabs(rowUid); parts.updateRowClassificationAppearance(rowUid); });
      subSelect?.addEventListener('change', () => { parts.refreshRowTabs(rowUid); parts.updateRowClassificationAppearance(rowUid); });
      detailSelect?.addEventListener('change', () => parts.updateRowClassificationAppearance(rowUid));
      parts.refreshRowTabs(rowUid);
      parts.updateRowClassificationAppearance(rowUid);
    });

    const maps = parts.getMaps();
    window.FDSStandardizedChart = {
      refreshRowTabs: parts.refreshRowTabs,
      updateRowClassificationAppearance: parts.updateRowClassificationAppearance,
      refillSelect: parts.refillSelect,
      buildDetailKey: parts.buildDetailKey,
      accountMainTabMap: maps.accountMainTabMap,
      accountSubTabMap: maps.accountSubTabMap,
      accountDetailTabMap: maps.accountDetailTabMap,
    };

    parts._linkedDropdownsInitialized = true;
  };
})();
