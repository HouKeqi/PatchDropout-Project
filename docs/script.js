// Keep the links available when JavaScript is disabled.
const menu = document.querySelector('#menu');
const sections = document.querySelector('#sections');
const compact = window.matchMedia('(max-width: 62rem)');

function showMenu(open) {
  menu.hidden = !compact.matches;
  menu.setAttribute('aria-expanded', String(open));
  sections.hidden = compact.matches && !open;
}

showMenu(false);
compact.addEventListener('change', () => showMenu(false));
menu.addEventListener('click', () => showMenu(sections.hidden));
sections.addEventListener('click', (event) => {
  if (event.target.closest('a')) showMenu(false);
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && compact.matches && !sections.hidden) {
    showMenu(false);
    menu.focus();
  }
});
