"""严出门 • 沿路口布置。照片册第17、19页及挂匾仪式，尺寸按影像估计。"""
from meshkit import *
from PIL import Image
from campus_halls import Face

RED,VERM,BASE,STONE,WOOD,DARK,SLATE,RIM=('#a74535','#bd543e','#4b5358','#d6d0c1','#61342a','#28313e','#465260','#667485')

def yanchu_textures():
    def img(k):return Image.open(Path(__file__).with_name('gate_art')/(k+'.png')).convert('RGB')
    a=img('exit_name')
    return dict(exit_name=(a,a.point(lambda c: max(0,c-100))),exit_school=(img('exit_school'),None))

def eaves(f,x0,half,depth,h,rise,ridge,curl):
    # Four tiled slopes with a common ridge and raised corners. Avoid duplicated
    # ridge vertices by closing each gable with a triangle fan.
    def p(u,v,t,off=0):
        z=h+rise*t**1.74+curl*abs(u*v)**3*(1-t)**2.1
        return (x0+u*(half+(ridge-half)*t),z+off,depth*v*(1-t))
    def xyz(a):return f.vtx(*a)
    for s in (-1,1):
        for along in (True,False):
            def at(u,t,off=0):return p(u,s,t,off) if along else p(s,u,t,off)
            div=round((half if along else depth)*6)
            for j in range(div):
                a,b=2*j/div-1,2*(j+1)/div-1
                for i in range(6):
                    l,r=i/6,(i+1)/6
                    row=[at(a,l),at(b,l),at(b,r),at(a,r)]
                    if not along and i==5:f.o.tri(SLATE,*map(xyz,row[:3]))
                    else:f.o.quad(SLATE,*map(xyz,row))
                    if j or along:f.line(at(a,l,.015),at(a,r,.015),.04,RIM,4)
                f.o.quad(WOOD,*map(xyz,[at(a,0,-.21),at(b,0,-.21),at(b,0),at(a,0)]))
                f.line(at(a,0),at(b,0),.09,DARK)
                f.line(at(a,0,-.17),at(b,0,-.17),.037,'trim')
                f.o.quad(WOOD,*map(xyz,[at(a,0,-.21),at(b,0,-.21),at(b,.36,-.72),at(a,.36,-.72)]))
        for side in (-1,1):
            for i in range(6):f.line(p(s,side,i/6,.08),p(s,side,(i+1)/6,.08),.118,DARK)
    f.line((x0-ridge-.15,h+rise+.074,0),(x0+ridge+.15,h+rise+.074,0),.168,DARK,8)
    f.box(x0-half*.62,x0+half*.62,h-.72,h-.19,depth*.7,WOOD,-depth*.7)

def bracket(f,x,z,d):
    for j in range(3):
        y=z+j*.225;r=.185+.125*j
        f.box(x-r,x+r,y,y+.143,d+j*.22,WOOD,.84)
        f.box(x-r*.5,x+r*.5,y+.143,y+.233,d+j*.22+.05,VERM,.94)
    for s in (-1,1):
        f.line((x,z+.08,d+.06),(x+s*.55,z+.69,d+.57),.073,RED,5)

def fret(f,x,z,s,d):
    points=[(0,0),(0,.99),(.33,.99),(.33,.6),(.66,.6),(.66,.35),(1.02,.35),(1.02,.15),(1.54,.15),(1.54,0)]
    for a,b in zip(points,points[1:]):
        f.line(*[(x+s*u,z-v,d) for u,v in (a,b)],.062,STONE)
    f.line((x,z-1.15,d),(x+s*1.25,z,d),.085,STONE)

def make_yanchu(byid):
    site=sh.orient_polygons(byid['way/612460513'])
    p=site.exterior.intersection(byid['way/612460516'])
    assert p.geom_type=='Point' and not p.is_empty
    a,b=min(segments(Polygon(site.exterior)),key=lambda ab:LineString(ab).distance(p))
    ux,uy=np.subtract(b,a)/length(a,b)
    o=Object('gate_yanchu','exit','entry/612460516',catalog_id='G2',name='严出门',center=[p.x,-p.y],radius=16,
        eave_m=11.12,levels=1,function='校园出口',evidence='照片册第 17、19 页 · 挂匾报道 · REF-02',
        confidence='外观高，位置中',flags=['[路口锚定]','[推断补全]'],height_source='[推断补全]',
        finish='三开间红墙门楼、高低灰瓦飞檐。校内一侧蓝底金字「严出门」，外侧校名按照片推断。',
        anchor_sources=['way/612460516','way/612460513'],front_azimuth_deg=round(degrees(atan2(-uy,ux))%360,3))
    ends=[(p.x+s*ux,p.y+s*uy) for s in (1,-1)]
    f=Face(o,*ends);rear=Face(o,*reversed(ends))
    # Three real passages. The vehicle lane and both side openings stay unblocked.
    for s in (-1,1):
        for x,r,d,h in [(s*5.41,1.05,1.95,10.41),(s*10.7,.75,1.55,6.86)]:
            for low,high,t,w,m in [(-.32,1.38,r+.11,d+.12,BASE),(1.38,1.52,r+.16,d+.16,'#878886'),(1.52,h,r,d,RED)]:
                f.box(x-t,x+t,low,high,w,m,-w)
        lo,hi=sorted((s*6.41,s*11.47))
        f.box(lo,hi,4.88,6.75,1.54,RED,-1.54)
        for h in (4.87,6.46):f.box(lo-.06,hi+.06,h,h+.19,1.69,STONE,-1.69)
        eaves(f,s*8.62,4.06,2.7,7.57,1.31,1.45,.92)
        lo,hi=sorted((s*6.13,s*12.14))
        f.box(lo,hi,-.24,.102,3.25,'paving',-3.25)
        for view in (f,rear):
            for x in np.linspace(6.92,11,4):bracket(view,x*s,6.63,1.8)
            view.quad(lo+.79,hi-.97,5.24,6.17,1.57,STONE)
            view.quad(lo+.86,hi-1.04,5.31,6.10,1.59,VERM)
            fret(view,s*9.95,4.87,-s,1.42)
            fret(view,s*6.46,4.87,s,1.42)
            fret(view,s*4.36,7.67,-s,1.85)
    f.box(-6.46,6.46,7.67,10.35,1.94,RED,-1.94)
    for z in (7.67,10.28):f.box(-6.55,6.55,z,z+.16,2.06,STONE,-2.06)
    for view in (f,rear):
        view.quad(-5.63,5.63,7.99,10.10,1.97,STONE)
        view.quad(-5.56,5.56,8.06,10.03,1.98,VERM)
        view.box(-6.45,6.45,10.43,11.29,1.81,'#c0a170',.97)
        view.line((-6.4,10.57,1.86),(6.4,10.57,1.86),.065,'trim')
        for x in np.linspace(-5.95,5.95,7):bracket(view,x,10.46,2.28)
    f.box(-2.81,2.81,8.07,10.02,2.14,WOOD,1.93)
    f.quad(-2.77,2.77,8.10,9.99,2.16,'exit_name')
    rear.quad(-4.3,4.3,8.08,10.0,2.05,'exit_school')
    eaves(f,0,8.23,3.52,11.55,2.08,2.11,1.39)
    o.data['roof_apex_m']=o.data['height_m']=round(max(v[1] for row in o.batches.values() for v in row),5)
    return o,Polygon([f.p(x,d) for x,d in [(-13,-4),(13,-4),(13,4),(-13,4)]])
