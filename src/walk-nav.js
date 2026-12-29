'use strict'
// Local broad phase, 8 m cells. Floor tests use the triangles of the visible decks, never roof bounds.
function walkNavigation(site){
 const cells=new Map(),grid=(i,j)=>i*2048+j,get=(x,z)=>cells.get(grid(Math.floor(x/8),Math.floor(z/8)))
 function put(k,o,x,z,X,Z){
  for(let i=Math.floor(x/8);i<=Math.floor(X/8);i++)for(let j=Math.floor(z/8);j<=Math.floor(Z/8);j++){
   const id=grid(i,j)
   if(!cells.has(id))cells.set(id,{floor:[],water:[],solid:[],wall:[]})
   cells.get(id)[k].push(o)
  }
 }
 function wall(a,b,r,layer,top=Infinity){
  if(a.distanceToSquared(b)<1e-8&&r===0)return
  let dx=b.x-a.x,dz=b.z-a.z
  put('wall',{x:a.x,z:a.z,dx,dz,len:dx*dx+dz*dz||1,r,layer,top},Math.min(a.x,b.x)-r-.4,Math.min(a.z,b.z)-r-.4,Math.max(a.x,b.x)+r+.4,Math.max(a.z,b.z)+r+.4)
 }
 function line(a,b,r,group){wall(V(a[0],0,a[1]),V(b[0],0,b[1]),r,group)}
 const radius=.29
 function inside(x,z,ring){
  let state=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
   let a=ring[i],b=ring[j]
   if((a[1]>z)!=(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])state=!state
  }
  return state
 }
 const places=[]
 function solid(rings,layer){
  const x=rings[0].map(p=>p[0]),z=rings[0].map(p=>p[1])
  put('solid',{rings,layer},Math.min(...x),Math.min(...z),Math.max(...x),Math.max(...z))
  for(let ring of rings)for(let i=1;i<ring.length;i++)line(ring[i-1],ring[i],.08,layer)
 }
 for(let o of labels){
  let f=rawGIS.features.find(f=>f.id===o.source)
  let polygons=f?.geometry.type==='Polygon'?[f.geometry.coordinates]:f?.geometry.type==='MultiPolygon'?f.geometry.coordinates:[]
  const rings=o.display_outline?[[o.display_outline]]:polygons.map(poly=>poly.map(r=>r.map(proj)))
  if(o.kind==='building')for(const poly of rings)solid(poly,'building')
  if(o.priority>1)places.push({o,rings:rings.map(r=>r[0])})
 }
 for(const [x,z,w] of site.sites){
  const a=w/2+.3,d=9.5
  solid([[[x-a,z-d],[x+a,z-d],[x+a,z+d],[x-a,z+d],[x-a,z-d]]],'garden')
 }
 for(const [a,b] of site.walls)wall(a,b,.08,'water',1.86)
 const axis=rawGIS.features.find(f=>f.id==='way/849768170').geometry.coordinates.map(proj)
 const [[ax,az],[bx,bz]]=axis
 const bridgeVec=V(bx-ax,0,bz-az).normalize()
 for(let s of [-1.94,1.94]){
  let v=V(-bridgeVec.z,0,bridgeVec.x).multiplyScalar(s)
  wall(V(ax,0,az).add(v),V(bx,0,bz).add(v),.13,'road',5.69)
 }
 const ray=new T.Raycaster(),hit=V(0,0,0),norm=V(0,0,0),ab=V(0,0,0),ac=V(0,0,0)
 ray.ray.direction.set(0,-1,0)

 function register(obj,name,layer){
  if(!obj.isMesh||obj.isInstancedMesh)return
  const p=obj.geometry.attributes.position,idx=obj.geometry.index
  const material=obj.material.name,tz=name==='pavilion_tianzhi',stone=name==='road_849768170'
  const deck=obj===site.board||tz&&material==='#b47e4c'||stone&&material==='paving'||['road_757270185','road_1058575524','road_1058575526'].includes(name)&&material==='asphalt'
  const water=layer==='water'&&['water','apple_pool','taoli_pool'].includes(material)
  const low=layer==='building'||layer==='gate'||layer==='exit'||layer==='reference'||tz||name==='sports_770814099'||name==='farm_gate'
  if(stone&&!deck||name==='presentation_base'||layer==='water'&&!tz&&!water&&!deck)return
  const read=(v,i)=>v.fromBufferAttribute(p,idx?idx.getX(i):i)
  let a=V(),b=V(),c=V()
  for(let i=0;i<(idx?idx.count:p.count);i+=3){
   read(a,i);read(b,i+1);read(c,i+2)
   const lo=Math.min(a.y,b.y,c.y),hi=Math.max(a.y,b.y,c.y)
   if(lo>2.15&&!deck)continue
   norm.crossVectors(ab.subVectors(b,a),ac.subVectors(c,a))
   if(norm.lengthSq()<1e-13)continue
   const flat=Math.abs(norm.normalize().y)>.72
   if(flat&&(deck||water||hi<=.4&&lo>=-.01)&&!(layer==='building'&&hi<.01)){
    const item={a:a.clone(),b:b.clone(),c:c.clone(),layer,deck,top:hi}
    put(water?'water':'floor',item,Math.min(a.x,b.x,c.x),Math.min(a.z,b.z,c.z),Math.max(a.x,b.x,c.x),Math.max(a.z,b.z,c.z))
   }
   if(!low||hi<.46||deck||tz&&hi<1||lo>2.15)continue
   if(flat&&hi>2.4)continue
   if(!flat||lo>.41){
    wall(a,b,.018,layer,hi);wall(b,c,.018,layer,hi);wall(c,a,.018,layer,hi)
   }
  }
 }
 for(let [n,item] of meshes){
  const kind=meta.meshes[n]?.kind||'garden'
  if(!['garden','dome'].includes(kind))item.traverse(obj=>register(obj,n,kind))
 }
 register(site.board,'walkDeck','water')
 // Slice the ground storey of Zhishan at waist level. Its through passage stays open.
 const cut=[]
 meshes.get('ref_zhishan').traverse(m=>{
  if(m.material?.name!=='zh_base')return
  const p=m.geometry.attributes.position
  for(let i=0;i<p.count;i+=3){
   let cross=[]
   for(let j=0;j<3;j++){
    let a=V().fromBufferAttribute(p,i+j),b=V().fromBufferAttribute(p,i+(j+1)%3)
    if((a.y>1)!=(b.y>1)){a.lerp(b,(1-a.y)/(b.y-a.y));cross.push([a.x,a.z])}
   }
   if(cross.length===2)cut.push(cross)
  }
 })

 for(let k of ['green','road'])layers[k].traverse(m=>{
  if(!m.isInstancedMesh)return
  const mat=new T.Matrix4()
  for(let i=0;i<m.count;i++){
   m.getMatrixAt(i,mat)
   const a=V().setFromMatrixPosition(mat)
   if(!mat.elements[0])continue
   wall(a,a,k==='road'?.105:m.count===161?.66:.19,k)
  }
 })
 function blocked(x,z,c=get(x,z),r=radius,cameraY=0){
  if(!c)return true
  if(layers.reference.visible&&x>109&&x<274&&z< -87&&z> -240){
   let val=false
   for(let edge of cut)if((edge[0][1]>z)!=(edge[1][1]>z)&&x<(edge[1][0]-edge[0][0])*(z-edge[0][1])/(edge[1][1]-edge[0][1])+edge[0][0])val=!val
   if(val)return true
  }
  for(let s of c.solid)if(layers[s.layer].visible&&inside(x,z,s.rings[0])&&!s.rings.slice(1).some(v=>inside(x,z,v)))return true
  for(let w of c.wall){
   if(!layers[w.layer].visible||cameraY>w.top+.12)continue
   let u=x-w.x,v=z-w.z,t=Math.min(1,Math.max(0,(w.dx*u+w.dz*v)/w.len))
   if((u-w.dx*t)**2+(v-w.dz*t)**2<(r+w.r)**2)return true
  }
  return false
 }
 function height(x,z,check=true){
  const c=get(x,z)
  if(!c||check&&blocked(x,z,c))return null
  ray.ray.origin.set(x,7,z)
  let y=-1,safe=false
  for(const f of c.floor){
   if(!layers[f.layer].visible||f.top<y-.0001&&!f.deck)continue
   if(ray.ray.intersectTriangle(f.a,f.b,f.c,false,hit)){
    y=Math.max(y,hit.y)
    if(f.deck)safe=true
   }
  }
  if(y<-.01)return null
  if(!safe)for(const f of c.water)if(ray.ray.intersectTriangle(f.a,f.b,f.c,false,hit))return null
  return y
 }
 function segment(a,b,step=.19){
  let n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/step)),prev
  for(let j=0;j<=n;j++){
   let h=height(a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n)
   if(h===null||prev!=null&&Math.abs(h-prev)>.34)return false
   prev=h
  }
  return true
 }
 function route(a,b){
  const dist=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1])
  if(height(...b)===null)return null
  if(segment(a,b))return [a,b]
  // Bounded A* for local destinations. Check edges and line-of-sight again before steering.
  const step=dist(a,b)<34?.65:1.45,open=[],seen=new Map()
  function enqueue(x,z,cost,parent){
   const id=x*8192+z
   if((seen.get(id)??Infinity)<=cost)return
   const pt=[a[0]+x*step,a[1]+z*step]
   if(parent&&!segment(parent.pt,pt,.29))return
   seen.set(id,cost)
   let node={x,z,pt,cost,parent,rank:cost+dist(pt,b)*1.14}
   let i=open.length
   while(i&&node.rank<open[(i-1)>>1].rank){open[i]=open[(i-1)>>1];i=(i-1)>>1}
   open[i]=node
  }
  enqueue(0,0,0,null)
  for(let k=0;k<5000&&open.length;k++){
   let o=open[0],v=open.pop()
   if(open.length){
    let i=0
    while(i*2+1<open.length){
     let j=i*2+1
     if(open[j+1]?.rank<open[j].rank)j++
     if(v.rank<=open[j].rank)break
     open[i]=open[j];i=j
    }
    open[i]=v
   }
   if(dist(o.pt,b)<step*2&&segment(o.pt,b)){
    const path=[b]
    for(let u=o;u;u=u.parent)path.unshift(u.pt)
    const result=[a]
    for(let i=0;i<path.length-1;){
     let j=path.length-1
     while(j>i+1&&!segment(path[i],path[j]))j--
     result.push(path[j]);i=j
    }
    return result
   }
   for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)if(i||j)enqueue(o.x+i,o.z+j,o.cost+step*Math.hypot(i,j),o)
  }
  return null
 }
 function nearby(x,z){
  let best=1,place=null
  for(const {o,rings} of places){
   if(!layers[o.kind].visible)continue
   const r=({gate:36,exit:36,road:15,building:39,water:24,green:28,sports:34,reference:88,garden:67})[o.kind]||30
   let d=Math.hypot(x-o.x,z-o.z)
   if(d>240)continue
   for(let ring of rings)for(let i=1;i<ring.length;i++){
    const [a,b]=ring[i-1],u=ring[i][0]-a,v=ring[i][1]-b
    const t=Math.min(1,Math.max(0,((x-a)*u+(z-b)*v)/(u*u+v*v||1)))
    d=Math.min(d,Math.hypot(x-a-u*t,z-b-v*t))
   }
   if(o.name==='芬芳桥'){const u=x-ax,v=z-az,along=u*bridgeVec.x+v*bridgeVec.z;if(along>=-1&&along<=47&&Math.abs(u*bridgeVec.z-v*bridgeVec.x)<2.7)return o;continue}
   if(o.name==='天知亭'){if(d<7.25)return o;continue}
   if(o.name==='苹果湖'&&inside(x,z,rings[0]))d=Math.min(d,16)
   if(d/r<best){best=d/r;place=o}
  }
  return place
 }
 return {height,blocked,segment,route,nearby,axis}
}
