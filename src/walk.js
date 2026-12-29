'use strict'
function startWalk(site){
 const nav=walkNavigation(site),human=walkFigure(),pos=human.root.position
 const {branches}=site
 const gate=[[33,-435],[14,-417],[-65.7,-335.2],[-99,-305]]
 const bridge=[[-170,-343],...nav.axis,[-111,-370],[-85,-346],[-76,-326],[-99,-305]]
 const shore=[[-99,-278.3],...branches[0].slice().reverse(),...branches[1].slice(1),[-45,-227],[-95,-227]]
 const halls=[[-99,-221],[-99,-160],[-99,-135],[-99,-79],[-29,-79],[33,-79]]
 const routes=[
  {title:'全程 · 桥畔至教学区',points:[...bridge,...shore,...halls]},
  {title:'广进门 · 广严大道',points:[...gate,[-99,-221],[-99,-135],[-99,-79]]},
  {title:'桃李湖 · 芬芳桥',points:bridge},
  {title:'苹果湖 · 天知亭',points:shore},
  {title:'信义 · 仁爱 · 忠孝',points:halls},
  {title:'至善大楼 · 中庭',points:[[130,-101],[142,-114],[165,-138],[187,-160]]},
  {title:'图书馆前广场',points:[[-99,-305],[-135,-303],[-169,-254]]},
  {title:'公寓间小路',points:[[23,155],[42,155],[83,155],[121,155],[137,155]]}
 ]
 const photos=Object.create(null)
 symbols.walk='M14 4a1.7 1.7 0 1 1-3.4 0 1.7 1.7 0 1 1 3.4 0ZM6 13l1-4 5-2 3 5 4 1m-7-6-2 7 4 3 1 5m-5-8-2 5-4 2'
 const trigger=button('#vertical','walk','角色漫游 · 双击地面跟随',()=>{panel.hidden=!panel.hidden;$('#layers').hidden=true},'','walkTrigger')
 $('#vertical').prepend(trigger)
 document.body.insertAdjacentHTML('beforeend',`
 <section id="walkPanel" class="float" hidden>
  <header><strong>角色漫游</strong><button title="关闭" id="walkClose">${icon('x',17)}</button></header>
  <p>单击地面放置，双击跟随。<br>WASD 或方向键移动，拖动转向。<br>Shift 切换骑行，Esc 退出。</p>
  <button id="walkEnter">跟随角色</button>
  <select id="walkPaths" aria-label="漫步路线">${routes.map((r,i)=>'<option value="'+i+'">'+r.title+'</option>').join('')}</select>
  <button id="walkStart">${icon('play',14)}自动沿线漫步</button>
 </section>
 <div id="walkBar" class="float">
  <button id="walkMode" title="切换步行与骑行 · Shift"></button>
  <button id="walkAuto"></button>
  <button id="walkReturn" title="退出跟随 · Esc">${icon('map',16)}沙盘</button>
 </div>
 <section id="walkPlace"><strong></strong><small></small><button>实景图 ↗</button></section>
 <dialog id="walkPhoto"><header><strong></strong><button title="关闭实景图">${icon('x')}</button></header><div><img alt=""></div></dialog>`)
 const personSwitch=button('#layerList','walk','漫游角色',()=>{
  visible=!visible
  if(!visible&&active)leave()
  personSwitch.setAttribute('aria-pressed',visible);dirty=true
 },'漫游角色<i></i>','Lperson')
 personSwitch.setAttribute('aria-pressed','true')
 function showPerson(){visible=true;personSwitch.setAttribute('aria-pressed','true')}
 const panel=$('#walkPanel'),paths=$('#walkPaths'),card=$('#walkPlace'),photo=$('#walkPhoto')
 const keys=new Set(),clamp=T.MathUtils.clamp,angle=(a,b)=>Math.atan2(sin(b-a),cos(b-a))
 let visible=true,active=false,transition=null,ride=false,auto=false,paused=false,path=[],yaw=2.35,heading=yaw
 let saved,zoom=4.35,tilt=.19,place=null,stamp=0,pan=null,tap=null,modeBefore=false,dragged=false
 let drift=0
 const rawPose=()=>[...camera.position.toArray(),...controls.target.toArray()]
 const ease=t=>t*t*(3-2*t)
 const current=()=>[pos.x,pos.z]
 function setPoint([x,z],limit=false){
  let y=nav.height(x,z)
  if(y===null||limit&&Math.abs(y-pos.y)>.34)return false
  pos.set(x,y,z);dirty=true;return true
 }
 if(!setPoint(gate[0]))setPoint([-99,-180])
 function updateButtons(){
  $('#walkMode').innerHTML=icon(ride?'road':'walk',17)+(ride?'骑行':'步行')
  $('#walkAuto').innerHTML=icon(auto&&!paused?'pause':'play',14)+(auto?(paused?'继续':'暂停'):'沿线漫步')
  $('#walkAuto').title=auto?'暂停或继续当前路线':'从所选路线起点出发'
  $('#walkEnter').textContent=active?'自由行走':'跟随角色'
  $('#walkTrigger').classList.toggle('sel',active||!panel.hidden)
 }
 function cancel(){path=[];paused=auto=false;updateButtons()}
 function enter(){
  showPerson();panel.hidden=true
  if(active){cancel();return}
  modeBefore=planMode
  stopFly();clearCard()
  if(planMode)switchPlan(false)
  saved=transition?.to||rawPose()
  active=true;transition={from:rawPose(),t:0,enter:true}
  controls.enabled=false;$('#layers').hidden=$('#routes').hidden=true
  heading=yaw;tilt=.19;zoom=4.35
  document.body.classList.add('walking');stamp=0;dirty=true;updateButtons()
 }
 function leave(immediate=false){
  if(!active&&!transition)return
  if(!active&&!immediate)return
  active=false;pan=null;keys.clear();panel.hidden=true;cancel()
  document.body.classList.remove('walking');card.classList.remove('show');place=null
  if(photo.open)photo.close()
  if(immediate){transition=null;controls.enabled=true;pose(saved)}
  else transition={from:rawPose(),to:saved,t:0,enter:false}
  dirty=true
 }
 function start(i=Number(paths.value)){
  const route=routes[i];if(!route)return
  if(!layers.road.visible)toggle('road')
  if(!layers.water.visible&&(i===0||i===2||i===3))toggle('water')
  if(!layers.reference.visible&&i===5)toggle('reference')
  const [a,b]=route.points
  if(!setPoint(a))return toast('路线起点不可用')
  const was=active;enter()
  if(was)transition={from:rawPose(),t:0,enter:true}
  keys.clear();paths.value=i;path=route.points.slice(1);auto=true;paused=ride=false
  heading=yaw=Math.atan2(a[0]-b[0],a[1]-b[1]);tilt=.14;zoom=4.65
  updateButtons()
 }
 function cadence(){
  if(!auto)return start()
  paused=!paused;updateButtons()
 }
 function change(){ride=!ride;updateButtons()}
 $('#walkClose').onclick=()=>{panel.hidden=true;updateButtons()}
 $('#walkEnter').onclick=()=>enter()
 $('#walkStart').onclick=()=>start()
 $('#walkReturn').onclick=()=>leave()
 $('#walkMode').onclick=change
 $('#walkAuto').onclick=cadence
 $('#walkPhoto button').onclick=()=>photo.close()
 photo.onclick=e=>{if(e.target===photo)photo.close()}
 $('#walkPlace button').onclick=()=>{
  if(!place||!photos[place.name])return
  let [src,x=0,y=0,w,h,W]=photos[place.name],img=photo.querySelector('img'),box=img.parentNode
  box.style.aspectRatio=w?w+'/'+h:'auto'
  img.style.cssText=w?'position:absolute;width:'+100*W/w+'%;left:'+(-100*x/w)+'%;top:'+(-100*y/h)+'%':''
  img.src='docs/photos/'+src;img.alt=place.name+'实景'
  photo.querySelector('strong').textContent=img.alt;keys.clear();photo.showModal()
 }
 function preview(now){
  if(!active||transition){card.classList.remove('show');return}
  if(now-stamp<170)return
  stamp=now
  let o=nav.nearby(pos.x,pos.z)
  if(o!==place){
   place=o;card.classList.remove('show')
   if(o){
    card.querySelector('strong').textContent=o.name
    card.querySelector('button').hidden=!photos[o.name]
    requestAnimationFrame(()=>{if(active&&o===place)card.classList.add('show')})
   }
  }
  if(o)card.querySelector('small').textContent=new Date().toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit',hour12:false})+'   ·   E '+pos.x.toFixed(1)+'   N '+(-pos.z).toFixed(1)+' m'
 }
 function step(dt){
  let f=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown'))
  let s=Number(keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('KeyA')||keys.has('ArrowLeft'))
  let u=-sin(heading)*f+cos(heading)*s,v=-cos(heading)*f-sin(heading)*s
  if(paused)return 0
  let limit=(ride?6:1.8)*dt
  if(path.length){
   const goal=path[0]
   u=goal[0]-pos.x;v=goal[1]-pos.z
   let r=Math.hypot(u,v)
   if(r<.036){path.shift();if(!path.length)cancel();return 0}
   limit=Math.min(limit,r)
   let bearing=Math.atan2(-u,-v)
   if(path.length>1&&r<2){
    const next=path[1]
    bearing+=angle(bearing,Math.atan2(goal[0]-next[0],goal[1]-next[1]))*.5*ease(1-r/2)
   }
   if(!pan&&drift<=0)heading+=angle(heading,bearing)*(1-Math.exp(-4.6*dt))
  }
  let magnitude=Math.hypot(u,v)
  if(magnitude<.0001||dt<=0)return 0
  yaw+=angle(yaw,Math.atan2(-u,-v))*(1-Math.exp(-12*dt))
  const n=Math.max(1,Math.ceil(limit/.12)),dx=u/magnitude*limit/n,dz=v/magnitude*limit/n
  let d=0
  for(let i=0;i<n;i++){
   const x=pos.x,z=pos.z
   if(!setPoint([x+dx,z+dz],true)){
    if(path.length){cancel();toast('前方不可通行，已停止');break}
    if(!setPoint([x+dx,z],true))setPoint([x,z+dz],true)
   }
   d+=Math.hypot(pos.x-x,pos.z-z)
  }
  return d/dt
 }
 function follow(){
  const forward=V(-sin(heading),0,-cos(heading)),right=V(cos(heading),0,-sin(heading))
  const target=pos.clone().addScaledVector(right,auto ? .29 : .4)
  target.y+=auto?1.04:1.01
  const eye=target.clone().addScaledVector(forward,-zoom*cos(tilt))
  eye.y+=zoom*sin(tilt)
  // Sweep back toward the shoulder if the boom meets a wall or a raised deck.
  let p=pos.clone();p.y+=1.46
  const original=p.clone()
  for(let j=1,n=Math.ceil(zoom/.14);j<=n;j++){
   const q=original.clone().lerp(eye,j/n)
   if(nav.blocked(q.x,q.z,undefined,.13,q.y))break
   const ground=nav.height(q.x,q.z,false)
   if(ground!==null&&ground+.26>q.y)q.y=ground+.26
   p.copy(q)
  }
  if(p.distanceToSquared(pos.clone().add(V(0,1.46,0)))<5.1){
   target.copy(pos).addScaledVector(forward,1.6);target.y+=1.42
   p.y=Math.max(p.y,pos.y+2.15)
  }
  return [...p.toArray(),...target.toArray()]
 }
 function tick(dt,now){
  let controlled=active||!!transition
  let speed=0;drift-=dt
  if(active&&!transition&&!document.querySelector('dialog[open]'))speed=step(dt)
  if(transition){
   let tr=transition;tr.t=Math.min(1,tr.t+dt/1.23)
   const f=ease(tr.t),to=tr.enter?follow():tr.to
   const p=lerpPose(tr.from,to,f)
   p[1]+=Math.min(98,Math.hypot(tr.from[0]-to[0],tr.from[2]-to[2])*.31)*sin(PI*f)
   pose(p)
   if(tr.t===1){
    transition=null
    if(!active){controls.enabled=true;if(modeBefore)switchPlan(true)}
   }
  }else if(active)pose(follow())
  let shown=visible&&!playing&&!soloTarget&&!document.body.classList.contains('examining')&&!window.offlineFilm
  const near=shown&&!planMode&&camera.position.distanceToSquared(pos)<1850
  if(near||dirty||controlled||human.root.visible!==shown||human.shade.visible){
   human.update(dt,pos,yaw,speed,ride,active,nav,shown)
   dirty=true
  }
  preview(now)
  return controlled
 }

 const cast=new T.Raycaster(),ndc=new T.Vector2(),ground=[]
 for(let [n,item] of meshes){
  let kind=meta.meshes[n]?.kind||'garden'
  if(['base','sports','road','water','green','reference'].includes(kind)&&n!=='presentation_base')item.traverse(m=>{
   if(m.isMesh&&!m.isInstancedMesh)ground.push(m)
  })
 }
 ground.push(site.board)
 function groundClick(e,hit){
  if(soloTarget||document.body.classList.contains('examining'))return false
  const o=hit?.object.userData.entity
  if(o&&['garden','building','gate','exit','reference'].includes(o.kind)&&hit.point.y>.32)return false
  ndc.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2)
  cast.setFromCamera(ndc,planMode?overhead:camera)
  let closest=cast.intersectObjects(ground,false).find(v=>{
   for(let a=v.object;a;a=a.parent)if(!a.visible)return false
   return true
  })
  if(!closest)return active
  const {x,z}=closest.point,now=performance.now()
  let dbl=tap&&now-tap.t<430&&Math.hypot(tap.x-e.clientX,tap.y-e.clientY)<9
  tap={x:e.clientX,y:e.clientY,t:now}
  if(nav.height(x,z)===null){
   if(active||!o)toast('请选择岸边、桥面或可通行的地面')
   return active||!o
  }
  if(active){
   const wall=cast.intersectObjects(targets.filter(m=>layers[m.userData.entity.kind].visible),false)[0]
   if(wall&&wall.distance<closest.distance-.08&&wall.point.y>Math.max(pos.y+.36,closest.point.y+.4)){
    toast('请选择可见的路面');return true
   }
   const result=nav.route(current(),[x,z])
   if(!result){toast('没有找到通路，请选择较近的落点');return true}
   cancel();path=result.slice(1);drift=0;return true
  }
  if(o&&['天知亭','芬芳桥'].includes(o.name)&&!dbl&&closest.point.y>5)return false
  clearCard();showPerson();setPoint([x,z]);panel.hidden=true
  if(!planMode)yaw=controls.getAzimuthalAngle()
  if(dbl){tap=null;enter()}else toast('角色已放置 · 双击地面跟随')
  return true
 }
 const codes=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','ShiftLeft','ShiftRight','Space','Escape']
 window.addEventListener('keydown',e=>{
  if(active&&e.code==='Escape'&&!document.querySelector('dialog[open]')){e.stopImmediatePropagation();e.preventDefault();leave();return}
  if(!active||document.querySelector('dialog[open]')||e.metaKey||e.ctrlKey||e.altKey||!codes.includes(e.code)||e.target.tagName==='SELECT')return
  e.stopImmediatePropagation();e.preventDefault()

  if(e.code.startsWith('Shift')){if(!e.repeat)change();return}
  if(e.code==='Space'){if(!e.repeat)cadence();return}
  if(path.length||auto)cancel()
  keys.add(e.code)
 },true)
 window.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',()=>{keys.clear();pan=null})
 canvas.addEventListener('pointerdown',e=>{
  panel.hidden=true;updateButtons()
  if(!active){if(transition)leave(true);return}
  e.stopImmediatePropagation()
  if(pan)return
  canvas.setPointerCapture(e.pointerId)
  pan={x:e.clientX,y:e.clientY,heading,tilt,id:e.pointerId};dragged=false
 },true)
 canvas.addEventListener('pointermove',e=>{
  if(!pan||pan.id!==e.pointerId)return
  let dx=e.clientX-pan.x,dy=e.clientY-pan.y
  if(Math.hypot(dx,dy)>4)dragged=true
  if(!dragged)return
  heading=pan.heading-dx*.0055;tilt=clamp(pan.tilt+dy*.0045,-.09,.98);drift=2.9
 },true)
 canvas.addEventListener('pointerup',e=>{
  if(!active)return
  e.stopImmediatePropagation()
  if(!pan||e.pointerId!==pan.id)return
  pan=null
  if(!dragged&&e.button===0&&!transition)groundClick(e,null)
 },true)
 canvas.addEventListener('pointercancel',()=>pan=null)
 canvas.addEventListener('wheel',e=>{
  if(!active)return
  e.stopImmediatePropagation();e.preventDefault()
  zoom=clamp(zoom*Math.exp(clamp(e.deltaY*(e.deltaMode?16:1),-210,210)*.0024),2.35,10)
  if(zoom>=9.55)leave()
 },{capture:true,passive:false})
 document.addEventListener('click',e=>{
  if(!e.target.closest('#walkTrigger,#walkPanel')){panel.hidden=true;updateButtons()}
  if((active||transition)&&e.target.closest('#reset,#spots,#verify,#play,#progress,#compass,#zin,#zout'))leave(true)
 },true)
 trigger.addEventListener('click',updateButtons)
 $('#catalog').addEventListener('change',()=>leave(true),true)
 updateButtons()
 return {human,nav,site,routes,pos,get active(){return active},get riding(){return ride},get auto(){return auto},get lock(){return active||!!transition},get paused(){return paused},
  get followingPath(){return path.length},groundClick,enter,leave,start,tick,replace:human.replace,resetFigure:human.clearAsset,
  place(x,z,angle=yaw){if(!setPoint([x,z]))return false;cancel();heading=yaw=angle;return true}}
}
