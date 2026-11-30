(() => {
  'use strict';
  const viewer = document.querySelector('#viewer');
  if (!viewer) return;
  const previews = [...document.querySelectorAll('.preview, [data-map-preview]')];
  const historyKey = viewer.dataset?.historyKey || 'annoStampViewer';
  let restoring = false;

  // Both stamp exporters use this one dialog implementation; maps keep their ownership-aware viewer.
  if (historyKey === 'annoStampViewer' && typeof viewer.showModal === 'function') {
    const full = document.querySelector('#full');
    const title = document.querySelector('#modalname');
    const download = document.querySelector('#download');
    for (const preview of previews) preview.addEventListener('click', () => {
      full.src = preview.dataset.full;
      full.alt = galleryI18n.t('stamp.alt', {name: preview.dataset.name});
      full.classList.remove('zoomed');
      title.textContent = preview.dataset.name;
      download.href = preview.dataset.full;
      download.download = preview.dataset.name + '.png';
      viewer.showModal();
    });
    document.querySelector('#close').addEventListener('click', () => viewer.close());
    full.addEventListener('click', () => full.classList.toggle('zoomed'));
    viewer.addEventListener('click', event => { if (event.target === viewer) viewer.close(); });
    document.addEventListener('gallerylanguagechange', () => {
      if (full.getAttribute('src')) full.alt = galleryI18n.t('stamp.alt', {name: title.textContent});
    });
  }

  function savedViewer() {
    try { return window.history.state?.[historyKey]; }
    catch { return null; }
  }

  for (const preview of previews) {
    // Opening runs first; the shared history layer then records the selected image.
    preview.addEventListener('click', () => {
      if (restoring || !viewer.open) return;
      try {
        window.history.pushState({...window.history.state, [historyKey]: {
          version: 1, source: preview.dataset.full, name: preview.dataset.name
        }}, '');
      } catch { /* The existing dialog remains usable with blocked history access. */ }
    });
  }

  viewer.addEventListener('close', () => {
    if (!viewer.open && savedViewer()?.version === 1) {
      try { window.history.back(); }
      catch { /* Closing the dialog must still work when navigation is blocked. */ }
    }
  });

  function restoreViewer() {
    const saved = savedViewer();
    const preview = saved?.version === 1 && previews.find(button =>
      button.dataset.full === saved.source && button.dataset.name === saved.name);
    if (preview) {
      if (viewer.open) return;
      restoring = true;
      try { preview.click(); }
      finally { restoring = false; }
    } else if (viewer.open) {
      viewer.close();
    }
  }

  window.addEventListener('popstate', restoreViewer);
  window.addEventListener('pageshow', restoreViewer);
  restoreViewer();
})();
