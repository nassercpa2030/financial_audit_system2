(() => {
  const reviewBackdrop = document.querySelector('[data-review-modal-backdrop]');
  const closeAllReviewModals = () => {
    document.querySelectorAll('[data-review-modal]').forEach((modal) => modal.classList.add('hidden'));
    reviewBackdrop?.classList.add('hidden');
  };
  document.querySelectorAll('[data-review-modal-open]').forEach((button) => {
    button.addEventListener('click', () => {
      closeAllReviewModals();
      const rowUid = button.dataset.reviewRow;
      const modal = document.querySelector(`[data-review-modal="${rowUid}"]`);
      modal?.classList.remove('hidden');
      reviewBackdrop?.classList.remove('hidden');
    });
  });
  document.querySelectorAll('[data-review-modal-close]').forEach((button) => button.addEventListener('click', closeAllReviewModals));
  reviewBackdrop?.addEventListener('click', closeAllReviewModals);
  const initialNoteRowUid = window.initialReviewNoteRowUid || '';
  if (initialNoteRowUid) {
    const modal = document.querySelector(`[data-review-modal="${initialNoteRowUid}"]`);
    modal?.classList.remove('hidden');
    reviewBackdrop?.classList.remove('hidden');
  }
})();
