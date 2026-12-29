// The same poses are used for the before/after gallery and for live inspection.
function reviewSet(){
 const focus=(id,r,h,a,y)=>{let o=fromID(id);return orbit(o.x,o.z,r,h,a,y)}
 const side=(id,r,h,a,y)=>{
  let o=fromID(id),entry=o.siwei_side_entry||o.side_entries
  return orbit(...entry.center,r,h,a,y)
 }
 const Z=fromID(1607)
 return {
  yanchu:['严出门','校内匾额',focus(612460516,28,4.3,-.782,6.25)],
  outer:['严出门','校外一面',focus(612460516,30,6.2,2.03,6)],
  zcourt:['至善大楼','俯看连接',focus(1607,118,197,-.42,8)],
  zedge:['至善大楼','两翼与后楼',focus(1607,169,58,-1.97,8)],
  zentry:['至善大楼','正面门洞',orbit(...Z.entrance,70,6,-.785,12)],
  zyard:['至善大楼','院内柱廊',orbit(205,-179,39,3.3,-1.03,12)],
  zcol:['至善大楼','沿廊近看',orbit(218,-149,29,2.1,-1.39,5.7)],
  aends:['忠孝大楼','两翼俯瞰',focus(10691911,86,155,PI-.015,9)],
  aleft:['忠孝大楼','左端近看',orbit(61,-38,62,49,2.37,10)],
  aentry:['忠孝大楼','弧廊与屋顶',focus(10691911,83,19,PI-.048,14)],
  acourt:['忠孝大楼','台阶与门厅',focus(10691911,69,5,PI-.032,12)],
  smain:['四维大楼','正面中段',focus(849768658,102,4,-Q,12.5)],
  splaque:['四维大楼','侧门匾额',side(849768658,15,2.5,.77,2.8)],
  send:['四维大楼','侧翼全景',side(849768658,52,8,.68,11)],
  bdoor:['仁爱大楼','侧面双门',side(770814728,38,5,-1.56,12.2)],
  bnear:['仁爱大楼','入口近看',side(770814728,17,2.4,-1.43,3.8)],
  cdoor:['信义大楼','侧门与山花',side(770814729,35,5,-1.71,10.8)],
  cnear:['信义大楼','门廊近看',side(770814729,15,2.6,-1.26,4)],
  lback:['图书馆','后部轮廓',focus(770814066,124,37,-.626,16)],
  lside:['图书馆','侧翼阳台',focus(770814066,125,32,.08,14)],
  ltop:['图书馆','后楼与穹顶',focus(770814066,121,124,2.45,12)],
  htop:['和平大楼','两翼天井',focus(770814067,138,122,-Q,14)],
  hwing:['和平大楼','翼楼小门廊',orbit(90.6,-244.34,41,9,-Q+.04,14.7)],
  stopview:['四维大楼','翼楼端面',orbit(-78.45,-396.08,82,31,-.24,10)],
  sroof:['四维大楼','俯瞰侧翼',focus(849768658,184,86,-Q+.52,12)],
  brear:['仁爱大楼','背面与屋顶',focus(770814728,126,69,PI-.28,11)],
  ctop:['信义大楼','楼体转折',focus(770814729,111,61,PI-.27,13)],
  cglass:['信义大楼','临湖蓝玻璃',focus(770814729,99,12,PI+.04,12)],
  btop:['仁爱大楼','两侧采光井',focus(770814728,100,130,.24,9)],
  deast:['学生公寓','东区折角楼',focus(1015738899,123,50,-1.91,21),1015738899],
  drear:['东区后排建筑','东区后排',focus(1015738903,56,79,-.73,24),1015738903],
  dwest:['西17栋','西区高层',focus(1490150448,88,18,-1.84,19),1490150448],
  dcourt:['学生公寓','中部独栋宿舍',orbit(23,182,160,172,3.44,6),10691904],
  dwing:['学生公寓','东侧独栋宿舍',orbit(149,99,146,164,.31,8),770814107],
  dlow:['学生公寓','横排公寓',focus(770814087,64,16,1.91,10),770814087],
  dgate:['学生公寓','门厅与隔板',focus(770814087,23,5,.03,5),770814087],
  stand:['东区运动场','看台正面',orbit(364,65.7,54,2.05,-PI/2,6)],
  standside:['东区运动场','看台与公寓',orbit(362,65.7,85,38,-PI/2-.55,7)],
  gymwall:['体育馆','拱顶与侧面',focus(770814068,126,18,-.87,7)],
  food1:['一二三食堂','一二三食堂',focus(770814071,88,12,1.08,5)],
  food2:['四五食堂','四五食堂',focus(770814073,76,16,1.53,5)],
  food3:['六食堂','六食堂',focus(770815499,34,8,-2.35,4.2)],
  safety:['保卫科','保卫科',focus(770815500,49,13,-1.74,5)],
  clinic:['医疗用房','医疗用房',focus(770814723,52,13,-1.63,5)],
  staff:['教师公寓','教师公寓',orbit(-57,254,18,3,.38,5.4)],
  hmain:['和平大楼','中轴钟楼',focus(770814067,68,5,-Q,18.8)],
  srear:['四维大楼','背面曲檐与门厅',orbit(-109,-497,182,118,2.355,7)],
  groupabc:['信义大楼','三座教学楼',orbit(-4,-141,209,101,3.15,11)],
  groupab:['仁爱大楼','与忠孝相望',orbit(2,-85,190,130,2.57,9)],
  zrear:['至善大楼','后楼中央山花',orbit(Z.x,Z.z,159,99,3.22,12)],
  zinner:['至善大楼','围合与十字步道',orbit(Z.x,Z.z,124,137,.72,11)],
  around:['忠孝大楼','东端圆厅',orbit(15,-33,158,114,2.25,8)],
  drows:['学生公寓','宿舍与农场',orbit(-66,54,357,269,2.08,3),770814087],
  awest:['忠孝大楼','西端双拱塔',orbit(-78,-33,55,6,-2.2,12)],
  lfarm:['图书馆','农场方向看穹顶',orbit(-196,-214,100,16,.17,21)],
  ccorner:['信义大楼','西翼转角',orbit(-70,-191,54,9,-.82,13)],
  bstairs:['仁爱大楼','圆梯与连廊',orbit(-71,-131,65,9,-.98,12)],
  alab:['忠孝大楼','创新创业学院入口',orbit(-79,-33,62,2.52,-1.59,11.74)],
  hside:['和平大楼','斜看门廊',focus(770814067,84,9,-Q-.42,17)]
 }
}
function endReview(){
 restoreSolo()
 document.body.classList.remove('examining')
 controls.maxPolarAngle=1.49
}
function startReview(id,immediate=false){
 const [name,caption,pose0,oid]=reviewSet()[id]
 const target=oid?(selected?.osm_id===oid?selected:fromID(oid)):labels.find(o=>o.name===name)
 if(selected!==target||soloTarget)jump(target)
 highlight(null)
 document.body.classList.add('examining')
 controls.maxPolarAngle=PI-.03
 $('#guide').classList.add('shut')
 info.scrollTop=0
 for(const b of info.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',b.dataset.view===id)
 const v=pose0.slice(),scale=Math.max(1,1.28/camera.aspect)
 if(scale>1){
  // Fit portrait screens without moving a street-level camera behind another building.
  const limited=Math.min(scale,1.78)
  v[0]=v[3]+(v[0]-v[3])*limited;v[2]=v[5]+(v[2]-v[5])*limited
  if(v[1]>v[4])v[1]=v[4]+(v[1]-v[4])*limited
 }
 // Keep both towers clear of the right-hand info card on narrower desktops.
 if(id==='alab'&&!window.offlineFilm&&innerWidth>900){
  const shift=Math.min(8.2,Math.max(0,(350+innerHeight*.49-innerWidth*.5)*51/innerHeight))
  v[5]+=shift
 }
 go(v,620)
 if(immediate){flight=null;pose(v);dirty=true}
}
function addViewButtons(o){
 let opts=Object.entries(reviewSet()).filter(([k,v])=>v[3]?v[3]===o.osm_id:v[0]===o.name)
 if(!opts.length&&o.kind!=='building')return
 let el=document.createElement('div');el.className='views'
 for(let [key,[,label]] of opts){
  let b=document.createElement('button')
  b.dataset.view=key;b.textContent=label;b.onclick=()=>startReview(key)
  el.append(b)
 }
 if(o.kind==='building'){
  let b=document.createElement('button');b.id='isolate';b.textContent='单栋查看';b.onclick=()=>solo(o);el.append(b)
 }
 let b=document.createElement('button');b.textContent='还原视角';b.className='back';b.onclick=()=>jump(o);el.append(b)
 info.querySelector('h2').after(el)
}
function openReviewHash(){
 const key=location.hash.slice(1)
 if(key==='dorms'||key==='east'){showResidences(key,true);return}
 if(key==='reswalk'){campusWalk.start(7);return}
 if(key==='walk'){campusWalk.enter();return}
 if(key==='walkway'){campusWalk.start(3);return}
 if(key==='garden'||key==='pavilion'){jump(labels.find(o=>o.name===(key==='garden'?'锦城嘉苑':'天知亭')));return}
 if(Object.hasOwn(reviewSet(),key))startReview(key,true)
 else if(/^b[0-9]{2}$/.test(key)){
  const obj=labels.find(o=>o.kind==='building'&&o.catalog_id===key.slice(1))
  if(obj)solo(obj,0,true)
 }
}
window.addEventListener('hashchange',()=>{if(window.campusReady)openReviewHash()})

let soloTarget=null
const soloHidden=[]
function setupCatalog(){
 const pick=$('#catalog'),groups=[
  ['学生公寓 · 高层',o=>o.style==='dorm'&&o.levels>=10&&o.confidence!=='低'],
  ['学生公寓 · 多层',o=>o.style==='dorm'&&o.levels<10],
  ['教学与图书馆',o=>['academy','library','stone','brick','vermilion'].includes(o.style)],
  ['生活与服务',o=>o.style!=='dorm'],
  ['东区后排',()=>true]
 ]
 const all=labels.filter(o=>o.kind==='building').sort((a,b)=>a.catalog_id.localeCompare(b.catalog_id))
 const added=new Set()
 for(let [name,test] of groups){
  const group=document.createElement('optgroup');group.label=name
  for(const o of all){
   if(added.has(o)||!test(o))continue
   const desc=o.name==='学生公寓'?(areaKeys.east.includes(o.catalog_id)?'东侧':o.x<-100?'西部':o.x>350?'东部':o.z>225?'南部':'中部')+' · 学生公寓':o.name
   group.append(new Option('#'+o.catalog_id+'  '+desc,o.catalog_id))
   added.add(o)
  }
  if(group.children.length)pick.append(group)
 }
 pick.onchange=()=>{
  const o=all.find(o=>o.catalog_id===pick.value)
  pick.blur()
  if(o)solo(o);else reset()
 }
}
function restoreSolo(){
 if(!soloTarget)return
 for(const child of soloHidden)child.visible=true
 soloHidden.length=0;soloTarget=null
 document.body.classList.remove('solo')
 info.querySelector('.soloViews')?.remove()
 renderer.shadowMap.needsUpdate=dirty=true
}
function solo(o,index=0,immediate=false){
 if(soloTarget!==o){
  jump(o)
  highlight(null)
  soloTarget=o
  for(const k of ['building','gate','exit','reference','road','sports','green','water','garden']){
   for(const child of layers[k].children){
    if(child===meshes.get(o.mesh_name)||!child.visible)continue
    soloHidden.push(child);child.visible=false
   }
  }
  const row=document.createElement('div')
  row.className='views soloViews'
  ;['斜看','侧面','背面','屋顶','回到校园'].forEach((txt,i)=>{
   const b=document.createElement('button');b.textContent=txt
   b.onclick=()=>i===4?jump(o):solo(o,i)
   row.append(b)
  })
  const s=document.createElement('span')
  s.textContent=o.levels+' 层 · '+(o.dorm_design||o.function)
  row.append(s)
  info.querySelector('h2').after(row)
  document.body.classList.add('examining','solo')
  $('#guide').classList.add('shut')
  info.scrollTop=0
  renderer.shadowMap.needsUpdate=dirty=true
 }
 const buttons=info.querySelectorAll('.soloViews button')
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',index===i))
 let a=o.a
 if(o.dorm_entry_centres?.length){
  const [x,z]=o.dorm_entry_centres[0]
  // Use the wall normal at the first entrance even on a bent or U-shaped footprint.
  const paths=layers.trace.children.filter(m=>m.name===(o.display_outline?o.mesh_name:o.source))
  let best=Infinity
  for(const m of paths){
   const pos=m.geometry.attributes.position
   for(let i=1;i<pos.count;i++){
    const u=pos.getX(i)-pos.getX(i-1),v=pos.getZ(i)-pos.getZ(i-1)
    const du=x-pos.getX(i-1),dv=z-pos.getZ(i-1)
    const k=(du*u+dv*v)/(u*u+v*v)
    if(!(k>0&&k<1))continue
    const d=Math.hypot(du-k*u,dv-k*v)
    if(d>=best)continue
    best=d;a=Math.atan2(-v,u)
    if((x-o.x)*sin(a)+(z-o.z)*cos(a)<0)a+=PI
   }
  }
 }else if(o.style==='white')a=o.osm_id===770815501?0:-PI/2
 const theta=a+[.54,PI/2-.075,PI+.14,.001][index]
 const elev=[.27,.1,.14,1.406][index]
 const p=V(o.x,o.y*.46,o.z),axis=V(sin(theta)*cos(elev),sin(elev),cos(theta)*cos(elev))
 const right=V(cos(theta),0,-sin(theta)),up=axis.clone().cross(right)
 let range=20
 // Fit actual vertex positions. A long diagonal wing should not set the
 // side-on distance as if it were parallel to the screen.
 const spread=Math.tan(T.MathUtils.degToRad(camera.fov*.5))
 const t=V(0,0,0)
 meshes.get(o.mesh_name).traverseVisible(m=>{
  if(!m.isMesh)return
  const pos=m.geometry.attributes.position
  for(let j=0;j<pos.count;j+=3){
   t.fromBufferAttribute(pos,j).sub(p)
   range=Math.max(range,t.dot(axis)+Math.max(Math.abs(t.dot(right))/camera.aspect,Math.abs(t.dot(up))*1.18)*1.31/spread)
  }
 })
 const v=[...axis.multiplyScalar(range).add(p).toArray(),...p.toArray()]
 go(v,520)
 if(immediate){flight=null;pose(v);dirty=true}
}


// Separate blocks can share the same OSM source. Select by the display ID.
const areaKeys={dorms:['01','47','48','02','49','50'],east:['30','51','31','52','53']}
let areaFocus=null,areaKey=''
function inResidenceView(o){return areaFocus!==null&&areaKeys[areaKey].includes(o.catalog_id)}
function clearResidences(){
 if(!areaFocus)return
 areaFocus=null;areaKey=''
 for(const button of document.querySelectorAll('#dormGuide button'))button.setAttribute('aria-pressed','false')
}
function showResidences(key,immediate=false){
 const ids=areaKeys[key];if(!ids)return
 window.campusWalk?.leave(true)
 clearCard()
 if(!layers.building.visible)toggle('building')
 if(planMode)switchPlan(false)
 areaKey=key;areaFocus=labels.find(o=>o.catalog_id===ids[0])
 highlight(areaFocus)
 $('#layers').hidden=$('#routes').hidden=true
 if(innerWidth<1080)$('#guide').classList.add('shut')
 for(const button of document.querySelectorAll('#dormGuide button'))button.setAttribute('aria-pressed',String(button.dataset.area===key))
 const compact=camera.aspect<.90
 const scale=Math.max(1,(compact?.74:1.43)/camera.aspect)
 const [x,z]=key==='east'?[146,97]:[23,180]
 const angle=compact?-1.49:-1.05
 const v=orbit(x,z,(compact?303:248)*scale,(compact?207:168)*scale,angle,10)
 go(v,800)
 if(immediate){flight=null;pose(v);dirty=true}
}
