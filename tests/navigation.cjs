const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require("node:vm"),zlib=require('node:zlib')
const read=f=>fs.readFileSync(f,'utf8').replace(/^\uFEFF/,'')
global.window=globalThis;global.self=globalThis
global.createImageBitmap=async()=>({width:1,height:1,close(){}})
global.ProgressEvent=class{constructor(type,o){Object.assign(this,o)}}
vm.runInThisContext(read('vendor/three-r170.min.js'))
const sceneText=read('src/scene.js')
const script=[sceneText.split('const renderer=')[0],
'const scene=new T.Scene(),layers={},meshes=new Map(),targets=[],labels=[],lamps=[],nightMats=[],domeParts=[];let meta,rawGIS;',
sceneText.slice(sceneText.indexOf('for(let k of ['),sceneText.indexOf('layers.trace.visible=')),
sceneText.slice(sceneText.indexOf('function projector'),sceneText.indexOf('function buildOverlays')),
sceneText.slice(sceneText.indexOf('const priority='),sceneText.indexOf('const materialState=')),
sceneText.slice(sceneText.indexOf('function mount'),sceneText.indexOf('async function loadAssets')),
read('src/walk-site.js'),read('src/walk-nav.js')].join('\n')
const run=vm.runInThisContext(script+'\n(async (glb,attrs,gis)=>{meta=attrs;rawGIS=gis;proj=projector(meta.projection);mount(glb);const site=walkSite(),nav=walkNavigation(site),{branches}=site;\n'+read('src/walk.js').split(' const {branches}=site')[1].split(' const photos=')[0]+'\nreturn {nav,labels,site,routes,domeParts}})')
;(async()=>{
 const bytes=zlib.gunzipSync(fs.readFileSync('assets/campus.bin'))
 const glb=await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length),'')
 const {nav,labels,routes,domeParts}=await run(glb,JSON.parse(read('assets/campus_meta.json')),JSON.parse(read('data/campus.geojson')))
 const buildings=labels.filter(x=>x.kind==='building'),dorms=buildings.filter(x=>x.style==='dorm'&&x.levels<10)
 assert.equal(buildings.length,53);assert.equal(dorms.length,32);assert.equal(domeParts.length,6)
 assert(!/待核|推算|估算|推断|未核|置信|待定/.test(labels.map(o=>o.name).join(' ')))
 for(const o of dorms){assert.equal(o.holes,0);assert.equal(nav.height(o.x,o.z),null)}
 const tests=[[23,137,155],[23,137,193],[-92,23,161],[-92,23,199],[35,138,84],[148,257,83],[148,257,119]]
 let count=0
 for(const [x1,x2,z0] of tests){
  let ok=[]
  for(let j=-10;j<=10;j++){let z=z0+j*.5;if(nav.segment([x1,z],[x2,z],.1))ok.push(z)}
  console.log('passage',x1,x2,z0,ok[0],ok.at(-1),'choices',ok.length)
  if(!ok.length) console.log('obstructions',Array.from({length:x2-x1},(_,i)=>i+x1).filter(x=>nav.height(x,z0)==null))
  else count++
 }
 console.log('passages',count,'of',tests.length)
 assert.equal(count,tests.length)
 assert.equal(routes.length,8)
 let failures=0
 for(const v of routes){
  let fail=[],total=0
  for(let i=1;i<v.points.length;i++){
   let [x,z]=v.points[i-1],[xx,zz]=v.points[i],n=Math.ceil(Math.hypot(xx-x,zz-z)*10),last
   for(let j=0;j<=n;j++){
    let a=x+(xx-x)*j/n,b=z+(zz-z)*j/n,h=nav.height(a,b)
    if(h==null||last!=null&&Math.abs(last-h)>.34)fail.push([i,+a.toFixed(1),+b.toFixed(1)])
    last=h;total++
   }
  }
  console.log(v.title,total,fail.length,JSON.stringify(fail.slice(0,2)));failures+=fail.length
 }
 assert.equal(failures,0)
})().catch(e=>{console.error(String(e.stack).slice(0,900));process.exitCode=1})
