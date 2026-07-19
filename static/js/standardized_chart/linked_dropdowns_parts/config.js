(function () {
  const parts = window.FDSStandardizedChartParts = window.FDSStandardizedChartParts || {};

  parts.getConfig = function getConfig() {
    return window.FDS_STANDARDIZED_CONFIG || {};
  };

  parts.getMaps = function getMaps() {
    const config = parts.getConfig();
    return {
      accountMainTabMap: config.accountMainTabMap || {},
      accountSubTabMap: config.accountSubTabMap || {},
      accountDetailTabMap: config.accountDetailTabMap || {},
    };
  };

  parts.buildDetailKey = function buildDetailKey(mainValue, subValue) {
    return `${mainValue || ''}||${subValue || ''}`;
  };

  parts.refillSelect = function refillSelect(select, options, selectedValue, fallbackValue) {
    if (!select) return;
    const normalizedOptions = Array.from(new Set((options || []).map((value) => String(value || '').trim()))).filter(Boolean);
    const preferredValue = [selectedValue, fallbackValue].map((value) => String(value || '').trim()).find(Boolean) || '';
    select.innerHTML = normalizedOptions.map((value) => `<option value="${value}">${value}</option>`).join('');
    if (normalizedOptions.includes(preferredValue)) select.value = preferredValue;
    else if (normalizedOptions.length) select.value = normalizedOptions[0];
    else select.value = '';
  };
})();
