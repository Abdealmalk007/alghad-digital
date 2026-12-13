// Node 22+, playwright-core and Chrome. Run from the repository root.
// Use an isolated loopback origin and a disposable Chrome profile.
const {chromium}=require('playwright-core')
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'..')
const currentCache=fs.readFileSync(path.join(root,'sw.js'),'utf8').match(/const CACHE="([^"]+)"/)[1]
let previous=true
const server=http.createServer((req,res)=>{
 const pathname=new URL(req.url,'http://localhost').pathname
 const file=path.resolve(root,'.'+pathname.replace(/\/$/,'/index.html'))
 if(!file.startsWith(root+path.sep)||!/^\/(assets\/|programs\/|en\/programs\/|sw\.js$|offline\.html$|icon-)/.test(pathname)){res.writeHead(404);res.end();return}
 fs.readFile(file,(error,data)=>{
 if(error){res.writeHead(404);res.end();return}
 if(previous && pathname==='/sw.js')data=data.toString().replace(currentCache,'alghad-v7-fixture')
 const type={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2','.png':'image/png'}
 res.writeHead(200,{'Content-Type':type[path.extname(file)]||'application/octet-stream','Cache-Control':'no-cache'});res.end(data)
 })
})
;(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r))
 const origin='http://127.0.0.1:'+server.address().port
 const b=await chromium.launch({channel:process.env.CHROME_CHANNEL || 'chrome'})
 try{
 const plain=await b.newPage({javaScriptEnabled:false,viewport:{width:375,height:812}})
 for(const slug of ['/programs/','/en/programs/']){
 await plain.goto(origin+slug)
 assert.ok(await plain.locator('#v8-nav-list').isVisible())
 assert.equal(await plain.locator('.release-facts').count()>=13,true)
 assert.equal(await plain.locator('img[fetchpriority="high"]').count(),1)
 assert.equal(await plain.locator('.ui-program-toolbar').isVisible(),false)
 }
 console.log('STATIC PASS')
 await plain.close()
 const ctx=await b.newContext({isMobile:true,hasTouch:true,viewport:{width:375,height:812},reducedMotion:'reduce'})
 const p=await ctx.newPage()
 p.setDefaultTimeout(9000)
 await p.goto(origin+'/programs/')
 await p.waitForFunction(()=>navigator.serviceWorker.controller)
 assert.ok((await p.evaluate(()=>caches.keys())).includes('alghad-v7-fixture'))
 await p.evaluate(()=>caches.open('other-app'))
 previous=false
 await p.evaluate(async()=>{const r=await navigator.serviceWorker.ready;await r.update()})
 await p.locator('.v7-update').waitFor()
 await Promise.all([p.waitForEvent('load'),p.tap('.v7-update')])
 const keys=await p.evaluate(()=>caches.keys())
 assert.ok(keys.includes('other-app')&&keys.includes(currentCache)&&!keys.includes('alghad-v7-fixture'))
 console.log('UPGRADE PASS',keys)
 for(const slug of ['/programs/','/en/programs/']){
 await p.goto(origin+slug)
 await p.tap('.v8-mobile-toggle');assert.ok(await p.locator('#v8-nav-list').isVisible())
 await p.tap('.v8-mobile-toggle')
 await p.tap('#program-query');await p.fill('#program-query','masareef')
 assert.equal(await p.locator('main :is(.directory-card,.en-product-card):visible').count(),1)
 await p.tap('#program-reset');assert.equal(await p.locator('#program-query').inputValue(),'')
 const ax=await ctx.newCDPSession(p)
 const tree=await ax.send('Accessibility.getFullAXTree')
 const inputs=tree.nodes.filter(n=>!n.ignored && ['searchbox','combobox','checkbox'].includes(n.role.value))
 assert.ok(inputs.length>=3 && inputs.every(n=>n.name.value))
 console.log('TOUCH AX PASS',slug,inputs.map(n=>n.name.value))
 }
 await ctx.setOffline(true)
 const r=await p.goto(origin+'/programs/')
 assert.equal(r.status(),200)
 assert.equal((await p.title()),fs.readFileSync(path.join(root,'offline.html'),'utf8').match(/<title>(.*?)<\/title>/)[1])
 console.log('OFFLINE PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>server.close())
