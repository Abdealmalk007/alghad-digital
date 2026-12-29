"use strict";
const {canonicalPageCount, generatedCount}=require('./catalog-expectations.cjs');
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const root=path.resolve(__dirname,"..");
const domain="https://alghad.digital";
const routes=["/","/programs/","/news/","/free-windows-tools/","/ai-news/",
 "/tech-companies/","/cars/","/about/","/security/","/privacy/","/protech/",
 ...["smart-excel","stone","marble","reports","hr","kitchen","download","care","quotes","google-maps-reviews-tracker","protech-music","astool"].map(x=>"/programs/"+x+"/"),"/windows-office/","/top-5/"];
assert.equal(routes.length,25);
const read=rel=>fs.readFileSync(path.join(root,rel),"utf8");
const releaseFacts=require("./release-facts.cjs")(root);
const english=[];
const arabic=[];
for(const route of routes){
  const relative=route.slice(1);
  const a=read((relative||"")+"index.html");
  const e=read("en/"+relative+"index.html");
  const arUrl=domain+route;
  const enUrl=domain+"/en/"+relative;
  assert.ok(a.includes('<html lang="ar" dir="rtl">'),"Arabic RTL: "+route);
  assert.ok(e.includes('<html lang="en" dir="ltr">'),"English LTR: "+route);
  assert.ok(a.includes('hreflang="ar" href="'+arUrl+'"'),"Arabic hreflang ar "+route);
  assert.ok(a.includes('hreflang="en" href="'+enUrl+'"'),"Arabic hreflang en "+route);
  assert.ok(e.includes('hreflang="en" href="'+enUrl+'"'),"English hreflang en "+route);
  assert.ok(e.includes('hreflang="ar" href="'+arUrl+'"'),"English hreflang ar "+route);
  assert.ok(e.includes('hreflang="x-default" href="'+arUrl+'"'),"x-default Arabic "+route);
  assert.ok(a.includes('<link rel="canonical" href="'+arUrl+'">'),"Arabic canonical "+route);
  assert.ok(e.includes('<link rel="canonical" href="'+enUrl+'">'),"English canonical "+route);
  assert.ok(e.includes('href="'+route+'" hreflang="ar"'),"Same-origin AR switch backlink "+route);
  assert.ok(a.includes('href="/en/'+relative+'"'),"Same-origin EN switch hyperlink "+route);
  assert.ok(e.includes('class="en-lang-switch"'),"Visible AR button "+route);
  assert.ok(a.includes('class="lang-toggle"'),"Visible EN button "+route);
  const heading=(e.match(/<h1\b[^>]*>([\s\S]*?)<\/h1>/g)||[]);
  assert.equal(heading.length,1,"Single EN H1 "+route);
  assert.ok(e.includes('name="description"'),"EN description "+route);
  assert.ok(!e.includes('name="keywords"'),"No obsolete SEO keywords "+route);
  assert.ok(!/Call Recorder PRO|Kids App Omar|Reem Recipes/.test(e),"Excluded projects stay excluded");
  assert.ok(e.includes('property="og:locale" content="en_US"'));
  assert.ok(e.includes('href="/assets/en.css"'));
  const revisedHeader = ["/", "/programs/", "/news/"].includes(route);
  const logo = revisedHeader ? "/assets/brand/dawn-g.svg" : "/icon-192.png?v=6";
  assert.ok(e.includes('src="'+logo+'"'),"Approved brand logo "+route);
  assert.ok(fs.statSync(path.join(root,logo.slice(1).split("?")[0])).size>0,"Logo asset exists "+route);
  assert.ok(e.includes('mailto:admin@alghad.digital'));
  english.push(e);
  arabic.push(a);
}
assert.equal(english.length,25);
const homepage=english[0];
function assertCompleteProductCards(html, label){
  const ids=[...html.matchAll(/class="en-product-card" data-product="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(ids.length,releaseFacts.productCount,label+" count");
  assert.equal(new Set(ids).size,ids.length,label+" duplicate IDs");
  assert.deepEqual([...ids].sort(),[...releaseFacts.productIds].sort(),label+" approved ID inventory");
}
assert.ok(homepage.indexOf('id="programs"')<homepage.indexOf('id="news"'),"Product-first English homepage");
assert.ok(homepage.includes('id="downloads"'));
assert.ok(homepage.indexOf('id="downloads"')<homepage.indexOf('id="news"'),"Downloads before news");
assertCompleteProductCards(homepage,"English homepage");
assert.equal((homepage.match(/class="en-release-card"/g)||[] ).length,releaseFacts.recommendedProducts,"Only approved recommended preview download choices");
assertCompleteProductCards(english[10],"English ProTech profile");
assert.ok(homepage.includes('id="en-search"'),"English search");
assert.ok(homepage.includes('data-en-filter="public"'),"English filter");
assert.ok(homepage.includes('href="/en/programs/"'),"Homepage keeps the direct program directory link");
if(homepage.includes('href="#downloads"')){
  assert.equal((homepage.match(/\bid="downloads"/g)||[]).length,1,"Secondary downloads link resolves to the existing downloads section");
}
// Validate all EN release assets are official and approved. Never publish guessed files.
const releaseUrls=(homepage.match(/https:\/\/github\.com\/Abdealmalk007\/[^" ]+\/releases\/download\/[^"]+/g)||[]);
assert.ok(new Set(releaseUrls).size>=releaseFacts.recommendedProducts,"Include recommended release files");
for(const u of releaseUrls)assert.ok(releaseFacts.knownFiles.has(u),"All download URLs must come from verified release manifest: "+u);
for(const u of releaseUrls)assert.match(u,/^https:\/\/github\.com\/Abdealmalk007\/[A-Za-z0-9_.-]+\/releases\/download\/[^"<> ]+$/);
// Product pages with no release must not offer made-up buttons.
for(const slug of ["kitchen"]){
  const page=read("en/programs/"+slug+"/index.html");
  assert.ok(page.includes("KitchenCADProV5_KITCHEN_DESIGN_BETA_R3_20261118_PORTABLE.zip"),"Verified Kitchen Beta is downloadable");
}
for(const slug of ["stone","download","hr","marble","reports","quotes","care"]){
  const page=read("en/programs/"+slug+"/index.html");
  assert.ok(page.includes('class="en-download-item"'),"Real release variants "+slug);
}
const sitemap=read("sitemap.xml");
assert.equal((sitemap.match(/<loc>/g)||[]).length,canonicalPageCount);
for(const route of routes){
  assert.ok(sitemap.includes("<loc>"+domain+route+"</loc>"));
  assert.ok(sitemap.includes("<loc>"+domain+"/en/"+route.slice(1)+"</loc>"));
}
const workflow=read(".github/workflows/update-tech-news.yml");
assert.ok(workflow.includes('cron: "30 4 * * *"'),"Keep 7:30 daily job");
assert.ok(workflow.includes("python scripts/build_en.py"),"Daily rebuild EN");
assert.ok(workflow.includes("node tests/bilingual-test.cjs"),"Daily bilingual QA");
assert.ok(workflow.includes("git add -- en/"),"Daily stage of English content");
const publisher=read("Publish_To_GitHub.ps1");
assert.ok(publisher.includes("scripts/build_en.py"));
assert.ok(publisher.includes("tests/bilingual-test.cjs"));
assert.ok(publisher.includes("$englishPages.Count -ne 25"));
const css=read("assets/en.css");
assert.ok(css.includes(".en-lang-switch"));
const src=read("assets/en.js");
assert.ok(src.includes('data-en-filter')||src.includes("dataset.enFilter"));
console.log(`BILINGUAL_QA_PASS AR=${routes.length} EN=${routes.length} TOTAL_SITEMAP=${routes.length*2} REAL_DOWNLOADS=${releaseFacts.recommendedProducts} ARABIC_DEFAULT=yes`);
