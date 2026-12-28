"use strict";
// Minimal DOM surface: execute real editorial/news/search scripts using fixture records.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const root=path.resolve(__dirname,"..");
const missing="Unseen zero-success translation checkpoint";
const available="خبر عربي متحقق للاختبار";
const row={title:missing,title_ar:null,translation_status:"unavailable",language:"en",url:"https://theverge.com/qa",published_at:new Date().toISOString(),source_name:"Fixture",category:"التقنية"};
const good={...row,title:"Original translated headline",title_ar:available,translation_status:"machine",url:"https://theverge.com/qa-valid"};
class Element{
 constructor(tag="div"){this.tag=tag;this.children=[];this.handlers={};this.map={};this.dataset={};this.classList={add(){},remove(){},toggle(){}};this._text="";this.value="";this.hidden=false}
 set textContent(t){this._text=String(t);this.children=[]}
 get textContent(){return this._text+this.children.map(c=>typeof c==="string"?c:c.textContent).join("")}
 append(...v){this.children.push(...v)}
 appendChild(v){this.append(v);return v}
 replaceChildren(...v){this.children=v;this._text=""}
 querySelector(k){return this.map[k]||(this.map[k]=new Element())}
 querySelectorAll(){return []}
 addEventListener(k,cb){this.handlers[k]=cb}
 setAttribute(){}
 focus(){}
 getClientRects(){return [1]}
}
function doc(lang="ar"){
 const body=new Element("body"),head=new Element("head"),nodes={};
 return {body,head,documentElement:{lang},readyState:"complete",activeElement:null,
 createElement:t=>new Element(t),createDocumentFragment:()=>new Element("fragment"),createTextNode:t=>String(t),
 querySelector(){return null},querySelectorAll(){return []},getElementById:id=>nodes[id]||null,addEventListener(){},nodes};
}
function run(file,document,window){
 vm.runInNewContext(fs.readFileSync(path.join(root,file),"utf8"),{document,window,URL,Date,Intl,Promise,setTimeout,clearTimeout,console},{timeout:2000});
}
const ed=doc(); ed.nodes["technology-news-grid"]=new Element();
run("assets/editorial.js",ed,{AL_GHAD_NEWS:{articles:[row,good]}});
assert.ok(ed.nodes["technology-news-grid"].textContent.includes(available));
assert.ok(!ed.nodes["technology-news-grid"].textContent.includes(missing));
const ind=doc(),industryRoot=new Element();industryRoot.dataset.industryTopic="ai";ind.querySelectorAll=()=>[industryRoot];
run("assets/industry-news.js",ind,{AL_GHAD_INDUSTRY_NEWS:{topics:{ai:{articles:[{...row,topic:"ai",official:true,url:"https://openai.com/qa"},{...good,topic:"ai",official:true,url:"https://openai.com/qa-valid"}]}},sources:[]}});
assert.ok(industryRoot.querySelector("[data-industry-list]").textContent.includes(available));
assert.ok(!industryRoot.querySelector("[data-industry-list]").textContent.includes(missing));
async function search(lang){
 const d=doc(lang),records=[{id:"missing",kind:"news",lang:"en",title:missing,description:"Fixture",content:missing,url:"/en/news/"}];
 for(let i=0;i<22;i++)records.push({id:"page"+i,kind:"page",lang:"ar",title:"other "+i,url:"/news/",description:"Other"});
 const w={AL_GHAD_SITE_SEARCH:{schema:1,records},AL_GHAD_HUB_SEARCH:[]};
 run("assets/site-search.js",d,w);
 const trigger=d.body.children[0],layer=d.body.children[1];layer.querySelector(".sitewide-search-input").value=missing;
 trigger.handlers.click();await Promise.resolve();await Promise.resolve();await new Promise(r=>setTimeout(r,30));
 return layer.querySelector(".sitewide-search-list").textContent;
}
(async()=>{assert.ok(!(await search("ar")).includes(missing));assert.ok((await search("en")).includes(missing));console.log("ARABIC_CLIENT_SURFACES_PASS editorial industry and Arabic search exclude missing headline; English search retains it")})().catch(e=>{console.error(e);process.exitCode=1});
