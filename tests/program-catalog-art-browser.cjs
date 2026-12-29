const {productCount}=require('./catalog-expectations.cjs');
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



  // Approved catalog uses a proportional 16:9 cover frame at every viewport.
  // Test actual geometry, image availability, containment and complete inventory
  // in both languages. The retired 160px fixed-height media slot is not the spec.
  let verified=0;
  for(const [route,selector] of [['/programs/','.directory-program-art'],['/en/programs/','.en-product-image']]){
   await call('Page.navigate',{url:base+route});
   for(let i=0;i<100;i++){await pause(100);if(await ev('document.readyState==="complete" && !!document.querySelector('+JSON.stringify(selector)+')'))break}
   const count=await ev('document.querySelectorAll('+JSON.stringify(selector)+').length');
   assert.equal(count,productCount,route+' complete catalog cover inventory');
   for(const width of [1440,768,540,390])for(const theme of ['light','dark']){
    await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<=600});
    await ev('window.AlghadTheme.set('+JSON.stringify(theme)+')');
    const rows=await ev('(async()=>{const a=[...document.querySelectorAll('+JSON.stringify(selector)+')];for(const x of a){const im=x.querySelector("img");im.loading="eager";await im.decode()}return a.map(x=>{const im=x.querySelector("img"),r=im.getBoundingClientRect(),frame=x.getBoundingClientRect(),style=getComputedStyle(x);return {fw:frame.width,fh:frame.height,w:r.width,h:r.height,x:r.left,y:r.top,fx:frame.left,fy:frame.top,bL:parseFloat(style.borderLeftWidth),bR:parseFloat(style.borderRightWidth),bT:parseFloat(style.borderTopWidth),bB:parseFloat(style.borderBottomWidth),src:im.getAttribute("src"),natural:im.naturalWidth,naturalHeight:im.naturalHeight,fit:getComputedStyle(im).objectFit,link:x.getAttribute("href"),visible:r.width>0&&r.height>0}})})()');
    assert.equal(rows.length,productCount,route+' image count');
    for(const r of rows){
     const context=JSON.stringify({route,width,theme,...r});
     assert.ok(r.visible&&r.natural>0&&r.naturalHeight>0&&r.fit==='contain'&&r.link.endsWith('/'),context);
     assert.ok(Math.abs(r.fw/r.fh-16/9)<.06,context+' proportional 16:9 frame');
     assert.ok(Math.abs(r.w-(r.fw-r.bL-r.bR))<1&&Math.abs(r.h-(r.fh-r.bT-r.bB))<1,context+' image fills frame interior');
     assert.ok(Math.abs(r.x-r.fx-r.bL)<1&&Math.abs(r.y-r.fy-r.bT)<1,context+' image inside frame, no clipping');
    }
    if(width<=600){
     const columns=await ev('getComputedStyle(document.querySelector(".directory-grid,.en-grid")).gridTemplateColumns.trim().split(/\\s+/).length');
     assert.equal(columns,1,route+' one column on narrow viewport '+width);
    }
    verified+=rows.length;
    console.log('CATALOG_BROWSER_PASS',route,width,theme,rows.length)
   }
   const urls=await ev('[...document.querySelectorAll('+JSON.stringify(selector+' img')+')].map(i=>i.getAttribute("src"))');
   for(const u of urls)assert.equal((await fetch(base+u)).status,200,u);
  }
  assert.equal(verified,productCount*16);
  console.log('PROGRAM_ART_BROWSER_PASS '+verified+' images, 16 bilingual layouts');
 }finally{if(ws)ws.close();browser.kill();server.close();await pause(400);try{const target=path.resolve(profile);assert.ok(target.startsWith(root+path.sep+"qa-hub-browser-"));fs.rmSync(target,{recursive:true,force:true})}catch{}}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
