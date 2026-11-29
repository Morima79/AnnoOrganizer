/* Switch prepared PNG variants without rebuilding cards, zoom or history. */
(() => {
  'use strict';
  const groups = [
    {selector: '[data-owned-toggle]', key: 'annoorganizer.gallery.ownedIslands', enabled: true},
    {selector: '[data-others-toggle]', key: 'annoorganizer.gallery.otherIslands', enabled: false}
  ];
  const links = [...document.querySelectorAll('a[data-owned-src], a[data-others-src]')];
  if (!links.length) return;
  for (const group of groups) {
    group.controls = [...document.querySelectorAll(group.selector)];
    try {
      const saved = window.localStorage.getItem(group.key);
      if (saved !== null) group.enabled = saved === 'true';
    } catch { /* Offline controls remain usable. */ }
  }
  for (const link of links) link.dataset.baseSrc = link.getAttribute('href');

  function apply() {
    const full = document.querySelector('#full');
    const download = document.querySelector('#download');
    for (const link of links) {
      const base = link.dataset.baseSrc;
      const own = link.dataset.ownedSrc;
      const others = link.dataset.othersSrc;
      const players = link.dataset.playersSrc;
      const source = groups[0].enabled
        ? (groups[1].enabled ? players || own || others || base : own || base)
        : (groups[1].enabled ? others || base : base);
      const wasOpen = full && [base, own, others, players].filter(Boolean).includes(full.getAttribute('src'));
      link.setAttribute('href', source);
      link.querySelector('img').setAttribute('src', source);
      if (wasOpen) {
        full.setAttribute('src', source);
        download.setAttribute('href', source);
        download.download = source.split(/[\\/]/).pop();
      }
    }
    for (const group of groups) for (const control of group.controls) {
      control.checked = group.enabled;
      control.disabled = false;
    }
  }
  for (const group of groups) for (const control of group.controls) control.addEventListener('change', () => {
    group.enabled = control.checked;
    try { window.localStorage.setItem(group.key, String(group.enabled)); } catch { /* Optional persistence. */ }
    apply();
  });
  // data-full/data-name identify the same map in viewer history in both modes.
  apply();
})();
