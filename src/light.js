// 四个时刻共用同一套几何体。静止光源的阴影只在时间或图层变化时更新。
const sun=new T.DirectionalLight(),hemi=new T.HemisphereLight(),center=V(0,0,0)
scene.add(sun,sun.target,hemi);sun.target.position.copy(center)
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
sun.castShadow=true;Object.assign(sun.shadow.camera,{left:-825,right:825,top:806,bottom:-806,near:32,far:2999})
sun.shadow.camera.updateProjectionMatrix()
sun.shadow.mapSize.setScalar(innerWidth<740?2048:4096);sun.shadow.bias=-.00011;sun.shadow.normalBias=.25
renderer.shadowMap.autoUpdate=false
const skyColors=[
// 天顶，天际，阳光，天光，地面反射，方位和高度
 ['#78bada','#ffe4cc','#ffcc92','#d8edff','#cbb59f',860,515,-390,2.75,1.93],
 ['#589fd6','#e3f1f4','#fff1da','#d3e8ff','#e2c9ac',750,1100,360,2.48,1.89],
 ['#576d9d','#ffc295','#ff9a50','#a5b6ec','#cc997d',-935,390,411,3.3,1.65],
 ['#07142e','#223a61','#9fbefe','#85afff','#6e7398',517,513,706,.48,.53]
]
const skyMat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{zen:{value:new T.Color()},rim:{value:new T.Color()},solar:{value:V(0,1,0)},level:{value:0}},vertexShader:`
 varying vec3 v;
 void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
`,fragmentShader:`
 uniform vec3 zen,rim,solar;
 uniform float level;
 varying vec3 v;
 void main(){
 vec3 n=normalize(v);
 float t=pow(clamp(n.y*1.65,0.,1.),.64);
 float s=max(0.,dot(n,solar));
 vec3 c=mix(rim,zen,t)+vec3(1.,.75,.43)*(pow(s,18.)*.34+pow(s,480.)*.64+smoothstep(.9996,.9999,s))*level;
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`})
const sky=new T.Mesh(new T.SphereGeometry(3500,40,16),skyMat);scene.add(sky)

scene.fog=new T.Fog(0xcfe6eb,720,2000)
let haloMap=texture(128,128,g=>{
 let a=g.createRadialGradient(64,64,0,64,64,64)
 for(let [k,v] of [[0,'#ffffffff'],[.07,'#ffe699e0'],[.2,'#ffc66a66'],[.55,'#ffb85727'],[1,'#ff9d4f00']])a.addColorStop(k,v)
 g.fillStyle=a;g.fillRect(0,0,128,128)
})
const pool=new T.MeshBasicMaterial({map:haloMap,transparent:true,blending:T.AdditiveBlending,depthWrite:false})
const glow=new T.PointsMaterial({map:haloMap,size:13,transparent:true,blending:T.AdditiveBlending,depthWrite:false})
function setupLights(){
 installWater()
 let lights=new T.Points(new T.BufferGeometry().setFromPoints(lamps.map(p=>V(...p))),glow);layers.road.add(lights)
 const halos=new T.InstancedMesh(new T.PlaneGeometry(20,20),pool,lamps.length)
 lamps.forEach(([x,y,z],i)=>halos.setMatrixAt(i,new T.Matrix4().makeRotationX(-PI/2).setPosition(x,.42,z)))
 layers.road.add(halos)
}
let currentTime=1
function skyTime(n){
 currentTime=n
 const [zt,hr,sc,hc,gc,x,y,z,ds,am]=skyColors[n]
 let u=skyMat.uniforms
 u.zen.value.set(zt);u.rim.value.set(hr);u.solar.value.set(x,y,z).normalize();u.level.value=n===3?0:1
 scene.fog.color.set(hr)
 hemi.color.set(hc);hemi.groundColor.set(gc);hemi.intensity=am
 sun.color.set(sc);sun.intensity=ds;sun.position.copy(center).add(V(x,y,z).normalize().multiplyScalar(1420))
 renderer.shadowMap.needsUpdate=true
 let f=[.06,0,.31,1][n]
 highlight(null)
 for(let m of nightMats){
 if(m.emissiveMap){m.emissive.set(0xffedc1);m.emissiveIntensity=f*2.1}
 else {m.emissive.set(0xffce86);m.emissiveIntensity=f*(m.name==='trim'?3.2:2.1)}
 }
 if(selected||areaFocus)highlight(selected||areaFocus)
 glow.opacity=f*1.5;pool.opacity=f*.89
 glow.visible=pool.visible=f>.1
}
// Orthographic inspection eliminates elevation parallax. Wheel/pan still use OrbitControls.
const overhead=new T.OrthographicCamera(-1,1,1,-1,1,4900)
overhead.up.set(0,0,-1)
let planMode=false
function switchPlan(on){
 planMode=on
 $('#plan').classList.toggle('sel',on)
 controls.enableRotate=!on
 if(on){
    stopFly();clearCard()
    controls.enableDamping=false;controls.update();controls.enableDamping=true
    const bounds=meta.projection.bbox_m
    const h=Math.min(2099,Math.max(1660,1190/camera.aspect))
    const x=(bounds[0]+bounds[2])/2,z=-(bounds[1]+bounds[3])/2
    pose([x,h,z+.03,x,0,z]);controls.update()
 }
 dirty=true
}
function draw(){
 let r=camera.position.distanceTo(controls.target)
 camera.near=window.campusWalk?.lock ? .055 : Math.max(.65,Math.min(9,r*.011))
 if(selected&&innerWidth<=650&&innerHeight>530&&!planMode)
   camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*(document.body.classList.contains('solo')?.115:.176),innerWidth,innerHeight)
 else if(camera.view?.enabled)camera.clearViewOffset()
 camera.updateProjectionMatrix()
 scene.fog.near=Math.max(188,r*.97)
 scene.fog.far=scene.fog.near+(currentTime===1?1010:870)
 sky.position.copy(camera.position)
 if(layers.grid.visible){let extent=Math.max(13,Math.min(84,r*.042));layers.grid.children.forEach(m=>{if(m.isSprite)m.scale.set(extent,extent*.25,1)})};if(planMode){
 const v=r*.433*Math.max(1,.62/camera.aspect),u=v*camera.aspect
 Object.assign(overhead,{left:-u,right:u,top:v,bottom:-v})
 overhead.position.copy(controls.target);overhead.position.y+=1750
 overhead.lookAt(controls.target);overhead.updateProjectionMatrix()
 scene.fog.near=2300;scene.fog.far=3500
 sky.position.copy(overhead.position);renderer.render(scene,overhead)
 }else {camera.updateMatrixWorld();reflection();renderer.render(scene,camera)}
}


// Render the opposite bank once for all three water meshes. Reflection and camera
// use a shared horizontal plane. A small UV perturbation breaks up the reflection.
const mirrorCam=new T.PerspectiveCamera(),mirrorRT=new T.WebGLRenderTarget(896,504)
const mirrorActive={value:0},waterSkins=[]
function installWater(){
 layers.water.traverse(obj=>{
   if(!obj.isMesh||!['taoli_pool','apple_pool','water'].includes(obj.material.name))return
   waterSkins.push(obj)
   obj.material.onBeforeCompile=s=>{
    s.uniforms.reflectionPass={value:mirrorRT.texture};s.uniforms.mirrorActive=mirrorActive
    s.vertexShader='varying vec4 waterClip;varying vec3 waterCoord;\n'+s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n waterClip=gl_Position; waterCoord=position;')
    s.fragmentShader='uniform sampler2D reflectionPass; uniform float mirrorActive; varying vec4 waterClip; varying vec3 waterCoord;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
     vec2 uvRef=waterClip.xy/waterClip.w*vec2(.5,-.5)+.5;
     float f=sin(11.*waterCoord.z+2.*sin(1.4*waterCoord.x))+sin(6.*waterCoord.z+1.2*waterCoord.x);
     vec3 mirrored=texture2D(reflectionPass,clamp(uvRef+vec2(.0007,.0017)*f,.002,.998)).rgb;
     float slope=normalize(cameraPosition-waterCoord).y;
     outgoingLight=mix(outgoingLight,mirrored*(vec3(.65,.84,.76)),mirrorActive*(.62-.35*slope));
     #include <opaque_fragment>`)
   }
 })
}
function reflection(){
 mirrorActive.value=0
 if(!layers.water.visible||planMode||camera.position.y>200||!waterSkins.length)return
 const box=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
 if(!waterSkins.some(m=>box.intersectsObject(m)))return
 const old=layers.base.visible
 mirrorCam.copy(camera);mirrorCam.position.y=.26-camera.position.y
 mirrorCam.lookAt(controls.target.x,.26-controls.target.y,controls.target.z)
 if(camera.view?.enabled)mirrorCam.setViewOffset(innerWidth,innerHeight,0,-camera.view.offsetY,innerWidth,innerHeight)
 layers.base.visible=false
 waterSkins.forEach(m=>m.visible=false)
 renderer.setRenderTarget(mirrorRT)
 renderer.render(scene,mirrorCam)
 renderer.setRenderTarget(null)
 waterSkins.forEach(m=>m.visible=true)
 layers.base.visible=old
 mirrorActive.value=Math.min(1,(200-camera.position.y)/70)
}
