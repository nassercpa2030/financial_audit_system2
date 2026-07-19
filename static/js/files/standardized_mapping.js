(() => {
  const fileInput = document.getElementById('standardized_excel_file_input');
  if (fileInput) {
    fileInput.addEventListener('change', () => {
      const formId = fileInput.dataset.importFormId;
      const form = formId ? document.getElementById(formId) : null;
      if (!form || !fileInput.files || !fileInput.files.length) return;
      if (typeof form.requestSubmit === 'function') form.requestSubmit();
      else form.submit();
    });
  }
})();
