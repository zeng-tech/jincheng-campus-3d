'use strict'
function walkFigure(){
 const root=new T.Group(),shape=new T.Group(),bike=new T.Group(),body=new T.Group(),head=new T.Group()
 root.name='校园漫游 · 1.70m';scene.add(root);root.add(shape,bike);shape.add(body);body.add(head)
 const mat=color=>new T.MeshStandardMaterial({color,roughness:.84})
 const ivory=mat(0xf5f0e6),limb=mat(0xe1dfd7),shoe=mat(0xa8aca8),frame=mat(0x2b675f),tyre=mat(0x373d41),metal=mat(0x9aa8a7)
 function mesh(parent,geo,m,x=0,y=0,z=0){
  let o=new T.Mesh(geo,m);parent.add(o);o.position.set(x,y,z);o.receiveShadow=true;return o
 }
 function egg(obj,m,x,y,z,w,h,d){
  let o=mesh(obj,new T.SphereGeometry(1,20,16),m,x,y,z);o.scale.set(w,h,d);return o
 }
 const Y=V(0,1,0)
 function bar(obj,m,a,b,r,r2=r){
  const rod=mesh(obj,new T.CylinderGeometry(r2,r,1,14),m)
  rod.setEnds=(a,b)=>{const dir=b.clone().sub(a);rod.scale.y=dir.length();rod.quaternion.setFromUnitVectors(Y,dir.normalize());rod.position.copy(a).lerp(b,.5)}
  rod.setEnds(a,b);return rod
 }
 // Two-bone articulated limbs. Neutral local forward is -Z.
 function chain(m,r,s,t){
  let u=bar(shape,m,V(),Y,r,s),v=bar(shape,m,V(),Y,s,t)
  const joint=egg(shape,m,0,0,0,s,s,s),tip=egg(shape,m,0,0,0,t,t,t)
  return (a,b,sign,l1,l2)=>{
   const vec=b.clone().sub(a),d=Math.max(.001,vec.length()),forward=vec.normalize()
   const bend=V(0,0,sign);bend.addScaledVector(forward,-bend.dot(forward)).normalize()
   const q=(d*d+l1*l1-l2*l2)/(2*d)
   const j=a.clone().addScaledVector(forward,q).addScaledVector(bend,Math.sqrt(Math.max(0,l1*l1-q*q)))
   u.setEnds(a,j);v.setEnds(j,b);joint.position.copy(j);tip.position.copy(b)
  }
 }
 const profile=[[0,-.065],[.116,-.052],[.145,.023],[.134,.112],[.126,.18],[.153,.294],[.177,.413],[.16,.465],[.078,.507],[0,.509]]
 let trunk=mesh(body,new T.LatheGeometry(profile.map(p=>new T.Vector2(...p)),32),ivory)
 trunk.scale.z=.687
 egg(body,limb,0,.02,0,.155,.115,.102)
 egg(body,ivory,0,.526,0,.058,.091,.057)
 head.position.y=.663
 egg(head,ivory,0,0,-.015,.094,.122,.105)
 const legs=[],arms=[],feet=[],hands=[]
 for(let i=0;i<2;i++){
  let a=i?1:-1
  legs.push(chain(limb,.084,.057,.038));arms.push(chain(ivory,.056,.041,.028))
  feet.push(egg(shape,shoe,0,0,0,.051,.052,.125))
  hands.push(egg(shape,ivory,0,0,0,.039,.068,.036))
  egg(body,ivory,a*.164,.424,0,.062,.059,.067)
 }
 const wheels=[]
 for(let s of [-1,1]){
  let w=new T.Group();bike.add(w);w.position.set(0,.33,s*.536);wheels.push(w)
  mesh(w,new T.TorusGeometry(.309,.021,10,44),tyre).rotation.y=PI/2
  mesh(w,new T.TorusGeometry(.285,.008,6,36),metal).rotation.y=PI/2
  for(let j=0;j<6;j++){
   let a=PI*j/6,y=.291*cos(a),z=.291*sin(a);bar(w,metal,V(0,-y,-z),V(0,y,z),.003)
  }
  bar(w,metal,V(-.043,0,0),V(.043,0,0),.028)
 }
 const rear=V(0,.33,.536),fork=V(0,.84,-.389),post=V(0,.85,.147),hub=V(0,.332,.033)
 for(let [a,b] of [[rear,post],[post,hub],[hub,rear],[post,fork],[hub,fork],[fork,V(0,.33,-.536)]])bar(bike,frame,a,b,.018)
 bar(bike,metal,post,V(0,.952,.157),.018)
 egg(bike,tyre,0,.935,.15,.084,.032,.135)
 bar(bike,metal,fork,V(0,1.056,-.357),.016)
 bar(bike,tyre,V(-.24,1.056,-.357),V(.24,1.056,-.357),.014)
 const cranks=[-1,1].map(s=>bar(bike,metal,hub,V(s*.1,.332,0),.014))
 const ring=mesh(scene,new T.RingGeometry(.93,1,72),new T.MeshBasicMaterial({color:0xfff7cf,transparent:true,depthWrite:false,opacity:.8,depthTest:false}))
 ring.rotation.x=-PI/2;ring.renderOrder=80
 const rim=mesh(ring,new T.RingGeometry(.84,1.095,72),new T.MeshBasicMaterial({color:0x104840,transparent:true,depthWrite:false,depthTest:false,opacity:.52}))
 rim.renderOrder=79
 const dot=mesh(ring,new T.CircleGeometry(.19,24),new T.MeshBasicMaterial({color:0xffdb8c,transparent:true,depthTest:false,depthWrite:false}))
 dot.renderOrder=81
 const light=new T.PointLight(0xffbf79,0,4.5,1.65);light.position.set(.32,1.36,-.19);root.add(light)
 // Separate local shadow map. The campus light, its camera and its static shadow texture are never moved.
 const local=new T.OrthographicCamera(-1.8,1.8,1.8,-1.8,.1,14)
 const target=new T.WebGLRenderTarget(192,192,{minFilter:T.LinearFilter})
 const shadowScene=new T.Scene(),white=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide})
 shadowScene.background=new T.Color(0);shadowScene.overrideMaterial=white
 const M=new T.Matrix4()
 const shade=mesh(scene,new T.PlaneGeometry(5.4,5.4),new T.ShaderMaterial({
  uniforms:{projection:{value:M},silhouette:{value:target.texture},alpha:{value:.38}},transparent:true,depthWrite:false,
  vertexShader:`uniform mat4 projection; varying vec2 uvS; varying vec2 tile;
  void main(){vec4 world=modelMatrix*vec4(position,1.);tile=uv;uvS=.5+.5*(projection*world).xy;gl_Position=projectionMatrix*viewMatrix*world;}`,
  fragmentShader:`uniform sampler2D silhouette;uniform float alpha; varying vec2 uvS; varying vec2 tile;
  void main(){float f=0.;for(int i=-2;i<3;i++)for(int j=-2;j<3;j++)f+=texture2D(silhouette,uvS+vec2(float(i),float(j))*.005).r;
    float contact=exp(-340.*dot(tile-.5,tile-.5));float edge=1.-smoothstep(.40,.50,length(tile-.5));
    gl_FragColor=vec4(.066,.084,.092,edge*(f*alpha*.04+contact*.16));}`
 }))
 shade.rotation.x=-PI/2;shade.renderOrder=2
 function project(pos,nav){
  const dir=sun.position.clone().sub(sun.target.position).normalize()
  local.position.copy(pos).addScaledVector(dir,6);local.position.y+=.8
  local.lookAt(pos.x,pos.y+.8,pos.z);local.updateMatrixWorld()
  M.multiplyMatrices(local.projectionMatrix,local.matrixWorldInverse)
  const old=renderer.getRenderTarget(),shadowAuto=renderer.shadowMap.needsUpdate
  renderer.shadowMap.needsUpdate=false
  shadowScene.add(root);renderer.setRenderTarget(target);renderer.render(shadowScene,local)
  renderer.setRenderTarget(old);scene.add(root);renderer.shadowMap.needsUpdate=shadowAuto
  const diff=(x,z)=>(nav.height(pos.x+x,pos.z+z,false)??pos.y)-(nav.height(pos.x-x,pos.z-z,false)??pos.y)
  let u=diff(.15,0),v=diff(0,.15)
  shade.quaternion.setFromUnitVectors(V(0,0,1),V(Math.abs(u)<.1?-u:0,.30,Math.abs(v)<.1?-v:0).normalize())
  shade.position.copy(pos);shade.position.y+=.018
  shade.material.uniforms.alpha.value=currentTime===3?.22:.37
 }
 let mixer=null,asset=null,actions={},current=null,phase=0,clock=0,move=0
 function clearAsset(){
  if(asset){mixer.stopAllAction();mixer.uncacheRoot(mixer.getRoot());root.remove(asset);asset.traverse(o=>{if(o.isMesh){o.geometry.dispose();for(const m of [].concat(o.material)){for(let v of Object.values(m))if(v?.isTexture)v.dispose();m.dispose()}}})}
  asset=mixer=current=null;actions={};shape.visible=true
 }
 // Embedded clips or compatible (same rig) Mixamo clips in separate GLB files.
 async function replace(source,clips={}){
  const loader=new GLTFLoader()
  async function load(f){return f instanceof Blob?loader.parseAsync(await f.arrayBuffer(),''):loader.loadAsync(f)}
  const model=await load(source),obj=model.scene,clipMap={}
  for(let [key,rule] of Object.entries({idle:/idle|breath/i,walk:/walk/i,ride:/cycle|rid(e|ing)|bik/i})){
   let arg=clips[key]
   let a=arg instanceof T.AnimationClip||arg?.isAnimationClip?arg:typeof arg==='string'?model.animations.find(v=>v.name===arg):null
   if(!a&&arg)a=(await load(arg)).animations[0]
   a=a||model.animations.find(v=>rule.test(v.name))
   if(!a)continue
   a=a.clone()
   for(const tr of a.tracks)if(/(hips|root)\.position$/i.test(tr.name))for(let i=3;i<tr.values.length;i+=3){
    tr.values[i]=tr.values[0];tr.values[i+2]=tr.values[2]
   }
   clipMap[key]=a
  }
  const bounds=new T.Box3().setFromObject(obj,true),height=bounds.max.y-bounds.min.y
  if(!Number.isFinite(height)||height<.0001)throw Error('角色模型无有效高度')
  clearAsset()
  const mid=bounds.getCenter(V()),factor=1.7/height
  asset=new T.Group();asset.add(obj);obj.position.sub(V(mid.x,bounds.min.y,mid.z))
  asset.scale.setScalar(factor);asset.rotation.y=clips.yaw??PI;root.add(asset)
  mixer=new T.AnimationMixer(obj)
  for(const [k,a] of Object.entries(clipMap))actions[k]=mixer.clipAction(a)
  dirty=true
 }
 function update(dt,pos,yaw,speed,ride,following,nav,visible){
  root.visible=visible;ring.visible=shade.visible=false;light.intensity=0
  if(!visible)return
  root.position.copy(pos);root.rotation.y=yaw;bike.visible=ride
  const dist=planMode?overhead.top*2:camera.position.distanceTo(pos)
  ring.visible=!following&&dist>34
  if(ring.visible){
   let size=(planMode?dist:dist*.808)*16/innerHeight
   ring.position.copy(pos);ring.position.y+=.055;ring.scale.setScalar(Math.max(.58,size))
   ring.material.opacity=.95*Math.min(1,(dist-34)/40);rim.material.opacity=ring.material.opacity*.59;dot.material.opacity=ring.material.opacity
   ring.quaternion.setFromUnitVectors(V(0,0,1),planMode?Y:V(0,1,0).lerp(camera.position.clone().sub(pos).normalize(),.64).normalize())
  }
  shade.visible=!planMode&&dist<43
  light.intensity=shade.visible&&currentTime>=2?(currentTime===3?1.6:.65):0
  if(!shade.visible&&!following)return
  clock+=dt;phase+=speed*dt*TAU/(ride?4.35:1.61)
  move+=(Math.min(1,speed/.92)-move)*(1-Math.exp(-13*dt))
  const q=sin(phase),sway=move*cos(phase),bob=.009*sin(clock*2.42)
  const h=ride?1.01:.907+bob-.041*move*q*q
  body.position.set(.019*sway,h,ride?.135:0);body.rotation.set(ride?-.52:-.043*move,.096*sway,.033*sway)
  head.rotation.set((ride?.42:.01)+bob,.062*sin(clock*.76),-.032*sway)
  body.updateMatrix()
  for(let i=0;i<2;i++){
   let s=i?1:-1,k=phase+i*PI,a=cos(k),b=sin(k),hip=V(.087*s,0,0).applyMatrix4(body.matrix)
   const ankle=ride?V(s*.118,.445+.159*a,.094-.159*b):V(s*.093,.104+.135*move*Math.max(0,a),-.333*b*move)
   legs[i](hip,ankle,-1,.415,.408)
   let foot=feet[i];foot.position.copy(ankle);foot.position.y-=.049;foot.position.z-=.05
   foot.rotation.x=ride?-.16:.32*move*Math.max(a,0)*b
   const hand=ride?V(s*.204,1.064,-.355):V(s*.213,h-.158+.077*q*q*move,-.055+.255*b*move)
   hands[i].position.copy(hand);hands[i].rotation.x=ride?.84:0
   arms[i](V(.174*s,.42,0).applyMatrix4(body.matrix),hand,1,.309,.29)
   if(ride){
    cranks[i].setEnds(hub,ankle.clone().add(V(0,-.113,-.061)))
    wheels[i].rotation.x-=speed*dt/.33
   }
  }
  const external=asset&&(!ride||actions.ride)
  shape.visible=!external
  if(asset){
   asset.visible=!!external
   const next=actions[ride?'ride':speed>.1?'walk':'idle']||actions.idle
   if(next!==current){current?.fadeOut(.24);next?.reset().fadeIn(.24).play();current=next}
   mixer.update(dt)
  }
  if(shade.visible)project(pos,nav)
 }
 return {root,ring,light,shade,update,replace,clearAsset}
}
