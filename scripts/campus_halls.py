"""实拍复原。四栋建筑的基底只取投影后的 OSM 面，立面构件和屋脊尺寸均为推断。"""
from meshkit import *
from PIL import Image, ImageDraw
from functools import lru_cache

ART = Path(__file__).with_name('hall_art')
SI,HE,RE,XI=849768658,770814067,770814728,770814729
WHITE,STONE,RED,BRICK,BROWN,IRON='#f2ece1','#ddd8d1','#cb3d35','#6a4554','#38292c','#343941'
WALL={SI:RED,HE:STONE,RE:BRICK,XI:'#bbbcb6'}
NAMES={SI:'四维大楼',HE:'和平大楼',RE:'仁爱大楼',XI:'信义大楼'}

def build_hall_textures():
    out={'lab_sign':(Image.open(ART/'lab_sign.png').convert('RGB'),None),
         'heping_clock':(Image.open(ART/'clock.png').convert('RGB'),None),
         'siwei_sign':(Image.open(ART/'inscription.png').convert('RGB'),None)}
    for i,mat in enumerate(['hall_glass','xi_curtain',SI,HE,RE,XI]):
        rng=random.Random(3271+i)
        color=WALL.get(mat,IRON)
        tex=Image.new('RGB',(512,512),color)
        light=Image.new('RGB',tex.size)
        day,night=ImageDraw.Draw(tex),ImageDraw.Draw(light)
        a,b,c=(1,1,127) if i<2 else {SI:(24,17,99),HE:(34,15,93),RE:(24,19,95),XI:(6,14,97)}[mat]
        for row in range(4):
            for col in range(4):
                x,y=128*col,128*row
                def rect(l,t,r,d,fill,draw=day):
                    draw.rectangle((x+l,y+t,x+r,y+d),fill)
                if mat==SI:
                    for e in (4,10,16):
                        day.rectangle((x+e,y+e-4,x+128-e,y+103),outline='#953331',width=2)
                    rect(0,122,127,126,'#b23732')
                if mat==HE:
                    rect(8,0,16,127,'#f2ece3');rect(17,0,20,127,'#bcb3aa')
                    rect(24,0,104,127,'#cec7bf');rect(33,95,95,119,'#796e62')
                    for k in range(98,118,4):rect(34,k,94,k+1,'#afa698')
                if mat==RE:
                    rect(a,0,128-a,127,'#d6d9da')
                    rect(a,102,128-a,107,'#b4b8bb')
                if mat==XI:
                    rect(0,120,127,127,BROWN)
                frame='#d7d5cf' if mat in (RE,XI) else '#232b31'
                rect(a,b,128-a,c,frame)
                n=4 if mat==XI else 3 if mat==RE else 2
                lit=rng.random()<.095
                for j in range(n):
                    l=a+2+(128-2*a)*j//n
                    r=a-2+(128-2*a)*(j+1)//n
                    v=rng.randint(-10,12)
                    base=(26,102,154) if i==1 else (34,69,84) if i==0 else (63,81,92)
                    rect(l,b+3,r,c-3,tuple(k+v for k in base))
                    rect(l,b+4,r,b+int((c-b)*.33),tuple(k+v+18 for k in base))
                    if lit:
                        rect(l,b+4,r,c-4,(255,205+rng.randrange(30),149),night)
                    t=b+int((c-b)*.33)
                    for draw,colr in ((day,frame),(night,'black')):rect(l,t,r,t+2,colr,draw)
                if i>=2:rect(a-3,c,131-a,c+4,'#f1e5d4' if mat!=SI else '#dd5743')
        out['hall_'+str(mat) if i>=2 else mat]=(tex,light)
    shutter=Image.new('RGB',(64,128),'#393842')
    for j in range(0,128,8):ImageDraw.Draw(shutter).rectangle((0,j,63,j+2),'#777482')
    out['hall_louver']=(shutter,None)
    pane=Image.new('RGB',(128,128),'#78919d')
    ImageDraw.Draw(pane).polygon([(0,0),(0,128),(128,0)],fill='#91a7af')
    out['crystal']=(pane,Image.new('RGB',pane.size,'#a9835a'))
    # Glazed grey roof tiles are neutral in the newer daylight aerials.
    yy,xx=np.indices((256,256))
    tint=6*np.sin(tau*xx/12)-11*(yy%18<2)+2*np.sin(tau*yy/143)
    slate=np.clip(tint[:,:,None]+np.asarray([106,111,119]),0,255).astype('uint8')
    out['siwei_tiles']=(Image.fromarray(slate),None)
    return out

@lru_cache(None)
def letter(c):
    # Alpha-free glyph geometry from a small baked KaiTi mask. Font not needed at runtime.
    i='四维和平仁爱信义大楼忠孝至善'.index(c)
    mask=np.asarray(Image.open(ART/'fascia.png'))[:,i*96:(i+1)*96]>120
    strips=[]
    for y,row in enumerate(mask):
        runs=np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2)
        strips.extend(sh.box(l,95-y,r,96-y) for l,r in runs)
    return np.concatenate([horiz(g) for g in parts(sh.union_all(strips).simplify(.85))])/96

class Face:
    """Coordinates along edge from centre, height and outward projection, in metres."""
    def __init__(self,o,a,b):
        self.o=o
        self.L=length(a,b)
        self.x=(a[0]+b[0])/2; self.y=(a[1]+b[1])/2
        self.u=(b[0]-a[0])/self.L; self.v=(b[1]-a[1])/self.L
    def p(self,x,d):return (self.x+self.u*x+self.v*d,self.y+self.v*x-self.u*d)
    def vtx(self,x,z,d):return loc(self.p(x,d),z)
    def quad(self,l,r,z,t,d,m,w=1,h=1):
        self.o.quad(m,self.vtx(l,z,d),self.vtx(r,z,d),self.vtx(r,t,d),self.vtx(l,t,d),w,h)
    def box(self,l,r,z,t,d,m,back=0):
        pts=[self.p(x,y) for x,y in [(l,d),(r,d),(r,back),(l,back)]]
        self.o.prism(Polygon(pts),z,t,m)
        if z>.15:self.o.cap(Polygon(pts),z,m,down=True)
    def line(self,a,b,rad,m,n=6):
        self.o.pipe(self.vtx(*a),self.vtx(*b),rad,m,n)
    def glyphs(self,s,xs,z,size):
        for x,c in zip(xs,s):
            for a,b,c1 in letter(c):
                self.o.tri('#ab262e',*(self.vtx(x+(u-.5)*size,z+v*size,.15) for u,v in [a,b,c1]))
            for u in (x-size*.28,x+size*.28):
                self.line((u,z-.68,.08),(u,z+size*.65,.08),.028,IRON,4)
    def pediment(self,x,z,r,h,d,m,back=0):
        for j in (back,d):
            self.o.tri(m,self.vtx(x-r,z,j),self.vtx(x+r,z,j),self.vtx(x,z+h,j))
        for k in [-1,1]:
            self.o.quad(m,self.vtx(x,z+h,back),self.vtx(x+k*r,z,back),
                        self.vtx(x+k*r,z,d),self.vtx(x,z+h,d))
            self.line((x,z+h,d),(x+k*r,z,d),.16,WHITE)
        self.box(x-r-.23,x+r+.23,z-.36,z+.03,d+.13,WHITE,back)
    def arch(self,x,z,r,h,d,m):
        self.quad(x-r,x+r,z-h,z,d,m)
        for i in range(10):
            a,b=pi*i/10,pi*(i+1)/10
            p=(x+r*cos(a),z+r*sin(a)*.68,d)
            q=(x+r*cos(b),z+r*sin(b)*.68,d)
            self.o.tri(m,self.vtx(x,z,d),self.vtx(*p),self.vtx(*q))
            self.line(p,q,.135,WHITE)
    def pyramid(self,x,d,z,r,h,m):
        corners=[(x-r,z,d+r),(x+r,z,d+r),(x+r,z,d-r),(x-r,z,d-r)]
        for a,b in zip(corners,corners[1:]+corners[:1]):
            tip=(x,z+h,d)
            self.o.tri(m,self.vtx(*a),self.vtx(*b),self.vtx(*tip),[(0,r/2),(r,r/2),(r/2,0)])
            self.line(a,tip,.08,IRON if m=='crystal' else m)
            if m=='crystal':
                blend=lambda p,q,t:tuple(i+(j-i)*t for i,j in zip(p,q))
                for k in range(1,6):
                    t=k/6
                    for u,v in [(blend(a,tip,t),blend(b,tip,t)),(blend(a,b,t),blend(tip,b,t)),
                                (blend(b,a,t),blend(tip,a,t))]:
                        self.line(u,v,.053,IRON,4)

def tower(f,x,z,r,h,d,body,roof,arch=False):
    f.box(x-r,x+r,z-2,z+h,d,body,d-2*r)
    f.box(x-r-.3,x+r+.3,z+h-.34,z+h,d+.32,WHITE,d-2*r-.32)
    if arch:
        f.box(x-r,x+r,z+h-2.9,z+h-.33,d+.05,WHITE,d-2*r)
        f.arch(x,z+h-1.72,r*.62,.96,d+.08,'#46434a')
    f.pyramid(x,d-r,z+h,r+.07,r*1.04,roof)
    f.line((x,z+h+r,d-r),(x,z+h+r+1.3,d-r),.055,IRON)


def along(f,q):
    return (q.x-f.x)*f.u+(q.y-f.y)*f.v

def span(f,x,y):
    return (x-f.x)*f.v-(y-f.y)*f.u

def frame_rect(f,l,r,a,b):
    return Polygon([f.p(x,d) for x,d in ((l,a),(r,a),(r,b),(l,b))])

def hip(f,l,r,a,b,z,rise,m='siwei_tiles'):
    # Four sloping faces share the two ridge ends. The shallow hip is continuous around each return.
    dx=min(r-l,b-a)*.49
    ends=[(l,a),(r,a),(r,b),(l,b)]
    ridge=[(l+dx,a+dx),(r-dx,a+dx),(r-dx,b-dx),(l+dx,b-dx)]
    if r-l>b-a:ridge=[(x,(a+b)/2) for x,d in ridge]
    else:ridge=[((l+r)/2,d) for x,d in ridge]
    tint='#d6bd9d' if m=='tile' else '#72818a'
    for i in range(4):
        x,d=ends[i-1];u,v=ends[i];rx,rd=ridge[i];ux,ud=ridge[i-1]
        f.o.quad(m,f.vtx(x,z,d),f.vtx(u,z,v),f.vtx(rx,z+rise,rd),f.vtx(ux,z+rise,ud),
                 hypot(u-x,v-d)/5,dx/5)
        f.line((u,z,v),(rx,z+rise,rd),.105,tint,5)
        if (rx,rd)!=(ux,ud):f.line((rx,z+rise,rd),(ux,z+rise,ud),.133,tint)
    f.box(l,r,z-.21,z,b,WHITE if m=='tile' else IRON,a)

def well(q,w,d,depth,z,mat,levels):
    # Leave the original GIS footprint intact at z=0. The inner walls rise from a tiled floor.
    g=frame_rect(q,-w,w,d-depth,d)
    q.o.cap(g,.46,'paving')
    for a,b in segments(g):
        t=Face(q.o,b,a)
        t.quad(-t.L/2,t.L/2,.46,z,0,'hall_'+str(mat),max(1,round(t.L/3.64))/4,levels/4)
        t.box(-t.L/2,t.L/2,z-.25,z+.03,.16,WHITE,-.02)
    return g

def heping_roof(f,faces,e,g):
    # Photo 4: two open light wells. Individual roofs are mitred at all four corners.
    wells=[]
    for q in faces:
        if not(q.v<-.62 and q.u>.61 and q.L>38):continue
        half=q.L/2
        depth=max(-span(q,*p) for p in g.exterior.coords if abs((p[0]-q.x)*q.u+(p[1]-q.y)*q.v)<half+1.3)
        w=half-10.95
        wells.append(well(q,w,-11,depth-22,e,HE,7))
        def ring(r):return [(-half+r,-r),(half-r,-r),(half-r,-depth+r),(-half+r,-depth+r)]
        outer=ring(-.34);mid=ring(5.47);inside=ring(11)
        for i in range(4):
            def p(i,z,xy):
                x,d=xy[i]
                return (x,z,d)
            for edge in (outer,inside):
                A,B,C,D=p(i-1,e+.04,edge),p(i,e+.04,edge),p(i,e+2.88,mid),p(i-1,e+2.88,mid)
                q.o.quad('tile',*(q.vtx(*v) for v in (A,B,C,D)),length(edge[i-1],edge[i])/4,1.84)
                q.line(B,C,.09,'#dfc7b5')
            q.line(C,D,.169,'#d9b4a4')
            q.line(p(i-1,e+.05,outer),p(i,e+.05,outer),.13,WHITE)
        q.pediment(0,e+.16,5.45,1.74,.48,STONE,-3.62)
        # End porticos, visible in both the new aerial and the street photograph.
        q.box(-5.47,5.47,.13,4.7,.48,STONE,-.04)
        glass_grid(q,4.63,.28,4.64,.51,8,2)
        for x in (-4.73,-3.49,3.49,4.73):
            q.line((x,.37,3.06),(x,4.77,3.06),.32,WHITE,11)
            for z in (.28,4.42):q.box(x-.46,x+.46,z,z+.36,3.52,STONE,2.6)
        q.pediment(0,5.17,5.48,1.85,3.88,WHITE,.29)
        for k in (-1,1):q.line((0,6.62,3.96),(k*4.34,5.19,3.96),.067,'#aea495')
        q.line((0,5.77,3.88),(0,5.77,3.98),.32,'#b7ad9e',12)
        for j in range(3):q.box(-5.46,5.46,.055,(j+1)*.133,4.84-.36*j,'#bbb8b1')
        q.box(-4.4,4.4,.021,.068,10,'paving',4.55)
    assert len(wells)==2
    f.o.cap(g.difference(sh.union_all(wells)),e,'#aba29b')
    hip(f,-29,29,-20.7,-6.8,e+.04,3.18,'tile')
    f.o.data['upper_lightwells']=dict(count=2,source='航拍图4，井宽及檐高按照片比例估算')

def siwei_roof(f,e):
    # Main ridge and four lower roofs inferred from two separate aerial views.
    hip(f,-59.3,59.3,-30.76,1.27,e+.08,4.52)
    for k in (-1,1):
        def cover(a,b,d,t,rise):
            hip(f,*sorted((k*a,k*b)),d,t,e-3.04,rise)
        cover(49.5,102.6,-42.5,-13.18,3.58)
        cover(80.16 if k<0 else 81.96,110 if k<0 else 111.4,-30.17,33.59 if k<0 else 32.42,3.94)
        x=96*k
        f.box(x-.47,x+.47,e+.29,e+2.21,9.54,IRON,8.48)
        f.box(x-.62,x+.62,e+2.2,e+2.36,9.68,'#88817b',8.32)

def shell(o,g,i,e,n):
    o.cap(g,0,'#afa89f',down=True)
    o.sides(g,0,.42,'paving')
    o.sides(g,.42,e-3.1 if i==SI else e,WALL[i])
    faces=[Face(o,a,b) for a,b in segments(g)]
    # Front segments selected by aspect and position on the original ring.
    target={SI:(-.71,-.71),HE:(-.71,-.71),RE:(0,-1),XI:(0,1)}[i]
    visible=[f for f in faces if f.v*target[0]-f.u*target[1]>.98]
    main=min(visible,key=lambda f:f.L) if i==HE else max(visible,key=lambda f:f.L)
    main_e=e
    if i==SI:
        # Separate the taller centre from the one-storey-lower side blocks.
        trunk=frame_rect(main,-58.11,58.14,-29.81,-.015).intersection(g)
        o.prism(trunk,e-3.14,e,RED)
    for f in faces:
        wing=i==SI and f is not main and f.L<90 and not (13.25<f.L<14.6)
        e=main_e-(3.1 if wing else 0)
        a=f.L/2
        if f.L<3:continue
        base=.44
        if i==SI:
            f.quad(-a,a,.43,3.83,.018,'hall_'+str(HE),max(1,round(f.L/3.8))/4,.25)
            f.box(-a,a,3.73,4,.24,'#eee4dd')
            base=4
        if i==RE:
            f.box(-a,a,e-3.75,e,.16,'#d6d9da')
            for j in range(round(f.L/4)):
                x=4*(j+.5)-a
                f.quad(x-.83,x+.83,e-2.98,e-.79,.19,'hall_glass',.25,.25)
            f.box(-a,a,e-3.89,e-3.68,.24,WHITE)
        t=e-(3.82 if i==RE else 3.12 if i==SI else .5)
        if i==SI:
            f.quad(-a,a,t,e-.42,.096,'hall_glass',round(f.L/3.22)/4,.25)
            f.box(-a,a,t-.07,t+.24,.39,'#d35b40')
            for x in np.linspace(-a+.13,a-.13,max(2,round(f.L/3.22)+1)):
                f.box(x-.124,x+.124,t+.24,e-.41,.29,'#aaa393')
        if i==RE and abs(f.u)<.1 and f.L<15:
            f.box(-a,a,.13,e-3.81,.25,BRICK)
            continue
        bays=max(1,round(f.L/(4.65 if i==HE else 3.8)))
        rows=(3 if wing else 4) if i==SI else n-int(i==RE)
        if i==XI and (f==main or (abs(f.u)<.1 and 8.4<f.L<10.1)):
            bays=10 if f==main else 2
        f.quad(-a,a,base,t,.04,'hall_'+str(i),bays/4,rows/4)
        f.box(-a,a,e-.46,e,.41,IRON if i==SI else WHITE)
        if i in [SI,HE]:
            f.line((-a,e,.48),(a,e,.48),.157,'trim',5)
            f.line((-a,.51,.48),(-a,e,.48),.147,'trim',5)
        if i in [SI,HE,RE]:
            for j in range(1,bays):
                x=-a+j*f.L/bays
                if i==SI and j%2:continue
                r={SI:.44,HE:.31,RE:.18}[i]
                f.box(x-r,x+r,base,t,.25,IRON if i==SI else WALL[i])
                if i==SI:
                    f.quad(x-r,x+r,base,t,.26,'hall_louver',1,7)
                if i==HE:
                    f.pediment(x-.5*f.L/bays,t-1.25,1.32,.74,.28,STONE)
        if i==XI and not (f.v<-.96 and f.L>22):
            for j in range(1,n):
                k=t-(t-base)*j/n
                f.box(-a,a,k-.08,k+.13,.24,BROWN)
            for j in ([] if f==main else range(3,bays,3)):
                x=-a+j*f.L/bays
                f.box(x-.32,x+.32,.5,e,.33,BROWN)
    e=main_e
    if i==HE:
        heping_roof(main,faces,e,g)
    elif i==SI:
        siwei_roof(main,e)
    else:
        footprint=g
        if i==RE:
            wells=[well(q,5.64,-4,8.24,e,RE,6) for q in faces if abs(q.u)<.15 and q.L>39]
            footprint=g.difference(sh.union_all(wells))
            o.data['upper_lightwells']=dict(count=2,source='航拍 v2、v3，推算侧端采光井')
        o.cap(footprint,e,'#999896')
        border=footprint.difference(footprint.buffer(-.36,join_style='mitre'))
        o.prism(border,e,e+.49,WHITE)
    return main,faces


# 用户确认牌匾位于侧面，PDF 第 41 页说明靠近广严大道，门位沿东南外墙取中点。
SIWEI_SIDE='SE'  # Rebuild with 'NW' to use the opposite end.

def glass_grid(f,w,lo,hi,d,nx,ny,frame='#23303b'):
    f.quad(-w,w,lo,hi,d,'hall_glass',nx/4,ny/4)
    if hi-lo>8:
        for iy in range(ny):
            z=lo+(hi-lo)*iy/ny
            shade=['#405c72','#4e6c82','#536f81'][iy%3]
            f.quad(-w,w,z+.06,z+(hi-lo)*.73/ny,d+.016,shade)
    for x in np.linspace(-w,w,nx+1):
        f.box(x-.048,x+.048,lo,hi,d+.105,frame,d-.03)
    for z in np.linspace(lo,hi,ny+1):
        f.quad(-w,w,z-.055,z+.055,d+.085,frame)

def siwei(f,faces,e):
    # IMG-17/27/28. Deep portal with pale vertical reveals and recessed curtain wall.
    light='#bdc4c5';dark='#1f2b37'
    f.box(-14.54,14.54,.01,e+.55,1.,'#922f29',-.3)
    f.box(-6.5,6.5,3.84,e-.62,1.23,dark,.95)
    glass_grid(f,5.66,4.03,e-1.33,1.27,8,9)
    for z in (7.67,12.18,14.35,e-1.33):
        f.box(-5.79,5.79,z-.18,z+.17,1.53,dark,1.21)
    for x in (-5.77,5.77):f.box(x-.19,x+.19,4,e-.7,1.66,dark,1.18)
    f.box(-5.58,5.58,4.02,6.36,1.46,'#303d41',1.2)
    for j in range(6):
        x=(j-2.5)*1.78
        f.quad(x-.84,x+.84,4.07,6.24,1.5,'#17212a' if j in [2,3] else '#435768')
        f.line((x+.54,4.8,1.56),(x+.54,5.47,1.56),.038,light)
    for s in (-1,1):
        def pier(a,b,z,t,d,m):f.box(*sorted([a*s,b*s]),z,t,d,m,.3)
        pier(5.68,10.3,.02,e-.32,3.83,'#85322d')
        pier(6.1,7.53,4,e-.72,4.03,light)
        pier(8.56,9.74,4,e-.72,4.06,light)
        pier(9.76,14.6,.01,e-.31,4.16,'#c24a39')
        for j in range(1,15):
            z=4+(e-4.76)*j/15
            for a,b in [(6.1,7.53),(8.56,9.74),(9.76,14.6)]:
                f.quad(*sorted([a*s,b*s]),z-.018,z+.018,4.175,'#6e6762' if b<10 else '#a5382f')
        f.line((s*14.51,4.12,4.22),(s*14.51,e,4.22),.049,'trim',4)
        l,r=sorted([s*14.5,s*f.L*.5])
        f.quad(l,r,e-2.72,e-.28,.37,'hall_glass',3,.25)
        for x in np.linspace(l,r,13):f.box(x-.17,x+.17,e-2.75,e-.34,.54,IRON)
        f.box(l,r,e-3.19,e-2.79,.6,'#d15940')
        f.box(l,r,e-.43,e+.12,1.44,IRON,-1.1)
        f.line((l,e+.14,1.45),(r,e+.14,1.45),.06,'trim')
    f.box(-14.8,14.8,e-.89,e+.53,4.38,RED,-.36)
    f.box(-15.1,15.1,e+.38,e+.69,4.63,'#db593f')
    f.box(-14.3,14.3,e+.69,e+1.97,4.05,'#c4c8c8',-3.6)
    f.box(-10.1,10.1,e-1.24,e-.87,4.17,'#722a26',1)
    rear=max((q for q in faces if q.u<-.65 and q.v>.65),key=lambda q:q.L)
    stop=span(f,rear.x,rear.y)-2.13
    # Silver gable with black horizontal louvres under a swept grey roof.
    p=f.vtx
    def elevation(x):return e+2.77+6.38*(1-abs(x)/18.)**1.89
    for a in range(-18,18):
        b=a+1
        u,v=elevation(a),elevation(b)
        f.o.quad('siwei_tiles',p(a,u,5.94),p(b,v,5.94),p(b,v,stop),p(a,u,stop),.25,5)
        for d,jamb in [(5.94,4.05),(stop,stop+.42)]:
            f.o.quad('#2b323b',p(a,u-1.08,d),p(b,v-1.08,d),p(b,v,d),p(a,u,d))
            f.line((a,u,d),(b,v,d),.066,'trim',4)
            if abs(a+.5)<14:
                f.o.quad('#b6c1c3',p(a,e+.70,jamb),p(b,e+.70,jamb),p(b,v-.96,jamb),p(a,u-.96,jamb))
        f.o.quad(IRON,p(a,u-1.08,5.94),p(a,u-1.08,stop),p(b,v-1.08,stop),p(b,v-1.08,5.94))
    for s in (-1,1):
        for x in (14.,18.):
            u=elevation(x)
            f.o.quad(IRON,p(s*x,u-1.08,stop),p(s*x,u,stop),p(s*x,u,5.94),p(s*x,u-1.08,5.94))
        f.box(*sorted([s*13.9,s*14.12]),e+.7,e+2.04,4.08,IRON,stop+.41)
    for x in np.arange(-12,12.01,1.5):
        f.quad(x-.025,x+.025,e+.76,elevation(x)-1.11,4.075,'#788690')
    for j in range(12):
        z=e+1.12+j*.54
        r=min(13.68,18*(1-(max(0,(z+.26-e-1.68)/6.38))**(1/1.89)))
        if r<.7:continue
        f.quad(-r,r,z,z+.21,4.096,'#5c7281')
        f.box(-r,r,z-.055,z+.065,4.27,dark,4.045)
    for x in (-9.38,-3.7,3.7,9.38):
        f.box(x-.22,x+.22,e+.72,elevation(x)-1.24,4.31,'#c2c8c9',4.03)

    # Three flights, two broad landings and a side passage on each side of the platform.
    f.box(-19.04,19.04,.012,4.025,6.83,'#c4c1bb',.91)
    for s in (-1,1):
        side=Face(f.o,f.p(s*19.04,1.46),f.p(s*19.04,6.81))
        if s>0:side=Face(f.o,f.p(19.04,6.81),f.p(19.04,1.46))
        glass_grid(side,2.37,.15,3.31,.04,5,1)
        side.box(-2.66,2.66,3.47,3.93,.53,WHITE)
    d=6.83
    for flight in range(3):
        first=d
        for j in range(8):
            t=4.025*(24-flight*8-j)/24
            d+=.473
            f.box(-18.65,18.65,.019,t,d,'#c0bfbb',d-.475)
            f.quad(-18.65,18.65,t-.129,t-.008,d+.009,'#767d81')
            for s in (-1,1):
                x=s*18.98
                f.box(x-.36,x+.36,.018,t+.59,d+.02,'#c7c9c8',d-.473)
        h=4.025*(2-flight)/3
        for s in (-1,1):
            x=s*18.98
            f.line((x,h+2.12,first),(x,h+.78,d),.14,WHITE,4)
        if flight<2:
            f.box(-18.67,18.67,.03,h,d+1.85,'#cdcbc4',d)
            for s in (-1,1):
                x=s*18.98
                f.box(x-.36,x+.36,.02,h+.74,d+1.85,'#c7c9c8',d)
            d+=1.85
    for s in (-1,1):
        x=s*f.L*.318
        f.box(x-5.85,x+5.85,.032,.31,21.0,IRON,9.3)
        f.pyramid(x,15.15,.31,5.8,7.18,'crystal')
    from photo_dec import rear_s
    rear_s(rear,e)
    f.glyphs(NAMES[SI],[-36,-28,28,36],e+.73,2.73)
    # PDF 22/24. Glass halls at the short, courtyard-facing ends of the wings.
    e-=3.1
    for end in faces:
        if not (end.v<-.6 and end.u>.6 and 25<end.L<31):continue
        end.box(-end.L/2,end.L/2,.06,e-2.47,.36,'#bc4d38')
        end.box(-end.L/2,end.L/2,.017,4.1,.52,'#e1d9ce')
        end.box(-end.L/2-.21,end.L/2+.21,e-3.07,e-2.52,.81,'#cc523e')
        end.quad(-end.L/2,end.L/2,e-2.47,e-.45,.46,'hall_glass',2.25,.25)
        end.box(-end.L/2-.48,end.L/2+.48,e-.5,e+.06,1.22,IRON)
        glass_grid(end,8.73,4.02,e-3.12,.55,12,6)
        for z in [7.13,10.41]:end.box(-8.68,8.68,z,z+.93,.73,'#b0503f')
        for x in (-8.85,-7.96,-3.44,3.44,7.96,8.85):
            end.box(x-.18,x+.18,4.01,e-3.08,.83,IRON if abs(x)<4 else '#b9bfc5')
        end.box(-9.25,9.25,3.76,4.18,1.48,'#b7b7b0')
        glass_grid(end,7.36,.12,3.74,.6,10,1)
        end.box(-7.6,7.6,.01,.12,1.95,'#c9c7bf')
        end.box(-6.82,6.82,.054,.137,2.5,'#a62f31',.74)
        for x in (-5.73,-2.83,.02,2.87,5.78):
            end.line((x,.19,.76),(x,3.67,.76),.066,IRON)
        for z in (1.3,2.97):end.quad(-7.31,7.31,z,z+.068,.69,IRON)
    direction={'SE':1,'NW':-1}[SIWEI_SIDE]
    q=max((q for q in faces if q.v*direction>.62 and q.u*direction>.62),key=lambda q:q.L)
    q.box(-5.18,5.18,.01,4.01,.52,'#d5d5cf')
    q.quad(-4.31,4.31,.09,3.36,.6,'hall_glass',1.5,.25)
    for j in range(-3,4):q.box(j*1.4-.055,j*1.4+.055,.08,3.4,.69,IRON,.55)
    q.box(-5.52,5.52,3.85,4.23,2.07,'#d9d6c9')
    q.box(-2.33,2.33,2.54,3.97,.84,IRON,.53)
    q.quad(-2.27,2.27,2.56,3.93,.88,'siwei_sign')
    q.box(-5.35,5.35,.005,.098,2.78,'#c7c6bf')
    # The photo shows two open glass leaves with red waist stripes and pull handles.
    for side in (-1,1):
        a,b=q.p(side*1.52,.73),q.p(side*1.47,1.95)
        door=Face(q.o,a,b)
        door.quad(-.61,.61,.119,2.54,0,'#436075')
        door.quad(-.61,.61,1.12,1.27,.018,'#aa2b2f')
        for x in (-.61,.61):door.line((x,.11,0),(x,2.57,0),.051,IRON)
        for z in (.135,2.51):door.line((-.61,z,0),(.61,z,0),.047,IRON)
        door.line((.38,.66,.045),(.38,1.69,.045),.03,'#c8c3b8')
    f.o.data['siwei_side_entry']=dict(wing=SIWEI_SIDE,center=[q.x,-q.y],azimuth_deg=round(degrees(atan2(q.v,-q.u))%360,2),
        note='PDF 第 41 页可见牌匾在靠广严的侧门，具体开间按该侧长墙中点推算。')


def heping(f,faces,e):
    # Outer stair towers are wider than their single narrow window slots.
    back=max(faces,key=lambda q:q.L)
    for point in (-10.1,10.1):
        back.box(point-.51,point+.51,.45,e,.59,WHITE)
    back.box(-10.57,10.57,e-.42,e+.21,.68,STONE)
    # IMG-03 and IMG-29 show three recessed upper window bays above a deep porch.
    pale='#f0e9dd'; sand='#d6cec1';shadow='#948a7b';metal='#4b5862'
    p=f.vtx
    f.box(-11.58,11.58,.015,e+1.5,.72,STONE,-5.52)
    f.box(-11.04,11.04,.018,12.2,.85,metal,.67)
    glass_grid(f,10.96,.26,12.14,.89,18,6,metal)
    f.box(-3.09,3.09,.03,3.72,1.26,'#9e9a93',.75)
    f.quad(-2.86,2.86,.49,3.4,1.29,'#161b20')
    f.box(-.075,.075,.49,3.4,1.37,'#4f4e4a',1.19)
    for j in range(3):
        f.box(-11.21+j*.22,11.21-j*.22,.014,.17*(j+1),7.06-j*.33,'#c6c2b9')
    # Real fluted circular columns with square plinths, rings and capitals.
    xs=(-9.28,-3.55,3.55,9.28)
    for x in xs:
        for d,r in [(5.24,.82),(1.86,.69)]:
            for lo,hi,w in [(.5,.83,r+.38),(.83,1.06,r+.29),(11.81,12.09,r+.31)]:
                f.box(x-w,x+w,lo,hi,d+w,pale,d-w)
            for lo,hi,w,m in [(1.05,1.25,r+.19,sand),(1.24,1.41,r+.075,pale),(1.4,11.48,r,WHITE),
                               (11.38,11.57,r+.061,sand),(11.56,11.71,r+.15,pale),(11.7,11.82,r+.24,WHITE)]:
                f.o.prism(Point(f.p(x,d)).buffer(w,quad_segs=7),lo,hi,m)
            for a in np.linspace(0,tau,17)[:-1]:
                u=x+r*cos(a);v=d+r*sin(a)
                f.line((u,1.45,v),(u,11.4,v),.038,'#d2cbbf',5)
        f.box(x-1.02,x+1.02,11.89,e+.3,1.53,pale)
        f.box(x-1.26,x+1.26,e-.34,e+.32,1.75,WHITE)
    for x,r in [(-6.45,1.7),(0,2.39),(6.45,1.7)]:
        f.quad(x-r,x+r,16.1,18.92,.79,'#8da9bd')
        for u in (x-r,x,x+r):f.line((u,16.12,.84),(u,18.95,.84),.064,metal)
        f.line((x-r,17.99,.85),(x+r,17.99,.85),.067,metal)
        f.box(x-r-.03,x+r+.03,19.,19.15,.98,WHITE)
        for u in ([-1.63,0,1.63] if x==0 else [x]):
            f.quad(u-.62,u+.62,20.56,22.39,.776,'#3f596b')
            f.line((u,20.59,.81),(u,22.36,.81),.042,'#c3cccf')
            f.box(u-.7,u+.7,22.37,22.56,.92,WHITE)
    for z,t,r,d,m in [(e-.44,e-.22,11.81,1.91,sand),(e-.22,e+.06,11.94,2.,pale),
                       (e+.06,e+1.83,11.83,1.91,STONE),(e+1.83,e+2.,12.16,2.14,shadow),
                       (e+2.,e+2.27,12.32,2.29,pale)]:
        f.box(-r,r,z,t,d,m,-6.26)
    f.box(-11.93,11.93,12.01,12.46,6.56,STONE)
    f.box(-12.12,12.12,12.23,12.44,6.74,WHITE)
    f.pediment(0,12.86,12.01,3.85,6.57,pale,.56)
    for s in (-1,1):
        f.line((0,16.28,6.63),(s*10.59,12.88,6.63),.046,shadow)
        f.line((0,16.46,6.68),(s*11.28,12.89,6.68),.077,WHITE)
    # PDF 28/29. Concentric colour bands indicate the medallion, without tiny lettering.
    for j,(r,m) in enumerate([(.89,'#525a61'),(.84,'#213f68'),(.68,'#d5c799'),(.63,'#e1d2bd'),(.36,'#c5a65d'),(.29,'#ab3639')]):
        a=6.61+j*.023
        for k in range(32):
            def v(i):return p(r*cos(i*tau/32),14.02+r*sin(i*tau/32),a)
            f.o.tri(m,p(0,14.02,a),v(k),v(k+1))
    for x in (-6.3,6.3):
        f.line((x,11.13,4.83),(x,11.88,4.83),.47,'#b62c24',12)
        f.line((x,10.85,4.83),(x,12.07,4.83),.086,'#dbb559')
        f.line((x,10.48,4.83),(x,10.93,4.83),.13,'#d49631')
    for x,r in [(-6.45,1.7),(0,2.39),(6.45,1.7)]:
        f.box(x-r,x+r,15.44,15.65,1.26,pale)
        f.line((x-r,16.77,1.19),(x+r,16.77,1.19),.06,pale,4)
        for u in np.arange(x-r+.12,x+r,.21):
            f.line((u,15.65,1.19),(u,16.76,1.19),.042,pale,5)
    # Relief joints on the upper lintel, piers and circular column drums.
    for x in np.arange(-11.53,11.55,.77):
        f.quad(x-.012,x+.012,e+.07,e+1.81,1.922,'#b8aea1')
    for x in xs:
        for z in (14.95,17.2,19.58,21.78):
            f.quad(x-1.02,x+1.02,z,z+.036,1.54,'#b9ada2')
        f.box(x-1.09,x+1.09,19.19,19.41,1.67,'#cdc2b3')
        for z in (3.43,5.52,7.61,9.7):
            f.o.prism(Point(f.p(x,5.24)).buffer(.861,quad_segs=7),z,z+.029,'#b8aea1')
    # Terraced clock tower. Broad pilasters flank a tall recessed central panel.
    h=e+2.24
    def tier(r,z,t,m):f.box(-r,r,h+z,h+t,-5.97+r,m,-5.97-r)
    tier(5.77,-.37,5.98,STONE)
    tier(5.97,.13,.36,sand)
    tier(5.99,5.87,6.27,pale)
    tier(6.11,6.25,6.53,shadow)
    tier(6.25,6.51,6.82,pale)
    tier(4.24,6.68,12.58,pale)
    tier(4.46,12.56,12.78,shadow)
    tier(4.64,12.74,13.12,WHITE)
    # PDF 6, 10 and 12. Square tiled pyramid and a tiny cap at the tip.
    f.pyramid(0,-5.97,h+13.09,3.76,6.04,'#e3dccc')
    f.line((0,h+19.05,-5.97),(0,h+19.49,-5.97),.062,'#ab9261')
    for k in range(4):
        # Normal faces forward on the selected side. The X axis goes to viewer's right.
        side=k*pi/2
        def at(x,d):
            return f.p(cos(side)*x-sin(side)*d,-5.97+sin(side)*x+cos(side)*d)
        q=Face(f.o,at(-6,0),at(6,0))
        for x in np.linspace(-4.18,4.18,15):
            q.quad(x-.018,x+.018,h+6.83,h+12.54,4.246,'#c0b8ad')
        for z in np.linspace(7.28,12.37,6):
            q.quad(-4.22,4.22,h+z,h+z+.025,4.248,'#c0b8ad')
        if k%2==0:
            q.quad(-1.86,1.86,h+7.99,h+11.71,4.277,'heping_clock')
            for r in range(12):
                v=r*tau/12
                q.line((1.33*sin(v),h+9.85+1.33*cos(v),4.312),
                       (1.61*sin(v),h+9.85+1.61*cos(v),4.312),.043,IRON,4)
            for dx,dy in [(-.49,1.23),(.71,-.64)]:
                q.line((0,h+9.85,4.34),(dx,h+9.85+dy,4.34),.086,'#302d29',5)
        for j in range(1,8):
            t=j/8
            half=3.76*(1-t)
            q.line((-half,h+13.09+t*6.04,half),(half,h+13.09+t*6.04,half),.025,'#a89e91',4)
            u=3.76*(2*t-1)
            q.line((u,h+13.09,3.76),(0,h+19.13,0),.024,'#a89e91',4)
        for s in (-1,1):
            for z,t,a,b,m in [(.25,1.04,1.21,5.97,STONE),(1.04,1.22,1.38,6.27,shadow),
                              (1.22,1.53,1.51,6.46,pale),(1.53,5.91,.81,6.01,pale),
                              (5.66,6.,1.28,6.31,WHITE),(6.,6.22,1.34,6.42,shadow),(6.22,6.55,1.45,6.49,WHITE)]:
                x=s*4.48
                q.box(x-a,x+a,h+z,h+t,b,m,4.14)
            q.line((1.65*s,h+.24,5.8),(1.65*s,h+3.76,5.8),.066,'#988d7a')
            q.line((1.65*s,h+3.76,5.8),(1.1*s,h+4.28,5.8),.071,shadow)
        q.line((-1.1,h+4.28,5.8),(1.1,h+4.28,5.8),.071,shadow)
        for z in [.47,1.23,2,2.77,3.55,4.35,5.16]:
            q.quad(-5.62,5.62,h+z,h+z+.023,5.784,'#c0b9af')
    wings=[q for q in faces if q.v<-.62 and q.u>.61 and q.L>38]
    for q in wings:
        for s in (-1,1):
            x=s*(q.L/2-4.5)
            q.box(x-3.96,x+3.96,.012,e,.74,STONE,-.1)
            if abs(along(f,q)+x)>70:
                q.quad(x-.77,x+.77,.2,2.96,.79,'#633d32')
                for z in np.arange(3.23,e,.96):
                    q.quad(x-3.83,x+3.83,z,z+.029,.76,'#bdb9b2')
                for u in np.arange(x-3.1,x+3.32,1.02):q.quad(u,u+.027,.32,e,.753,'#bcb9b5')
                for z in (e-6.38,e-4.32,e-2.26):q.quad(x-.42,x+.42,z,z+.91,.782,IRON)
            else:q.quad(x-.92,x+.92,.45,e-.63,.79,'hall_'+str(HE),.25,1.75)
            if abs(along(f,q)+x)>70:
                tower(q,x,e,3.96,3.53,.74,STONE,STONE)
            else:
                q.box(x-3.96,x+3.96,e-.18,e+3.42,.74,STONE,-7.18)
                q.box(x-4.14,x+4.14,e+2.98,e+3.44,.91,WHITE,-7.35)
                q.box(x-3.28,x+3.28,e+3.39,e+5.22,.18,STONE,-6.62)
                q.box(x-3.55,x+3.55,e+5.1,e+5.42,.42,WHITE,-6.84)
                q.arch(x,e+1.59,.85,1.28,.79,'#435460')
    for q in faces:
        if q.v<-.61 and q.u>.61 and 28<q.L<38:
            q.glyphs('和平' if q.x<f.x else '大楼',[-4,4],e+.59,2.56)


def renai(f,faces,e):
    f.box(-18.72,18.72,.085,e+.16,1.23,BRICK)
    f.box(-14,14,.09,7.35,2.09,'#88888c')
    f.box(-14.3,14.3,7.28,7.62,2.31,WHITE)
    for i in range(6):
        f.box(-14.64,14.64,.04,.12*(i+1),4.79-i*.36,'#605b5c')
    for x,r in [(-10.4,2.72),(0,6.48),(10.4,2.72)]:
        # V5 shows shallow segmental arches with separate glazing on two storeys.
        f.quad(x-r,x+r,.73,3.46,2.16,'#22292c')
        f.quad(x-r,x+r,3.81,5.51,2.16,'hall_glass',round(r)/4,.25)
        for z in (.75,3.51,3.75):f.box(x-r,x+r,z,z+.075,2.29,STONE,2.06)
        for u in np.linspace(x-r,x+r,9 if x==0 else 5):
            f.line((u,.73,2.22),(u,3.47,2.22),.042,'#88837a',4)
        for i in range(16):
            def curve(j):
                u=j/8-1
                return (x+u*r,5.51+.69*(1-u*u),2.2)
            a,b=curve(i),curve(i+1)
            f.o.tri('#394651',f.vtx(x,5.51,2.2),f.vtx(*a),f.vtx(*b))
            f.line(a,b,.104,WHITE)
    for x in (-7.4,0,7.4):
        for u in range(20):
            def vertex(j):return f.vtx(x+.49*cos(j*pi/10),6.62+.49*sin(j*pi/10),2.24)
            f.o.tri('#366182' if not x else '#7c8087',f.vtx(x,6.62,2.24),vertex(u),vertex(u+1))
        f.line((x,6.62,2.12),(x,6.62,2.29),.52,WHITE,20)
        f.line((x,6.62,2.28),(x,6.62,2.33),.43,'#366182' if not x else '#7c8087',20)
    for j in range(16):
        def medallion(k):return f.vtx(.31*cos(k*pi/8),6.62+.31*sin(k*pi/8),2.38)
        f.o.tri('#dabe64',f.vtx(0,6.62,2.38),medallion(j),medallion(j+1))
    for x in (-7.4,7.4):
        f.line((x,7.6,2),(x,e,2),.39,WHITE,12)
        f.box(x-.64,x+.64,e-1.4,e,2.61,WHITE)
    for s in (-1,1):
        x=s*17.5
        f.box(x-3.64,x+3.64,.11,e,2.69,BRICK,-.24)
        f.quad(x-1.61,x+1.61,1,e-1,2.75,'hall_'+str(HE),.25,1.52)
        tower(f,x,e,3.64,3.45,2.69,BRICK,'slate')
        f.quad(x-1.58,x+1.58,e-1.8,e+1.22,2.77,'hall_glass',.56,.38)
        for j in range(3):
            for u in (5,9.46,12.53):
                z=8.44+j*4.53
                f.quad(u*s-.81,u*s+.81,z,z+2.61,1.28,'hall_glass',.25,.25)
                f.box(u*s-1,u*s+1,z+2.6,z+2.78,1.63,WHITE)
    f.pediment(0,e-.25,10,4.85,3.38,WHITE,-3)
    for k in (-1,1):
        f.line((0,e+3.87,3.42),(k*8.19,e-.07,3.42),.135,STONE)
        f.line((0,e+3.39,3.46),(k*7.25,e-.07,3.46),.063,'#aaa8a2')
    f.line((0,e+1.12,3.39),(0,e+1.12,3.49),.46,STONE,16)
    for z in (7.83,12.4,16.97):
        f.quad(-3.37,3.37,z,z+3.14,1.52,'hall_glass',1.02,.25)
        f.box(-3.6,3.6,z-.39,z,3.47,WHITE)
        f.box(-3.54,3.54,z+1,z+1.12,3.46,WHITE,3.32)
        for x in np.linspace(-3.46,3.46,19):
            f.line((x,z,3.4),(x,z+1,3.4),.052,WHITE,4)
    for q in faces:
        if abs(q.u)>.15 or q.L<39:continue
        q.box(-q.L/2,q.L/2,.2,e,.47,'#e4e1da')
        q.quad(-7,7,.24,e-.76,.51,'#48484a')
        for j in range(1,6):
            z=3.72*j
            q.box(-7,7,z,z+.63,.92,WHITE)
            q.line((-7,z+1.65,.83),(7,z+1.65,.83),.084,WHITE)
            for x in np.linspace(-7,7,29):
                q.line((x,z+.58,.84),(x,z+1.64,.84),.057,STONE,4)
        from photo_dec import stair
        stair(q,e)
    # Rear gallery and the contrasting section of flat white roof seen in v2_08–16.
    back=max((q for q in faces if q.u<-.97),key=lambda q:q.L)
    for q in (f,back):
        count=round(q.L/3.8)
        for j in range(count):
            x=q.L*((j+.5)/count-.5)
            if abs(x)<21.6:continue
            q.arch(x,e-4.96,1.24,.13,.31,'#dbd8d0')
            q.box(x-1.36,x+1.36,e-5.14,e-4.99,.42,WHITE)
        q.box(-q.L/2,q.L/2,.16,3.54,.36,'#817c7c')
        for j in range(12):
            x=(j-5.5)*q.L/12
            if abs(x)<20:continue
            q.quad(x-3.74,x+3.74,.41,2.76,.39,'hall_glass',.76,.25)
            q.box(x-3.9,x+3.9,2.75,2.96,.57,STONE)
    back.box(-18.66,18.66,3.31,e+1.91,.43,BRICK,-5.8)
    back.quad(-18.35,18.35,3.52,16.3,.47,'hall_'+str(RE),2.51,1.)
    back.box(-18.71,18.71,16.26,e+1.92,.6,WHITE,-5.82)
    for x in np.arange(-17.5,17.7,2.2):
        back.quad(x-.63,x+.63,16.58,e+1.38,.63,'hall_glass',.25,.52)
    back.box(-10.09,10.09,3.29,e+2.34,1.48,WHITE,-18.56)
    back.quad(-9.85,9.85,3.37,16.31,1.5,'hall_'+str(RE),1.75,1.)
    for x in np.arange(-8.78,9.3,2.2):
        back.arch(x,e+.67,.71,e+.67-16.52,1.56,'#394c54')
        for h0 in (18.47,20.03,e+.65):
            back.line((x-.7,h0,1.62),(x+.7,h0,1.62),.05,WHITE,4)
        back.line((x,16.52,1.64),(x,e+1.1,1.64),.045,WHITE,4)
    for x in (-3,3):
        back.box(x-.92,x+.92,e+2.32,e+3.54,-8.1,STONE,-9.93)
        back.box(x-.99,x+.99,e+3.52,e+3.64,-8.04,'#bdbab0',-10)
    back.box(-6.16,6.16,.13,3.55,.59,'#70686a')
    back.quad(-5.73,5.73,.21,3.38,.61,'hall_glass',1.5,.25)
    back.box(-6.43,6.43,3.42,3.69,2.61,STONE)
    f.glyphs('仁爱大楼',[-37,-29,29,37],e+.93,2.78)

def xinyi(f,faces,e):
    # The pointed towers sit behind the two returns of the lake elevation, not on the front corners.
    returns=[q for q in faces if q.u<-.96 and 11.14<q.L<12.4]
    assert len(returns)==2
    for q in returns:
        sign=1 if along(f,q)>0 else -1
        x=-sign*(q.L/2-2.83)
        q.box(-q.L/2,q.L/2,.17,e,.47,'#dbd6cc')
        for j in range(6):
            z=.21+3.62*j
            q.box(-q.L/2,q.L/2,z,z+.43,.61,BROWN,.42)
            for u in (sign*.76,sign*4.83):
                q.quad(u-.39,u+.39,z+1.39,z+3.23,.5,'#4e5e62')
        q.box(x-2.79,x+2.79,.17,e,1.46,BROWN,-4.41)
        q.quad(x-1.67,x+1.67,.68,e-.35,1.49,'hall_'+str(XI),.25,1.5)
        for j in range(6):
            z=.57+j*3.62
            q.box(x-1.81,x+1.81,z,z+.18,1.79,STONE,1.42)
        tower(q,x,e,2.79,3.24,1.46,BROWN,'#302f3d',True)
        for k in (-1,1):
            t=Face(f.o,q.p(x+2.8*k,1.46),q.p(x+2.8*k,-4.12))
            t.quad(-2.74,2.74,e+.38,e+2.86,0,WHITE)
            t.arch(0,e+1.49,1.58,.92,-k*.052,'#46434a')
    # A lower central pyramid tops the stair core on the grey terrace.
    f.pyramid(0,-20.7,e+.09,2.79,3.24,'#313139')
    f.box(-2.8,2.8,e-.16,e+.13,-17.9,BROWN,-23.5)
    f.box(-28.92,28.92,e-.07,e+.34,.01,'#dfdad1',-15.12)
    f.box(-28.76,28.76,e+.32,e+.57,-14.89,STONE,-15.17)
    for x in (-23.04,-5.76,11.52,23.04):
        f.box(x-.42,x+.42,.23,e-.55,.49,'#725053')
        for j in range(1,6):
            z=.51+3.54*j
            f.box(x-.82,x+.82,z,z+.88,1.09,'#b8b1a4')
            for h in np.arange(z+.07,z+.82,.14):f.quad(x-.77,x+.77,h,h+.045,1.101,'#736e6c')
    facade=min((q for q in faces if q.u<-.96 and q.x<f.x and q.L>10),key=lambda q:span(f,q.x,q.y))
    facade.quad(-facade.L/2+.13,facade.L/2-.13,.35,e-.49,.46,'xi_curtain',1.25,1.5)
    for x in np.linspace(-5.06,5.06,6):facade.line((x,.34,.52),(x,e-.51,.52),.064,'#294353',4)
    facade.box(-4.43,4.43,.24,4.56,.57,BROWN)
    glass_grid(facade,4.05,.24,4.4,.6,8,2)
    facade.box(-4.67,4.67,4.32,4.71,4.13,STONE)
    facade.line((0,.08,3.36),(0,4.31,3.36),.33,WHITE,12)
    facade.box(-4.74,4.74,.01,.139,5.2,'paving')
    # The far wing has a narrow window at each corner, with a wide white panel left between bays.
    far=next(q for q in faces if q.u<-.96 and 17<q.L<20)
    far.box(-far.L/2,far.L/2,.03,e-.49,.37,'#ddd7c9')
    for x in (-far.L/2+.24,far.L/2-.24):
        far.box(x-.32,x+.32,.07,e-.52,.61,BROWN)
    for j in range(6):
        z=.22+3.61*j
        far.box(-far.L/2,far.L/2,z,z+.33,.64,BROWN,.34)
        for x,w in [(-7.06,1.29),(.12,2.2),(7.11,1.24)]:
            far.quad(x-w,x+w,z+1.05,z+3.17,.39,'#4c5b66')
            for u in np.linspace(x-w,x+w,5):
                far.line((u,z+1.02,.47),(u,z+3.19,.47),.045,WHITE,4)
            far.line((x-w,z+2.58,.47),(x+w,z+2.58,.47),.045,WHITE,4)
    from photo_dec import corner
    corner(faces,e)
    f.glyphs('信义大楼',[-10,-4,2,8],e+.96,2.65)

def decorate_hall(o,g,info,byid):
    i=int(info['osm_id'])
    e=info['height_m']-(2.84 if i in (SI,HE) else .5)
    front,faces=shell(o,g,i,e,int(info['levels']))
    {SI:siwei,HE:heping,RE:renai,XI:xinyi}[i](front,faces,e)
    o.data['eave_m']=round(e,3)
    o.data['roof_apex_m']=round(max(v[1] for rows in o.batches.values() for v in rows),3)
    o.data['front_azimuth_deg']=round(degrees(atan2(front.v,-front.u))%360,2)
    return []
