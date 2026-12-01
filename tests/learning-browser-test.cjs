"use strict";
/* Real Chrome headless integration test; Node.js >= 22, no npm dependencies. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const http = require("node:http");
const net = require("node:net");
const {spawn} = require("node:child_process");
const root = path.resolve(__dirname, "..");
const qaDir = path.resolve(root, "..", "AlghadDigitalSite_QA", "LEARNING_20261201");
const chromePath = process.env.CHROME_PATH ||
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
async function startLocalPreview() {
  const mime={".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",
    ".js":"text/javascript; charset=utf-8",".svg":"image/svg+xml",".json":"application/json; charset=utf-8",".woff2":"font/woff2",".webmanifest":"application/manifest+json",".png":"image/png"};
  let workerVersion=2;
  const server=http.createServer((req,res)=>{
    try{
      const target=new URL(req.url,"http://127.0.0.1");
      const pathname=decodeURIComponent(target.pathname);
      const local=path.resolve(root,"."+(pathname==="/"?"/index.html":pathname.endsWith("/")?pathname+"index.html":pathname));
      if(!local.startsWith(root+path.sep) || !fs.existsSync(local) || !fs.statSync(local).isFile()){
        res.writeHead(404);res.end("Not Found");return;
      }
      res.writeHead(200,{"Content-Type":mime[path.extname(local)]||"application/octet-stream"});
      if(pathname==="/sw.js" && workerVersion!==2){
        res.end(fs.readFileSync(local,"utf8").replace('alghad-v7-2','alghad-v7-'+workerVersion));return;
      }
      fs.createReadStream(local).pipe(res);
    }catch(_){res.writeHead(400);res.end("Invalid Request")}
  });
  await new Promise((resolve,reject)=>{
    server.once("error",reject);
    server.listen(0,"127.0.0.1",resolve);
  });
  return {server,url:"http://127.0.0.1:"+server.address().port+"/",nextWorker(){workerVersion++}};
}
// A dedicated CONNECT tunnel isolates only this test browser, including its worker.
// No TLS interception and no changes to the computer's network configuration.
async function startLiveProxy(target) {
  const sockets=new Set(); let offline=false;
  const server=http.createServer((req,res)=>{res.writeHead(403);res.end()});
  server.on("connect",(req,client,head)=>{
    if(offline || req.url!==target.host+":443"){client.destroy();return;}
    const upstream=net.connect(443,target.hostname);
    sockets.add(client);sockets.add(upstream);
    const close=()=>{client.destroy();upstream.destroy();sockets.delete(client);sockets.delete(upstream)};
    client.on("error",close);upstream.on("error",close);
    client.on("close",close);upstream.on("close",close);
    upstream.on("connect",()=>{
      if(offline){close();return}
      client.write("HTTP/1.1 200 Connection Established\r\n\r\n");
      if(head.length)upstream.write(head);
      upstream.pipe(client);client.pipe(upstream);
    });
  });
  await new Promise((resolve,reject)=>{server.once("error",reject);server.listen(0,"127.0.0.1",resolve)});
  return {port:server.address().port,disconnect(){offline=true;for(const socket of sockets)socket.destroy()},close(){this.disconnect();server.close()}};
}
async function main() {
  assert.ok(fs.existsSync(chromePath), "Chrome is required for browser integration test");
  fs.mkdirSync(qaDir, {recursive: true});
  const preview=process.env.ALGHAD_TEST_URL?null:await startLocalPreview();
  const fileUrl=process.env.ALGHAD_TEST_URL||preview.url;
  const liveProxy=preview?null:await startLiveProxy(new URL(fileUrl));
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "alghad-cdp-"));
  const chrome = spawn(chromePath, [
    "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
    "--disable-background-networking", "--disable-extensions", "--remote-debugging-port=0",
    "--remote-allow-origins=*", "--user-data-dir=" + profile, "--window-size=1440,900",
    ...(liveProxy?["--disable-quic","--proxy-server=http://127.0.0.1:"+liveProxy.port]:[]),
    fileUrl
  ], {stdio:"ignore", windowsHide:true});
  let socket;
  try {
    const active = path.join(profile,"DevToolsActivePort");
    for(let i=0; i<120 && !fs.existsSync(active); i++) await delay(100);
    assert.ok(fs.existsSync(active), "Chrome debugging endpoint did not start");
    let port;
    for (let attempt=0; attempt<50; attempt++) {
      try {
        port=fs.readFileSync(active,"utf8").split(/\r?\n/)[0];
        if (/^\d+$/.test(port)) break;
      } catch (error) {
        if (!["EBUSY","ENOENT","EACCES"].includes(error.code)) throw error;
      }
      await delay(100);
    }
    assert.match(port||"",/^\d+$/,"Chrome debugging port unavailable");
    let pages;
    for(let i=0;i<40;i++) {
      try { pages=await (await fetch("http://127.0.0.1:"+port+"/json/list")).json(); if(pages.length)break; } catch (_) {}
      await delay(100);
    }
    // Chrome can expose an empty startup tab alongside the requested local preview.
    const page = pages.find(p => p.type==="page" && p.url===fileUrl)
      || pages.find(p => p.type==="page" && p.url.startsWith(fileUrl))
      || pages.find(p => p.type==="page");
    assert.ok(page, "No page target");
    socket = new WebSocket(page.webSocketDebuggerUrl);
    await new Promise((resolve,reject) => {
      socket.addEventListener("open",resolve,{once:true});
      socket.addEventListener("error",reject,{once:true});
    });
    let seq=0;
    const pending=new Map(), exceptions=[];
    socket.addEventListener("message",e => {
      const m=JSON.parse(e.data);
      if(m.method==="Runtime.exceptionThrown") exceptions.push(m.params.exceptionDetails.text);
      if(m.id && pending.has(m.id)) {
        const callback=pending.get(m.id); pending.delete(m.id);
        if(m.error) callback.reject(Error(m.error.message)); else callback.resolve(m.result);
      }
    });
    const send = (method,params={}) => {
      return new Promise((resolve,reject) => {
        const id=++seq;
        pending.set(id,{resolve,reject});
        socket.send(JSON.stringify({id,method,params}));
        const timeout=setTimeout(()=>{if(pending.has(id)){pending.delete(id);reject(Error("CDP timeout: "+method));}},40000);
        timeout.unref();
      });
    }
    const evaluate = async expression => {
      const r=await send("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});
      if(r.exceptionDetails)throw Error("JS exception: "+r.exceptionDetails.text);
      return r.result.value;
    }
    await send("Page.enable");
    await send("Runtime.enable");
    await send("Network.enable");
    // Some headless Chrome builds start with about:blank despite a startup URL.
    // Navigate only in that case; avoid needless reloads in the normal path.
    if(await evaluate("location.href")==="about:blank"){
      await send("Page.navigate",{url:fileUrl});
    }

    const results=[];
    const navigate=async route=>{
      await send("Page.navigate",{url:new URL(route,fileUrl).href});
      for(let i=0;i<100;i++){
        if(await evaluate('document.readyState==="complete" && !!document.querySelector(".learning-shell")'))return;
        await delay(100);
      }
      throw Error("Learning page did not load");
    };
    for(const route of ["software/courses/","en/software/courses/","articles/","en/articles/","articles/python-virtual-environment/","en/articles/python-virtual-environment/"]){
      await navigate(route);
      for(const mode of ["dark","light"]){
        await evaluate('window.AlghadTheme.set('+JSON.stringify(mode)+')');
        for(const width of [320,390,768,1440]){
          await send("Emulation.setDeviceMetricsOverride",{width,height:900,deviceScaleFactor:1,mobile:width<500});
          await delay(100);
          const data=await evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth,h1:document.querySelectorAll("h1").length})');
          assert.equal(data.h1,1);assert.ok(data.scroll<=data.width+2,route+JSON.stringify(data));
          results.push({route,mode,...data});
          if((width===390||width===1440)&&!route.startsWith("en/")){
            const shot=await send("Page.captureScreenshot",{format:"png"});
            fs.writeFileSync(path.join(qaDir,route.replaceAll("/","-")+mode+"-"+width+".png"),Buffer.from(shot.data,"base64"));
          }
        }
      }
    }
    await navigate("software/courses/");
    assert.equal(await evaluate('document.querySelectorAll(".hub-card:not([hidden])").length'),27);
    await evaluate('document.getElementById("hub-category").value="security";document.getElementById("hub-category").dispatchEvent(new Event("change"))');
    assert.equal(await evaluate('document.querySelectorAll(".hub-card:not([hidden])").length'),1);
    await evaluate('document.getElementById("hub-search").value="zzznomatch";document.getElementById("hub-search").dispatchEvent(new Event("input"))');
    assert.equal(await evaluate('document.getElementById("hub-empty").hidden'),false);
    await evaluate('document.getElementById("hub-clear").click()');
    assert.equal(await evaluate('document.querySelectorAll(".hub-card:not([hidden])").length'),51);
    await evaluate('document.getElementById("hub-language").value="ar";document.getElementById("hub-language").dispatchEvent(new Event("change"));location.hash=document.querySelector(".hub-card[data-language=en]").id');
    await delay(150);
    assert.equal(await evaluate('document.getElementById(location.hash.slice(1)).hidden'),false);
    await navigate("articles/");
    await evaluate('document.getElementById("hub-search").value="SHA256";document.getElementById("hub-search").dispatchEvent(new Event("input"))');
    assert.equal(await evaluate('document.querySelectorAll(".hub-card:not([hidden])").length'),1);
    await evaluate('document.querySelector(".v8-search-button").click();document.querySelector(".sitewide-search-input").value="SHA256";document.querySelector(".sitewide-search-input").dispatchEvent(new Event("input",{bubbles:true}))');
    let articleFound=false;
    for(let i=0;i<60;i++){if(await evaluate(`!!document.querySelector('.sitewide-search-list a[href="/articles/verify-download-sha256/"]')`)){articleFound=true;break}await delay(100)}
    assert.ok(articleFound,"New article absent from global search");
    await evaluate('document.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true}))');
    const before=await evaluate('document.documentElement.dataset.v7Theme');
    await evaluate('document.getElementById("hub-theme").click()');
    assert.notEqual(await evaluate('document.documentElement.dataset.v7Theme'),before);
    assert.equal(exceptions.length,0,JSON.stringify(exceptions));
    fs.writeFileSync(path.join(qaDir,"browser-results.json"),JSON.stringify({results,runtimeErrors:exceptions,filterTests:7},null,2));
    console.log("LEARNING_BROWSER_PASS layouts="+results.length+" filters=7 runtimeErrors=0");
  }finally{if(socket)socket.close();chrome.kill();if(liveProxy)liveProxy.close();if(preview&&preview.server.listening){preview.server.closeAllConnections();preview.server.close()}}
}
main().catch(e=>{console.error(e);process.exitCode=1});
