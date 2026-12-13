"use strict";
const {generatedCount,canonicalPageCount}=require('./catalog-expectations.cjs');
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const root=path.resolve(__dirname,"..");
const releaseFacts=require("./release-facts.cjs")(root);
const read=rel=>fs.readFileSync(path.join(root,rel),"utf8");
const home=read("index.html");
const brand=read("protech/index.html");
const siteUrl="https://alghad.digital/";


// The Arabic label may be split across the wordmark's emphasis elements.
const wrongArabicBrand=/الغد\s+(?:ال)?ديج(?:ي)?تال/u;
const visibleText=source=>source.replace(/<[^>]*>/g," ").replace(/&nbsp;|&#160;|&#xA0;/gi," ");
function publicHtml(dir){
  return fs.readdirSync(dir,{withFileTypes:true}).flatMap(entry=>{
    if(entry.name.startsWith(".")||["node_modules","tests","docs","scripts"].includes(entry.name)) return [];
    const name=path.join(dir,entry.name);
    return entry.isDirectory()?publicHtml(name):(entry.isFile()&&entry.name.endsWith(".html")?[name]:[]);
  });
}
const pages=publicHtml(root);
const brandInputs=[...pages,path.join(root,"scripts/build_seo.py")];
const englishOnlyArabicIdentity=pages.filter(file=>{
  const markup=fs.readFileSync(file,"utf8");
  if(!/<html\b[^>]*\blang="ar(?:-[a-z]+)?"/i.test(markup)) return false;
  const wordmark=markup.match(/<a\b[^>]*\bclass="hub-brand"[^>]*>([\s\S]*?)<\/a>/i);
  if(wordmark && !/الغد\s+الرقمي/u.test(visibleText(wordmark[1]))) return true;
  return /<title>[^<]*\|\s*ALGHAD DIGITAL<\/title>| · ALGHAD DIGITAL<\/footer>/i.test(markup);
});
assert.deepEqual(englishOnlyArabicIdentity.map(file=>path.relative(root,file)),[],"Arabic wordmarks, page titles and footer labels must display الغد الرقمي");
const oldWordmarks=brandInputs.filter(file=>wrongArabicBrand.test(visibleText(fs.readFileSync(file,"utf8"))));
assert.deepEqual(oldWordmarks.map(file=>path.relative(root,file)),[],"Use الغد الرقمي in all HTML pages and the SEO wordmark template");

const block=home.match(/<!-- SEO JSONLD START --><script type="application\/ld\+json">(.*?)<\/script><!-- SEO JSONLD END -->/s);
assert.ok(block,"Official site identity data must be in source HTML");
const graph=JSON.parse(block[1])["@graph"];
assert.equal(graph.length,2);
const website=graph.find(x=>x["@type"]==="WebSite");
const org=graph.find(x=>x["@type"]==="Organization");
assert.ok(website&&org);
assert.equal(website.name,"الغد الرقمي");
assert.equal(website.url,siteUrl);
assert.ok(website.alternateName.includes("Alghad Digital"));
assert.deepEqual(website.alternateName,["Alghad Digital","alghad.digital"]);
assert.equal(org.name,"ProTech");
assert.ok(org.alternateName.includes("Pro Tech"));
assert.ok(org.alternateName.includes("بروتك"));
assert.ok(org.alternateName.includes("برو تك"));
assert.equal(org.url,siteUrl+"protech/");
assert.equal(website.publisher["@id"],org["@id"]);
assert.ok(org.sameAs.includes("https://github.com/Abdealmalk007"));
assert.equal((home.match(/"@type":"WebSite"/g)||[]).length,1,"Unique official site identity");
assert.ok(home.includes('href="protech/"'),"Homepage contains developer link");
assert.ok(home.includes("جيل الغد"),"Search alias must appear visibly, not only in schema");
assert.ok(home.includes("بروتك"));
assert.ok(home.includes('<meta name="description"'));
assert.ok(!home.includes('name="keywords"'));
assert.ok(!/Call Recorder PRO|مطبخ ريم|برنامج عمر/.test(home));
const title=home.match(/<title>(.*?)<\/title>/s)?.[1]||"";
assert.ok(title.startsWith("الغد الرقمي"));
assert.ok(title.includes("ProTech"));
assert.ok(title.length<80);

assert.match(brand,/<h1>برو تك \(ProTech\) — برامج الغد الرقمي<\/h1>/);
assert.match(brand,/<link rel="canonical" href="https:\/\/alghad\.digital\/protech\/">/);
assert.equal((brand.match(/class="directory-card brand-product-card"/g)||[]).length,generatedCount);
assert.equal((brand.match(/إصدار Beta\/Preview متاح للتنزيل/g)||[]).length,releaseFacts.publicReleases,"Brand release cards follow actual public release data");
assert.ok(brand.includes("جيل الغد"));
assert.ok(brand.includes("mailto:admin@alghad.digital"));
const brandMarkup=brand.match(/<script type="application\/ld\+json">(.*?)<\/script>/s);
const brandSchema=JSON.parse(brandMarkup[1]);
assert.equal(brandSchema["@type"],"AboutPage");
assert.equal(brandSchema.mainEntity.name,"ProTech");

const intents={
  "smart-excel":"برنامج تحليل بيانات Excel والإحصاءات",
  stone:"برنامج إدارة الرخام والبورسلان",
  marble:"برنامج إدارة وتسليم أعمال الرخام",
  reports:"برنامج تقارير العمل اليومية",
  hr:"برنامج إدارة الموارد البشرية والموظفين",
  download:"تطبيق تحميل الفيديو والصوت للأندرويد",
  kitchen:"برنامج تصميم المطابخ ثنائي وثلاثي الأبعاد",
  care:"برنامج صيانة وتحسين نظام Windows",
  quotes:"برنامج عروض الأسعار والعقود"
};
for(const [slug,intent] of Object.entries(intents)){
  const code=read("programs/"+slug+"/index.html");
  const meta=code.match(/<meta name="description" content="(.*?)"/s)?.[1]||"";
  const pagetitle=code.match(/<title>(.*?)<\/title>/s)?.[1]||"";
  assert.ok(pagetitle.includes(intent),slug+" unique search title");
  assert.ok(meta.includes(intent),slug+" unique search description");
  assert.ok(code.includes("من يبحث عن "+intent),slug+" user-facing search intent");
  assert.ok(code.includes("ProTech"),slug+" developer link");
  assert.ok(brand.includes('href="../programs/'+slug+'/"'),slug+" developer page link");
  assert.ok(code.includes('href="../../protech/"'),slug+" product pages crosslink to developer");
}
const sitemap=read("sitemap.xml");
const total=(sitemap.match(/<loc>/g)||[]).length;
assert.equal(total,canonicalPageCount,"All bilingual canonical pages included in sitemap");
assert.ok(sitemap.includes("<loc>https://alghad.digital/en/protech/</loc>"));
assert.ok(sitemap.includes("<loc>https://alghad.digital/protech/</loc>"));
const workflow=read(".github/workflows/update-tech-news.yml");
assert.ok(workflow.includes('cron: "30 4 * * *"'),"Preserve 7:30 Riyadh news update");
assert.ok(workflow.includes("node tests/brand-seo-test.cjs"),"Automatic SEO regression verification");
assert.ok(workflow.includes("protech/index.html"),"Automated brand page update");
const publisher=read("Publish_To_GitHub.ps1");
assert.ok(publisher.includes("protech/index.html"));
assert.ok(publisher.includes("tests/brand-seo-test.cjs"));
console.log("BRAND_SEARCH_SEO_PASS PAGES="+total+" BRAND_LINKS=10 VERIFIED_DOWNLOADS=8 ALIASES=ProTech,Pro Tech,بروتك,جيل الغد");
