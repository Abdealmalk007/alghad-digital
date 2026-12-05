const {readFileSync} = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const src = readFileSync(require('node:path').resolve(__dirname, '..', 'assets/arcade-play.js'), 'utf8');
class El {
 constructor(tag){this.tagName=tag;this.children=[];this.events={};this.attrs={};this.hidden=false;this.disabled=false;this.textContent="";this.className="";this.classList={add:name=>this.classList.toggle(name,true),toggle:(name,flag)=>{const cur=new Set(this.className.split(" ").filter(Boolean));flag?cur.add(name):cur.delete(name);this.className=[...cur].join(" ")}}}
 addEventListener(k,f){(this.events[k]||=[]).push(f)}
 removeEventListener(k,f){this.events[k]=this.events[k]?.filter(x=>x!==f)}
 setAttribute(k,v){this.attrs[k]=v}
 focus(){this.focused=true}
 append(...elm){this.children.push(...elm)}
 replaceChildren(...elm){this.children=[...elm]}
 get firstElementChild(){return this.children[0]}
 emit(k,params={}){if(!this.disabled) for(const fn of this.events[k]||[])fn(params)}
 click(){this.emit('click')}
 matches(c){return this.className.split(' ').includes(c)}
 by(c){return this.children.flatMap(el=>[...(el.matches(c)?[el]:[]),...el.by(c)])}
}
function setup(slug,lang){
 const doc=new El('document'), box=new El('section'), launch=new El('button'), stage=new El('div');
 const timers=new Map();let serial=0;
 box.dataset={arcadeGame:slug};
 stage.hidden=true;doc.documentElement={lang};doc.hidden=false;
 doc.querySelector=()=>box;
 doc.createElement=t=>new El(t);box.querySelector=s=>s.includes('start')?launch:stage;
 const math=Object.create(Math);math.random=()=>0;
 vm.runInNewContext(src,{document:doc,Intl,Math:math,setTimeout:f=>{timers.set(++serial,f);return serial;},clearTimeout:i=>timers.delete(i)});
 assert.equal(stage.children.length,0);assert.equal(timers.size,0);
 launch.click();assert.equal(stage.hidden,false);assert.equal(launch.hidden,true);
 return {doc,stage,timers,tick(){const event=timers.entries().next().value;assert.ok(event);timers.delete(event[0]);event[1]()}};
}
const status = (s,re) => assert.match(s.by('ag-status')[0].textContent,re);
for (const lang of ['ar','en']) {
 let g=setup('memory',lang),s=g.stage,c=s.by('ag-cell');assert.equal(c.length,12);
 c[0].click();c[1].click();assert.equal(g.timers.size,1);g.tick();
 assert.equal(s.by('ag-face').length,0);
 for(const [a,b] of [[0,6],[1,7],[2,8],[3,9],[4,10],[5,11]]){c[a].click();c[b].click();}
 status(s,/فزت|You won/);assert.equal(s.by('ag-matched').length,12);s.by('ag-btn')[0].click();assert.equal(s.by('ag-matched').length,0);
 g=setup('lights',lang);s=g.stage;c=s.by('ag-cell');assert.equal(c.length,25);
 for(let i=1;i<=6;i++)c[i].click();
 assert.equal(s.by('ag-lit').length,0);status(s,/فزت|You won/);
 g=setup('tic-tac-toe',lang);s=g.stage;c=s.by('ag-cell');assert.equal(c.length,9);
 c[0].click();assert.equal(c[0].textContent,'X');assert.equal(c[4].textContent,'O');
 c[1].click();assert.equal(c[2].textContent,'O');assert.equal(s.by('ag-o').length,2);
 g=setup('sprint',lang);s=g.stage;c=s.by('ag-track');assert.equal(c.length,24);
 assert.ok(c[22].matches('ag-car'));s.emit('keydown',{key:'ArrowRight',preventDefault:()=>{}});assert.ok(c[23].matches('ag-car'));
 g.doc.hidden=true;g.doc.emit('visibilitychange');assert.equal(g.timers.size,0);status(s,/متوقف|paused/);
 s.by('ag-btn')[2].click();assert.equal(g.timers.size,1);
 for(let i=0;i<50;i++)g.tick();
 status(s,/فزت|You won/);assert.equal(g.timers.size,0);
 g=setup('snake',lang);s=g.stage;c=s.by('ag-spot');assert.equal(c.length,196);
 for(let i=0;i<4;i++)g.tick();
 assert.equal(s.by('ag-sbody').length,4);
 s.by('ag-btn')[1].click();g.tick();assert.equal(s.by('ag-shead')[0],c[6*14+9]);
 s.by('ag-btn')[4].click();assert.equal(g.timers.size,0);
 s.by('ag-btn')[4].click();for(let i=0;i<7;i++)g.tick();
 status(s,/انتهت|Round over/);assert.equal(g.timers.size,0);
}
console.log('ARCADE_GAMEPLAY_PASS: 5 games × 2 locales, no autoplay, reset/pause, keyboard and touch');
