// Shared search, visibility and entry-local history for every catalogue.
window.annoGalleryCatalog = {
  normalise(value, language = 'de-CH') { return String(value).toLocaleLowerCase(language); },
  matchesText(card, query, language = 'de-CH') {
    return this.normalise((card.dataset.search || '') + ' ' + galleryI18n.searchText(card), language)
      .includes(this.normalise(query, language));
  },
  filter(cards, predicate) {
    let shown = 0;
    for (const card of cards) { card.hidden = !predicate(card); if (!card.hidden) shown++; }
    return shown;
  },
  readState(key) {
    try { const saved = window.history.state?.[key]; return saved?.version === 1 ? saved : null; }
    catch { return null; }
  },
  saveState(key, values) {
    try { window.history.replaceState({...window.history.state, [key]: {version: 1, ...values}}, ''); }
    catch { /* Filtering remains usable with blocked history access. */ }
  }
};
