const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const common = fs.readFileSync(path.join(root, 'templates/gallery_catalog.js'), 'utf8');
const runtime = fs.readFileSync(path.join(root, 'templates/stamp_catalog.js'), 'utf8');

function environment(game) {
  const element = id => ({id, value: '', checked: false, listeners: {},
    addEventListener(type, fn) { this.listeners[type] = fn; }});
  const ids = game === 'anno117' ? ['ceres', 'cdlc'] : ['dlc', 'tractor', 'silo', 'electricity', 'townhall', 'tradeunion'];
  const nodes = Object.fromEntries(['search', 'region', 'folder', 'count', 'empty', ...ids,
    ...(game === 'anno1800' ? ['geometry'] : [])].map(id => [id, element(id)]));
  const rows = [
    {name: 'Bakery & More', region: 'A', folder: '', ceres: 'no', cdlc: 'no', dlc: 'no', packs: '',
      tractor: 'no', silo: 'no', electricity: 'none', townhall: 'no', tradeunion: 'no', powerplant: '0', geometry: '0'},
    {name: 'Farm', region: 'A', folder: 'Mine', ceres: 'yes', cdlc: 'yes', dlc: 'yes', packs: 'cdlc02',
      tractor: 'yes', silo: 'yes', electricity: 'optional', townhall: 'yes', tradeunion: 'no', powerplant: '0', geometry: '0'},
    {name: 'Unknown', region: 'B', folder: 'Mine', ceres: 'unknown', cdlc: 'unknown', dlc: 'unknown', packs: '',
      tractor: 'unknown', silo: 'unknown', electricity: 'unknown', townhall: 'unknown', tradeunion: 'unknown', powerplant: '1', geometry: '1'}
  ].map(dataset => ({dataset: {...dataset, search: dataset.name}, hidden: false, details: {open: true}}));
  nodes.folder.replaceChildren = function(option) { this.options = [option]; this.value = ''; };
  nodes.folder.add = function(option) { this.options.push(option); };
  const document = {body: {dataset: {game}}, listeners: {},
    querySelector(selector) { return nodes[selector.slice(1)] || null; },
    querySelectorAll(selector) { return selector === '.card' ? rows : [nodes.region, nodes.folder, ...ids.map(id => nodes[id])]; },
    addEventListener(type, fn) { this.listeners[type] = fn; }};
  const galleryI18n = {language: 'de', searchText(card) {
    return card.dataset.name === 'Farm' ? (this.language === 'de' ? 'Bauernhof' : 'Farmhouse') : '';
  }, t(key, values = {}) { return key === 'stamp.count' || key === 'stamp.count117' ? `${values.shown}/${values.total}` : `${this.language}:${key}`; }};
  const window = {};
  function Option(text, value) { this.text = text; this.value = value; }
  vm.runInNewContext(common + runtime, {document, window, galleryI18n, Option});
  return {nodes, rows, galleryI18n, document,
    set(id, value) { nodes[id].value = value; nodes[id].listeners[id === 'search' ? 'input' : 'change'](); },
    visible() { return rows.filter(row => !row.hidden).map(row => row.dataset.name); }};
}

for (const game of ['anno117', 'anno1800']) {
  test(`${game}: shared search, exact folder/region and language changes preserve filters and details`, () => {
    const e = environment(game);
    assert.equal(e.nodes.count.textContent, '3/3');
    e.set('folder', '__root__');
    assert.deepEqual(e.visible(), ['Bakery & More']);
    e.set('folder', 'Mine'); e.set('region', 'B');
    assert.deepEqual(e.visible(), ['Unknown']);
    e.set('region', 'A'); e.set('search', 'bauernhof');
    assert.deepEqual(e.visible(), ['Farm']);
    e.galleryI18n.language = 'en'; e.document.listeners.gallerylanguagechange();
    assert.equal(e.nodes.folder.value, 'Mine');
    assert.equal(e.nodes.region.value, 'A');
    assert.equal(e.nodes.search.value, 'bauernhof');
    assert.equal(e.nodes.empty.hidden, false);
    e.set('search', 'farmhouse');
    assert.deepEqual(e.visible(), ['Farm']);
    assert.ok(e.rows.every(row => row.details.open));
    e.set('region', 'B'); e.set('folder', ''); e.set('search', 'missing');
    assert.equal(e.nodes.count.textContent, '0/3');
    assert.equal(e.nodes.empty.hidden, false);
  });
}

test('117 retains independent Ceres, cosmetic requirement and exact CDLC pack filters', () => {
  const e = environment('anno117');
  e.set('ceres', 'yes'); e.set('cdlc', 'cdlc02');
  assert.deepEqual(e.visible(), ['Farm']);
  e.set('cdlc', 'unknown'); assert.deepEqual(e.visible(), []);
  e.set('ceres', 'unknown'); assert.deepEqual(e.visible(), ['Unknown']);
  e.set('ceres', ''); e.set('cdlc', 'no'); assert.deepEqual(e.visible(), ['Bakery & More']);
});

test('1800 combines DLC, geometry, civic and technology filters without treating optional power as required', () => {
  const e = environment('anno1800');
  e.set('dlc', 'cosmetic'); e.set('tractor', 'yes'); e.set('silo', 'yes'); e.set('townhall', 'yes');
  e.set('electricity', 'consumers'); assert.deepEqual(e.visible(), ['Farm']);
  e.set('electricity', 'required'); assert.deepEqual(e.visible(), []);
  e.set('electricity', 'optional'); assert.deepEqual(e.visible(), ['Farm']);
  for (const id of ['dlc', 'tractor', 'silo', 'townhall']) e.set(id, '');
  e.set('electricity', 'powerplant'); assert.deepEqual(e.visible(), ['Unknown']);
  e.nodes.geometry.checked = true; e.nodes.geometry.listeners.change(); assert.deepEqual(e.visible(), []);
  e.nodes.geometry.checked = false; e.nodes.geometry.listeners.change();
  e.set('electricity', ''); e.set('tradeunion', 'unknown'); assert.deepEqual(e.visible(), ['Unknown']);
});

test('all five snapshots embed the shared catalogue utilities; stamp runtimes have one canonical implementation', () => {
  for (const [game, kind] of [['anno117', 'maps'], ['anno1800', 'maps'], ['anno1404', 'maps'], ['anno117', 'stamps'], ['anno1800', 'stamps']]) {
    const page = fs.readFileSync(path.join(root, 'site', game, kind, 'index.html'), 'utf8');
    const scripts = [...page.matchAll(/<script id="gallery-catalog">([\s\S]*?)<\/script>/g)];
    assert.equal(scripts.length, 1);
    assert.equal(scripts[0][1], common);
    if (kind === 'maps') assert.equal(page.match(/<script id="map-catalog-runtime">([\s\S]*?)<\/script>/)[1], fs.readFileSync(path.join(root, 'templates/map_catalog.js'), 'utf8'));
    if (kind === 'stamps') assert.equal(page.match(/<script id="stamp-catalog-runtime">([\s\S]*?)<\/script>/)[1], runtime);
  }
});
