/* Switch prepared PNG variants without rebuilding cards, zoom or history. */
(() => {
  'use strict';
  const switches = [...document.querySelectorAll('[data-owned-toggle]')];
  const links = [...document.querySelectorAll('a[data-owned-src]')];
  if (!switches.length || !links.length) return;
  const key = 'annoorganizer.gallery.ownedIslands';
  let enabled = true;
  try { enabled = window.localStorage.getItem(key) !== 'false'; } catch { /* Offline controls remain usable. */ }
  for (const link of links) link.dataset.baseSrc = link.getAttribute('href');

  function apply() {
    const full = document.querySelector('#full');
    const download = document.querySelector('#download');
    for (const link of links) {
      const base = link.dataset.baseSrc;
      const own = link.dataset.ownedSrc;
      const source = enabled ? own : base;
      const wasOpen = full && [base, own].includes(full.getAttribute('src'));
      link.setAttribute('href', source);
      link.querySelector('img').setAttribute('src', source);
      if (wasOpen) {
        full.setAttribute('src', source);
        download.setAttribute('href', source);
        download.download = source.split(/[\\/]/).pop();
      }
    }
    for (const control of switches) {
      control.checked = enabled;
      control.disabled = false;
    }
  }
  for (const control of switches) control.addEventListener('change', () => {
    enabled = control.checked;
    try { window.localStorage.setItem(key, String(enabled)); } catch { /* Optional persistence. */ }
    apply();
  });
  // data-full/data-name identify the same map in viewer history in both modes.
  apply();
})();
