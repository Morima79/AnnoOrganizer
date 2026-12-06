/* Link saved island outlines, accessible island boxes and pointer resource lists. */
(() => {
  'use strict';
  for (const inventory of document.querySelectorAll('[data-island-inventory]')) {
    if (inventory.dataset.ready) continue;
    inventory.dataset.ready = 'true';
    const figure = inventory.closest('figure');
    const card = inventory.closest('article');
    const link = (figure || card)?.querySelector('a:has(img)');
    if (!link) continue;
    const host = figure?.closest('.maps') || link;
    let panel = card.querySelector('.island-resource-panel');
    if (!panel) {
      panel = document.createElement('details'); panel.className = 'island-resource-panel';
      const summary = document.createElement('summary');
      summary.dataset.i18n = 'islands.details';
      summary.textContent = window.galleryI18n?.t('islands.details') || 'Inseln & Ressourcen';
      panel.append(summary);
      if (figure) host.after(panel); else inventory.before(panel);
    }
    const layout = document.createElement('div'); layout.className = 'island-linked-layout';
    const column = document.createElement('div'); column.className = 'island-map-column';
    const map = document.createElement('div'); map.className = 'island-interactive-map';
    const filter = document.createElement('label'); filter.className = 'island-own-filter';
    const ownOnly = document.createElement('input'); ownOnly.type = 'checkbox';
    const filterText = document.createElement('span'); filterText.dataset.i18n = 'islands.ownOnly';
    filterText.textContent = window.galleryI18n?.t('islands.ownOnly') || 'Nur meine Inseln';
    filter.append(ownOnly, filterText);
    panel.append(layout); layout.append(column, inventory); column.append(map);
    const original = link.querySelector('img'), image = original.cloneNode(true);
    // Capture the unmarked PNG before the independent gallery ownership switch runs.
    image.setAttribute('src', link.dataset.baseSrc || link.getAttribute('href'));
    image.classList.add('island-interactive-image'); map.append(image);
    const caption = figure?.querySelector('figcaption');
    const regionName = caption?.querySelector('[data-i18n^="region."]');
    if (regionName) inventory.querySelector('h3').replaceChildren(regionName.cloneNode(true));
    else if (caption) inventory.querySelector('h3').replaceChildren(...[...caption.childNodes].map(node => node.cloneNode(true)));
    const enlarge = document.createElement('button'); enlarge.type = 'button'; enlarge.className = 'island-open-map';
    enlarge.dataset.i18n = 'islands.openMap';
    enlarge.textContent = window.galleryI18n?.t('islands.openMap') || 'Interaktive Karte vergrössern';
    const controls = document.createElement('div'); controls.className = 'island-map-controls';
    controls.append(enlarge, filter); column.append(controls);
    const tooltip = document.createElement('div'); tooltip.className = 'island-resource-tooltip'; tooltip.hidden = true;
    tooltip.setAttribute('role', 'tooltip'); map.append(tooltip);
    const size = JSON.parse(inventory.dataset.imageSize || '[]');
    const dialog = document.createElement('dialog'); dialog.className = 'island-map-dialog';
    const bar = document.createElement('div'); bar.className = 'island-map-dialog-bar';
    const title = document.createElement('strong'); title.dataset.i18n = 'islands.interactiveMap';
    const zoom = document.createElement('button'); zoom.type = 'button';
    const close = document.createElement('button'); close.type = 'button'; close.dataset.i18n = 'stamp.close';
    close.autofocus = true;
    const canvas = document.createElement('div'); canvas.className = 'island-map-dialog-canvas';
    bar.append(title, zoom, close); dialog.append(bar, canvas); document.body.append(dialog);
    let placeholder = null, originalSize = false;
    function updateDialogLabels() {
      title.textContent = window.galleryI18n?.t('islands.interactiveMap') || 'Interaktive Karte';
      dialog.setAttribute('aria-label', title.textContent);
      close.textContent = window.galleryI18n?.t('stamp.close') || 'Schliessen';
      zoom.dataset.i18n = originalSize ? 'viewer.fit' : 'viewer.originalSize';
      zoom.textContent = window.galleryI18n?.t(zoom.dataset.i18n) || zoom.dataset.i18n;
      zoom.setAttribute('aria-pressed', String(originalSize));
    }
    updateDialogLabels();
    enlarge.addEventListener('click', () => {
      tooltip.hidden = true;
      placeholder = document.createElement('div');
      placeholder.style.height = map.getBoundingClientRect().height+'px';
      map.before(placeholder); canvas.append(map);
      originalSize = false; map.style.width = ''; updateDialogLabels();
      dialog.showModal(); canvas.scrollTop = canvas.scrollLeft = 0;
    });
    zoom.addEventListener('click', () => {
      originalSize = !originalSize;
      map.style.width = originalSize ? (size[0] || image.naturalWidth)+'px' : '';
      tooltip.hidden = true; updateDialogLabels();
    });
    close.addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
    dialog.addEventListener('close', () => {
      tooltip.hidden = true; map.style.width = '';
      placeholder?.replaceWith(map); placeholder = null;
      enlarge.focus({preventScroll: true});
    });
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.classList.add('island-map-overlay'); svg.setAttribute('aria-hidden', 'true');
    if (size.length === 2) svg.setAttribute('viewBox', `0 0 ${size[0]} ${size[1]}`);
    map.append(svg);
    const entries = [...inventory.querySelectorAll('[data-island-entry]')];
    const polygons = new Map(), pins = new Map();
    const count = inventory.querySelector('.island-inventory-heading>span');
    const originalCount = [...count.childNodes];
    const empty = document.createElement('p'); empty.dataset.i18n = 'islands.noOwned';
    empty.textContent = window.galleryI18n?.t('islands.noOwned') || 'Keine eigenen Inseln in dieser Region.';
    empty.hidden = true; inventory.querySelector('.island-boxes').after(empty);
    function applyOwnFilter() {
      tooltip.hidden = true;
      let visible = 0;
      const resources = new Set();
      const identity = resource => resource.dataset.resource + ':' + Boolean(resource.querySelector('.is-seeded'));
      for (const entry of entries) {
        const hidden = ownOnly.checked && entry.dataset.own !== 'true';
        entry.hidden = hidden;
        const polygon = polygons.get(entry), pin = pins.get(entry);
        if (polygon) polygon.style.display = hidden ? 'none' : '';
        if (pin) pin.hidden = hidden;
        if (hidden) {
          entry.classList.remove('is-selected'); polygon?.classList.remove('is-selected');
          entry.querySelector('.island-select').setAttribute('aria-pressed', 'false');
        } else {
          visible++;
          for (const resource of entry.querySelectorAll('.island-resource-body .named-resource')) resources.add(identity(resource));
        }
      }
      empty.hidden = !ownOnly.checked || visible > 0;
      if (ownOnly.checked) {
        const text = document.createElement('span'); text.dataset.i18n = 'islands.count.owned';
        text.dataset.i18nParams = JSON.stringify({count: visible});
        text.textContent = window.galleryI18n?.t('islands.count.owned', {count: visible}) || `${visible} eigene Inseln`;
        count.replaceChildren(text);
      } else {
        count.replaceChildren(...originalCount);
        for (const label of count.querySelectorAll('[data-i18n]')) {
          label.textContent = window.galleryI18n?.t(label.dataset.i18n, JSON.parse(label.dataset.i18nParams || '{}')) || label.textContent;
        }
      }
      const overview = inventory.querySelector('.island-region-summary');
      if (overview) {
        for (const resource of overview.querySelectorAll('.named-resource')) resource.hidden = ownOnly.checked && !resources.has(identity(resource));
        for (const group of overview.querySelectorAll('.island-resource-group')) group.hidden = ![...group.querySelectorAll('.named-resource')].some(r => !r.hidden);
        overview.hidden = ownOnly.checked && visible === 0;
      }
    }
    ownOnly.addEventListener('change', applyOwnFilter);
    function select(entry) {
      for (const box of entries) {
        const active = box === entry;
        box.classList.toggle('is-selected', active);
        box.querySelector('.island-select').setAttribute('aria-pressed', String(active));
        polygons.get(box)?.classList.toggle('is-selected', active);
      }
    }
    function position(event, target) {
      const bounds = map.getBoundingClientRect(), anchor = target.getBoundingClientRect();
      const pointer = event && Number.isFinite(event.clientX) && event.type !== 'focus';
      const x = (pointer ? event.clientX : anchor.right) - bounds.left;
      const y = (pointer ? event.clientY : anchor.bottom) - bounds.top;
      const gap = 14, edge = 8, width = tooltip.offsetWidth, height = tooltip.offsetHeight;
      let left = x + gap, top = y + gap;
      if (left + width > bounds.width - edge) left = x - gap - width;
      if (top + height > bounds.height - edge) top = y - gap - height;
      tooltip.style.left = Math.max(edge, Math.min(left, bounds.width-width-edge))+'px';
      tooltip.style.top = Math.max(edge, Math.min(top, bounds.height-height-edge))+'px';
    }
    function show(entry, event, target) {
      const list = document.createElement('ul');
      for (const resource of entry.querySelectorAll('.island-resource-body .named-resource, .island-resource-body .island-empty-resources')) {
        const item = document.createElement('li'); item.append(resource.cloneNode(true)); list.append(item);
      }
      tooltip.replaceChildren(list); tooltip.hidden = !list.children.length;
      position(event, target);
    }
    for (const entry of entries) {
      const button = entry.querySelector('.island-select'), toggle = entry.querySelector('.island-collapse');
      const body = entry.querySelector('.island-resource-body');
      const setClosed = closed => {
        entry.classList.toggle('is-collapsed', closed); body.hidden = closed;
        toggle.setAttribute('aria-expanded', String(!closed)); toggle.textContent = closed ? '\u2304' : '\u2303';
        const key = closed ? 'islands.expand' : 'islands.collapse'; toggle.dataset.i18nAriaLabel = key;
        toggle.setAttribute('aria-label', window.galleryI18n?.t(key) || (closed ? 'Insel ausklappen' : 'Insel einklappen'));
      };
      setClosed(true);
      entry.addEventListener('click', event => {
        if (!event.target.closest('.island-collapse')) select(entry);
      });
      toggle.addEventListener('click', () => setClosed(!body.hidden));
      const points = JSON.parse(entry.dataset.polygon || '[]');
      if (points.length < 3 || size.length !== 2) continue;
      const polygon = document.createElementNS(svg.namespaceURI, 'polygon');
      polygon.setAttribute('points', points.map(p => p.join(',')).join(' ')); svg.append(polygon); polygons.set(entry, polygon);
      const pin = document.createElement('button'); pin.type = 'button'; pin.className = 'island-map-pin';
      const center = [0, 1].map(axis => points.reduce((sum, p) => sum+p[axis], 0)/points.length);
      pin.style.left = (100*center[0]/size[0])+'%'; pin.style.top = (100*center[1]/size[1])+'%';
      pin.textContent = entry.dataset.islandEntry;
      pin.setAttribute('aria-label', button.innerText.trim()); map.append(pin);
      pins.set(entry, pin);
      for (const target of [polygon, pin]) {
        target.addEventListener('click', event => { event.preventDefault(); event.stopPropagation(); select(entry); });
        target.addEventListener('pointerenter', event => show(entry, event, target));
        target.addEventListener('pointermove', event => { if (!tooltip.hidden) position(event, target); });
        target.addEventListener('pointerleave', () => { tooltip.hidden = true; });
      }
      pin.addEventListener('focus', event => show(entry, event, pin));
      pin.addEventListener('blur', () => { tooltip.hidden = true; });
    }
    map.addEventListener('keydown', event => { if (event.key === 'Escape') tooltip.hidden = true; });
    document.addEventListener('gallerylanguagechange', () => {
      applyOwnFilter();
      updateDialogLabels();
      tooltip.hidden = true;
      for (const [entry, pin] of pins) pin.setAttribute('aria-label', entry.querySelector('.island-select').innerText.trim());
    });
  }
})();
