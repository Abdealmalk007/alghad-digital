const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),cp=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),chrome=process.env.CHROME_PATH||'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript','.svg':'image/svg+xml','.png':'image/png','.woff2':'font/woff2','.json':'application/json'};
const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!p.startsWith(root+path.sep)&&p!==root){res.writeHead(403);return res.end()}try{if(fs.statSync(p).isDirectory())p=path.join(p,'index.html');res.writeHead(200,{'Content-Type':mime[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(res)}catch{res.writeHead(404);res.end()}});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;
 const profile=fs.mkdtempSync(path.join(root,'qa-hub-browser-'));const browser=cp.spawn(chrome,['--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
 let ws;
 try{const file=path.join(profile,'DevToolsActivePort');for(let i=0;i<80&&!fs.existsSync(file);i++)await pause(250);assert.ok(fs.existsSync(file));
  let port='';for(let i=0;i<80&&!port;i++){try{port=fs.readFileSync(file,'utf8').split(/\r?\n/)[0]}catch(e){if(e.code!=='EBUSY'&&e.code!=='ENOENT')throw e}if(!port)await pause(250)}assert.ok(port);const pages=await(await fetch('http://127.0.0.1:'+port+'/json/list')).json();ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true})});
  let seq=0;const pending=new Map();ws.addEventListener('message',e=>{const d=JSON.parse(e.data);if(pending.has(d.id)){const [r,j]=pending.get(d.id);pending.delete(d.id);d.error?j(Error(JSON.stringify(d.error))):r(d.result)}});
  const call=(method,params={})=>new Promise((r,j)=>{const id=++seq;pending.set(id,[r,j]);ws.send(JSON.stringify({id,method,params}));setTimeout(()=>{if(pending.delete(id))j(Error('CDP timeout '+method))},15000).unref()});
  const ev=async expression=>{const v=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value};
  await call('Page.enable');

  for(const route of ['/','/en/','/software/','/en/software/linux/','/free-windows-tools/','/software/windows/','/software/linux/','/software/android/','/software/courses/','/en/software/courses/','/news/','/programs/hr/']){
   await call('Page.navigate',{url:base+route});
   let ready=false;for(let i=0;i<100;i++){await pause(100);ready=await ev('document.readyState==="complete" && !!document.querySelector(".v8-navigation.v8-ready") && !!document.querySelector("#sitewide-search-trigger")');if(ready)break}
   assert.ok(ready,route+' not ready');
   for(const width of [1440,390])for(const theme of ['light','dark']){
    await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width===390});
    const v=await ev('(()=>{window.AlghadTheme.set('+JSON.stringify(theme)+');const n=document.querySelector(".v8-navigation"),m=n.querySelector(".v8-mobile-toggle");if('+width+'===390 && !n.classList.contains("v8-open"))m.click();const links=[...n.querySelectorAll(".v8-nav-list > a")];const a=links[0],c=getComputedStyle(a),b=getComputedStyle(n);return {count:links.length,visible:links.every(x=>x.getClientRects().length>0),overflow:document.documentElement.scrollWidth>innerWidth+3,navOverflow:n.scrollWidth>n.clientWidth+3,theme:document.documentElement.dataset.v7Theme,more:n.querySelector(".v8-more").getClientRects().length>0}})()');
    assert.ok(v.count===10&&v.visible&&!v.overflow&&!v.navOverflow&&v.theme===theme&&v.more,route+' '+width+' '+theme+' '+JSON.stringify(v));
    if(width===390)await ev('document.querySelector(".v8-mobile-toggle").click()');
   }
   if(route==='/'||route==='/en/'){
    assert.equal(await ev('document.querySelectorAll(".v8-tile").length'),12);
    await ev('document.querySelector(".v8-portal-search").click()');
    await ev('(()=>{const i=document.querySelector(".sitewide-search-input");i.value="Ubuntu";i.dispatchEvent(new Event("input",{bubbles:true}));return true})()');
    let found=false;for(let i=0;i<80;i++){await pause(150);found=await ev('!!document.querySelector(".sitewide-search-list a[href$=\\"#app-ubuntu\\"]")');if(found)break}
    assert.ok(found,route+' global hub search failed');await ev('document.querySelector(".sitewide-search-close").click()');
   }

   if(route.includes('/software/courses/')){
    assert.equal(await ev('document.querySelectorAll(".hub-card").length'),24);
    const n=await ev('(()=>{const i=document.getElementById("hub-category");i.value="ai";i.dispatchEvent(new Event("change"));return document.querySelectorAll(".hub-card:not([hidden])").length})()');
    assert.equal(n,6);
    await ev('document.getElementById("hub-clear").click()');
    await ev('document.getElementById("sitewide-search-trigger").click()');
    await ev('(()=>{const i=document.querySelector(".sitewide-search-input");i.value="Harvard CS50";i.dispatchEvent(new Event("input",{bubbles:true}));return true})()');
    let found=false;for(let i=0;i<80;i++){await pause(100);found=await ev('!!document.querySelector(".sitewide-search-list a[href$=\\"#course-cs50ai\\"]")');if(found)break}
    assert.ok(found,route+' course search');await ev('document.querySelector(".sitewide-search-close").click()');
   }
   if(route.includes('/software/linux/')){
    assert.equal(await ev('document.querySelectorAll(".hub-group").length'),2);
    assert.equal(await ev('document.querySelector(".hub-group").querySelectorAll(".hub-card").length'),17);
    const result=await ev('(()=>{const i=document.getElementById("hub-search");i.value="Ubuntu";i.dispatchEvent(new Event("input"));return [...document.querySelectorAll(".hub-card:not([hidden])")].map(x=>x.dataset.id)})()');
    assert.ok(result.includes('ubuntu'));
    await ev('document.getElementById("hub-clear").click()');
   }
   if(route==='/software/windows/')assert.equal(await ev('document.querySelectorAll(".hub-card").length'),57);
   if(route==='/software/android/')assert.equal(await ev('document.querySelectorAll(".hub-card").length'),19);
   console.log('V8_BROWSER_ROUTE_PASS',route,'desktop/mobile light/dark');
  }
  console.log('V8_BROWSER_PASS routes=12 layouts=48 search=4');
 }finally{if(ws)ws.close();browser.kill();server.close();await pause(400);try{fs.rmSync(profile,{recursive:true,force:true})}catch{}}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
