"use strict";
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const script=fs.readFileSync('assets/top5-hub.js','utf8');
function run(start,denyHistory=false){
 const handlers={}, tabs=['alpha','beta'].map(id=>({dataset:{top5Id:id},tabIndex:0,attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v},getAttribute(k){return this.attrs[k]},addEventListener(k,v){this.events[k]=v},focus(){}}));
 const panels=tabs.map(x=>({id:'top5-panel-'+x.dataset.top5Id,hidden:false}));
 const root={querySelectorAll(s){return s.includes('tabpanel')?panels:tabs},querySelector(){return null}};
 const location={href:'https://example.test/en/top-5/'+start,hash:start};
 const history={replaceState(_a,_b,url){if(denyHistory)throw new Error('History denied');location.hash=url.slice(url.indexOf('#'));}};
 const sandbox={document:{getElementById:id=>id==='top5-hub'?root:null,documentElement:{dir:'ltr'}},location,history,URL,window:{addEventListener(k,v){handlers[k]=v}},decodeURIComponent};
 vm.runInNewContext(script,sandbox);
 const check=id=>{assert.equal(tabs.find(t=>t.attrs['aria-selected']==='true').dataset.top5Id,id);assert.equal(panels.filter(p=>!p.hidden).length,1)};
 return {tabs,location,handlers,check};
}
for(const hash of ['','#not-a-category','#category-%','#category-%E0%A4%A','#category-missing'])run(hash).check('alpha');
run('#category-beta').check('beta');
run('#category-%62eta').check('beta');
const blocked=run('',true);blocked.tabs[1].events.click();blocked.check('beta');assert.equal(blocked.location.hash,'');
const changed=run('');changed.location.hash='#category-beta';changed.handlers.hashchange();changed.check('beta');
changed.location.hash='#category-%';changed.handlers.hashchange();changed.check('beta');
console.log('TOP5_HASH_RUNTIME_PASS malformed/unknown/encoded/history-denied/hashchange');
