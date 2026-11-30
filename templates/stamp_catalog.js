(() => {
  'use strict';
  const search = document.querySelector('#search'), region = document.querySelector('#region'), folder = document.querySelector('#folder');
  if (!search || !region || !folder) return;
  const catalog = window.annoGalleryCatalog;
  const cards = [...document.querySelectorAll('.card')];
  const filters = [...document.querySelectorAll('.controls select, .tech-controls select')].filter(element => element !== region && element !== folder);
  const geometry = document.querySelector('#geometry'), count = document.querySelector('#count'), empty = document.querySelector('#empty');
  const is117 = document.body.dataset.game === 'anno117';
  const regions = new Set(cards.map(card => card.dataset.region)).size;
  function folders() {
    const keep = folder.value;
    const values = [...new Set(cards.filter(card => !region.value || card.dataset.region === region.value).map(card => card.dataset.folder))]
      .sort((a, b) => a.localeCompare(b, galleryI18n.language, {numeric: true}));
    folder.replaceChildren(new Option(galleryI18n.t('filters.allFolders'), ''));
    for (const value of values) folder.add(new Option(value || galleryI18n.t('filters.rootFolder'), value || '__root__'));
    if ([...folder.options].some(option => option.value === keep)) folder.value = keep;
  }
  function matchesFilter(card, filter) {
    const value = filter.value;
    if (!value || card.dataset[filter.id] === value) return true;
    const packs = (card.dataset.packs || '').split(' ');
    if (filter.id === 'dlc' || filter.id === 'cdlc') return packs.includes(value) ||
      (filter.id === 'dlc' && value === 'cosmetic' && packs.some(pack => pack.startsWith('cdlc')));
    if (filter.id === 'electricity') return (value === 'consumers' && ['required', 'optional'].includes(card.dataset.electricity)) ||
      (value === 'powerplant' && card.dataset.powerplant === '1');
    return false;
  }
  function refresh() {
    const shown = catalog.filter(cards, card => (!region.value || card.dataset.region === region.value) &&
      (!folder.value || (folder.value === '__root__' ? !card.dataset.folder : card.dataset.folder === folder.value)) &&
      filters.every(filter => matchesFilter(card, filter)) && (!geometry?.checked || card.dataset.geometry === '0') &&
      catalog.matchesText(card, search.value, galleryI18n.language));
    const values = {shown, total: cards.length};
    if (is117) values.region = region.value || galleryI18n.t(regions === 1 ? 'stamp.regions.one' : 'stamp.regions', {count: regions});
    count.textContent = galleryI18n.t(is117 ? 'stamp.count117' : 'stamp.count', values);
    empty.hidden = shown !== 0;
  }
  search.addEventListener('input', refresh);
  region.addEventListener('change', () => { folders(); refresh(); });
  for (const filter of [folder, ...filters, ...(geometry ? [geometry] : [])]) filter.addEventListener('change', refresh);
  document.addEventListener('gallerylanguagechange', () => { folders(); refresh(); });
  folders(); refresh();
})();
