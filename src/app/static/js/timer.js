document.addEventListener('DOMContentLoaded', () => {
  const timer = document.getElementById('timer');
  const form = document.querySelector('.exam-form');
  if (!timer || !form) return;

  let remaining = Number(timer.dataset.seconds || 0);
  if (!Number.isFinite(remaining) || remaining < 0) remaining = 0;

  let submitted = false;
  const render = () => {
    const mins = Math.floor(remaining / 60);
    const secs = remaining % 60;
    timer.textContent = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    const card = timer.closest('.timer-card');
    if (card) card.classList.toggle('is-warning', remaining <= 60);
  };

  const submitAutomatically = () => {
    if (submitted) return;
    submitted = true;
    const notice = document.createElement('p');
    notice.className = 'flash flash-info';
    notice.textContent = 'Time is up. Your answers are being submitted.';
    form.prepend(notice);
    form.submit();
  };

  render();
  if (remaining === 0) {
    submitAutomatically();
    return;
  }
  const interval = window.setInterval(() => {
    remaining -= 1;
    render();
    if (remaining <= 0) {
      window.clearInterval(interval);
      submitAutomatically();
    }
  }, 1000);
});
