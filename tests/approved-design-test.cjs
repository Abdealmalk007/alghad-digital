"use strict";
const {readFileSync,existsSync}=require("node:fs");
const assert=require("node:assert/strict");
const path=require("node:path");
const root=path.resolve(__dirname,".."),read=p=>readFileSync(path.join(root,p),"utf8");
for(const prefix of ["","en/"]){
 const home=read(prefix+"index.html");
 const quick=home.match(/<!-- V8_PORTAL_BEGIN -->.*?<!-- V8_PORTAL_END -->/s)?.[0];
 assert.equal((quick.match(/class="approved-shortcut"/g)||[]).length,8);
 assert.ok(quick.includes('class="approved-emblem"')&&quick.includes('class="approved-quick-directory"'));
 const contact=home.match(/<section class="approved-contact.*?<\/section>/s)?.[0];
 assert.ok(contact.includes('href="mailto:')&&contact.includes('https://wa.me/')&&!contact.includes('+966 '));
 assert.ok(!/>(?:[^<]*@gmail\.com)[^<]*</.test(contact));
 const wa=contact.match(/href="(https:\/\/wa.me\/[^"]+)"/)[1];
 assert.match(new URL(wa).searchParams.get('text'),prefix?/contact you about/:/أرغب بالتواصل معكم بخصوص/);
 const ids=prefix
   ? [...home.matchAll(/<article class="en-product-card" data-product="([a-z0-9-]+)"/g)].map(m=>m[1])
   : [...home.matchAll(/data-prerender-product="([a-z0-9-]+)"/g)].map(m=>m[1]);
 assert.deepEqual(ids.slice(0,6),["masareef","hr","download","reports","astool","smart-excel"]);
 assert.equal(new Set(ids).size,ids.length);
 assert.ok(home.includes('/assets/approved-design.css?v=3'));
 const about=home.match(/<section id="about" class="approved-about.*?<\/section>/s)?.[0];
 assert.ok(about&&about.includes(`href="/${prefix}programs/"`));
 assert.equal((about.match(/<li>/g)||[]).length,4);
 assert.ok(home.includes('/assets/approved-about.css?v=3'));
 const trust=home.match(/<section id="(?:security|trust)" class="approved-trust".*?<\/section>/s)?.[0];
 const next=home.match(/<!-- APPROVED_NEXT_BEGIN -->.*?<!-- APPROVED_NEXT_END -->/s)?.[0];
 assert.equal((trust.match(/<li>/g)||[]).length,3);
 assert.ok(trust.includes(`href="/${prefix}articles/verify-download-sha256/"`));
 assert.equal((next.match(/<a href=/g)||[]).length,3);
 const faq=home.indexOf(prefix?'id="approved-english-faq"':'id="faq"'),end=home.indexOf('</main>');
 assert.ok(faq>home.indexOf('id="contact"')&&faq<end);
 const faqBlock=home.slice(faq,end);
 assert.equal((faqBlock.match(/<details>/g)||[]).length,4);
 assert.match(faqBlock,/class="approved-faq-header"/);
 assert.equal((faqBlock.match(/<span aria-hidden="true">\+<\/span>/g)||[]).length,4);
 assert.doesNotMatch(faqBlock,/03 \/ FAQ/);
 for(const route of ["","news/","top-5/","ai-news/","tech-companies/","cars/"]){
   const h=read(prefix+route+"index.html");
   const images=[...h.matchAll(/class="editorial-art" src="([^"]+)"/g)].map(m=>m[1]);
   assert.doesNotMatch(h,/src="\/assets\/editorial\/|class="editorial-story-art"/,prefix+route);
   assert.ok(images.every(i=>i.startsWith("/assets/news-photos/")&&existsSync(path.join(root,i.slice(1)))));
   assert.ok(h.includes('/assets/approved-design.css?v='+(route?2:3)));
 }
}
console.log("APPROVED_DESIGN_PASS RTL LTR shortcuts, contacts, FAQ order and original-or-no-photo news");
