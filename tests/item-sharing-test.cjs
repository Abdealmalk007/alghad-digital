"use strict";
const assert=require("node:assert/strict"), fs=require("node:fs"), path=require("node:path"), vm=require("node:vm");
const R=path.resolve(__dirname,".."), D="https://alghad.digital";
const rd=p=>fs.readFileSync(path.join(R,p),"utf8");
const esc=s=>s.replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#x27;"})[c]);
const software=JSON.parse(rd("assets/software-hub/catalog.json")).items.filter(x=>x.sections.includes("windows"));
assert.ok(software.length>0);
for(const it of software){
  for(const pre of ["","en/"]){
    const route="/"+pre+"software/windows/apps/"+it.id+"/";
    assert.ok(fs.existsSync(path.join(R,route,"index.html")),route+" standalone preview");
    const s=rd(route+"index.html");
    assert.ok(s.includes('rel="canonical" href="'+D+route+'"'),route+" canonical");
    assert.ok(s.includes('property="og:title" content="'+esc(it.name)+'"'),route+" title");
    assert.ok(s.includes('property="og:description" content="'+esc(it["description_"+(pre?"en":"ar")])+'"'),route+" description");
    assert.ok(s.includes('class="hub-primary" href="'+esc(it.url)+'"'),route+" original publisher destination");
    assert.ok(s.includes(pre?"Third-party software":"برنامج من ناشر خارجي"),route+" attribution");
    assert.ok(s.includes('property="og:image" content="'+D+'/assets/social/items/windows-'+it.id+'.jpg"'));
    assert.ok(s.includes('name="twitter:card" content="summary_large_image"'));
    assert.ok(fs.existsSync(path.join(R,"assets/social/items/windows-"+it.id+".jpg")));
    assert.ok(rd(pre+"software/windows/index.html").includes('data-item-share-url="'+route+'"'));
  }
}
for(const pre of ["","en/"]){
 for(const id of (pre?["astool","hr"]:["astool","masareef","hr"])){
  const s=rd(pre+"programs/"+id+"/index.html");
  assert.ok(s.includes('property="og:image" content="'+D+'/assets/social/items/protech-'+id+'.jpg"'),pre+id+" program preview");
 }
}
// Exercise the actual browser script's resolver while bypassing unrelated DOM wiring.
const script=rd("assets/share.js").replace(/\n  scan\(\);[\s\S]*?(?=\n\}\)\(\);)/,"\n  window.testMeta=meta;");
const state={window:{},document:{baseURI:D+"/software/windows/",documentElement:{lang:"ar"},querySelector:()=>({getAttribute:()=>D+"/software/windows/"}),addEventListener(){},getElementById(){return null}},location:{origin:D,pathname:"/software/windows/"},URL};
vm.runInNewContext(script,state);
const card={id:"app-7zip",dataset:{itemShareUrl:"/software/windows/apps/7zip/"},matches:s=>s===".hub-card",querySelector:s=>s.includes("h2")?{textContent:"7-Zip"}:null};
assert.equal(state.window.testMeta(card).url,D+"/software/windows/apps/7zip/");
card.dataset.itemShareUrl="https://foreign.example/not-allowed";
assert.equal(state.window.testMeta(card).url,D+"/software/windows/#app-7zip");
const news={dataset:{},matches:s=>s.includes(".news-article"),querySelector:s=>s.includes("href")?{getAttribute:()=>"https://publisher.example/news/story"}:{textContent:"Example headline"}};
assert.equal(state.window.testMeta(news).url,"https://publisher.example/news/story");
console.log("ITEM_SHARING_PASS",software.length*2,"Windows detail pages, product previews, and safe share destinations");
