const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const scope={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../assets/products.js'),'utf8'),scope,{timeout:1000});
const ids=scope.window.AL_GHAD_PRODUCTS.map(p=>p.id);
assert.equal(new Set(ids).size,ids.length,'Product IDs must be unique');
for(const id of ['smart-excel','reports','hr','download','marble','stone','kitchen','care','quotes','google-maps-reviews-tracker','protech-music','astool','masareef']) assert.ok(ids.includes(id),'Previously public program missing: '+id);
const generated=ids.filter(id=>id!=='masareef');
module.exports={generatedIds:generated,productCount:ids.length,generatedCount:generated.length,canonicalPageCount:(13+generated.length)*2+1 /* + Arabic-only Masareef */};
