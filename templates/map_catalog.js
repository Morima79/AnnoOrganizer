(() => {
  'use strict';
  const query = document.querySelector('#query'), edition = document.querySelector('#edition');
  const grid = Boolean(edition), category = edition || document.querySelector('#mode');
  const sort = document.querySelector('#sort'), count = document.querySelector('#count');
  const container = document.querySelector(grid ? '#cards' : '#variants');
  if (!query || !category || !container) return;
  const catalog = window.annoGalleryCatalog, cards = [...container.querySelectorAll('article')];
  const profiles = new Map(cards.map(card => [card, JSON.parse(card.dataset.profiles)]));
  const backs = document.querySelectorAll(grid ? '.back' : '[data-back-to-profiles]');
  const links = [...document.querySelectorAll(grid ? '[data-profile]' : '[data-profile-filter]')];
  const ranking = document.querySelector(grid ? '#rangliste' : '#profile-ranking');
  const controls = document.querySelector(grid ? '#filter' : '#variant-filters');
  const historyKey = grid ? 'annoMap1404' : 'annoMapCatalog', categoryKey = grid ? 'edition' : 'mode';
  const sorts = grid ? ['timestamp', 'oldest', 'time', 'seed'] : ['latest', 'variant', 'first', 'totalTime'];
  let selectedProfile = null, returnLink = null;
  const profileName = link => grid ? link.dataset.profile : link.dataset.profileFilter;
  function restoreState() {
    const saved = catalog.readState(historyKey);
    if (!saved) return;
    if (typeof saved.query === 'string') query.value = saved.query;
    if (typeof saved[categoryKey] === 'string') category.value = saved[categoryKey];
    if (sorts.includes(saved.sort)) sort.value = saved.sort;
    selectedProfile = typeof saved.profile === 'string' && cards.some(card => profiles.get(card).includes(saved.profile)) ? saved.profile : null;
    returnLink = links.find(link => profileName(link) === selectedProfile) || null;
  }
  function compare(a, b) {
    const key = sort.value;
    if (key === 'variant') return Number(a.dataset.seed) - Number(b.dataset.seed) || Number(a.dataset.variant) - Number(b.dataset.variant);
    const direction = ['first', 'oldest', 'seed'].includes(key) ? 1 : -1;
    return direction * (Number(a.dataset[key]) - Number(b.dataset[key])) || (grid ? 0 : Number(a.dataset.variant) - Number(b.dataset.variant));
  }
  function refresh() {
    const search = catalog.normalise(query.value.trim());
    const shown = catalog.filter(cards, card => {
      const names = profiles.get(card);
      if (grid) return (!selectedProfile || names.includes(selectedProfile)) &&
        (!category.value || JSON.parse(card.dataset.editions).includes(category.value)) && catalog.matchesText(card, search);
      const hit = selectedProfile !== null ? names.includes(selectedProfile) : /^\d+$/.test(search)
        ? card.dataset.seed === search : names.some(name => catalog.normalise(name).includes(search)) || search === '';
      return hit && (!category.value || card.dataset.mode === category.value);
    });
    container.append(...[...cards].sort(compare));
    for (const button of backs) button.hidden = selectedProfile === null;
    count.textContent = galleryI18n.t('map.count', {shown, total: cards.length}) + (grid && selectedProfile ? ' · ' + selectedProfile : '');
    catalog.saveState(historyKey, {query: query.value, [categoryKey]: category.value, sort: sort.value, profile: selectedProfile});
  }
  function showCards() { refresh(); query.focus({preventScroll: true}); controls.scrollIntoView({block: 'start'}); }
  query.addEventListener('input', () => { if (!grid) selectedProfile = null; refresh(); });
  category.addEventListener(grid ? 'input' : 'change', refresh);
  sort.addEventListener(grid ? 'input' : 'change', refresh);
  for (const link of links) link.addEventListener('click', event => {
    event.preventDefault(); selectedProfile = profileName(link); returnLink = link;
    query.value = grid ? '' : selectedProfile; category.value = ''; showCards();
  });
  for (const button of backs) button.addEventListener('click', () => {
    selectedProfile = null; query.value = ''; category.value = ''; refresh(); ranking.open = true;
    (returnLink || ranking.querySelector('summary')).focus({preventScroll: true}); ranking.scrollIntoView({block: 'start'}); returnLink = null;
  });
  for (const button of document.querySelectorAll('[data-filter]')) button.addEventListener('click', () => {
    selectedProfile = null; query.value = button.dataset.filter; category.value = ''; showCards();
  });
  document.addEventListener('gallerylanguagechange', refresh);
  window.addEventListener('pageshow', () => { restoreState(); refresh(); });
  restoreState(); refresh();
})();
