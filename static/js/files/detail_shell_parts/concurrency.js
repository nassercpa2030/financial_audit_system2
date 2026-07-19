(function () {
  const token = window.FDS_FILE_CONCURRENCY_TOKEN || '';
  if (!token) return;
  const forms = document.querySelectorAll('form[method="post"], form[method="POST"], form:not([method])');
  forms.forEach((form) => {
    const action = form.getAttribute('action') || window.location.pathname;
    if (!action.includes('/files/')) return;
    let input = form.querySelector('input[name="file_updated_at"]');
    if (!input) {
      input = document.createElement('input');
      input.type = 'hidden';
      input.name = 'file_updated_at';
      form.appendChild(input);
    }
    input.value = token;
  });
})();
