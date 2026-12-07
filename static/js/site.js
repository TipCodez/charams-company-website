const menu = document.querySelector('.menu-toggle');
if (menu) {
  const nav = document.getElementById(menu.getAttribute('aria-controls'));
  menu.hidden = false;
  nav.classList.add('collapsible');
  function closeMenu() {
    menu.setAttribute('aria-expanded', 'false');
    nav.classList.remove('open');
  }
  menu.addEventListener('click', () => {
    const opening = menu.getAttribute('aria-expanded') === 'false';
    menu.setAttribute('aria-expanded', String(opening));
    nav.classList.toggle('open', opening);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && nav.classList.contains('open')) {
      closeMenu();
      menu.focus();
    }
  });
}

const slides = [...document.querySelectorAll('.hero-slide')];
if (slides.length > 1) {
  const slideInterval = 3800;
  const label = document.querySelector('[data-slide-name]');
  let index = 0;
  let timer;

  function advance() {
    const outgoing = slides[index];
    outgoing.classList.remove('active');
    outgoing.classList.add('leaving');
    index = (index + 1) % slides.length;
    slides[index].classList.add('active');
    if (label) label.textContent = slides[index].dataset.store;
    window.setTimeout(() => outgoing.classList.remove('leaving'), 950);
  }

  function stopSlideshow() {
    window.clearInterval(timer);
    timer = undefined;
  }

  function startSlideshow() {
    stopSlideshow();
    timer = window.setInterval(advance, slideInterval);
  }

  startSlideshow();
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stopSlideshow();
    else startSlideshow();
  });
}

const quoteForm = document.querySelector('[data-quote-form]');
if (quoteForm) {
  const add = quoteForm.querySelector('[data-add-row]');
  const total = quoteForm.querySelector('[name="form-TOTAL_FORMS"]');
  const rows = document.getElementById('quote-rows');
  const template = document.getElementById('quote-row-template');
  const max = 20;
  add.hidden = false;
  add.disabled = Number(total.value) >= max;
  add.addEventListener('click', () => {
    const index = Number(total.value);
    if (index >= max) return;
    rows.insertAdjacentHTML('beforeend', template.innerHTML.replaceAll('__prefix__', index));
    total.value = index + 1;
    add.disabled = Number(total.value) >= max;
    rows.lastElementChild.querySelector('select').focus();
  });
}
