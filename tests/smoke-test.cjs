"use strict";
/* Alghad Digital v2: production-safe static build verification */
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const root=path.resolve(__dirname,"..");
const read=p=>fs.readFileSync(path.join(root,p),"utf8");
const ctx={window:{}};
vm.runInNewContext(read("assets/products.js"),ctx,{timeout:1000});
vm.runInNewContext(read("assets/downloads.js"),ctx,{timeout:1000});
const manifest=ctx.window.AL_GHAD_DOWNLOADS;
const p=ctx.window.AL_GHAD_PRODUCTS;
assert.deepEqual(Object.keys(manifest).sort(), Array.from(p, item => item.id).sort());
const publishedReleaseIds=["smart-excel","stone","download","hr","marble","reports","quotes","care","kitchen","google-maps-reviews-tracker","protech-music","astool","masareef","windows-ready"];
for(const id of publishedReleaseIds){
  const d=manifest[id];
  const product=p.find(x=>x.id===id);
  assert.ok(product && product.status===(id==="masareef"?"published":"public"),id);
  assert.equal(d.repository,product.github.split("/").pop());
  assert.ok(d.release.startsWith(product.github+"/releases/tag/"),id);
  assert.equal(d.channel,id==="masareef"?undefined:"preview",id);
  assert.ok(Array.isArray(d.files) && d.files.length>0,id);
  assert.equal(d.files.filter(x=>x.recommended).length,1,"One default choice per release: "+id);
  for(const asset of d.files){
    assert.match(asset.url,/^https:\/\/github\.com\/Abdealmalk007\/[A-Za-z0-9._-]+\/releases\/download\/[A-Za-z0-9._-]+\/[A-Za-z0-9._-]+\.(?:apk|exe|zip)$/);
    assert.ok(asset.url.startsWith(product.github+"/releases/download/"));
    assert.ok(asset.bytes>50000,"Asset appears too small: "+asset.url);
    assert.ok(!/debug/i.test(asset.url),"Never promote a Debug binary: "+asset.url);
  }
}
assert.equal(manifest.stone.files.length,1,"Unsigned preview is publicly available");
assert.match(manifest.stone.release,/v2\.0\.0-unsigned-preview$/);

assert.ok(Array.isArray(p));
assert.equal(p.length,publishedReleaseIds.length);
assert.equal(new Set(p.map(x=>x.id)).size,p.length);
const published=["smart-excel","stone","marble","reports","hr","download","quotes","care","kitchen","google-maps-reviews-tracker","protech-music","astool","masareef","windows-ready"].sort();
assert.deepEqual(Array.from(p.filter(x=>["public","published"].includes(x.status)),x=>x.id).sort(),published);
assert.equal(p.filter(x=>x.status==="dev").length,0);
assert.ok(!p.some(x=>["omar","reem","recorder","tv"].includes(x.id)));
assert.ok(!fs.existsSync(path.join(root,"assets/previews/recorder.svg")),"Removed preview must not ship");
const allIds=new Set(p.map(x=>x.id));
for(const id of ["kitchen"])assert.ok(allIds.has(id));
for(const item of p){
  for(const field of ["id","title","english","description","details","category","version","preview","previewAlt","displayStatus"]){
    assert.equal(typeof item[field],"string",item.id+":"+field);
    assert.ok(item[field].trim(),item.id+":"+field+" empty");
  }
  assert.ok(Array.isArray(item.features)&&item.features.length>=3,item.id+": insufficient features");
  assert.ok(Array.isArray(item.platforms)&&item.platforms.length>=1);
  assert.equal(item.displayStatus,item.id==="masareef"?"\u0645\u062a\u0627\u062d \u0644\u0644\u062a\u0646\u0632\u064a\u0644":item.id==="windows-ready"?"\u0646\u0633\u062e\u0629 \u0645\u062d\u0645\u0648\u0644\u0629 \u062a\u062c\u0631\u064a\u0628\u064a\u0629 \u063a\u064a\u0631 \u0645\u0648\u0642\u0651\u0639\u0629":item.id==="astool"?"Beta / Preview":item.id==="protech-music"?"Beta 0.4.9 — تجريبي وليس نهائيًا":item.id==="google-maps-reviews-tracker"?"Beta v46 · Setup + Portable":item.id==="kitchen"?"نسخة Beta للتجربة":item.id==="care"?"Portable Preview · غير موقّع":["smart-excel","stone","quotes","reports","hr","download","marble"].includes(item.id)?"Beta · نسخة تجريبية":item.status==="public"?"مكتمل":"قريبًا جدًا");
  assert.match(item.preview,/^assets\/previews\/[a-z0-9_-]+\.(?:svg|png)$/);
  if(item.preview.endsWith(".svg")){
    const svg=read(item.preview);
    assert.match(svg,/<svg\b/);assert.match(svg,/<\/svg>/);
    assert.match(svg,item.id==="masareef"?/viewBox="0 0 108 108"/:/viewBox="0 0 960 540"/);
    assert.doesNotMatch(svg,/<script\b|xlink:href|<foreignObject\b|javascript:/i);
  } else {
    const png=fs.readFileSync(path.join(root,item.preview));
    assert.equal(png.subarray(0,8).toString("hex"),"89504e470d0a1a0a",item.preview+" must be a PNG");
  }
  if(["public","published"].includes(item.status)){
    assert.equal(item.github,"https://github.com/Abdealmalk007/"+{
      "smart-excel":"SmartExcelAnalyzer-30.7",stone:"ProTechStoneManager",marble:"MarbleDeliveryPro",
      reports:"DailyWorkReports-Flexible",hr:"HR",download:"Download-Anything-PRO",quotes:"ProTechQuotesContracts",care:"ProTechWindowsCare",kitchen:"KitchenCADProV5","google-maps-reviews-tracker":"GoogleMapsReviewsTracker","protech-music":"ProTechMusic","astool":"ProTechFleetManager",masareef:"MasareefPlus","windows-ready":"ProTechWindowsReady"
    }[item.id]);
  }else{
    assert.equal(item.github,null,item.id+": coming soon must not link nonexistent repo");
    assert.equal(item.release,null);
  }
}
const html=read("index.html");
assert.match(html,/<html lang="ar" dir="rtl">/);
for(const key of ['id="catalog"','id="search"','id="featured-cards"','id="stat-upcoming"',
                  'id="product-modal"','data-filter="public"','data-filter="dev"'])assert.ok(html.includes(key),key);
for(const f of ["index.html","assets/style.css","assets/v2.css","assets/v3.css","assets/v3.js","assets/v3_1.css","assets/v3_1.js","assets/downloads.css","assets/downloads.js","assets/downloads-ui.js","assets/v3_3.js","assets/v3_3.css","assets/v3_4.js","assets/v3_4.css",".well-known/security.txt","assets/app.js","assets/products.js",
                "favicon.svg","CNAME","robots.txt","sitemap.xml"])assert.ok(fs.existsSync(path.join(root,f)),f);
assert.equal(read("CNAME").trim(),"alghad.digital");
assert.equal(read("google3f39246447a165d6.html"),"google-site-verification: google3f39246447a165d6.html","Google Search Console verification must match original file exactly");
const publicSources=[html,read("assets/products.js"),read("assets/app.js"),read("assets/v3.js"),read("assets/v3_1.js"),read("assets/downloads-ui.js"),read("assets/downloads.js"),read("assets/downloads.css"),read("assets/style.css"),read("assets/v2.css"),read("assets/v3.css"),read("assets/v3_1.css")].join("\n");
assert.doesNotMatch(publicSources,/مطبخ ريم|عالم الصغار|Omar Kids|Reem Kitchen|عُمر/);
// Owner-approved WhatsApp link is allowed only to the documented number.
assert.doesNotMatch(publicSources,/0503276927/);
assert.ok(html.includes('https://wa.me/966503276927?text='));
assert.ok(html.includes('class="protech-whatsapp-float"'));
const officialEmail="admin@alghad.digital";
assert.ok(html.includes('href="mailto:'+officialEmail+'"'));
assert.ok(html.includes('id="copy-protech-email"'));
assert.ok(html.includes('id="contact"'));
assert.ok(html.includes('href="#contact"'));
assert.ok(html.includes("assets/v3_1.js") && read("assets/home-core.bundle.css").replace(/\r\n/g,"\n").includes(read("assets/v3_1.css").replace(/\r\n/g,"\n").trim()));
assert.ok(html.includes('property="og:image" content="https://alghad.digital/assets/social/alghad-digital.png"'));
assert.ok(html.includes('name="twitter:card" content="summary_large_image"'));
assert.ok(fs.existsSync(path.join(root,"assets/social/alghad-digital.png")));
for(const key of ["assets/v3_3.js",'id="release-showcase"','id="security"','id="trust-current-connection"','href="#downloads"'])assert.ok(html.includes(key),key);
assert.ok(read("assets/v3_3.js").includes("isSecureContext"));
assert.ok(read("assets/home-core.bundle.css").replace(/\r\n/g,"\n").includes(read("assets/v3_3.css").replace(/\r\n/g,"\n").trim()));
assert.ok(html.includes('id="gallery-portfolio-count"') && html.includes('id="back-to-top-floating"'));
assert.ok(html.includes("assets/products.js?v=3.4.3"));
assert.ok(html.includes("assets/v3_4.js") && read("assets/home-core.bundle.css").replace(/\r\n/g,"\n").includes(read("assets/v3_4.css").replace(/\r\n/g,"\n").trim()));
assert.ok(read("assets/v3_4.js").includes("history.replaceState"));
assert.doesNotMatch(read("assets/products.js"),/Call Recorder PRO|CALL RECORDER|recorder\.svg/);
assert.ok(read(".well-known/security.txt").includes("Contact: mailto:admin@alghad.digital"));
for(const key of ["assets/downloads.js","assets/downloads-ui.js","/assets/home-core.bundle.css?v=","Content-Security-Policy","upgrade-insecure-requests"])assert.ok(html.includes(key),key);
assert.ok(read("assets/downloads-ui.js").includes("https:") && read("assets/downloads-ui.js").includes('url.hostname !== "github.com"'));
assert.ok(read("assets/v3_1.js").includes(officialEmail));
for(const key of ['id="sort-products"','assets/v3.js"','/assets/home-core.bundle.css?v='])assert.ok(html.includes(key),key);
assert.ok(!html.includes('id="compare-tray"')&&!html.includes('id="compare-dialog"'));
assert.ok(!read("assets/v3.js").includes("hydrateCompareButtons"));
assert.ok(read("assets/v3.js").includes('searchParams.set("app"'));
const js=read("assets/app.js");
for(const word of ['"مكتمل"','"قريبًا جدًا"',"renderFeatured","aria-label"])assert.ok(js.includes(word));
console.log("PASS: 14 projects, 14 public repos, 0 upcoming, 13 preview channels, recorder excluded, HTTPS and CSP.");
