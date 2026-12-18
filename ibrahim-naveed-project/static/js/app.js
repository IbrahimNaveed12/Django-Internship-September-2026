// HireTrack UI helpers
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('form[data-disable-on-submit]').forEach((form) => {
        form.addEventListener('submit', () => {
            const btn = form.querySelector('button[type="submit"]');
            if (btn) {
                btn.disabled = true;
                const label = btn.dataset.loadingText || 'Processing...';
                btn.textContent = label;
            }
        });
    });
});
