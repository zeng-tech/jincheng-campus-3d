'use strict'
const PI=Math.PI,Q=PI/4,TAU=2*PI,cos=Math.cos,sin=Math.sin,$=s=>document.querySelector(s),V=(x,y,z)=>new T.Vector3(x,y,z)
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
const scene=new T.Scene(),camera=new T.PerspectiveCamera(44,innerWidth/innerHeight,3,4900)
const canvas=renderer.domElement;$('#view').append(canvas)
const controls=new OrbitControls(camera,canvas)
controls.enableDamping=true;controls.dampingFactor=.12;controls.screenSpacePanning=false
controls.minDistance=14;controls.maxDistance=2100;controls.maxPolarAngle=1.49
camera.position.set(0,700,920);controls.update()
const layers={},lamps=[],nightMats=[],labels=[],targets=[],meshes=new Map()
for(let k of ['building','reference','gate','exit','green','sports','road','water','label','base','trace','grid']){
 scene.add(layers[k]=new T.Group());layers[k].name=k
}
layers.trace.visible=layers.grid.visible=false
let meta,rawGIS,domesOn=true
const domeParts=[]
function resize(){
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.75,Math.sqrt(4600000/(innerWidth*innerHeight))))
 renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
}
function texture(w,h,fn){
 const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h)
 let tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;return tex
}
// Independent check: WGS84 geodetic → ECEF → tangent East / North.
// All overlay paths come directly from the delivered geographic rings.
function projector({lon,lat}){
 const rad=PI/180,l=lon*rad,p=lat*rad
 function ecef(a,b){
 let x=a*rad,y=b*rad,e=6.6943799901413165e-3
 let R=6378137/Math.sqrt(1-e*sin(y)**2)
 return V(R*cos(y)*cos(x),R*cos(y)*sin(x),R*(1-e)*sin(y))
 }
 const origin=ecef(lon,lat)
 return pair=>{
 let {x,y,z}=ecef(...pair).sub(origin)
 return [-x*sin(l)+y*cos(l),x*sin(p)*cos(l)+y*sin(p)*sin(l)-z*cos(p)]
 }
}
const fromID=id=>labels.find(x=>x.osm_id===id)
let proj
function buildOverlays(){
 const table={building:0xff9238,road:0x087076,sports:0xa94e8e,water:0x047aca,base:0x214741,green:0x286d36}
 const g=new T.GridHelper(1600,32,0x0e6763,0x326665)
 g.material.transparent=true;g.material.opacity=.38;g.material.depthTest=false;g.material.depthWrite=false
 g.renderOrder=41;g.position.y=.03;layers.grid.add(g)
 for(let i=-600;i<=600;i+=100){
 for(let j=0;j<(i?2:1);j++){
 const map=texture(256,64,(c,w,h)=>{c.fillStyle='#163e3d';c.fillRect(0,0,w,h);c.fillStyle='white';c.font='bold 41px Consolas';c.textAlign='center';c.fillText((i?(j?'N ':'E '):'')+i+' m',128,47)})
 let sp=new T.Sprite(new T.SpriteMaterial({map,depthTest:false,depthWrite:false}));sp.renderOrder=44
 sp.scale.set(33,8.25,1);sp.position.set(j?0:i,1,j?-i:0);layers.grid.add(sp)
 }}
 for(let f of rawGIS.features){
 let p=f.properties,k=p.kind
 if(p.scope!=='campus'&&p.name!=='西源大道')continue
 if(['parking','plaza'].includes(k))k='road'
 if(k==='boundary')k='base'
 if(k==='part')k='building'
 if(!table[k])continue
 let {type,coordinates:a}=f.geometry
 let paths=type==='LineString'?[a]:type==='Polygon'||type==='MultiLineString'?a:type==='MultiPolygon'?a.flat():[]
 const split=k==='building'?labels.filter(o=>o.source===f.id&&o.display_outline):[]
 const lines=split.length?split.map(o=>[o.mesh_name,o.display_outline]):paths.map(path=>[f.id,path.map(proj)])
 for(let [id,path] of lines){
 let points=path.map(([x,z])=>V(x,.065,z))
 let line=new T.Line(new T.BufferGeometry().setFromPoints(points),new T.LineBasicMaterial({color:table[k],transparent:true,opacity:.98,depthTest:false,depthWrite:false}))
 line.renderOrder=43;line.name=id;layers.trace.add(line)
 }
 }
}
const priority={'至善大楼':9,'严出门':9,'广进门':9,'芬芳桥':2,'图书馆':11,'忠孝大楼':10,'东区运动场':9,'四维大楼':7,'仁爱大楼':7,'信义大楼':7,'体育馆':7,'和平大楼':6,'锦城农场':6,'爱心湖':5,'桃李湖':5,'苹果湖':5,'西区足球场':4,'西18栋':3}
const materialState=new Map()
const selectedEdges=new T.Group()
layers.building.add(selectedEdges)
const edgeTint=new T.LineBasicMaterial({color:0xffac36,transparent:true,opacity:.97,depthTest:false,depthWrite:false})
function highlight(o){
 for(let [m,v] of materialState){m.color.copy(v[0]);m.emissive.copy(v[1]);m.emissiveIntensity=v[2]}
 materialState.clear()
 selectedEdges.clear()
 if(!['reference','gate','exit','building','garden'].includes(o?.kind))return
 // A thin perimeter identifies the selected building without tinting its domes.
 for(const src of layers.trace.children)if(src.name===(o.display_outline?o.mesh_name:o.source)){
   const line=new T.Line(src.geometry,edgeTint)
   line.renderOrder=40;line.position.y=o.osm_id===770814066?.19:(o.eave_m||o.height_m)
   selectedEdges.add(line)
 }
 meshes.get(o.mesh_name).traverse(part=>{
 if(!part.isMesh||part.userData.dome)return
 const m=part.material
 materialState.set(m,[m.color.clone(),m.emissive.clone(),m.emissiveIntensity])
 if(o.dome_nodes||o.kind==='reference'||['gate','exit'].includes(o.kind)){
   if(m.emissiveMap)m.color.lerp(new T.Color(0xffd698),.062)
   return
 }
 m.color.lerp(new T.Color(0xffc669),.085)
 if(!m.emissiveMap){m.emissive.set(0xffa237);m.emissiveIntensity=currentTime===3?.068:.027}
 else{m.emissive.set(0xffdda6);m.emissiveIntensity=Math.max(m.emissiveIntensity,.055)}
 })
}
function mount(gltf){
 // Attach the named skins only after every parent building has been mounted.
 const objects=[...gltf.scene.children]
 const rank=item=>Number(item.userData.kind==='dome')
 for(let item of objects.sort((a,b)=>rank(a)-rank(b))){
 const info=meta.meshes[item.userData.mesh_name||item.name]
 if(!info)throw Error('GLB 与元数据不对应 '+item.name)
 const kind=info.kind
 if(kind==='dome'){
 const parent=meshes.get(info.parent_mesh)
 const entity=labels.find(o=>o.mesh_name===info.parent_mesh)
 if(!parent||!entity)throw Error('缺少穹顶所属建筑 '+info.parent_mesh)
 parent.add(item);domeParts.push(item);meshes.set(info.mesh_name,item)
 item.traverse(m=>{
 if(!m.isMesh)return
 m.material=m.material.clone()
 m.userData.entity=entity;m.userData.dome=true;m.castShadow=m.receiveShadow=true
 targets.push(m)
 })
 continue
 }
 layers[kind].add(item);meshes.set(info.mesh_name,item)
 if(info.lamps)lamps.push(...info.lamps)
 let o=null
 if(info.center&&(kind==='building'||priority[info.name])){
 let [x,z]=info.center,r=info.radius
 o={...info,osm_id:Number(info.source.split("/")[1]),x,z,dist:0,y:info.roof_apex_m||info.height_m||1,priority:priority[info.name]||1,
 a:({'图书馆':2.37,'忠孝大楼':PI,'四维大楼':-Q,'和平大楼':-Q,'体育馆':-PI/2,'严出门':-Q,'广进门':3*Q,'至善大楼':-Q,'仁爱大楼':0,'信义大楼':PI})[info.name]??.2,
 range:['gate','exit'].includes(kind)?39:r?Math.max(80,2.59*r):kind==='sports'?252:kind==='green'?208:147}
 labels.push(o)
 }
 item.traverse(m=>{
 if(!m.isMesh)return
 m.castShadow=['building','gate','exit','reference','green','road'].includes(kind)
 m.receiveShadow=true
 if(['building','gate','exit','reference'].includes(kind))m.material=m.material.clone()
 const mat=m.material
 if(mat.map)mat.map.anisotropy=4
 if(mat.emissiveMap||['trim','lamp'].includes(mat.name))nightMats.push(mat)
 if(o){targets.push(m);m.userData.entity=o}
 })
 }
}
async function loadAssets(){
 const loader=new GLTFLoader()
 const loading=document.querySelector('#loading .loadBox')
 const progress=(n,label)=>{
   loading.querySelector('i').style.width=n+'%'
   if(label)loading.querySelector('span').textContent=label
 }
 const get=async path=>{
  const res=await fetch(path)
  if(!res.ok)throw Error('Failed to load '+path+' ('+res.status+')')
  return res
 }
 async function model(){
  const res=await get('assets/campus.bin')
  const data=res.body
  let total=0
  const stream=data.pipeThrough(new TransformStream({transform(chunk,controller){
    total+=chunk.length
    progress(Math.min(82,8+74*total/(Number(res.headers.get('Content-Length'))||7100000)),'正在载入校园建筑…')
    controller.enqueue(chunk)
  }})).pipeThrough(new DecompressionStream('gzip'))
  const buffer=await new Response(stream).arrayBuffer()
  if(buffer.byteLength<12 || new DataView(buffer).getUint32(8,true)!==buffer.byteLength)throw Error('Incomplete campus model')
  progress(87,'正在布置道路与绿化…')
  return loader.parseAsync(buffer,'')
 }
 const values=await Promise.all([model(),get('assets/campus_meta.json').then(r=>r.json()),get('data/campus.geojson').then(r=>r.json())])
 progress(96,'正在生成漫游路线…')
 return values
}
async function loadWorld(){
 resize()
 const [glb,attrs,gis]=await loadAssets()
 const residences=Object.values(attrs.meshes).filter(v=>v.style==='dorm'&&v.levels<10)
 if(residences.length!==32||residences.some(v=>v.holes)||residences.filter(v=>v.display_outline).length!==11)
  throw Error('校园文件版本不一致，请重新打开完整的独栋宿舍版。')
 meta=attrs;rawGIS=gis;proj=projector(meta.projection)
 mount(glb);buildOverlays();setupLights();initRoutes();const site=walkSite();skyTime(1);boot();window.campusWalk=startWalk(site)
 $('#loading').remove();window.campusReady=true;openReviewHash()
}
