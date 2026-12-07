const {readFileSync} = require('node:fs');
const assert = require('node:assert/strict');
const path = require('node:path');
const read = p => readFileSync(path.join(__dirname,'..',p),'utf8');
const games = ['sprint','memory','lights','tic-tac-toe','snake'];
const sitemap = read('software/sitemap.xml');
for(const locale of ['', 'en/']){
 const root = locale+'software/gaming/';
 const html = read(root+'index.html');
 const ar = locale==='';
 const play=html.indexOf('id="play-now"'),downloads=html.indexOf('id="free-games"'),tools=html.indexOf('id="gaming-tools"');
 assert.ok(play>0&&downloads>play&&tools>downloads);
 assert.equal((html.match(/class="arc-card arc-download"/g)||[]).length,6);
 assert.equal((html.match(/class="hub-card"/g)||[]).length,17);
 assert.equal((html.match(/class="arc-featured"/g)||[]).length,1);
 assert.ok(!html.includes('arcade-play.js'));
 assert.ok(!html.includes('<iframe'));
 const poki = Array.from(html.matchAll(/href="(https:\/\/poki\.com\/[^"]+)"/g), match => match[1]);
 assert.equal(poki.length,7);
 assert.equal(poki[0],'https://poki.com/'+(ar?'ar':'en')+'/g/level-devil');
 assert.equal((html.match(/class="arc-photo"/g)||[]).length,2);
 for (const game of ['supertuxkart','openttd']){
   const art = '/assets/game-photos/'+game+'.webp';
   assert.ok(html.includes('src="'+art+'"'));
   assert.equal(readFileSync(path.join(__dirname,'..',art.slice(1))).subarray(8,12).toString(),'WEBP');
 }
 assert.ok(!html.includes('poki-cdn.com'));
 for(const game of games){
   const url='/'+root+'play/'+game+'/';
   assert.ok(!html.includes('href="'+url+'"'));
   const player=read(url.slice(1)+'index.html');
   assert.ok(player.includes('rel="canonical" href="https://alghad.digital'+url+'"'));
   assert.ok(!sitemap.includes('<loc>https://alghad.digital'+url+'</loc>'));
   assert.ok(player.includes('data-arcade-game="'+game+'"'));
   assert.ok(player.includes('data-arcade-stage hidden'));
   assert.ok(player.includes('connect-src \'none\''));
   assert.ok(player.includes('hreflang="'+(ar?'en':'ar')+'" lang="'+(ar?'en':'ar')+'"'));
 }
}
console.log('ARCADE_ROUTES_PASS: 7 Poki links per locale, 2 licensed screenshots, legacy direct URLs retained');
