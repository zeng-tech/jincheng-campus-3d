"""Landscape details derived from the campus photos. No surveyed geometry is changed."""
from meshkit import *
from PIL import Image, ImageDraw, ImageFont

def build_site_textures():
    rng=np.random.default_rng(2026)
    result={}
    # Staggered masonry. In bridge space the course height is 0.38 m.
    y,x=np.mgrid[:256,:512]
    f=1.3*rng.standard_normal(y.shape)+np.where((y%32<2)|((x+40*(y//32))%128<2),-36,0)
    result['arch_stone']=(Image.fromarray(np.clip(f[:,:,None]+[189,186,179],0,255).astype('uint8')),None)
    for key,rgb in [('taoli_pool',(111,149,140)),('apple_pool',(110,125,88))]:
        ripple=1.8*rng.standard_normal(y.shape)
        for i,j in ((4,29),(2,-51),(14,-80),(3,34)):
            ripple+=np.sin(tau*(i*x/512+j*y/256)+2*np.sin(tau*x/512))*3.7
        ripple+=np.maximum(ripple-7,0)*2
        result[key]=(Image.fromarray(np.clip(ripple[:,:,None]+rgb,0,255).astype('uint8')),None)
    for i,rgb in enumerate([(102,122,59),(90,119,58),(127,136,78),(109,101,65)]):
        v=11*np.sin(tau*12*x/512)+rng.standard_normal(y.shape)*7
        result['crop%d'%i]=(Image.fromarray(np.clip(rgb+v[:,:,None],0,255).astype('uint8')),None)
    # Single tile sheet for the farm entrance. Labels face the avenue.
    sheet=Image.new('RGB',(512,512),'#661826')
    d=ImageDraw.Draw(sheet)
    font=None
    for path in ('simkai.ttf','msyhbd.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'):
        try:
            font=ImageFont.truetype(path,97)
            break
        except OSError:pass
    if font:
        for i,letter in enumerate('劳动教育实践基地劳动光荣创造伟大'):
            u,v=i%4*128+64,i//4*128+64
            b=d.textbbox((0,0),letter,font=font)
            d.text((u-(b[0]+b[2])/2,v-(b[1]+b[3])/2),letter,font=font,fill='#f5d185')
    result['farm_sign']=(sheet,None)
    return result

def along(a,b):
    L=length(a,b)
    dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
    return lambda u,v:(a[0]+dx*u-dy*v,a[1]+dy*u+dx*v)

def patch(frame,u,v,w,h):
    return Polygon([frame(u+i*w/2,v+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])

def stone_bridge(o,line,lake,w):
    at=along(line.coords[0],line.coords[-1])
    L=line.length
    s=line.project(line.intersection(lake).centroid)
    o.data.update(name='芬芳桥',arches=3,center=[at(s,0)[0],-at(s,0)[1]],
                  references=['IMG-04','IMG-13','IMG-22','VID-03'],axis_length_m=L,
                  note='按步桥中心线与桃李湖交叠区居中开孔，桥高、拱跨与栏杆由实拍估计')
    def pt(u,v,h):return loc(at(u,v),h)
    def grade(u):return .21+4.24*min(1,u/(s-1.4),(L-u)/(L-s-1.4))
    stone='#e6e5dd'
    spans=[(s-9.1,1.97,1.44),(s,5.53,3.51),(s+9.1,1.97,1.44)]
    cuts=[0,s-1.4,s+1.4,L]
    for c,r,h in spans:
        cuts.extend(c+r*cos(pi*i/24) for i in range(25))
    cuts=sorted(cuts)
    def soffit(u):
        for c,r,h in spans:
            if abs(u-c)<r:return .035+h*sqrt(1-((u-c)/r)**2)
        return .035
    for a,b in zip(cuts,cuts[1:]):
        p,q=grade(a),grade(b)
        l,r=soffit(a),soffit(b)
        v=w/2
        o.quad('paving',pt(a,-v,p),pt(b,-v,q),pt(b,v,q),pt(a,v,p),(b-a)/3,w/3)
        o.quad('#81796e',pt(a,v,l),pt(b,v,r),pt(b,-v,r),pt(a,-v,l))
        for side in [-v,v]:
            da,db=(a,b) if side<0 else (b,a)
            corners=[(da,soffit(da)),(db,soffit(db)),(db,grade(db)),(da,grade(da))]
            for ids in [(0,1,2),(0,2,3)]:
                o.tri('arch_stone',*(pt(*[corners[i][0],side,corners[i][1]]) for i in ids),
                      uv=[(corners[i][0]/6,-corners[i][1]/3) for i in ids])
    for k in (-1,1):
        v=k*(w/2-.12)
        for c,r,h in spans:
            for i in range(20):
                points=[]
                for t,p in [(i,0),(i+1,0),(i+1,.22),(i,.22)]:
                    angle=t*pi/20
                    points.append(pt(c+(r+p)*cos(angle),k*(w/2+.018),.035+(h+p)*sin(angle)))
                o.quad('#d7d1c7' if i%2 else '#cac6bd',*points)
        for a,b in zip([0,s-1.4,s+1.4],[s-1.4,s+1.4,L]):
            for offset,rad,material in [(-.14,.048,'trim'),(-.05,.11,stone),(.46,.054,stone),(.89,.095,stone)]:
                y=k*(w/2+.018) if offset<0 else v
                o.pipe(pt(a,y,grade(a)+offset),pt(b,y,grade(b)+offset),rad,material,6)
            for u in np.linspace(a,b,max(2,round((b-a)/1.64)),endpoint=False):
                o.prism(patch(at,u,v,.205,.205),grade(u)-.055,grade(u)+1.12,stone)
                o.prism(patch(at,u,v,.265,.265),grade(u)+1.04,grade(u)+1.13,stone)
        o.prism(patch(at,L,v,.23,.23),0,1.33,stone)
    # Low transverse risers on the two slopes, following the real bridge line.
    for u in np.arange(.32,L-.25,.355):
        if abs(u-s)<1.48:continue
        o.quad('#aaa9a5',pt(u,-w*.45,grade(u)+.009),pt(u+.047,-w*.45,grade(u+.047)+.009),
               pt(u+.047,w*.45,grade(u+.047)+.009),pt(u,w*.45,grade(u)+.009))

def pavilion(writer,lake):
    x,y=lake.centroid.coords[0]
    o=Object('pavilion_tianzhi','water','way/770814721',name='天知亭',center=[x,-y],
        flags=['[推断补全]'],references=['IMG-18','IMG-21','VID-06'],note='亭位取苹果湖形心，栈桥无可靠矢量，未增绘连接线')
    def pt(i,r,h):return loc((x+r*cos(i*pi/4),y+r*sin(i*pi/4)),h)
    def deck(r):return Point(x,y).buffer(r,quad_segs=2)
    o.prism(deck(4.75),.28,.72,'#885032')
    o.prism(deck(4.82),.72,.84,'#b47e4c')
    for i in range(8):
        o.pipe(pt(i,4,0),pt(i,4,.29),.23,'#57463b')
        o.pipe(pt(i,3.28,.8),pt(i,3.28,4.25),.154,'#923621',8)
        o.pipe(pt(i,3.28,3.96),pt(i+1,3.28,3.96),.203,'#743219')
        if i%2==0:
            for h in [1.14,1.68]:
                o.pipe(pt(i,4.32,h),pt(i+1,4.32,h),.076,'#a96329')
            for f in np.linspace(0,1,8):
                p=np.array(pt(i,4.32,.83))*(1-f)+np.array(pt(i+1,4.32,.83))*f
                o.pipe(p,p+[0,.93,0],.064,'#8c461f')
        for j in range(6):
            def tile(k,t):
                f=k/6
                z=4.17+2.84*(1-t)**2.05+(.57*(2*f-1)**2)*t**4
                return np.array(pt(i,5.06*t,z))*(1-f)+np.array(pt(i+1,5.06*t,z))*f
            for p,q in zip([.035,.22,.48,.74],[.22,.48,.74,1]):
                o.quad('#3d424b' if j%2 else '#353742',tile(j,p),tile(j,q),tile(j+1,q),tile(j+1,p))
                if j==0:o.pipe(tile(j,p),tile(j,q),.087,'#53585a')
            o.pipe(tile(j,1),tile(j+1,1),.08,'#22232f')
            o.pipe(tile(j,1)-[0,.095,0],tile(j+1,1)-[0,.095,0],.024,'trim',4)
    o.prism(deck(.24),6.75,7.16,'#373e46')
    o.pipe(pt(0,0,7.14),pt(0,0,7.59),.074,'#29282e')
    o.prism(deck(.32),3.15,3.69,'lamp')
    o.pipe(pt(0,0,3.69),pt(0,0,5.76),.05,'#63362b')
    writer.add(o)


def farm(writer,o,g,junction):
    # Rectangular plots are clipped to the source farm. No access road is inferred.
    a,b=max(segments(g),key=lambda ab:length(*ab))
    at=along(a,b)
    L=length(a,b)
    D=g.area/L
    from photo_dec import farm_pool
    reserve=farm_pool(writer,g)
    o.cap(g,.15,'#b4a68a')
    for i in range(6):
        for j in range(6):
            q=patch(at,L*(i+.5)/6,D*(j+.5)/6,L/6-(1.4 if i in (2,3) else .68),D/6-.76).intersection(g)
            o.prism(q.difference(reserve),.153,.25,'crop'+str((i*19+j*3+i*j)%4))
    center=g.boundary.interpolate(g.boundary.project(junction))
    x,y=center.coords[0]
    # Face the main road, along the long N-S fence at the east edge.
    a,b=min(segments(g),key=lambda ab:LineString(ab).distance(center))
    frame=along(center.coords[0],(x+b[0]-a[0],y+b[1]-a[1]))
    def pt(u,v,h):return loc(frame(u,v),h)
    red='#591720'
    gate=Object('farm_gate','green','way/770814070',name='劳动教育实践基地',center=[x,-y],
        references=['IMG-09','IMG-23'],flags=['[推断补全]'],note='农场边界上距广严大道与 W757270187 路口最近的点，入口尺寸按实拍估算')
    def sign(u,h,i,size,v=-.18):
        r=size/2
        corners=[pt(u-r,v,h-r),pt(u+r,v,h-r),pt(u+r,v,h+r),pt(u-r,v,h+r)]
        uv=[((i%4+a)/4,(i//4+b)/4) for a,b in [(0,1),(1,1),(1,0),(0,0)]]
        for ids in [(0,1,2),(0,2,3)]:
            gate.tri('farm_sign',*(corners[k] for k in ids),uv=[uv[k] for k in ids])
    for k in (-1,1):
        for u in (k*3.09,k*3.48):
            gate.prism(patch(frame,u,0,.105,.15),0,4.21,red)
        for h in [.18,.99,1.78,2.43]:
            gate.pipe(pt(k*.054,0,h),pt(k*3.09,0,h),.033,red)
        for u in np.linspace(.054,3.03,11):
            gate.pipe(pt(k*u,0,.18),pt(k*u,0,2.43),.025,red)
        gate.prism(patch(frame,3.94*k,0,.9,.26),1.53,4.15,'#451113')
        for i in range(4):sign(k*3.94,3.64-.55*i,(8 if k<0 else 12)+i,.55)
    def arch(u):return 5.14-1.04*(u/3.22)**2
    for a,b in zip(np.linspace(-3.48,3.48,21),np.linspace(-3.48,3.48,21)[1:]):
        gate.pipe(pt(a,0,arch(a)),pt(b,0,arch(b)),.067,red)
    for i in range(-4,5):
        u=i*.656
        h=arch(u)
        gate.pipe(pt(u,-.163,h),pt(u,.16,h),.32 if i else .41,red if i else '#2d4264',14)
        if i:sign(u,h,i+4 if i<0 else i+3,.46)
        else:
            for r,v,m in [(.32,-.17,'#d4a854'),(.215,-.18,'#7c1521')]:
                ring=[pt(r*cos(t),v,h+r*sin(t)) for t in np.linspace(0,tau,17)]
                for a,b in zip(ring,ring[1:]):gate.tri(m,pt(0,v,h),a,b)
    writer.add(gate)
    return center

def _blob(o,mat,center,radii,detail=0):
    shape=trimesh.creation.icosphere(subdivisions=detail)
    verts=shape.vertices
    if o.name.startswith('trees_'):
        x,y,z=verts.T
        verts=verts*(1+.14*np.sin(7*x+3*y+2*z+center[0]*3)*np.cos(5*z-3*y+center[1]))[:,None]
    for a,b,c in (verts*radii+center)[shape.faces]:o.tri(mat,a,b,c)

def plant(writer,families):
    palette=[('#446845','#5b794c','#719356'),('#587539','#758e43','#87a558'),
             ('#355d46','#426b4c','#54805d'),('#4e753e','#658c4b','#8aa257'),
             ('#526d3e','#677f43','#748b46'),('#326246','#437456','#5c8950')]
    for k,items in families.items():
        willow=k==6
        o=Object('trees_'+str(k),'green',name='湖岸垂柳' if willow else '乔木树群',flags=['[推断补全]'])
        o.pipe([0,0,0],[0,.61,0],.069,'#594835',5)
        if willow:
            _blob(o,'#718646',[0,.75,0],[.87,.23,.87],1)
            for i in range(10):
                t=i*tau/10
                x,z=cos(t),sin(t)
                _blob(o,['#7e994c','#8aa051','#788b42'][i%3],[x*.74,.54,z*.74],[.36,.38+.066*cos(i*3),.33])
                for dt in (-.17,0,.17):
                    a,b=cos(t+dt),sin(t+dt)
                    o.tri('#829646' if i%2 else '#8da753',[a*1.02-b*.092,.56,b*1.02+a*.092],
                        [a*1.02+b*.092,.56,b*1.02-a*.092],[a*1.045,.08+.077*cos(i*2+dt*5),b*1.045])
        else:
            c=palette[k]
            _blob(o,c[0],[0,.59,0],[.86,.285,.84],1)
            for i in range(5):
                t=i*tau/5+k*.62
                _blob(o,c[1+i%2],[cos(t)*.56,.645+.09*sin(3*t),.55*sin(t)],[.57,.238,.57])
            _blob(o,c[2],[.025,.816,-.03],[.638,.204,.642])
            for i in range(6):
                t=i*tau/6+k*.93
                _blob(o,c[i%3],[cos(t)*.87,.553+.15*sin(t*2),sin(t)*.83],[.392,.139,.37])
                o.pipe([0,.3,0],[.79*cos(t),.55+.13*sin(2*t),.79*sin(t)],.031,'#594835',4)
        writer.add(o,items)

def streetlights(writer,items):
    if not items:return
    o=Object('streetlights','road',name='校园路灯',flags=['[推断补全]'])
    m='#36403b'
    o.pipe([0,0,0],[0,.56,0],.195,m)
    o.pipe([0,.54,0],[0,5.36,0],.09,m)
    for k in [-1,1]:
        o.pipe([0,4.45,0],[.45*k,4.97,0],.041,m,4)
        _blob(o,'lamp',[k*.46,5.1,0],[.222,.25,.222])
    _blob(o,'lamp',[0,5.52,0],[.286,.296,.286],1)
    writer.add(o,items)
