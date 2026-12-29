'use strict'
// Presentation geometry only. All points use the native east / up / south frame in metres.
function walkSite(){
 const pier=new T.Group(), homes=layers.garden=new T.Group()
 scene.add(homes);layers.water.add(pier);pier.name='苹果湖 · 栈道'
 const boxes=[],walls=[],block=[],jitter=[]
 const center=meta.meshes.pavilion_tianzhi.center
 const branches=[
  [[-56.6,-270.2],[-60.4,-278.3],[-71,-278.3],[-79,-278.3]],
  [[-50.5,-255.4],[-45,-249],[-45,-238.5],[-45,-230.5]],
  [[-35.7,-261.54],[-27,-266],[-17,-256.4],[-10,-256.4],[-2,-256.4]]
 ].map(v=>[center,...v])
 function add(arr,c,x,y,z,w,h,d,ry=0,rx=0){
  arr.push([c,x,y,z,w,h,d,ry,rx])
 }
 // A single batched mesh per family, with vertex colours and no modifications to the shared GLB.
 function bake(parent,arr){
  const g=new T.BoxGeometry(),p=[],n=[],c=[],v=V(0,0,0)
  for(const [hex,x,y,z,w,h,d,ry,rx] of arr){
   const tint=new T.Color(hex),rot=new T.Euler(rx,ry,0,'YXZ')
   for(const i of g.index.array){
    v.fromBufferAttribute(g.attributes.position,i);v.set(v.x*w,v.y*h,v.z*d).applyEuler(rot)
    p.push(x+v.x,y+v.y,z+v.z)
    n.push(...v.fromBufferAttribute(g.attributes.normal,i).applyEuler(rot).toArray())
    c.push(tint.r,tint.g,tint.b)
   }
  }
  const geo=new T.BufferGeometry()
  for(const [key,src] of [['position',p],['normal',n],['color',c]])geo.setAttribute(key,new T.Float32BufferAttribute(src,3))
  const obj=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,roughness:.76}))
  obj.castShadow=obj.receiveShadow=true;parent.add(obj);g.dispose();return obj
 }
 const vec=([x,z],h=.838)=>V(x,h,z)
 const unit=(a,b)=>b.clone().sub(a).setY(0).normalize()
 const offset=d=>V(-d.z,0,d.x)
 function beam(a,b,w,h,c,arr=boxes){
  const v=b.clone().sub(a),m=a.clone().lerp(b,.5)
  add(arr,c,m.x,m.y,m.z,w,h,v.length()+.012,Math.atan2(v.x,v.z),-Math.asin(v.y/v.length()))
 }
 const surface=[],tints=['#aa734b','#b78153','#c08b5b','#b47c4f']
 function quad(a,b,c,d,hex){
  const col=new T.Color(hex)
  for(const p of [a,b,c,c,d,a])surface.push([p,col])
 }
 for(const path of branches){
  const pts=path.map((p,i)=>vec(p,i===path.length-1?.095:.838))
  pts[0].addScaledVector(unit(pts[0],pts[1]),4.3)
  const rails=pts.map((p,i)=>{
   const a=unit(pts[Math.max(0,i-1)],pts[i]),b=unit(pts[i],pts[Math.min(i+1,pts.length-1)])
   const perp=offset(a.clone().add(b).normalize())
   const s=1.17/perp.dot(offset(i? a:b))
   return [p.clone().addScaledVector(perp,s),p.clone().addScaledVector(perp,-s)]
  })
  for(let i=1;i<pts.length;i++){
   const a=pts[i-1],b=pts[i],r=rails[i-1],q=rails[i]
   const at=(side,t,h=0)=>{const v=r[side].clone().lerp(q[side],t);v.y+=h;return v}
   const count=Math.ceil(a.distanceTo(b)/.237)
   for(let j=0;j<count;j++){
    let l=j/count,u=(j+1)/count
    quad(at(0,l),at(1,l),at(1,u),at(0,u),tints[(j+Math.floor(j/4))%4])
   }
   for(let side of [0,1]){
    beam(at(side,0,-.103),at(side,1,-.103),.14,.19,'#6e452b')
    for(let h of [.48,.88])beam(at(side,0,h),at(side,1,h),.075,.075,'#935735')
    let num=Math.ceil(r[side].distanceTo(q[side])/2.15)
    for(let j=0;j<=num;j++){
     if(i>1&&!j)continue
     let p=at(side,j/num)
     add(boxes,'#674534',p.x,(p.y+.93)/2,p.z,.134,p.y+.93,.134)
     add(boxes,'#c7aa79',p.x,p.y+.935,p.z,.162,.06,.162)
    }
    walls.push([r[side],q[side]])
   }
  }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(surface.flatMap(([p])=>p.toArray()),3))
 geo.setAttribute('color',new T.Float32BufferAttribute(surface.flatMap(([,c])=>c.toArray()),3))
 geo.computeVertexNormals()
 const board=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.83}))
 board.receiveShadow=true;board.userData.walkDeck=true;pier.add(board);bake(pier,boxes)
 const sites=[[-307,-72,30,14],[-265,-69,30,14],[-284,-26,35,14]]
 const stone='#e5dbcc',sand='#b99f89',ink='#424955',brick='#925c4b',glass='#536675'
 for(const [x,z,w,floors] of sites){
  let H=floors*3.06,d=15.6
  const part=(c,u,y,v,b,h,a)=>add(block,c,x+u,y,z+v,b,h,a)
  const win=(u,y,side,col)=>{
   part(col,u,y,side*7.89,2.52,1.87,.17)
   part(stone,u,y,side*8.0,.075,1.91,.1)
   part(sand,u,y-.98,side*8.06,2.8,.105,.41)
   part(stone,u,y+.47,side*8,.056+2.5,.055,.115)
  }
  part(stone,0,H/2,0,w,H,d)
  part(brick,0,1.58,0,w+.26,3.16,d+.27)
  for(let side of [-1,1]){
   for(let s of [-1,1]){
    part(brick,s*(w/2-1.02),H/2,side*7.87,1.98,H,.26)
    part(sand,s*w*.26,H/2,side*7.9,2.98,H,.3)
   }
   part(brick,0,H/2,side*7.87,3.56,H,.26)
   for(let j=0;j<floors;j++){
    const y=j*3.06+1.78
    for(let k=-3;k<=3;k++){
     const u=k*(w-4)/7
     if(!j&&!k)continue
     win(u,y,side,(k+3*j)%4===0?'#74878b':glass)
     if((Math.abs(k)===2||(!k&&side===-1))&&j){
      part(stone,u,y-1.51,side*8.61,3.63,.19,1.65)
      part('#7c8989',u,y-.98,side*9.36,3.51,.76,.12)
      part(ink,u,y-.57,side*9.36,3.61,.082,.14)
      for(let v of [-1,1])part(stone,u+1.72*v,y-.02,side*8.62,.15,2.97,1.58)
     }
    }
    for(let s of [-1,1]){
     part(glass,side*(w/2+.07),y,s*4.02,.18,1.79,1.37)
     part(stone,side*(w/2+.15),y-.94,s*4.02,.32,.13,1.54)
    }
    if(j===2||j===floors-2)part(sand,0,y-1.58,0,w+.66,.29,d+.81)
   }
   part(ink,0,1.43,side*8.01,3.33,2.86,.19)
   part(stone,0,3,side*8.7,4.32,.22,2.8)
   part(ink,0,H+.46,side*7.78,w+.24,.75,.26)
   part(ink,side*(w/2),H+.46,0,.26,.75,d)
  }
  part('#988e82',0,H,0,w+.88,.36,d+.8)
  // Stepped roof service cores and recessed side bays seen in the sand table (#07).
  for(let s of [-1,1]){
   part(sand,s*w*.25,H+.83,0,5.5,1.65,5.6)
   part(stone,s*w*.25,H+1.67,0,5.89,.24,6.11)
   part(stone,s*3.71,H+1.49,0,2.99,3,6.39)
   part(ink,s*3.71,H+3,0,3.21,.25,6.65)
   part(sand,s*2.09,H*.52,0,.52,H*.98,16.41)
  }
  part(stone,0,H+2,0,5.1,4,6.98);part(ink,0,H+4.04,0,5.49,.3,7.25)
 }
 const houses=bake(homes,block)
 homes.name='锦城嘉苑'
 const name='garden_reference'
 meshes.set(name,houses)
 const ent={name:'锦城嘉苑',kind:'garden',source:'display/jiayuan',x:-286,z:-51,y:46,priority:7,dist:0,mesh_name:name,range:153,a:.5}
 houses.userData.entity=ent;targets.push(houses);labels.push(ent)
 ent.note='住宅组团共三栋，可在图层中单独显示或隐藏。'
 const o={...meta.meshes.pavilion_tianzhi,x:center[0],z:center[1],y:7.7,priority:2,dist:0,range:68,a:2.41,source:'display/tianzhi'}
 labels.push(o)
 meshes.get('pavilion_tianzhi').traverse(m=>{if(m.isMesh){m.userData.entity=o;targets.push(m)}})
 // Keep original instance transforms for exact restoration when the reference layer is hidden.
 const mtx=new T.Matrix4(),pt=V(0,0,0)
 layers.green.traverse(m=>{
  if(!m.isInstancedMesh)return
  for(let i=0;i<m.count;i++){
   m.getMatrixAt(i,mtx);pt.setFromMatrixPosition(mtx)
   if(sites.some(([x,z,w])=>Math.abs(pt.x-x)<w/2+1.9&&Math.abs(pt.z-z)<10.4))jitter.push([m,i,mtx.clone()])
  }
 })
 function sync(){
  for(const [m,i,orig] of jitter){
   m.setMatrixAt(i,homes.visible?mtx.makeScale(0,0,0):orig);m.instanceMatrix.needsUpdate=true
  }
 }
 sync()
 return {pier,board,branches,walls,sites,sync}
}
