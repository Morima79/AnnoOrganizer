const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {runInNewContext} = require('node:vm');

test('shared return control follows scroll position and restored page position', () => {
  const control = {hidden: true};
  const handlers = {};
  const window = {scrollY: 0, addEventListener: (name, handler) => {handlers[name] = handler;}};
  const document = {querySelector: () => control};
  runInNewContext(readFileSync('templates/gallery_scroll_top.js', 'utf8'), {window, document});
  assert.equal(control.hidden, true);
  window.scrollY = 600;
  handlers.scroll();
  assert.equal(control.hidden, false);
  window.scrollY = 0;
  handlers.scroll();
  assert.equal(control.hidden, true);
  window.scrollY = 450;
  handlers.pageshow();
  assert.equal(control.hidden, false);
});
