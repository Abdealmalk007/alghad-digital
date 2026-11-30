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
  const catalog=JSON.parse(fs.readFileSync(path.join(root,'assets/software-hub/catalog.json'),'utf8')).items;
  const sections=['','android','linux','gaming','github','macos','ai','security','developers'];
  for(const lang of ['ar','en'])for(const sec of sections){
   const route=(lang==='en'?'/en':'')+'/software/'+(sec?sec+'/':'');const expected=catalog.filter(d=>!sec||d.sections.includes(sec)).length;
   await call('Page.navigate',{url:base+route});let count=0;
   for(let i=0;i<60;i++){await pause(100);count=await ev('document.querySelectorAll(".hub-card").length');if(count===expected&&await ev('document.readyState==="complete" && document.getElementById("hub-count").textContent.includes("/")'))break}
   assert.equal(count,expected,route);
   for(const width of [1280,390])for(const theme of ['light','dark']){
    await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width===390});
    const v=await ev('(()=>{window.AlghadTheme.set('+JSON.stringify(theme)+');const p=document.querySelector(".hub-desc"),c=document.querySelector(".hub-card");function lum(s){const a=s.match(/[\\d.]+/g).slice(0,3).map(x=>{let z=Number(x)/255;return z<=.04045?z/12.92:((z+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]}const x=lum(getComputedStyle(p).color),y=lum(getComputedStyle(c).backgroundColor);return {contrast:(Math.max(x,y)+.05)/(Math.min(x,y)+.05),font:parseFloat(getComputedStyle(p).fontSize),overflow:document.documentElement.scrollWidth>innerWidth+2}})()');
    assert.ok(v.contrast>=4.5&&v.font>=16&&!v.overflow,route+' '+width+' '+theme+' '+JSON.stringify(v));
   }
   if(!sec){
    const result=await ev('(()=>{const q=document.getElementById("hub-search");q.value="Ubuntu";q.dispatchEvent(new Event("input"));return [...document.querySelectorAll(".hub-card:not([hidden])")].map(x=>x.dataset.id)})()');
    assert.ok(result.includes('ubuntu')&&result.length<expected);
    const filt=await ev('(()=>{document.getElementById("hub-clear").click();const s=document.getElementById("hub-section");s.value="linux";s.dispatchEvent(new Event("change"));return document.querySelectorAll(".hub-card:not([hidden])").length})()');
    assert.equal(filt,catalog.filter(d=>d.sections.includes('linux')).length);
    const dist=await ev('(()=>{const c=document.getElementById("hub-category");c.value="distributions";c.dispatchEvent(new Event("change"));return document.querySelectorAll(".hub-card:not([hidden])").length})()');
    assert.equal(dist,17);
   }
   console.log('HUB_BROWSER_ROUTE_PASS',route,'cards='+expected,'desktop/mobile light/dark');
  }
  console.log('HUB_BROWSER_PASS routes=18 layouts=72');
 }finally{if(ws)ws.close();browser.kill();server.close();await pause(400);try{fs.rmSync(profile,{recursive:true,force:true})}catch{}}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
