(() => {
  const materialityForm = document.querySelector('[data-materiality-form]');
  if (!materialityForm) return;
  const benchmarkSelect = materialityForm.querySelector('[data-materiality-benchmark]');
  const percentageInput = materialityForm.querySelector('[data-materiality-percentage]');
  const performancePercentInput = materialityForm.querySelector('[data-materiality-performance-percent]');
  const manualBaseInput = materialityForm.querySelector('[data-materiality-manual-base]');
  const manualBaseWrapper = materialityForm.querySelector('[data-manual-base-wrapper]');
  const overallOutput = materialityForm.querySelector('[data-materiality-overall-output]');
  const performanceOutput = materialityForm.querySelector('[data-materiality-performance-output]');
  const benchmarkCards = window.reviewMaterialityCards || {};
  const recalcMateriality = () => {
    const benchmark = benchmarkSelect?.value || 'profit_before_tax';
    const percentage = Number(percentageInput?.value || 0);
    const performancePercent = Number(performancePercentInput?.value || 0);
    const baseValue = benchmark === 'manual' ? Number(manualBaseInput?.value || 0) : Number((benchmarkCards[benchmark] || {}).value || 0);
    if (manualBaseWrapper) manualBaseWrapper.classList.toggle('hidden', benchmark !== 'manual');
    const overall = baseValue && percentage ? (baseValue * percentage / 100) : 0;
    const performance = overall && performancePercent ? (overall * performancePercent / 100) : 0;
    if (overallOutput) overallOutput.value = overall;
    if (performanceOutput) performanceOutput.value = performance;
  };
  [benchmarkSelect, percentageInput, performancePercentInput, manualBaseInput].forEach((input) => input?.addEventListener('input', recalcMateriality));
  benchmarkSelect?.addEventListener('change', recalcMateriality);
  recalcMateriality();
})();
