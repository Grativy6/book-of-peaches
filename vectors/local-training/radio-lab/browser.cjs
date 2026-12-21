'use strict'
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const path=require('node:path'),a=require('node:assert/strict')
const grid=require('./data/grid.json'),calls=require('./data/calls.json')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
   const p=await b.newPage({offline:true}),errors=[]
   p.setDefaultTimeout(9000)
   p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
   p.on('pageerror',e=>errors.push(String(e)))
   await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
   const text=id=>p.innerText('#'+id)
   const click=(k,v)=>p.click('[data-'+k+'='+v+']')
   const fit=async()=>a(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
   a.equal(await p.locator('#heat button').count(),400)
   a.equal(await text('seedRate'),'95.36%');a.equal(await text('orderRate'),'93.05%')
   await click('view','orders');await click('weight','distinct')
   a.equal(await text('seedRate'),'93.20%');a.equal(await text('orderRate'),'94.00%')
   await click('weight','tie');a.equal(await text('seedCount'),await text('orderCount'))
   await click('view','cross');await click('group','new')
   a.match(await text('more'),/3,276/)
   await click('group','all');a.match(await text('shares'),/46.14%/)
   await p.focus('#heat button[aria-pressed=true]');await p.keyboard.press('ArrowRight')
   a.equal(await p.inputValue('#orders'),'1')
   for(const width of [320,390,760,1340]){
     await p.setViewportSize({width,height:875})
     for(const view of ['starts','orders','cross']){
       await click('view',view);await fit()
     }
     for(const stage of ['selected','final']){
       await click('stage',stage)
       await p.selectOption('#seeds',{value:'7'});await p.selectOption('#orders',{value:'4'})
       a.equal(await p.textContent('#selection'),'Start 8 · Schedule 5')
       await fit()
       a.equal(await text('cost'),grid.stages[stage].grid[7][4].toFixed(5)+' BPC')
       for(const rule of ['greedy','matched']){
          await click('rule',rule)
          for(let k=0;k<4;k++){
             await p.selectOption('#opening',String(k))
             a.equal(await p.textContent('#completion'),calls[stage][k][rule][144]||'[end]')
          }
       }
     }
     console.log('PASS groups, checkpoints and samples at width',width)
   }
   a.deepEqual(errors,[])
   console.log('PASS all 400 selectors, 86 vs 126 contexts, tie, keyboard and offline use')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
