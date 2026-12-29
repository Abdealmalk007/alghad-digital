const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert=require('node:assert/strict');
const base='http://127.0.0.1:8764';
(async()=>{const b=await chromium.launch({channel:'chrome'});let fails=[];try{
for(const route of ['/','/en/','/programs/','/en/programs/','/news/','/en/news/'])for(const width of [400,662,1440])for(const theme of ['light','dark']){
const p=await b.newPage({viewport:{width,height:950},colorScheme:theme,serviceWorkers:'block'});
let release;const gate=new Promise(r=>release=r);
await p.route('**/*',async r=>{const u=new URL(r.request().url());if(u.origin!==base)return r.abort();if(u.pathname==='/assets/site-search.js')await gate;return r.continue()});
const loaded=p.goto(base+route,{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>document.querySelector('header .v8-navigation.v8-ready'));await p.evaluate(()=>document.fonts.ready);
const snapshot=()=>p.evaluate(()=>{let q=s=>document.querySelector(s),rect=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(x=>Math.round(x))},vis=e=>e&&!!e.getClientRects().length&&getComputedStyle(e).visibility==='visible';let h=q('header'),wa=q('.protech-whatsapp-float');let search=q('#sitewide-search-trigger')||q('header .v8-search-button');return {head:rect(h),toggle:rect(q('.v8-mobile-toggle')),contact:rect(q('.quick-contact')),switch:Array.from(h.querySelectorAll('a[hreflang]')).filter(vis).map(rect),search:rect(search),searchVisible:vis(search),wa:wa?getComputedStyle(wa).position:null,waVisible:vis(wa),overflow:document.documentElement.scrollWidth-innerWidth}});
const before=await snapshot();release();await loaded;await p.waitForSelector('#sitewide-search-trigger',{state:'attached'});const decline=p.locator('.protech-analytics-choice.decline');if(await decline.isVisible())await decline.click();await p.evaluate(()=>document.fonts.ready);
const after=await snapshot();const name=route+' '+width+' '+theme;
if(before.switch.length!==1||after.switch.length!==1)fails.push(name+' duplicate language controls '+after.switch.length);
if(after.wa==='fixed'||after.wa==='absolute')fails.push(name+' floating WhatsApp '+after.wa);
if(before.search.some((x,i)=>Math.abs(x-after.search[i])>2)||before.head.some((x,i)=>Math.abs(x-after.head[i])>2)||before.switch.length!==after.switch.length||before.switch.some((r,i)=>r.some((x,j)=>Math.abs(x-after.switch[i][j])>2)))fails.push(name+' header shift '+JSON.stringify({before,after}));
if(after.overflow>1)fails.push(name+' horizontal overflow '+after.overflow);
if(width<=760){const toggle=p.locator('.v8-mobile-toggle');await toggle.focus();await p.keyboard.press('Enter');if(await toggle.getAttribute('aria-expanded')!=='true')fails.push(name+' menu did not open');await p.keyboard.press('Tab');await p.keyboard.press('Escape');if(await toggle.getAttribute('aria-expanded')!=='false'||!(await toggle.evaluate(el=>el===document.activeElement)))fails.push(name+' escape focus');}
const trigger=p.locator('#sitewide-search-trigger');if(await trigger.isVisible()){await trigger.focus();await p.keyboard.press('Enter');if(!(await p.locator('#sitewide-search-layer').isVisible()))fails.push(name+' search not open');if(await p.locator('.protech-whatsapp-float').isVisible())fails.push(name+' WhatsApp covers search dialog');await p.keyboard.press('Escape');if(await p.locator('#sitewide-search-layer').isVisible()||!(await trigger.evaluate(el=>el===document.activeElement)))fails.push(name+' search focus');}
console.log(name,JSON.stringify({before,after}));if(['verified','final'].includes(process.argv[2]))await p.screenshot({path:'../../outputs/omar-'+process.argv[2]+'-'+(route.replaceAll('/','')||'home')+'-'+width+'-'+theme+'.png'});await p.close();}
}finally{await b.close()}console.log('FAILURES',JSON.stringify(fails));if(fails.length)process.exitCode=1;})().catch(e=>{console.error(e);process.exitCode=2})
