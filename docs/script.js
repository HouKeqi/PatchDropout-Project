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

// The file preview has opaque origins, so identify the emitting frame as well.
const sampler = document.querySelector('#sampler');
const localPreview = location.protocol === 'file:';
window.addEventListener('message', (event) => {
  if (event.source !== sampler.contentWindow) return;
  if (!localPreview && event.origin !== location.origin) return;
  const { type, height } = event.data ?? {};
  if (type === 'sampler-height' && Number.isInteger(height) && height > 0) {
    sampler.height = String(height);
  }
});
// An offscreen file iframe may defer ResizeObserver until it enters the viewport.
function measureSampler() {
  sampler.contentWindow.postMessage('measure-sampler', localPreview ? '*' : location.origin);
}
window.addEventListener('load', measureSampler);
window.addEventListener('resize', measureSampler);
