(() => {
  const partnersForm = document.querySelector('[data-partners-form]');
  if (!partnersForm) return;
  const rowsContainer = partnersForm.querySelector('[data-partners-rows]');
  const totalNode = partnersForm.querySelector('[data-partners-total]');
  const recalcPartnersTotal = () => {
    let total = 0;
    rowsContainer?.querySelectorAll('input[name="partner_ratio"]').forEach((input) => {
      total += Number(input.value || 0);
    });
    if (totalNode) totalNode.textContent = total % 1 === 0 ? String(total) : total.toFixed(2).replace(/0+$/, '').replace(/\.$/, '');
  };
  partnersForm.querySelector('[data-add-partner-row]')?.addEventListener('click', () => {
    if (!rowsContainer) return;
    const row = document.createElement('tr');
    row.innerHTML = '<td><input class="field-input" type="text" name="partner_name" placeholder="اسم الشريك" /></td><td><input class="field-input text-center" type="number" min="0" step="0.01" name="partner_ratio" placeholder="0" /></td>';
    rowsContainer.appendChild(row);
  });
  partnersForm.addEventListener('input', (event) => {
    if (event.target && event.target.name === 'partner_ratio') recalcPartnersTotal();
  });
  recalcPartnersTotal();
})();
