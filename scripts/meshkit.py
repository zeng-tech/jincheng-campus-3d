"""Small glTF 2.0 writer. Source polygons live in EN metres, glTF vectors in E,U,-N."""
from pathlib import Path
from math import *
from collections import defaultdict
import json,struct,io,random,re
import numpy as np
import mapbox_earcut as earcut
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,shape
import trimesh
root=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((root/p).read_text(encoding='utf8'))
def parts(g,typ='Polygon'):
    if g.is_empty:return
    if g.geom_type==typ:yield g
    elif hasattr(g,'geoms'):
        for item in g.geoms:yield from parts(item,typ)
def rings(p):return [p.exterior,*p.interiors]
def loc(p,h):return (p[0],h,-p[1])
def linear(color):return [((int(color[i:i+2],16)/255+.055)/1.055)**2.4 for i in (1,3,5)]
def length(a,b):return hypot(a[0]-b[0],a[1]-b[1])
def segments(g):
    for p in parts(g):
        for r in rings(sh.orient_polygons(p)):
            for a,b in zip(r.coords,list(r.coords)[1:]):
                if length(a,b)>1e-6:yield a,b
def horiz(p):
    rs=[list(r.coords)[:-1] for r in rings(p)]
    v=np.array(sum(rs,[]),dtype='f8')
    tri=earcut.triangulate_float64(v,np.cumsum(list(map(len,rs)),dtype='uint32'))
    return v[tri].reshape((-1,3,2))
class Object:
    def __init__(self,meshname,kind,source='',**data):
        self.name=meshname;self.kind=kind
        self.data=dict(kind=kind,source=source,mesh_name=meshname,**data)
        self.batches=defaultdict(list)
    def tri(self,m,a,b,c,uv=None):
        if uv is None:uv=[(p[0]/4,p[2]/4) for p in (a,b,c)]
        self.batches[m].extend([(*p,*t) for p,t in zip((a,b,c),uv)])
    def quad(self,m,a,b,c,d,w=1,h=1,seed=0):
        self.tri(m,a,b,c,[(seed,h),(seed+w,h),(seed+w,0)])
        self.tri(m,a,c,d,[(seed,h),(seed+w,0),(seed,0)])
    def cap(self,g,h,m,scale=6,down=False):
        for p in parts(g):
            for a,b,c in horiz(p):
                if down:b,c=c,b
                self.tri(m,loc(a,h),loc(b,h),loc(c,h),[(u/scale,-v/scale) for u,v in (a,b,c)])
    def sides(self,g,h0,h1,m,levels=0):
        for i,(a,b) in enumerate(segments(g)):
            u=max(1,round(length(a,b)/3.8))/4 if levels else length(a,b)/6
            self.quad(m,loc(a,h0),loc(b,h0),loc(b,h1),loc(a,h1),u,levels/4 if levels else (h1-h0)/6,(i%4)/4)
    def prism(self,g,h0,h1,m):
        self.sides(g,h0,h1,m);self.cap(g,h1,m)
    def pipe(self,a,b,r,m,n=6):
        v=np.subtract(b,a);v=v/np.linalg.norm(v)
        i=np.cross(v,[1,0,0] if abs(v[0])<.8 else [0,0,1]);i/=np.linalg.norm(i)
        j=np.cross(v,i)
        pts=[r*(cos(t*tau/n)*i+sin(t*tau/n)*j) for t in range(n)]
        for p,q in zip(pts,pts[1:]+pts[:1]):self.quad(m,a+p,a+q,b+q,b+p)
class Writer:
    def __init__(self,tex):
        self.tex=tex;self.buffer=bytearray();self.mi={};self.records={}
        self.doc=dict(asset=dict(version='2.0',generator='Jincheng / GIS build · shapely, mapbox_earcut, trimesh',copyright='© OpenStreetMap contributors / ODbL 1.0'),
            scenes=[dict(nodes=[])],scene=0,nodes=[],meshes=[],buffers=[],bufferViews=[],accessors=[],materials=[],images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
    def push(self,key,d):
        a=self.doc[key];a.append(d);return len(a)-1
    def view(self,b):
        while len(self.buffer)%4:self.buffer.append(0)
        i=self.push('bufferViews',dict(buffer=0,byteOffset=len(self.buffer),byteLength=len(b)))
        self.buffer.extend(b);return i
    def acc(self,a):
        a=np.array(a,dtype='<f4',order='C')
        assert np.isfinite(a).all()
        index=self.view(a.tobytes())
        self.doc['bufferViews'][index]['target']=34962
        return self.push('accessors',dict(bufferView=index,componentType=5126,count=len(a),type='VEC'+str(a.shape[1]),min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist()))
    def image(self,image):
        b=io.BytesIO();image.save(b,format='PNG')
        i=self.push('images',dict(bufferView=self.view(b.getvalue()),mimeType='image/png'))
        return self.push('textures',dict(source=i,sampler=0))
    def material(self,k):
        if k in self.mi:return self.mi[k]
        metal=k=='metal' or 'steel' in k
        glass='glass' in k.lower() or k in ('#395365','navy','gym')
        pbr=dict(metallicFactor=.42 if metal else .10 if glass else 0,roughnessFactor=.19 if glass or k=='water' else .37 if metal else .84)
        m=dict(name=k,doubleSided=True,pbrMetallicRoughness=pbr)
        if k in self.tex:
            day,night=self.tex[k];pbr['baseColorTexture']=dict(index=self.image(day))
            if night is not None:
                m['emissiveTexture']=dict(index=self.image(night));m['emissiveFactor']=[0,0,0]
        else:
            color={'trim':'#fcdfac','lamp':'#fff5c9','navy':'#345676'}.get(k,k)
            pbr['baseColorFactor']=linear(color)+[1]
        self.mi[k]=self.push('materials',m);return self.mi[k]
    def add(self,obj,instances=None):
        prims=[];tn=0;ext={}
        for mat,rows in obj.batches.items():
            if not len(rows):continue
            v=np.asarray(rows,dtype='f4').reshape((-1,3,5))
            a,b,c=v[:,:,0:3].transpose(1,0,2)
            normals=np.cross(b-a,c-a);ln=np.linalg.norm(normals,axis=1);keep=ln>1e-8
            if not keep.any():continue
            vv=v[keep].reshape((-1,5))
            nn=np.repeat(normals[keep]/ln[keep,None],3,axis=0)
            attrs=dict(POSITION=self.acc(vv[:,:3]),NORMAL=self.acc(nn))
            if mat in self.tex:attrs['TEXCOORD_0']=self.acc(vv[:,3:])
            prims.append(dict(attributes=attrs,material=self.material(mat)))
            tn+=len(vv)//3
        if not prims:return
        if instances is not None:
            self.doc['extensionsUsed']=self.doc['extensionsRequired']=['EXT_mesh_gpu_instancing']
            ext['extensions']=dict(EXT_mesh_gpu_instancing=dict(attributes=dict(TRANSLATION=self.acc([v[0] for v in instances]),SCALE=self.acc([v[1] for v in instances]))))
            obj.data['instances']=len(instances)
        mesh=self.push('meshes',dict(name=obj.name,primitives=prims,extras=obj.data))
        node=self.push('nodes',dict(name=obj.name,mesh=mesh,extras=obj.data,**ext))
        self.doc['scenes'][0]['nodes'].append(node)
        assert obj.name not in self.records
        self.records[obj.name]=dict(**obj.data,triangles=tn,materials=list(obj.batches.keys()),mesh_index=mesh)
    def save(self,path):
        while len(self.buffer)%4:self.buffer.append(0)
        self.doc['buffers']=[dict(byteLength=len(self.buffer))]
        s=json.dumps(self.doc,ensure_ascii=False,separators=(',',':')).encode()
        s+=b' '*((-len(s))%4)
        pack=struct.pack
        path.write_bytes(pack('<4sII',b'glTF',2,28+len(s)+len(self.buffer))+pack('<I4s',len(s),b'JSON')+s+pack('<I4s',len(self.buffer),b'BIN\0')+self.buffer)
