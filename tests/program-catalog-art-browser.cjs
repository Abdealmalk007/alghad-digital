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



  // The new directory deliberately uses a 160px-wide-screen media slot.
  // Keep checking 16:9 on the legacy layout and contain/no clipping on both.
  const route='/programs/';
  await call('Page.navigate',{url:base+route});
  for(let i=0;i<100;i++){await pause(100);if(await ev('document.readyState==="complete" && !!document.querySelector(".directory-program-art")'))break}
  const count=await ev('document.querySelectorAll(".directory-program-art").length');
  assert.equal(count,productCount);
  for(const width of [1440,768,390])for(const theme of ['light','dark']){
   await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width===390});
   await ev('window.AlghadTheme.set('+JSON.stringify(theme)+')');
   const rows=await ev('(async()=>{const a=[...document.querySelectorAll(".directory-program-art")];for(const x of a){const im=x.querySelector("img");im.loading="eager";await im.decode()}return a.map(x=>{const im=x.querySelector("img"),r=im.getBoundingClientRect();const frame=x.getBoundingClientRect();return {compact:document.body.dataset.uiPage==="programs",fw:frame.width,fh:frame.height,src:im.getAttribute("src"),w:r.width,h:r.height,natural:im.naturalWidth,fit:getComputedStyle(im).objectFit,link:x.getAttribute("href"),visible:r.width>0&&r.height>0}})})()');
   for(const r of rows){assert.ok(r.visible&&r.natural>0&&r.fit==='contain'&&r.link.endsWith('/'),JSON.stringify(r));if(r.compact){assert.ok(Math.abs(r.h-160)<1&&Math.abs(r.h-r.fh)<1&&Math.abs(r.w-r.fw)<1,JSON.stringify(r))}else{assert.ok(Math.abs(r.w/r.h-16/9)<.06,JSON.stringify(r))}}
   console.log('CATALOG_BROWSER_PASS',width,theme,rows.length)
  }
  const urls=await ev('[...document.querySelectorAll(".directory-program-art img")].map(i=>i.getAttribute("src"))');
  for(const u of urls)assert.equal((await fetch(base+u)).status,200,u);
  console.log('PROGRAM_ART_BROWSER_PASS '+(productCount*6)+' images');
 }finally{if(ws)ws.close();browser.kill();server.close();await pause(400);try{fs.rmSync(profile,{recursive:true,force:true})}catch{}}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
