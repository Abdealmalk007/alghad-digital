"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const root=path.resolve(__dirname,".."),read=f=>fs.readFileSync(path.join(root,f),"utf8").replace(/\r\n/g,"\n");
const h=read("index.html");
const groups={core:["style.css","v2.css","v3.css","v3_1.css","downloads.css","v3_3.css","v3_4.css"],secondary:["seo-home.css","product-first.css","language.css","share.css","refinement.css"]};
for(const [name,files] of Object.entries(groups)){
 const payload=files.map(f=>"/* "+f+" */\n"+read("assets/"+f).trimEnd()+"\n").join("\n");
 const bundle=read("assets/home-"+name+".bundle.css");
 assert.equal(bundle,payload);
 const digest=crypto.createHash("sha256").update(payload).digest("hex").slice(0,12);
 assert.ok(h.includes("/assets/home-"+name+".bundle.css?v="+digest));
 for(const f of files)assert.ok(!new RegExp('<link rel="stylesheet" href="(?:/)?assets/'+f.replace(".","\\.")+'(?:\\?[^"]*)?"').test(h));
}
const styles=[...h.matchAll(/<link rel="stylesheet" href="([^"]+)"/g)].map(m=>m[1].split("?")[0].replace(/^\//,""));
const expected=["home-core.bundle.css","editorial.css","home-secondary.bundle.css","site-search.css","topic-tags.css","program-experience.css","contact-safe.css","home-redesign-v4.css","hero-adfree-v5.css","top5-hub.css","analytics-consent.css","v6.css","fonts/plex.css","v7.css","v8.css","v8-quality.css","social-links.css","approved-design.css","approved-about.css"].map(f=>"assets/"+f);
if (fs.existsSync(path.join(root,"assets/home-programs.css"))) expected.push("assets/home-programs.css");
expected.push("assets/home-front-news.css","assets/site-review.css");
const store=JSON.parse(read("config/microsoft-store-releases.json"));
const publishedStore=Object.entries(store.published).filter(([slug,item])=>item.visibility==="public"&&/^[A-Z0-9]{12}$/.test(item.store_id));
if(publishedStore.length){
 expected.push("assets/store-downloads.css");
 assert.ok(h.includes('/assets/store-listings-data.js?v=1'));
 assert.ok(h.includes('/assets/store-downloads.js?v=1'));
 for(const [,item] of publishedStore)assert.ok(h.includes("https://apps.microsoft.com/detail/"+item.store_id));
}
assert.deepEqual([...styles].sort(),[...expected].sort());
assert.equal(new Set(styles).size,expected.length);
for(const prefix of ["","en/"])for(const id of ["smart-excel","reports","hr","download"]){
 const page=read(prefix+"programs/"+id+"/index.html");assert.equal((page.match(/V6_TUTORIAL_BEGIN/g)||[]).length,1);assert.ok(page.includes('data-v6-tutorial="'+id+'"'));
 if(id==="download")assert.ok(page.includes("/assets/screenshots/download-v6-tools-20261029.webp"));
}
const img=fs.readFileSync(path.join(root,"assets/screenshots/download-v6-tools-20261029.webp"));assert.equal(img.toString("ascii",0,4),"RIFF");assert.equal(img.toString("ascii",8,12),"WEBP");assert.ok(img.length<150000);
const w=read(".github/workflows/update-tech-news.yml");assert.ok(w.indexOf("bundle_home_css.py --restore")<w.indexOf("scripts/prerender_home.py"));assert.ok(w.indexOf("run: python scripts/bundle_home_css.py\n")>w.indexOf("scripts/polish_search_snippets.py"));
console.log("V63_PASS styles="+styles.length+" tutorials=8 screenshotBytes="+img.length);
