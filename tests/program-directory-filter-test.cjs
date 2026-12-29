/* Node 22+: exercise the existing DOM controller without browser dependencies. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const element = () => ({value: '', checked: false, hidden: true, listeners: {},
  addEventListener(event, handler) { this.listeners[event] = handler; },
  focus() { this.focused = true; }});
const controls = Object.fromEntries(['query', 'downloadable', 'platform', 'reset', 'results', 'empty'].map(id => ['program-' + id, element()]));
const toolbar = element();
// These are the real form controls in the static toolbar; results/empty are paragraphs.
const interactiveIds = ['program-query', 'program-downloadable', 'program-platform', 'program-reset'];
const interactive = interactiveIds.map(id => controls[id]);
interactive.forEach(el => { el.disabled = true; });
toolbar.querySelectorAll = selector => {
  assert.equal(selector, 'input:disabled,button:disabled,select:disabled');
  return interactive.filter(el => el.disabled);
};
assert.ok(interactive.every(el => el.disabled), 'Static controls start disabled until listeners are installed');
const cards = [
  ['أداة أندرويد', 'android', true],
  ['Reports Windows Android', 'windows android', true],
  ['Desktop preview', 'windows', false],
].map(([textContent, platforms, downloadable], index) => ({textContent, dataset: {platforms}, index,
  querySelectorAll() { return []; },
  querySelector(selector) { return selector === 'h2,h3' ? {after(row) { this.row = row; }} : downloadable ? {} : null; }}));
controls['program-platform'].value = 'all';
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../assets/program-directory.js'), 'utf8'), {document: {
  documentElement: {lang: 'ar'},
  createElement: () => ({append() {}}),
  querySelector: () => toolbar, getElementById: id => controls[id], querySelectorAll: () => cards,
}});
const visible = () => cards.filter(card => !card.hidden).map(card => card.index);
const change = (id, value, event = 'change') => {
  controls['program-' + id].value = value;
  controls['program-' + id].listeners[event]();
};
assert.equal(toolbar.hidden, false);
assert.ok(interactive.every(el => el.disabled === false), 'Controller enables all real form controls');
assert.equal(toolbar.querySelectorAll('input:disabled,button:disabled,select:disabled').length, 0);
assert.deepEqual(visible(), [0, 1, 2]);
change('platform', 'windows'); assert.deepEqual(visible(), [1, 2]);
controls['program-downloadable'].checked = true;
controls['program-downloadable'].listeners.change(); assert.deepEqual(visible(), [1]);
change('platform', 'android'); assert.deepEqual(visible(), [0, 1]);
change('query', 'اداة اندرويد', 'input'); assert.deepEqual(visible(), [0]);
change('query', 'android', 'input'); assert.deepEqual(visible(), [0, 1]);
change('query', 'zznomatch', 'input'); assert.deepEqual(visible(), []);
assert.equal(controls['program-empty'].hidden, false);
controls['program-reset'].listeners.click();
assert.deepEqual(visible(), [0, 1, 2]);
assert.equal(controls['program-platform'].value, 'all');
assert.equal(controls['program-query'].focused, true);
assert.equal(controls['program-results'].textContent, '3 / 3');
console.log('PROGRAM_FILTER_PASS default/all/windows/android/combined/arabic/empty/reset stable-order');
