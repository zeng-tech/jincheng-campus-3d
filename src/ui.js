const symbols={
 sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19m0-14-1.5 1.5m-11 11L5 19 M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
 dawn:'M2 17h20M5 21h14M7 17a5 5 0 0 1 10 0M12 9V2m-3 3 3-3 3 3M3 8l2 2m14 0 2-2',
 dusk:'M2 17h20M5 21h14M7 17a5 5 0 0 1 10 0M12 2v7m-3-3 3 3 3-3M3 8l2 2m14 0 2-2',
 moon:'M20.7 14A9 9 0 0 1 10 3a9 9 0 1 0 10.7 11Z M18 2v6m-3-3h6',
 reset:'M3 4v6h6M3 10a9 9 0 1 1 1 7 M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 camera:'M3 7h4l2-3h6l2 3h4v13H3ZM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 video:'M3 6h12v12H3ZM15 10l6-4v12l-6-4',
 full:'M3 9V3h6m6 0h6v6m0 6v6h-6M9 21H3v-6',
 map:'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2ZM9 3v16m6-14v16',
 chev:'M6 9l6 6 6-6',x:'M6 6l12 12M18 6 6 18',
 home:'M3 11l9-8 9 8M5 10v11h14V10M10 21v-7h4v7',
 gate:'M2 20h20M4 20V7h16v13M2 7h20M7 7V4h10v3M9 20v-9h6v9',
 book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
 school:'M2 9l10-6 10 6-10 5L2 9Zm4 3v5q6 5 12 0v-5m3-2v7',
 building:'M4 21V3h11v18m0-13h5v13M2 21h20M8 7h3m-3 4h3m-3 4h3',
 water:'M2 7q2 2 5 0t5 0 5 0 5 0M2 12q2 2 5 0t5 0 5 0 5 0M2 17q2 2 5 0t5 0 5 0 5 0',
 ball:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2v20M5 5q9 7 0 14M19 5q-9 7 0 14',
 tree:'M12 22v-6m0-4Q4 14 3 5q9-1 9 7Zm0 4q0-11 10-12-1 11-10 12Z',
 layers:'M2 8l10-5 10 5-10 5ZM2 12l10 5 10-5M2 16l10 5 10-5',
 plus:'M4 12h16M12 4v16',minus:'M4 12h16',
 loop:'M17 2l4 4-4 4M3 11V8q0-2 3-2h15M7 22l-4-4 4-4M21 13v3q0 2-3 2H3',
 road:'M7 3 3 21M17 3l4 18M12 3v4m0 3v4m0 3v4',
 label:'M4 7V4h16v3M12 4v16m-4 0h8',mouse:'M5 9a7 7 0 0 1 14 0v6a7 7 0 0 1-14 0ZM12 6v4',
 play:'M7 4L20 12 7 20Z',pause:'M6 5h4v14H6zM14 5h4v14h-4z',stop:'M5 5h14v14H5z'
}
function icon(k,w=19){return '<svg aria-hidden="true" width="'+w+'" height="'+w+'" viewBox="0 0 24 24" fill="'+(['play','pause','stop'].includes(k)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="'+symbols[k]+'"/></svg>'}
function button(where,key,title,fn,caption='',id=''){
 let b=document.createElement('button');b.title=title;b.setAttribute('aria-label',title)
 if(id)b.id=id
 b.innerHTML=icon(key)+caption;b.onclick=fn;$(where).append(b);return b
}
let selected=null,flight=null,playing=false,loop=false,index=0,elapsed=0,last=0,dirty=true,rec=null,startRecord=0,toastID
const pinRoot=$('#pins'),info=$('#info'),range=$('#progress')
const spots=[['校园全景','map'],['图书馆','book'],['忠孝大楼','school'],['仁爱大楼','school'],['信义大楼','school'],['四维大楼','building'],['和平大楼','building'],['体育馆','building'],['东区运动场','ball'],['爱心湖','water'],['苹果湖','water'],['天知亭','water'],['锦城嘉苑','building'],['桃李湖','water'],['锦城农场','tree'],['广进门','gate'],['至善大楼','building'],['芬芳桥','water'],['一二三食堂','home'],['四五食堂','home'],['六食堂','home'],['严出门','gate']]
function toast(msg){
 clearTimeout(toastID);$('#message').textContent=msg;$('#message').classList.add('on')
 toastID=setTimeout(()=>$('#message').classList.remove('on'),2400)
}
function chooseButton(sel,i){
 Array.from($(sel).children).forEach((b,j)=>{b.classList.toggle('sel',j===i);b.setAttribute('aria-pressed',i===j)})
}
function clearCard(){clearResidences();endReview();highlight(null);selected=null;$('#catalog').value='';info.hidden=true;chooseButton('#spots',-1);dirty=true}
function playback(value){
 playing=value
 $('#play').innerHTML=icon(value?'pause':'play',21)
 $('#play').title=value?'暂停':'播放';$('#play').setAttribute('aria-label',$('#play').title)
 pinRoot.hidden=value;dirty=true
}
function stopFly(){flight=null;playback(false)}
function go(dest,ms=1250){
 window.campusWalk?.leave(true)
 if(planMode)switchPlan(false)
 stopFly()
 controls.enableDamping=false;controls.update();controls.enableDamping=true
 flight={from:[...camera.position.toArray(),...controls.target.toArray()],dest,start:performance.now(),ms}
}
function reset(){
 clearCard();go(home());chooseButton('#spots',0);elapsed=0;bar();$('#layers').hidden=true
}
function toggleDomes(){
 domesOn=!domesOn
 for(const m of domeParts)m.visible=domesOn
 for(const o of labels)if(o.dome_nodes)o.y=domesOn?o.roof_apex_m:o.body_apex_m
 updateDomeSwitch()
 renderer.shadowMap.needsUpdate=true;dirty=true
}
function updateDomeSwitch(){
 $('#Ldome').setAttribute('aria-pressed',domesOn)
 const btn=$('#roofToggle')
 if(btn){
 btn.textContent=domesOn?'隐藏穹顶':'显示穹顶'
 btn.setAttribute('aria-pressed',domesOn)
 btn.title='同时切换图书馆和忠孝大楼的六处穹顶'
 }
}
function jump(o){
 clearResidences()
 endReview()
 if(!o)return reset()
 if(!layers[o.kind].visible)toggle(o.kind)
 if(innerWidth<850)$('#guide').classList.add('shut')
 $('#layers').hidden=true
 selected=o;$('#catalog').value=o.catalog_id||'';info.hidden=false;highlight(o)
 let rec=o.kind==='garden'?o:meta.meshes[o.mesh_name],b=['building','gate','exit','reference'].includes(o.kind)
 info.innerHTML='<small></small><h2></h2><p></p><footer></footer>'
 info.querySelector('small').textContent=b?(o.kind==='reference'?'校园建筑':'建筑档案　/　'+rec.function):'校园地标'
 info.querySelector('h2').textContent=(o.kind==='building'?'#'+o.catalog_id+'　':'')+o.name
 const descriptions={'严出门':'三开间红墙门楼、高低灰瓦飞檐，校内一侧为蓝底金字匾。','至善大楼':'两翼连接门楼与后楼，围合中庭，白色柱廊沿内院展开。','保卫科':'横窗、端部玻璃门与雨篷','教师公寓':'分户阳台、楼梯窗与门厅','芬芳桥':'桃李湖上的三孔拱桥'}
 const details=descriptions[o.name]||rec.dorm_design||rec.finish
 info.querySelector('p').textContent=b?[details,rec.area_m2&&Math.round(rec.area_m2).toLocaleString()+' m² 基底'].filter(Boolean).join(' · '):descriptions[o.name]||o.name
 let foot=info.querySelector('footer')
 if(b){
 const head=['gate','exit'].includes(o.kind)?'模型高度 '+rec.height_m.toFixed(1)+' m':o.kind==='reference'?'后楼模型高度 34.2 m':rec.levels+' 层　模型高度 '+rec.height_m.toFixed(1)+' m'
 foot.innerHTML=head+'<br>'+(rec.holes?rec.holes+' 个内院<br>':'')
 }
 if(/^way\/|^relation\//.test(o.source)){
 let a=document.createElement('a');a.href='https://www.openstreetmap.org/'+o.source;a.target='_blank';a.rel='noopener';a.textContent='OSM · '+o.source+' ↗';foot.append(a)
 }
 if(o.style==='dorm'&&o.levels<10&&o.display_outline){
  const area=areaKeys.east.includes(o.catalog_id)?'east':'dorms'
  const row=document.createElement('div');row.className='roofActions dormLinks'
  const add=(txt,fn)=>{const b=document.createElement('button');b.textContent=txt;b.onclick=fn;row.append(b)}
  add('楼群全景',()=>showResidences(area))
  if(['01','47','48'].includes(o.catalog_id))add('穿过楼间小路',()=>campusWalk.start(7))
  info.append(row)
 }
 if(o.name==='苹果湖'){
  const btn=button('#info','walk','沿栈道漫步',()=>campusWalk.start(3),'沿栈道漫步');btn.className='refSwitch'
 }
 if(o.kind==='garden'||o.name==='天知亭'){
  info.querySelector('small').textContent='校园地标'
  info.querySelector('p').textContent=o.kind==='garden'?rec.note:'苹果湖上的折线栈道连接西、南、东三侧湖岸。'
  let btn=button('#info','walk',o.kind==='garden'?'附近漫游':'沿栈道漫步',()=>{
   if(o.kind==='garden'){if(campusWalk.place(-287,-49,0))campusWalk.enter()}
   else campusWalk.start(3)
  },o.kind==='garden'?'附近漫游':'沿栈道漫步')
  btn.className='refSwitch'
 }
 if(o.kind==='reference'){
 const q=button('#info','layers','隐藏至善大楼',()=>toggle('reference'),'隐藏至善大楼')
 q.className='refSwitch'
 }
 if(rec.dome_nodes){
 const row=document.createElement('div');row.className='roofActions'
 const t=document.createElement('button');t.id='roofToggle';t.onclick=toggleDomes
 const link=document.createElement('a');link.href=rec.vr_url;link.target='_blank'
 link.rel='noopener noreferrer';link.textContent='实景全景 ↗'
 const old=link.cloneNode();old.href=rec.historic_url;old.textContent='旧景 ↗';old.title='查看旧校名时期的 720 云全景'
 row.append(t,link,old);info.append(row);updateDomeSwitch()
 }
 addViewButtons(o);info.scrollTop=0
 button('#info','x','关闭简介',clearCard,'','close')
 chooseButton('#spots',spots.findIndex(s=>s[0]===o.name))
 const az=o.a+(o.name.includes('门')?.027:-.095),r=o.range*Math.max(1,1.15/camera.aspect)
 const ang=o.name.includes('门')?.155:o.kind==='water'?.66:.43
 const k=Math.max(1,1.15/camera.aspect)
 if(o.style==='dorm'&&o.levels<10){
  if(innerWidth<1180)$('#guide').classList.add('shut')
  const portrait=innerWidth<=650&&innerHeight>530
  const span=Math.max(36,o.radius)
  const size=Math.max(1,(portrait?.82:1.32)/camera.aspect)
  const dist=span*size,theta=portrait?-1.09:-.82
  const shift=portrait?0:Math.min(.40,Math.max(0,(1240-innerWidth)/550)) * dist
  return go(orbit(o.x+shift*cos(theta),o.z-shift*sin(theta),dist*2.56,dist*2.15,theta,10))
 }
 if(o.name==='芬芳桥')return go(orbit(o.x,o.z,38*k,6*k,2.67,4))
 if(o.kind==='reference')return go(orbit(o.x,o.z,189*k,60*k,-.83,9))
 if(o.kind==='exit')return go(orbit(o.x,o.z,32*k,7*k,-Q,6))
 if(o.kind==='gate')return go(orbit(o.x,o.z,35*k,5.5*k,2.41,5.5))
 go(orbit(o.x,o.z,r*cos(ang),r*sin(ang)+o.y*.34,az,o.y*.38))
}
function toggle(k){
 if(window.campusWalk&&layers[k].visible&&['road','water'].includes(k)){
  let p=campusWalk.pos
  if(campusWalk.active)return toast('请先退出角色漫游再隐藏道路或水系')
  if(p.y>.26)campusWalk.place(-99,-180)
 }
 const on=layers[k].visible=!layers[k].visible
 if(k==='garden')campusWalk.site.sync()
 $('#L'+k)?.setAttribute('aria-pressed',on)
 if(k==='trace'||k==='grid')$('#'+k+'Btn').classList.toggle('sel',on)
 if(selected?.kind===k||k==="building"&&areaFocus)clearCard()
 renderer.shadowMap.needsUpdate=true;dirty=true
}
function updatePins(){
 let used=[],w=innerWidth,h=innerHeight,mobile=w<650
 let test=labels.slice().sort((a,b)=>Number(b===(selected||areaFocus))-Number(a===(selected||areaFocus))||Number(inResidenceView(b))-Number(inResidenceView(a))||b.priority-a.priority||a.dist-b.dist)
 let near=camera.position.distanceTo(controls.target)
 let cap=areaFocus?9:mobile?5:near>610?13:10
 for(let o of test){
 const p=o.node;p.hidden=true
 if(!layers.label.visible||!layers[o.kind].visible||used.length>=cap)continue
 let point=V(o.x,o.y+1,o.z);o.dist=point.distanceTo(camera.position)
 if(areaFocus&&o.style==='dorm'&&!inResidenceView(o))continue
 if(o!==selected&&!inResidenceView(o)&&((o.priority<2&&o.dist>392)||(o.priority<3&&o.dist>800)||(near<340&&o.dist>near*1.95)))continue
 point.project(planMode?overhead:camera)
 let x=(point.x+1)*w/2,y=(1-point.y)*h/2
 const short=inResidenceView(o)&&(o!==areaFocus||innerWidth<1100)
 const caption=short?'#'+o.catalog_id:o.node.title
 if(p.textContent!==caption){p.textContent=caption;p.classList.toggle('numberOnly',short)}
 const ww=short?21:Math.max(o.name.length*(mobile?6:7)+15,o.pinWidth||0)
 if(Math.abs(point.z)>1||x<ww+12||x>w-ww-12||y<136||y>h-65)continue
 if(x<$('#guide').getBoundingClientRect().right+ww+6&&y<$('#guide').getBoundingClientRect().bottom+50)continue
 if(!info.hidden&&x>info.getBoundingClientRect().left-ww&&y<info.getBoundingClientRect().bottom+43&&y>info.getBoundingClientRect().top)continue
 if(window.campusWalk?.human.ring.visible&&!selected){
   const spot=campusWalk.pos.clone().project(planMode?overhead:camera)
   if(Math.abs(x-(spot.x+1)*w/2)<ww+20&&Math.abs(y-15-(1-spot.y)*h/2)<35){
    y=(1-spot.y)*h/2-26
    if(y<136)continue
   }
 }
 if(used.some(([a,b,r])=>Math.abs(x-a)<r+ww+12&&Math.abs(b-y)<56))continue
 used.push([x,y,ww]);p.hidden=false
 p.style.left=Math.round(x)+'px';p.style.top=Math.round(y)+'px';p.classList.toggle('chosen',o===selected||o===areaFocus)
 }
 $('#north').style.setProperty('--heading',(planMode?0:-controls.getAzimuthalAngle())+'rad');$('#north').style.transform='rotate('+(planMode?0:controls.getAzimuthalAngle())+'rad)'
}
function scale(k){
 stopFly();const p=camera.position.clone().sub(controls.target),r=T.MathUtils.clamp(p.length()*k,16,1720)
 p.setLength(r).add(controls.target);if(planMode){camera.position.copy(p);dirty=true;return}go([...p.toArray(),...controls.target.toArray()],330)
}
function bar(){
 let t=tracks[index],v=elapsed/t.duration
 range.value=v*1000;range.style.setProperty('--p',v*100+'%')
 const ts=n=>'0:'+String(Math.floor(n)).padStart(2,'0')
 $('#clock').textContent=ts(elapsed)+' / '+ts(t.duration)
}
function applyTrack(i,seek=true){
 index=i;elapsed=0;clearCard();stopFly()
 $('#routes').hidden=true;$('#route span').textContent=tracks[i].title;chooseButton('#routes',i)
 if(seek)go(tracks[i].at(0),680)
 bar()
}
function save(blob,ext){
 if(!blob||!blob.size)return toast('没有可保存的画面')
 let a=document.createElement('a');a.href=URL.createObjectURL(blob)
 a.download='锦城漫游_'+new Date().toISOString().replace(/[-:T.]/g,'').slice(0,14)+'.'+ext
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
function record(){
 if(rec){rec.stop();return}
 let stream
 try{
 let mime=['video/webm;codecs=vp9','video/webm;codecs=vp8','video/webm'].find(k=>MediaRecorder.isTypeSupported(k))
 if(!mime)throw Error()
 let parts=[];stream=canvas.captureStream(30)
 rec=new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:13000000})
 rec.ondataavailable=e=>{if(e.data.size)parts.push(e.data)}
 rec.onstop=()=>{
 stream.getTracks().forEach(t=>t.stop());save(new Blob(parts,{type:'video/webm'}),'webm');rec=null
 $('#rec').innerHTML=icon('video');$('#rec').classList.remove('busy');$('#recording').hidden=true;$('#rec').title='录制 WebM'
 }
 rec.onerror=()=>toast('录制中断，请检查浏览器编码支持')
 rec.start(1000);startRecord=performance.now()
 $('#rec').innerHTML=icon('stop');$('#rec').classList.add('busy');$('#rec').title='停止并下载'
 $('#recording').hidden=false;toast('已开始录制纯场景，再次点击停止并下载')
 }catch(e){stream?.getTracks().forEach(t=>t.stop());rec=null;toast('此浏览器不支持 WebM，请使用 Chrome 或 Edge')}
}
function boot(){
 setupCatalog()
 for(let n of document.querySelectorAll('[data-i]'))n.innerHTML=icon(n.dataset.i)
 for(let o of labels){
 o.node=button('#pins','map',o.name,()=>jump(o))
 o.node.textContent=(o.style==='dorm'&&!o.real_name?'#'+o.catalog_id+' ':'')+o.name
 o.node.title=o.node.textContent;o.node.setAttribute('aria-label',o.node.textContent)
 o.node.className='pin '+o.kind
 }
 for(const o of labels)o.pinWidth=Math.ceil(o.node.offsetWidth*.5)
 for(const b of document.querySelectorAll('#dormGuide button'))b.onclick=()=>showResidences(b.dataset.area)
 ;['清晨','正午','黄昏','夜景'].forEach((t,i)=>button('#times',['dawn','sun','dusk','moon'][i],t,()=>{
 skyTime(i);chooseButton('#times',i);dirty=true
 },t));chooseButton('#times',1)
 button('#actions','reset','复位视角 · R',reset,'','reset')
 button('#actions','camera','保存场景 PNG',()=>{draw();canvas.toBlob(b=>save(b,'png'))},'','shot')
 button('#actions','video','录制 WebM',record,'','rec')
 button('#actions','full','切换全屏',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('请使用浏览器全屏功能')}},'','full')
 spots.forEach(([n,k])=>button('#spots',k,n,()=>jump(labels.find(o=>o.name===n)),n))
 chooseButton('#spots',0)
 $('#fold').onclick=()=>{$('#guide').classList.toggle('shut');dirty=true}
 if(innerWidth<850)$('#guide').classList.add('shut')
 $('#compass').onclick=()=>{let r=controls.getDistance();let p=controls.target
 go(orbit(p.x,p.z,r*sin(controls.getPolarAngle()),camera.position.y,0,p.y),720)}
 button('#vertical','layers','图层',()=>{$('#layers').hidden=!$('#layers').hidden},'','layerBtn')
 button('#vertical','plus','放大',()=>scale(.76),'','zin');button('#vertical','minus','缩小',()=>scale(1.32),'','zout')
 for(let [k,n] of Object.entries({building:'建筑',reference:'至善大楼',garden:'锦城嘉苑',gate:'广进门',exit:'严出门',green:'绿化',sports:'操场',road:'道路',water:'水系',label:'文字标签'})){
 button('#layerList',({green:'tree',sports:'ball',garden:'building',reference:'layers',exit:'gate'})[k]||k,n,()=>toggle(k),n+'<i></i>','L'+k).setAttribute('aria-pressed','true')
 }
 button('#layerList','school','穹顶',toggleDomes,'穹顶<i></i>','Ldome').setAttribute('aria-pressed',true)
 tracks.forEach((track,i)=>button('#routes',['map','road','reset','tree'][i],track.title,()=>applyTrack(i),track.title))
 $('#route').onclick=()=>$('#routes').hidden=!$('#routes').hidden
 $('#play').onclick=()=>{
 if(playing)return playback(false)
 if(planMode)switchPlan(false)
 flight=null;clearCard()
 if(elapsed>=tracks[index].duration)elapsed=0
 playback(true)
 }
 $('#loop').onclick=()=>$('#loop').classList.toggle('sel',loop=!loop)
 range.oninput=()=>{if(planMode)switchPlan(false);flight=null;clearCard();elapsed=range.value/1000*tracks[index].duration;pose(tracks[index].at(range.value/1000));bar();dirty=true}
 let down=null
 const ray=new T.Raycaster()
 canvas.addEventListener('pointerdown',e=>{stopFly();down=e;$('#routes').hidden=true;$('#layers').hidden=true})
 canvas.addEventListener('wheel',stopFly,{passive:true})
 canvas.addEventListener('pointerup',e=>{
 if(!down||down.button!==0||Math.hypot(e.clientX-down.clientX,e.clientY-down.clientY)>5)return
 ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),planMode?overhead:camera)
 let hit=ray.intersectObjects(targets,false).find(v=>(!soloTarget||v.object.userData.entity===soloTarget)&&(!v.object.userData.dome||domesOn)&&layers[v.object.userData.entity.kind].visible)
 if(window.campusWalk?.groundClick(e,hit))return
 if(hit){if(!soloTarget)jump(hit.object.userData.entity)}else clearCard()
 })
 controls.addEventListener('change',()=>dirty=true)
 window.addEventListener('resize',()=>{resize();dirty=true})
 window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey)return
 if(e.key.toLowerCase()==='r')reset()
 if(e.key==='Escape'){stopFly();clearCard();$('#layers').hidden=$('#routes').hidden=true}
 if(e.code==='Space'&&e.target===document.body){e.preventDefault();$('#play').click()}
 })
 for(let k of ['grid','trace'])$('#'+k+'Btn').onclick=()=>toggle(k)
 $('#plan').onclick=()=>{if(planMode)reset();else switchPlan(true)}
 applyTrack(0,false);chooseButton('#spots',0);pose(home())
 renderer.setAnimationLoop(now=>{
 if(window.offlineFilm)return
 let dt=Math.min(.12,(now-last)/1000);last=now
 if(window.campusWalk?.tick(dt,now)){
 dirty=true
 }else if(flight){
 let t=Math.min(1,(now-flight.start)/flight.ms);t=Math.max(t,0)
 let v=lerpPose(flight.from,flight.dest,t*t*(3-2*t))
 v[1]+=Math.min(76,Math.abs(flight.dest[0]-flight.from[0])*.16)*sin(PI*t)
 pose(v);if(t>=1)flight=null;dirty=true
 }else if(playing){
 let {duration,at}=tracks[index];elapsed+=dt
 if(elapsed>=duration){if(loop)elapsed%=duration;else{elapsed=duration;playback(false)}}
 pose(at(elapsed/duration));bar();dirty=true
 }else {
 if(document.body.classList.contains('examining')){
  controls.maxPolarAngle=Math.acos(Math.max(-.998,Math.min(1,(.9-controls.target.y)/Math.max(14,controls.getDistance()))))
 }
 controls.update()
 }
 if(rec)$('#recording').textContent='● REC　'+Math.max(0,Math.floor((now-startRecord)/1000))+' s'
 if(dirty||rec){draw();if(!playing&&!window.campusWalk?.active)updatePins();dirty=false}
 })
}
// 内置使用文档和来源清单，不主动向外请求
const brand=$('#brand')
brand.title='校园导览与操作说明'
brand.insertAdjacentHTML('beforeend','<button id="about" aria-label="使用说明">i</button>')
brand.onclick=()=>{stopFly();$('#manual').showModal()}
for(let a of document.querySelectorAll('#manual a')){a.target='_blank';a.rel='noreferrer noopener'}
