"use strict";
const fs=require("node:fs"),path=require("node:path"),http=require("node:http"),os=require("node:os"),cp=require("node:child_process"),assert=require("node:assert/strict");
const root=path.resolve(__dirname,".."),chrome=process.env.CHROME_PATH||(process.platform==="win32"?"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe":"google-chrome");
const mime={".html":"text/html; charset=utf-8",".css":"text/css",".js":"text/javascript",".svg":"image/svg+xml",".png":"image/png",".woff2":"font/woff2",".json":"application/json",".webp":"image/webp"};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const files=["sitemap.xml","software/sitemap.xml","articles/sitemap.xml"];
const routes=[...new Set(files.flatMap(f=>[...fs.readFileSync(path.join(root,f),"utf8").matchAll(/<loc>https:\/\/alghad\.digital([^<]*)<\/loc>/g)].map(m=>m[1]||"/")))];
for(const route of routes){
 const s=fs.readFileSync(path.join(root,route,"index.html"),"utf8");
 assert.equal((s.match(/\/assets\/share\.js\?v=2/g)||[]).length,1,route+" script");
 assert.ok(s.includes("/assets/share.css?v=2")||route==="/"&&s.includes("home-secondary.bundle.css?v="),route+" CSS");
}
console.log("SHARE_STATIC_PASS routes="+routes.length);
if(process.argv.includes("--static"))process.exit(0);
const server=http.createServer((req,res)=>{
 try{let p=path.resolve(root,"."+decodeURIComponent(new URL(req.url,"http://localhost").pathname));if(p!==root&&!p.startsWith(root+path.sep))return res.writeHead(403).end();if(fs.statSync(p).isDirectory())p=path.join(p,"index.html");res.writeHead(200,{"Content-Type":mime[path.extname(p)]||"application/octet-stream"});fs.createReadStream(p).pipe(res)}catch{return res.writeHead(404).end()}
});
(async()=>{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const base="http://127.0.0.1:"+server.address().port;
 const profile=fs.mkdtempSync(path.join(os.tmpdir(),"alghad-share-qa-"));
 const browser=cp.spawn(chrome,["--headless=new","--no-first-run","--disable-gpu","--disable-background-networking","--remote-debugging-port=0","--user-data-dir="+profile,"about:blank"],{stdio:"ignore",windowsHide:true});let ws;
 try{
  const f=path.join(profile,"DevToolsActivePort");let port="";
  for(let i=0;i<120&&!port;i++){try{port=fs.readFileSync(f,"utf8").split(/\r?\n/)[0]}catch{}if(!port)await sleep(100)}
  assert.ok(port,"Chrome debug port");
  const pages=await(await fetch("http://127.0.0.1:"+port+"/json/list")).json();ws=new WebSocket(pages.find(x=>x.type==="page").webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.addEventListener("open",r,{once:true});ws.addEventListener("error",j,{once:true})});
  let seq=0;const pending=new Map(),errors=[];
  ws.addEventListener("message",e=>{const d=JSON.parse(e.data);if(d.method==="Runtime.exceptionThrown")errors.push(d.params.exceptionDetails.text);if(pending.has(d.id)){const [r,j]=pending.get(d.id);pending.delete(d.id);d.error?j(Error(JSON.stringify(d.error))):r(d.result)}});
  const call=(method,params={})=>new Promise((r,j)=>{const id=++seq;pending.set(id,[r,j]);ws.send(JSON.stringify({id,method,params}));setTimeout(()=>{if(pending.delete(id))j(Error("CDP timeout "+method))},20000).unref()});
  const ev=async expression=>{const v=await call("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value};
  await call("Page.enable");await call("Runtime.enable");
  const checks=[["/free-windows-tools/",".tool-card"],["/en/free-windows-tools/",".en-product-card"],["/software/",".hub-card"],["/en/software/",".hub-card"],["/software/courses/",".hub-card"],["/en/software/courses/",".hub-card"],["/articles/",".hub-card"],["/en/articles/",".hub-card"],["/top-5/",".top5-story"],["/en/top-5/",".top5-story"],["/news/",".news-stream-row"],["/en/news/",".news-stream-row"],["/cars/",".news-article"],["/windows-office/",".microsoft-direct-source"],["/software/windows/",".hub-ms-row"],["/programs/",".directory-card"],["/programs/hr/",null],["/en/programs/astool/",null],["/software/windows/apps/7zip/",null],["/",".v6-card"],["/en/",".v6-card"],["/en/",".en-release-card"],["/",".pre-release-card,.showcase-release[data-release-id]"]];
  let cases=0,total=0;
  for(const [route,selector] of checks){
   await call("Page.navigate",{url:base+route});
   let ready=false;
   for(let i=0;i<100;i++){await sleep(100);ready=await ev("location.pathname==="+JSON.stringify(route)+"&&document.readyState==='complete'&&!!document.querySelector('.alghad-page-share')").catch(()=>false);if(ready)break}
   assert.ok(ready,route+" ready");
   const q=await ev("(()=>{const list="+(selector?"[...document.querySelectorAll("+JSON.stringify(selector)+")]":"[]")+";return {count:list.length,missing:list.filter(x=>!x.querySelector('.alghad-share-button')).map(x=>x.textContent.slice(0,60)),duplicates:list.filter(x=>x.querySelectorAll('.alghad-share-button').length!==1).length,invalid:list.filter(x=>!x.querySelector('.alghad-share-button')?.dataset.shareUrl.startsWith('https://')).length,page:document.querySelector('.alghad-page-share').dataset.shareUrl}})()");
   assert.ok(!selector||q.count>0,route+" cards");assert.deepEqual(q.missing,[],route);assert.equal(q.duplicates,0,route);assert.equal(q.invalid,0,route);assert.ok(q.page.startsWith("https://alghad.digital/"));total+=q.count;
   for(const width of [390,1440])for(const theme of ["light","dark"]){
    await call("Emulation.setDeviceMetricsOverride",{width,height:850,deviceScaleFactor:1,mobile:width===390});
    await ev("window.AlghadTheme?.set("+JSON.stringify(theme)+")");
    const target=selector?selector+" .alghad-share-button":".alghad-page-share";
    if(selector===".news-stream-row"){
      const news=await ev(`(()=>{const n=document.querySelector(".news-stream-row"), b=n.querySelector(".alghad-share-button"), h=n.querySelector(".news-stream-headline a"), c=getComputedStyle(h).color.match(/\\d+/g).slice(0,3).map(Number);return {link:h.href,share:b.dataset.shareUrl,name:b.getAttribute("aria-label"),label:getComputedStyle(b.querySelector("span")).display,width:b.getBoundingClientRect().width,color:c,rows:document.querySelectorAll(".news-stream-row").length}})()`);
      assert.equal(news.link,news.share);assert.ok(news.name&&news.rows>=30&&news.width>=44);
      if(width===390)assert.equal(news.label,"none");
      assert.ok(theme==="light"?news.color[0]<100:news.color[0]>150);
    }

    const rail=await ev(`(()=>{const n=document.querySelector(".alghad-share-dock");if(!n)return null;const r=n.getBoundingClientRect();return {links:[...n.querySelectorAll("a")].map(x=>[x.getAttribute("aria-label"),x.href]),visible:getComputedStyle(n).display!=="none",base:n.querySelector("button").dataset.shareUrl,bottom:r.bottom,inner:innerHeight,icons:n.querySelectorAll("svg").length}})()`);
    const isApp=["/programs/hr/","/en/programs/astool/","/software/windows/apps/7zip/"].includes(route);
    if(isApp){
      assert.ok(rail,route+" app share rail");assert.equal(rail.icons,5);assert.equal(rail.visible,width===390);
      assert.equal(rail.base,q.page);assert.deepEqual(rail.links.map(x=>x[0]),["Facebook","X","WhatsApp","Telegram"]);
      assert.ok(rail.links.every(x=>decodeURIComponent(x[1]).includes(rail.base)));
      if(width===390)assert.ok(Math.abs(rail.bottom-rail.inner)<=2);
    }else assert.equal(rail,null,route+" must not pin a page-wide rail");

    const d=await ev("(()=>{const b=document.querySelector("+JSON.stringify(target)+");b.click();const d=document.querySelector('dialog.alghad-share-panel'),r=d.getBoundingClientRect();return {open:d.open,featured:d.querySelectorAll('.alghad-share-primary svg').length,titleDir:d.querySelector('.alghad-share-title').getAttribute('dir'),links:[...d.querySelectorAll('a')].map(a=>a.href),focus:d.contains(document.activeElement),within:r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1,url:b.dataset.shareUrl,expanded:b.getAttribute('aria-expanded')}})()");
    assert.ok(d.open&&d.focus&&d.within,route+" modal "+width+" "+JSON.stringify(d));assert.equal(d.featured,5);assert.equal(d.titleDir,"auto",route+" share title direction");assert.equal(d.expanded,"true");assert.ok(d.links.find(x=>x.includes("facebook.com/sharer")&&x.includes(encodeURIComponent(d.url))));assert.ok(d.links.find(x=>x.includes("linkedin.com/sharing")&&x.includes(encodeURIComponent(d.url))));assert.ok(d.links.find(x=>x.startsWith("mailto:")));
    const social=await ev(`(()=>{const area=document.querySelector(".alghad-share-networks");return area ? {name:area.querySelector("h3")?.innerText, links:[...area.querySelectorAll("a")].map(a=>({href:a.href,target:a.target,rel:a.rel,visible:a.getBoundingClientRect().height>=44})),footer:[...document.querySelectorAll(".alghad-social-links a")].map(a=>a.href)} : null})()`);
    assert.ok(social,route+" account links are a separate visible section");
    assert.equal(social.name,route.startsWith("/en/")?"Open accounts and platforms":"فتح الحسابات والمنصات");
    assert.equal(d.links.length-social.links.length,12,route+" preserves link-sharing options");
    const urls=social.links.map(x=>x.href);
    assert.deepEqual(new Set(urls),new Set([...social.footer,"https://www.youtube.com/"]),route+" open published accounts and YouTube");
    assert.ok(social.links.every(x=>x.target==="_blank"&&x.rel.includes("noopener")&&x.rel.includes("noreferrer")&&x.visible));
    await call("Input.dispatchKeyEvent",{type:"keyDown",key:"Escape",code:"Escape",windowsVirtualKeyCode:27,nativeVirtualKeyCode:27});
    await call("Input.dispatchKeyEvent",{type:"keyUp",key:"Escape",code:"Escape",windowsVirtualKeyCode:27,nativeVirtualKeyCode:27});
    assert.ok(await ev("!document.querySelector('dialog.alghad-share-panel').open"),route+" Escape");
    assert.equal(await ev("document.querySelector("+JSON.stringify(target)+").getAttribute('aria-expanded')"),"false");
    cases++;
   }
   console.log("SHARE_ROUTE_PASS",route,"cards="+q.count,"layouts=4");
  }
  assert.deepEqual(errors,[]);console.log("SHARE_BROWSER_PASS cases="+cases+" cards="+total+" runtimeErrors=0");
 }finally{ws?.close();browser.kill();server.closeAllConnections();server.close()}
})().catch(e=>{console.error(e);process.exitCode=1;server.closeAllConnections();server.close()});
