const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const root = require('node:path').join(__dirname,'..');
const load = f => fs.readFileSync(require('node:path').join(root,f),'utf8');
const sandbox={window:{}};
for(const f of ['assets/products.js','assets/downloads.js','assets/release-facts-data.js'])vm.runInNewContext(load(f),sandbox);
const {AL_GHAD_PRODUCTS,AL_GHAD_DOWNLOADS,AL_GHAD_RELEASE_FACTS}=sandbox.window;
const p=AL_GHAD_PRODUCTS.find(x=>x.id==='astool'), d=AL_GHAD_DOWNLOADS.astool, facts=AL_GHAD_RELEASE_FACTS.releases.astool;
const main=d.files.find(x=>x.recommended), portable=d.files.find(x=>!x.recommended);
for(const x of [p,d,facts])assert.equal(x.version,'0.1.0-beta.8');
assert.equal(d.files.filter(x=>x.recommended).length,1);
assert.ok(main.url.endsWith('/ASTOOL-0.1.0-beta.8-Setup-Windows-11-x64.exe'));
assert.ok(portable.url.endsWith('/ASTOOL-0.1.0-beta.8-Portable-Windows-11-x64.zip'));
assert.ok(d.legacy_url.endsWith('/ASTOOL-0.1.0-beta.6-Windows-x64.zip'));
assert.equal(main.bytes,42383852);
assert.equal(d.checksum,main.url+'.sha256');
assert.equal(facts.assets.find(x=>x.recommended).sha256,'b54fda9e5287534184e0ba29bbeec8bf1ce59e9dbe81fe5e510ba0e80fb7c822');
for(const path of ['index.html','en/index.html','programs/index.html','en/programs/index.html','protech/index.html','en/protech/index.html']){
  const page=load(path);
  assert.ok(page.includes(main.url),path);
  assert.ok(!page.includes(d.legacy_url),path);
}
for(const path of ['programs/astool/index.html','en/programs/astool/index.html']){
  const page=load(path);
  assert.ok(page.includes('id="setup-beta8"') && page.includes('id="portable-beta8"'),path);
  assert.ok(page.includes(main.url) && page.includes(portable.url) && page.includes(d.legacy_url),path);
  assert.ok(page.indexOf(main.url)<page.indexOf(d.legacy_url),path);
  assert.ok(page.includes('"softwareVersion":"0.1.0-beta.8"'),path);
}
console.log('ASTOOL Beta 8 Setup direct on eight Arabic/English routes, portable and Beta 6 fallback verified');
