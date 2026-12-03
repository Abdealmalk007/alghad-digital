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


  const routes=['/','/en/','/software/','/en/software/','/software/windows/','/software/linux/','/software/android/','/software/courses/','/software/gaming/','/software/github/','/software/macos/','/software/ai/','/software/security/','/software/developers/','/en/software/windows/','/en/software/linux/','/en/software/android/','/en/software/gaming/','/en/software/github/','/en/software/macos/','/en/software/ai/','/en/software/security/','/en/software/developers/','/en/software/courses/','/news/','/en/news/','/top-5/','/ai-news/','/tech-companies/','/cars/','/free-windows-tools/','/en/free-windows-tools/'];
  let cases=0,hits=0,contrast=0,clicks=0,keyClicks=0,minContrast=99;const destinations=new Set();
  for(const route of routes){
   await call('Page.navigate',{url:base+route});
   let ready=false;for(let i=0;i<100;i++){await pause(100);ready=await ev('document.readyState==="complete" && !!document.querySelector(".v8-navigation.v8-ready")');if(ready)break}
   assert.ok(ready,route);
   for(const width of [1440,768,390])for(const theme of ['light','dark']){
    await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width===390});
    await ev('window.AlghadTheme.set('+JSON.stringify(theme)+')');
    const v=await ev('(()=>{const targets=[...document.querySelectorAll(".original-news-title,.translation-disclaimer,.editorial-original-headline,.editorial-translation-label,.pre-news-original,.pre-news-date,.editorial-story-meta,.news-article h2 a,.en-news-card h2 a,.en-news-card h3 a,.en-news-card p,.hub-desc,.windows-tool-description,.vendor-tool-grid .directory-card p,.vendor-tool-grid .en-product-card p")].filter(x=>x.getClientRects().length);function lum(s){const a=s.match(/[\\d.]+/g).slice(0,3).map(x=>{let z=Number(x)/255;return z<=.04045?z/12.92:((z+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]}let min=99,fail=[];for(const e of targets){let c=getComputedStyle(e),b=e,opacity=1;while(b){const t=getComputedStyle(b);opacity*=Number(t.opacity);b=b.parentElement}b=e;let bg;while(b){bg=getComputedStyle(b).backgroundColor;if(!bg.startsWith("rgba")||!bg.endsWith(", 0)"))break;b=b.parentElement}if(!b)continue;const a=lum(c.color),z=lum(bg),ratio=(Math.max(a,z)+.05)/(Math.min(a,z)+.05);min=Math.min(min,ratio);if(ratio<4.5||opacity<.99)fail.push([e.className,e.textContent.slice(0,60),c.color,bg,ratio,opacity])}return {n:targets.length,min,fail,overflow:document.documentElement.scrollWidth>innerWidth+3}})()');
    assert.ok(!v.fail.length,route+' '+width+' '+theme+' '+JSON.stringify(v.fail.slice(0,4)));assert.ok(!v.overflow,route+' overflow '+width);contrast+=v.n;minContrast=Math.min(minContrast,v.min);cases++;
    const n=await ev('document.querySelectorAll(".v8-tile,.hub-tile").length');
    if(route==='/'||route==='/en/')assert.equal(n,13);
    for(let i=0;i<n;i++){
     const q=await ev('(()=>{const a=document.querySelectorAll(".v8-tile,.hub-tile")['+i+'];a.scrollIntoView({block:"center",inline:"center",behavior:"instant"});const r=a.getBoundingClientRect();const coords=[[.5,.5],[.2,.2],[.8,.8]].map(([x,y])=>[r.left+r.width*x,r.top+r.height*y]);return {href:a.getAttribute("href"),svg:a.querySelectorAll("svg").length,coords,pass:coords.every(([x,y])=>document.elementFromPoint(x,y)?.closest("a")===a)}})()');
     assert.ok(q.pass&&q.svg===1,route+' '+width+' '+theme+' '+JSON.stringify(q));hits+=3;destinations.add(q.href);
     if(width===1440&&theme==='light'){
      await ev('(()=>{window.__hit=null;document.addEventListener("click",e=>{const a=e.target.closest(".v8-tile,.hub-tile");if(a){e.preventDefault();window.__hit={href:a.getAttribute("href"),trusted:e.isTrusted}}},{once:true,capture:true});return true})()');
      const [x,y]=q.coords[0];await call('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',clickCount:1});await call('Input.dispatchMouseEvent',{type:'mouseReleased',x,y,button:'left',clickCount:1});
      const hit=await ev('window.__hit');assert.deepEqual(hit,{href:q.href,trusted:true});clicks++;
     }
    }
   }

   if(route==='/'||route==='/en/'||route==='/software/'||route==='/en/software/'){
    await call('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
    const n=await ev('document.querySelectorAll(".v8-tile,.hub-tile").length');
    for(let i=0;i<n;i++){
     const q=await ev('(()=>{const a=document.querySelectorAll(".v8-tile,.hub-tile")['+i+'];a.focus();window.__hit=null;document.addEventListener("click",e=>{const a=e.target.closest(".v8-tile,.hub-tile");if(a){e.preventDefault();window.__hit={href:a.getAttribute("href"),trusted:e.isTrusted}}},{once:true,capture:true});return {href:a.getAttribute("href"),focused:document.activeElement===a}})()');
     assert.ok(q.focused);await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});
     assert.deepEqual(await ev('window.__hit'),{href:q.href,trusted:true});keyClicks++;
    }
    const q=await ev('(()=>{const a=document.querySelector(".v8-tile,.hub-tile");a.scrollIntoView({block:"center",behavior:"instant"});const r=a.getBoundingClientRect();return {href:a.getAttribute("href"),x:r.left+r.width/2,y:r.top+r.height/2}})()');
    await call('Input.dispatchMouseEvent',{type:'mousePressed',x:q.x,y:q.y,button:'left',clickCount:1});await call('Input.dispatchMouseEvent',{type:'mouseReleased',x:q.x,y:q.y,button:'left',clickCount:1});
    let navigated=false;for(let i=0;i<60;i++){await pause(100);navigated=await ev('location.pathname==='+JSON.stringify(q.href));if(navigated)break}assert.ok(navigated,route+' navigation');
   }
   console.log('QUALITY_ROUTE_PASS',route,'layouts=6');
  }
  for(const href of destinations){const r=await fetch(base+href);assert.equal(r.status,200,href)}
  console.log('QUALITY_PASS layouts='+cases+' hitpoints='+hits+' trustedClicks='+clicks+' textSamples='+contrast+' destinations='+destinations.size+' keyboard='+keyClicks+' minimumContrast='+minContrast.toFixed(2));
 }finally{if(ws)ws.close();browser.kill();server.close();await pause(400);try{fs.rmSync(profile,{recursive:true,force:true})}catch{}}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
