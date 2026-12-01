// Scroll reveals, copy buttons and the keycaps that press themselves.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const rv = document.querySelectorAll('.rv');
  if (still || !('IntersectionObserver' in window)) rv.forEach(el => el.classList.add('in'));
  else {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { threshold: .15, rootMargin: '0px 0px -40px 0px' });
    rv.forEach(el => io.observe(el));
  }

  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const label = b.querySelector('em');
    try {
      await navigator.clipboard.writeText(b.dataset.copy);
      b.classList.add('done'); label.textContent = 'copied';
    } catch { label.textContent = 'select it'; }
    setTimeout(() => { b.classList.remove('done'); label.textContent = 'copy'; }, 1600);
  }));

  // keycaps: one after the other, while the section is on screen
  const keys = [...document.querySelectorAll('.key')];
  if (!still && keys.length) {
    let i = 0, timer = 0;
    const tick = () => {
      keys.forEach(k => k.classList.remove('hit'));
      keys[i % keys.length].classList.add('hit');
      i += 1;
    };
    new IntersectionObserver(([e]) => {
      clearInterval(timer);
      if (e.isIntersecting) timer = setInterval(tick, 520);
      else keys.forEach(k => k.classList.remove('hit'));
    }).observe(document.querySelector('.keys'));
  }
})();
