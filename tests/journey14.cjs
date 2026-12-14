const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch({channel:'chrome'});
try{for(const width of [390,1440])for(const en of ['', 'en/']){
const p=await b.newPage({viewport:{width,height:830},isMobile:width<500,hasTouch:width<500,serviceWorkers:'block'});
await p.route('**/*',r=>{let u=new URL(r.request().url()),file=path.resolve('.'+u.pathname.replace(/\/$/,'/index.html'));return u.hostname==='localhost'&&file.startsWith(process.cwd()+path.sep)&&fs.existsSync(file)?r.fulfill({path:file}):r.abort()});
p.setDefaultTimeout(12000);
const base='http://localhost/'+en;
await p.goto(base); await p.locator('.protech-analytics-choice.decline').click();
await p.locator('a:visible').evaluateAll((links,url)=>{
 const a=links.find(x=>x.href===url); if(!a)throw Error(url); a.click()
},base+'programs/');
await p.waitForURL(base+'programs/');
const q=p.locator('#program-query'), cards=p.locator('main .directory-card:visible,main .en-product-card:visible');
let out=[];for(const term of ['astool','أسطول','fleet','hr','الموارد البشرية','masareef','مصاريف','smart excel','SmartExcelAnalyzer']){
await q.fill(term,{timeout:3000});out.push(await cards.count())}
console.log(width,en,out.join(','));const assert=require('node:assert/strict');
assert.deepEqual(out,Array(9).fill(1));
await q.fill('masareef');
await p.locator('#program-downloadable').check();
assert.equal(await cards.count(),1);
const apk=cards.locator('a[href$=".apk"]');
assert.ok(await apk.isVisible());
assert.equal(await apk.getAttribute('href'), 'https://github.com/Abdealmalk007/MasareefPlus/releases/download/v2.0.1/MasareefPlus.apk');
await p.locator('.alghad-page-share').first().click();
await p.locator('dialog.alghad-share-panel[open]').waitFor();
const shared = await p.locator('.alghad-share-primary a').evaluateAll(as=>as.map(a=>decodeURIComponent(a.href)));
assert.ok(shared.some(url=>url.includes('alghad.digital/'+en+'programs/')));
assert.equal(await p.locator('.alghad-share-networks a[href="https://www.youtube.com/"]').count(),1);
assert.equal(await p.locator('.alghad-share-networks a[href*="sharer"]').count(),0);
await p.keyboard.press('Escape');
await p.locator('#program-reset').click();
assert.equal(await cards.count(),14);
await p.route(base+'programs/',r=>{
 const html=fs.readFileSync(en+'programs/index.html','utf8');
 const card=html.match(/<article[^>]*class="(?:directory-card|en-product-card)"[^>]*>[\s\S]*?<\/article>/)[0];
 r.fulfill({contentType:'text/html',body:html.replace(card,card+card.replaceAll('Masareef Plus','JourneyFixture').replaceAll('masareef','journeyfixture'))})
});
await p.reload();await q.fill('JourneyFixture');assert.equal(await cards.count(),1);
await p.close()
}}finally{await b.close()}})()
