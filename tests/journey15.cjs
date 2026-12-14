'use strict';
// Run from repository root with Node 22+, playwright-core and Chrome.
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function check(browser, width, lang, failure = '') {
  const page = await browser.newPage({
    viewport: { width, height: 830 }, isMobile: width < 500,
    hasTouch: width < 500, serviceWorkers: 'block'
  });
  page.setDefaultTimeout(10000);
  const events = [];
  let start, end;
  await page.route('**/*', async route => {
    const url = new URL(route.request().url());
    const file = path.resolve('.' + url.pathname.replace(/\/$/, '/index.html'));
    if (url.origin !== 'http://localhost' || !file.startsWith(process.cwd() + path.sep)
        || !fs.existsSync(file)) return route.abort();
    if (process.env.JOURNEY_BASELINE && url.pathname === '/assets/site-search.js') {
      const body = require('node:child_process').execFileSync('git', ['show', process.env.JOURNEY_BASELINE + ':assets/site-search.js']);
      return route.fulfill({body, contentType:'application/javascript'});
    }
    const key = url.pathname.endsWith('/site-search-index.js') ? 'main'
      : url.pathname.endsWith('/search-data.js') ? 'hub' : '';
    if (key) {
      start ??= Date.now();
      events.push(key);
      await wait(200);
      end = Date.now();
      events.push(key + '-end');
      if (failure === key && events.filter(x => x === key).length === 1) return route.abort();
    }
    return route.fulfill({ path: file });
  });
  await page.goto('http://localhost/' + lang);
  await page.locator('.protech-analytics-choice.decline').click();
  assert.deepEqual(events, []);
  await page.keyboard.press('Control+k');
  const field = page.locator('.sitewide-search-input');
  if (failure === 'main') {
    await page.waitForFunction(() => !document.querySelector('.sitewide-search-count').textContent);
    await page.keyboard.press('Escape');
    await page.keyboard.press('Control+k');
  }
  await field.fill('astool');
  const first = page.locator('.sitewide-search-list a').first();
  await first.waitFor();
  const previous = await first.getAttribute('href');
  const target = await field.evaluate(input => {
    let selected = null;
    document.addEventListener('click', event => {
      selected = event.target.closest('a')?.getAttribute('href');
      event.preventDefault();
    }, { capture: true, once: true });
    input.value = 'Masareef Plus';
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
    return selected;
  });
  console.log(width, lang || 'ar', failure, events.join(','), end - start, previous, target);
  if (!process.env.JOURNEY_BASELINE) {
    assert.equal(previous, '/' + lang + 'programs/astool/');
    await field.fill('مصاريف بلس');
    await page.waitForFunction(() => document.querySelector('.sitewide-search-list a')?.textContent.includes('مصاريف'));
    assert.equal(await first.getAttribute('href'), '/programs/masareef/');
    assert.equal(await page.locator('.sitewide-search-list a[href="/programs/masareef/"]').count(), 1);
    const stale = await field.evaluate(input => {
      let clicked = false;
      document.addEventListener('click', e => { clicked = true; e.preventDefault(); }, { once: true });
      input.value = 'zzzzzz-no-product-424242';
      input.dispatchEvent(new Event('input', { bubbles: true }));
      input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
      return clicked;
    });
    assert.equal(stale, false);
    assert.match(target, /masareef/);
    assert.deepEqual(events.slice(0,2).sort(), ['hub','main']);
    if (!failure) {
      await field.fill('7-Zip');
      await page.locator('.sitewide-search-list a').filter({hasText:'7-Zip'}).first().waitFor();
    }
  }
  await page.close();
}
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    for (const width of [390,1440]) for (const lang of ['', 'en/']) await check(browser,width,lang);
    if (!process.env.JOURNEY_BASELINE) for (const failure of ['main','hub']) await check(browser,390,'',failure);
  } finally { await browser.close(); }
})();
