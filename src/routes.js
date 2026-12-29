// Camera targets come from the loaded metadata and transformed avenue vertices.
function orbit(x,z,r,h,a,y=10){return [x+r*sin(a),h,z+r*cos(a),x,y,z]}
function home(){
 const b=meta.projection.bbox_m
 const k=Math.max(1,1.12/camera.aspect)
 return orbit((b[0]+b[2])/2,-(b[1]+b[3])/2+145,980*k,1090*k,0,0)
}
function lerpPose(a,b,t){return a.map((v,i)=>v+(b[i]-v)*t)}
function pose(p){camera.position.set(...p.slice(0,3));controls.target.set(...p.slice(3));camera.lookAt(controls.target)}
let tracks=[],reel=[]
function initRoutes(){
 const lib=fromID(770814066),A=fromID(10691911),B=fromID(770814728),C=fromID(770814729),pitch=fromID(770814099)
 const farm=fromID(770814070)
 const bridge=fromID(849768170)

 const G=fromID(965288627),S=fromID(849768658),Z=fromID(1607),H=fromID(770814067)
 const gate=[G.x,G.z]
 const aim=(p,r,h,a,v=10)=>orbit(p.x,p.z,r,h,a,v)
 const from=(p,h,t)=>[gate[0]+(p.x-gate[0])*t,h,gate[1]+(p.z-gate[1])*t,p.x,14,p.z]
 tracks=[
 {title:'全景鸟瞰',duration:32,at:t=>orbit(0,0,740-140*sin(PI*t),574+90*cos(TAU*t),1.77+t*3.68,0)},
 {title:'主轴推进',duration:21,at:t=>from(lib,14+34*t,.02+.68*t)},
 {title:'地标环绕',duration:26,at:t=>aim(lib,169-49*t,92-35*t,1+t*4.1,16)},
 {title:'低空穿行',duration:25,at:t=>{let a=proj(rawGIS.features.find(f=>f.id==='way/757270186').geometry.coordinates[0]);let b=proj(rawGIS.features.find(f=>f.id==='way/757270186').geometry.coordinates.at(-1));let [x,z]=lerpPose(b,a,t*.88);return [x,27+5*cos(TAU*t),z,x+7,11,z+91]}}
 ]
 reel=[
 [7,0,'成都锦城学院','JINCHENG    /    CAMPUS   ATLAS',t=>orbit(48,82-123*t,988-257*t,1082-435*t,.02+.57*t,1)],
 [6,0,'广进门','广严大道  /  清晨',t=>aim(G,53-31*t,9-4*t,2.5-.19*t,5.4)],
 [8,1,'图书馆','四柱门廊  /  青灰穹顶',t=>aim(lib,152-40*t,59-30*t,1.84+t*.91,17)],
 [7,1,'四维大楼','桃李湖畔  /  红墙与灰瓦',t=>aim(S,170-63*t,54-37*t,-1.17+.62*t,12)],
 [6,1,'和平大楼','钟楼  /  行政办公区',t=>aim(H,155-49*t,61-42*t,-.55-.46*t,16)],
 [8,1,'至善大楼','教学楼  /  中庭与柱廊',t=>{
   // Stay above the neighbouring roof until the cut to the plaza approach.
   if(t<.625)return orbit(...Z.entrance,152-101*t,82-78*t,-1.04+.45*t,26-11*t)
   const f=(t-.625)/.375
   return orbit(...Z.entrance,55-10*f,6-3.4*f,-.854+.066*f,10.5)
 }],
 [7,1,'忠孝大楼','环廊与双院  /  A 教',t=>aim(A,104-39*t,56-42*t,3.55-.64*t,13)],
 [6,1,'仁爱 · 信义','教学楼群  /  B 教与 C 教',t=>aim(B,139-33*t,94-33*t,-.44+.81*t,7)],
 [6,1,'东区运动场','田径场  /  学生公寓',t=>aim(pitch,210-44*t,160-54*t,-1.2-.87*t,1)],
 [5,2,'锦城农场','劳动实践  /  生活区',t=>aim(farm,189-37*t,150-51*t,1.98-.74*t,1)],
 [6,2,'桃李湖畔','芬芳桥  /  暮色',t=>aim(bridge,44-9*t,13-8*t,2.94-.28*t,4.8)],
 [8,3,'锦城之夜','成都锦城学院   /   JINCHENG',t=>orbit(-87,-234,201+365*t,90+296*t,1.65+.91*t,10)]
 ]
}
function frameAt(sec){
 let start=0,i=0
 while(i<reel.length-1&&sec>=start+reel[i][0])start+=reel[i++][0]
 let [len,n,title,sub,fn]=reel[i],t=(sec-start)/len
 if(n!==currentTime)skyTime(n)
 pose(fn(t));draw();return {i,len,n,title,sub,t,elapsed:t*len}
}
