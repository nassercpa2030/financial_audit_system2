(() => {
  document.querySelectorAll('[data-tab-root]').forEach((root) => {
    const triggers = root.querySelectorAll('[data-tab-trigger]');
    const panels = root.parentElement.querySelectorAll('[data-tab-panel]');
    triggers.forEach((trigger) => {
      trigger.addEventListener('click', () => {
        triggers.forEach((item) => item.classList.remove('active'));
        trigger.classList.add('active');
        const target = trigger.dataset.tabName;
        panels.forEach((panel) => panel.classList.toggle('hidden', panel.dataset.tabPanel !== target));
      });
    });
  });

  document.querySelectorAll('[data-tab-group]').forEach((button) => {
    button.addEventListener('click', () => {
      const group = button.dataset.tabGroup;
      const target = button.dataset.tabTarget;
      document.querySelectorAll(`[data-tab-group="${group}"]`).forEach((item) => item.classList.remove('active'));
      button.classList.add('active');
      document.querySelectorAll(`[data-tab-panel="${group}"]`).forEach((panel) => {
        panel.classList.toggle('hidden', panel.dataset.tabName !== target);
      });
    });
  });
})();
