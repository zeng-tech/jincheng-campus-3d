"""广进门。只以广严大道和校界的交点为锚，构件尺寸按 IMG-15 推断。"""
from meshkit import *
from PIL import Image
from campus_halls import Face

ART=Path(__file__).with_name('gate_art')
PALE,STONE,SHADE,PLINTH='#cfcac1','#b9b5ad','#90908e','#6d6968'
IRON,GOLD,GLASS='#595955','#e5ac44','#374a56'

def gate_textures():
    def load(name):return Image.open(ART/(name+'.png')).convert('RGB')
    out={'gate_'+s:(load(s),load(s+'_light')) for s in ['academy','motto']}
    out['gate_plaque']=(load('gate'),load('gate').point(lambda c: c if c>130 else 0))
    out['gate_lantern']=(Image.new('RGB',(4,4),'#b71820'),Image.new('RGB',(4,4),'#ff3510'))
    return out

def flank(f,x):
    # Real void under the arch. Fill between intrados and entablature only.
    r,z,d=2.12,3.14,1.08
    for k in [-1,1]:
        a,b=sorted([x+k*r,x+k*3.22])
        f.box(a,b,-.26,6.96,d,STONE,-d)
        f.box(a-.05,b+.05,-.26,1.06,d+.06,PLINTH,-d-.06)
        f.box(a-.06,b+.06,2.97,z+.05,d+.12,PALE,-d-.12)
    p=f.vtx
    def at(rad,t,v):return p(x+rad*cos(t),z+rad*sin(t),v)
    for j in range(22):
        a,b=j*pi/22,(j+1)*pi/22
        f.o.quad(SHADE,at(r,a,-d),at(r,b,-d),at(r,b,d),at(r,a,d))
        for s in (-1,1):
            f.o.quad(STONE,at(r,a,s*d),at(r,b,s*d),p(x+r*cos(b),6.96,s*d),p(x+r*cos(a),6.96,s*d))
            for low,high,v,m in [(r,r+.16,1.18,PALE),(r+.16,r+.25,1.19,SHADE),
                                 (r+.25,r+.54,1.16,PALE)]:
                f.o.quad(m,at(low,a,s*v),at(high,a,s*v),at(high,b,s*v),at(low,b,s*v))
            if j%2==0:
                f.o.pipe(at(r+.26,a,s*1.17),at(r+.54,a,s*1.17),.018,SHADE,4)
    f.box(x-3.22,x+3.22,5.91,6.15,1.17,PALE,-1.17)
    f.box(x-3.29,x+3.29,6.83,7.04,1.27,SHADE,-1.27)
    f.box(x-3.33,x+3.33,7.04,7.16,1.35,PALE,-1.35)
    f.box(x-.22,x+.22,5.15,5.93,1.26,PALE,-1.26)
    for dx in (-2,-1,0,1,2):
        f.box(x+dx-.041,x+dx+.041,6.15,6.83,1.14,SHADE,-1.14)

def pillar(f,x):
    for i in range(14):
        r=1.63 if i<=1 else 1.5
        m=PLINTH if i<2 else STONE if i%3==0 else PALE
        f.box(x-r,x+r,-.26+i*.78,.505+i*.78,r,m,-r)
    f.box(x-1.46,x+1.46,-.26,10.62,1.46,SHADE,-1.46)
    for z,r,m in [(1.14,1.75,SHADE),(1.31,1.69,STONE),(7.55,1.64,SHADE),
                  (7.79,1.71,PALE),(8.11,1.59,STONE),(9.78,1.62,SHADE),
                  (10.37,1.7,STONE),(10.59,1.84,SHADE),(10.76,1.9,PALE)]:
        f.box(x-r,x+r,z,z+.17,r,m,-r)
    for s in [-1,1]:
        d=s*1.53
        f.quad(x-.61,x+.61,1.52,6.48,d,GLASS)
        for i in range(12):
            a,b=i*pi/12,(i+1)*pi/12
            p,q=[(x+.61*cos(t),6.48+.61*sin(t),d) for t in (a,b)]
            f.o.tri(GLASS,f.vtx(x,6.48,d),f.vtx(*p),f.vtx(*q))
            f.line(p,q,.046,IRON)
        f.line((x,1.51,d),(x,7.03,d),.037,PALE)
        for u in [x-.65,x+.65]:f.line((u,1.52,d),(u,6.49,d),.056,IRON)
        for z in [1.63,2.84,4.04,5.25,6.47]:f.line((x-.61,z,d),(x+.61,z,d),.04,PALE)
        for dx in [-.58,.58]:f.line((x+dx,8.26,d),(x+dx,9.83,d),.018,SHADE,4)
    for a,b in [(1,0),(-1,0),(0,1),(0,-1)]:
        f.line((x+a*1.06,10.88,b*1.06),(x,11.82,0),.15,STONE,4)
    for z,r,h in [(11.45,.32,.31),(11.76,.24,.38),(12.14,.35,.14),(12.28,.19,.32)]:
        f.o.prism(Point(f.p(x,0)).buffer(r,quad_segs=2),z,z+h,PALE)
    f.pyramid(x,0,12.6,.17,.32,STONE)

def lantern(f,x):
    # Rotational profile and spaced ribs.
    rings=[(5.05,.11),(5.1,.24),(5.22,.43),(5.4,.5),(5.58,.43),(5.7,.24),(5.75,.11)]
    def v(t,q):
        h,r=q
        return (x+r*sin(t),h,r*cos(t))
    for j in range(16):
        a,b=j*tau/16,(j+1)*tau/16
        for p,q in zip(rings,rings[1:]):
            f.o.quad('gate_lantern',*(f.vtx(*u) for u in [v(a,p),v(b,p),v(b,q),v(a,q)]))
            if j%2==0:f.line(v(a,p),v(a,q),.009,GOLD,4)
    f.line((x,4.97,0),(x,5.82,0),.125,GOLD,8)
    f.line((x,5.79,0),(x,6.2,0),.026,IRON,4)
    for k in range(-2,3):
        f.line((x+.022*k,4.57,0),(x+.014*k,4.98,0),.018,'trim',4)

def flag(f,x,z,color):
    f.line((x,z,0),(x,z+2.78,0),.035,IRON)
    for j in range(5):
        def q(k,h):
            t=k/5
            return f.vtx(x+.63*t+.09*h,z+2.59-1.89*h-.19*t,.155*sin(6*t+h))
        f.o.quad(color,q(j,1),q(j+1,1),q(j+1,0),q(j,0))

def make_gate(byid):
    road=byid['way/965288627']
    site=sh.orient_polygons(byid['way/612460513'])
    origin=site.exterior.intersection(road)
    if origin.geom_type!='Point' or origin.is_empty:
        raise ValueError('广严大道与校界应只有一个交点，请核查 GIS。')
    a,b=min(segments(Polygon(site.exterior)),key=lambda t:LineString(t).distance(origin))
    x,y=origin.x,origin.y
    ux,uy=(b[0]-a[0])/length(a,b),(b[1]-a[1])/length(a,b)
    o=Object('gate_guangjin','gate','entry/965288627',center=[x,-y],name='广进门',radius=19,
             height_m=12.92,roof_apex_m=12.92,eave_m=9.66,levels=1,function='校园主入口',
             evidence='IMG-15、VID-06',confidence='中',flags=['[推断补全]','[道路锚定]'],
             finish='灰石门楼、弧形侧门、红字与蓝底金字匾',height_source='[推断补全]',
             anchor_sources=['way/965288627','way/612460513'],front_azimuth_deg=round(degrees(atan2(uy,-ux))%360,3))
    ends=[(x+s*ux,y+s*uy) for s in (-1,1)]
    f=Face(o,*ends)
    rear=Face(o,*reversed(ends))
    # Deck limited to side entries. Uninterrupted road passes through the central span.
    for s in (-1,1):
        l,r=sorted([7.15*s,17.34*s])
        f.box(l,r,-.27,.089,4.25,'paving',-4.25)
        flank(f,s*13.46)
        pillar(f,s*8.76)
        x0=s*7.37
        f.line((x0,1.38,1.15),(x0,6.19,1.15),.224,PALE,10)
    f.box(-7.32,7.32,6.15,9.61,1.06,STONE,-1.06)
    for z,t,r,m in [(6.11,6.28,1.21,PALE),(7.18,7.38,1.23,SHADE),(7.38,7.53,1.33,PALE),
                    (9.09,9.17,1.17,PALE),(9.61,9.84,1.3,SHADE),(9.84,9.94,1.39,PALE)]:
        f.box(-7.32,7.32,z,t,r,m,-r)
    for face,sign in [(f,'academy'),(rear,'motto')]:
        face.quad(-7.3,7.3,7.53,9.09,1.09,'gate_'+sign)
        for j in range(-8,9):
            u=j*.82
            face.line((u,9.16,1.078),(u,9.61,1.078),.014,SHADE,4)
            face.line((u,6.28,1.078),(u,7.18,1.078),.014,SHADE,4)
        face.line((-7.13,9.62,1.34),(7.13,9.62,1.34),.032,'trim',4)
    f.box(-1.92,1.92,6.29,7.52,1.43,IRON)
    f.quad(-1.88,1.88,6.33,7.47,1.45,'gate_plaque')
    for u in [-5.24,-1.75,1.75,5.24]:lantern(f,u)
    for j,x0 in enumerate([-14.35,-11.79,-6.59,-4.46,-2.24,0,2.24,4.46,6.59,11.79,14.35]):
        flag(f,x0,7.16 if abs(x0)>10 else 9.94,('#e4c828','#ba2332','#3b95c5','#ba2332')[j%4])
    exclusion=Polygon([f.p(u,v) for u,v in [(-17.4,4.3),(17.4,4.3),(17.4,-4.3),(-17.4,-4.3)]])
    o.data['roof_apex_m']=o.data['height_m']=round(max(v[1] for row in o.batches.values() for v in row),5)
    return o,exclusion
