const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),cp=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const chrome=process.env.CHROME_PATH||'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript','.svg':'image/svg+xml','.png':'image/png','.woff2':'font/woff2','.json':'application/json'};
const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!p.startsWith(root+path.sep)&&p!==root){res.writeHead(403);return res.end()}try{if(fs.statSync(p).isDirectory())p=path.join(p,'index.html');res.writeHead(200,{'Content-Type':mime[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(res)}catch{res.writeHead(404);res.end()}});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r)); const base='http://127.0.0.1:'+server.address().port;
 const profile=fs.mkdtempSync(path.join(root,'qa-browser-'));
 const browser=cp.spawn(chrome,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
 let ws;
 try{
  const portfile=path.join(profile,'DevToolsActivePort');for(let i=0;i<60&&!fs.existsSync(portfile);i++)await pause(250);
  assert.ok(fs.existsSync(portfile),'Chrome debugging unavailable');
  const port=fs.readFileSync(portfile,'utf8').split(/\r?\n/)[0];
  const pages=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true})});
  let seq=0;const pending=new Map();ws.addEventListener('message',e=>{const d=JSON.parse(e.data);if(pending.has(d.id)){const [r,j]=pending.get(d.id);pending.delete(d.id);d.error?j(Error(JSON.stringify(d.error))):r(d.result)}});
  const call=(method,params={})=>new Promise((r,j)=>{const id=++seq;pending.set(id,[r,j]);ws.send(JSON.stringify({id,method,params}));setTimeout(()=>{if(pending.delete(id))j(Error('CDP timeout '+method))},15000).unref()});
  const evaljs=async expression=>{const v=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value};
  await call('Page.enable');
  for(const route of ['/free-windows-tools/','/en/free-windows-tools/','/']){
   const home=route==='/'; const sel=home?'.windows-tool-card':'.vendor-tool-grid article';
   await call('Page.navigate',{url:base+route});
   let count=0;for(let i=0;i<60;i++){await pause(250);count=await evaljs('document.querySelectorAll('+JSON.stringify(sel)+').length');if(count===24 && await evaljs("document.readyState === 'complete' && [...document.styleSheets].some(s=>s.href?.includes('v7.css?v=7.1.1'))"))break}
   assert.equal(count,24,route+' card count');
   for(const width of [1280,390]){
    await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width===390});
    for(const theme of ['light','dark']){
     const out=await evaljs(`(()=>{document.documentElement.dataset.v7Theme=${JSON.stringify(theme)};const cards=[...document.querySelectorAll(${JSON.stringify(sel)})];function lum(c){let a=c.match(/[\\d.]+/g).slice(0,3).map(x=>{let z=Number(x)/255;return z<=.04045?z/12.92:((z+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]}let min=99,minFont=99;for(const card of cards){const p=card.querySelector(${JSON.stringify(home?'.windows-tool-description':'p')});const cs=getComputedStyle(p),bg=getComputedStyle(card).backgroundColor;const a=lum(cs.color),b=lum(bg);min=Math.min(min,(Math.max(a,b)+.05)/(Math.min(a,b)+.05));minFont=Math.min(minFont,parseFloat(cs.fontSize))}return {count:cards.length,minContrast:min,minFont,firstColor:getComputedStyle(cards[0].querySelector("p")).color,firstBg:getComputedStyle(cards[0]).backgroundColor,styles:[...document.styleSheets].map(s=>s.href).filter(Boolean).filter(x=>x.includes("v7.css")),overflow:document.documentElement.scrollWidth>innerWidth+2,theme:document.documentElement.dataset.v7Theme}})()`);
     console.log('BROWSER_CATALOG',route,width,theme,JSON.stringify(out));assert.equal(out.count,24);assert.ok(out.minContrast>=4.5,JSON.stringify(out));assert.ok(out.minFont>=16);assert.equal(out.theme,theme);
    }
   }
   if(home){const n=await evaljs(`(()=>{const b=[...document.querySelectorAll('[data-tool-category]')].find(x=>x.dataset.toolCategory.includes('خصوصية'));b.click();return document.querySelectorAll('.windows-tool-card').length})()`);assert.equal(n,1,'security filter');}
  }
  console.log('BROWSER_CATALOG_PASS routes=3 themes=2 widths=2');
 }finally{if(ws)ws.close();browser.kill();server.close();await pause(400);try{fs.rmSync(profile,{recursive:true,force:true})}catch{}}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
