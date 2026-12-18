document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('form[data-confirm-submit="true"]').forEach((form) => {
    form.addEventListener('submit', (event) => {
      if (!window.confirm('Are you sure you want to submit this quiz?')) {
        event.preventDefault();
      }
    });
  });

  document.querySelectorAll('input[type="checkbox"]').forEach((checkbox) => {
    checkbox.addEventListener('change', () => {
      const row = checkbox.closest('.choice-row');
      if (row) row.classList.toggle('selected', checkbox.checked);
    });
  });
});
