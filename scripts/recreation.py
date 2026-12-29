"""体育、餐饮与学生生活。局部构件按源轮廓沿边放样，标高与窗格参照逐栋复原施工单。
入口位置、屋顶设备及重复开间均为推断，双院及折线楼不使用外包矩形替代。
"""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageFont
from meshkit import Polygon, segments, loc, length, parts

EAST = range(1015738898,1015738904)
WEST = (1490150447,1490150448)
GYM = 770814068
DINING = {770814071: '123',770814073: '45',770815499: '6'}
SIGNS = {
    'gym': ('锦城体育馆','#C1C2B5','#8e3940',False),
    '123': ('三食堂','#dcded8','#973d44',True),
    '45': ('学生四五食堂','#b88430','#fff1d9',True),
    '6': ('学生六食堂','#BCBCBE','#9b3346',False),
    '17': ('西17栋','#8e4843','#f8ead4',False),
    '18': ('西18栋','#8e4843','#f8ead4',False)
}

def _plaque(key):
    # Portable raster copies of the six signs. Font is not required on replay.
    path=Path(__file__).with_name('recreation_assets')/(key+'.png')
    if path.is_file():
        with Image.open(path) as im:
            return im.convert('RGB')
    text,bg,ink,v=SIGNS[key]
    font=ImageFont.truetype('simkai.ttf',116)
    n=150*len(text)
    im=Image.new('RGB',(144,n) if v else (n,144),bg)
    d=ImageDraw.Draw(im)
    for j,t in enumerate(text):
        p=(72,j*150+75) if v else (j*150+75,72)
        d.text(p,t,font=font,fill=ink,anchor='mm',stroke_width=2)
    path.parent.mkdir(exist_ok=True)
    im.save(path)
    return im

def _wall(style):
    """四层 × 四开间的贴图。东塔阳台、西塔横条与低层旧楼分别绘制。"""
    rng=Random('jincheng/'+style)
    paint={'east':'#f0e5dc','west':'#935352','low':'#ebe3d5','stair':'#8e5052',
           'glass':'#293b41','123':'#52443d','45':'#987e7b','6':'#bcbcbe'}
    base=Image.new('RGB',(512,512),paint[style])
    glow=Image.new('RGB',base.size)
    d,e=ImageDraw.Draw(base),ImageDraw.Draw(glow)
    for j in range(4):
        for i in range(4):
            x,y=i*128,j*128
            def r(a,b,c,f,col,lit='black'):
                box=(x+a,y+b,x+c,y+f)
                d.rectangle(box,fill=col)
                e.rectangle(box,fill=lit)
            l,t,w,h,panes={
                'east': (9,14,119,108,4), 'west': (19,21,108,90,3),
                'low': (15,15,113,104,3), 'stair': (8,21,119,83,3),
                'glass': (0,1,127,126,3), '123': (3,18,124,105,4),
                '45': (29,12,98,109,2), '6': (22,15,105,108,2)
            }[style]
            if style=='6':
                for k in range(0,128,8):
                    r(k,0,k,127,'#b4b4b6')
                    r(0,k,127,k,'#b3b3b5')
            elif style=='45':
                for k in range(0,128,4):r(0,k,127,k,'#8d7170')
            elif style=='west':
                r(0,107,127,127,'#f0e5dc')
                r(0,96,127,106,'#713e3a')
            elif style=='low':
                r(4,0,123,127,'#a76558')
                r(0,0,127,9,'#ede4d6')
            elif style=='123':
                r(0,106,127,121,'#c1bfb2')
            frame='#d3d2ca' if style in ('low','45','west') else '#272b2b'
            r(max(0,l-4),max(0,t-5),min(127,w+4),min(127,h+1),'#433939')
            r(l,t,w,h,frame)
            lamp=rng.random() < (.16 if style!='glass' else .23)
            for k in range(panes):
                u=l+2+(w-l)*k//panes
                end=l+(w-l)*(k+1)//panes-1
                light=rng.choice(['#ffcd86','#ffeac8','#f3dbaf','#ffdda8']) if lamp else 'black'
                tint=rng.choice(['#44565d','#334850','#546169','#35454c','#2c3a40'])
                if style=='east': tint=rng.choice(['#30312f','#3f3a37','#3b4145'])
                r(u,t+3,end,h-2,tint,light)
                r(u,t+3,end,t+10,'#242c30')
                r(u,t+11,u,h-2,'#7d8788')
                if rng.random()<.32 and style!='glass':
                    r(u,t+9,end,rng.randint(t+12,h-12),'#74787a')
            r(l,t+22,w,t+24,frame)
            if style in ('low','east'):
                for k in range(l,w,8):r(k,78,k+1,109,'#4a4848')
                r(l,77,w,80,'#ada59b')
                r(l,103,w,114,'#5d5350')
                r(0,115,127,122,paint[style])
                r(0,123,127,127,'#b3a99f')
                if rng.random()<.6:
                    r(w-24,85,w,103,'#d0cccc')
                    for k in range(87,102,3):r(w-22,k,w-3,k,'#878783')
    return base,glow

def build_life_textures():
    from dorms import build_dorm_textures
    out={'life_'+k:_wall(k) for k in ('east','west','low','stair','glass','123','45','6')}
    out.update(build_dorm_textures())
    out.update({'life_sign_'+key:(_plaque(key),None) for key in SIGNS})
    for key,base,seam,pitch in [('shell','#a6a8ac','#818489',16),
            ('rib','#c1c2b5','#a2a39b',8),('brick','#884d2f','#77432b',4)]:
        im=Image.new('RGB',(256,256),base)
        d=ImageDraw.Draw(im)
        for k in range(0,256,pitch):
            d.line((0,k,255,k),fill=seam)
            if key=='brick':
                for u in range(2*k%16,256,16):d.line((u,k,u,k+3),fill=seam)
            if key=='shell':d.line((0,k+1,255,k+1),fill='#c0c2c7')
        out['life_'+key]=(im,None)
    return out


class Edge:
    """x 沿外立面向右，d 为向外挑度，z 为标高。"""
    def __init__(self,o,a,b):
        self.o,self.a,self.b=o,a,b
        self.L=length(a,b)
        self.u,self.v=(b[0]-a[0])/self.L,(b[1]-a[1])/self.L
    def p(self,x,d=0):
        return self.a[0]+x*self.u+d*self.v,self.a[1]+x*self.v-d*self.u
    def at(self,x,d,z):
        return loc(self.p(x,d),z)
    def panel(self,l,r,b,t,m,d=.03,w=1,h=1):
        self.o.quad(m,self.at(l,d,b),self.at(r,d,b),self.at(r,d,t),self.at(l,d,t),w,h)
    def box(self,l,r,inside,outside,b,t,m):
        p=Polygon([self.p(l,inside),self.p(l,outside),self.p(r,outside),self.p(r,inside)])
        self.o.prism(p,b,t,m)
        self.o.cap(p,b,m,down=True)
    def tag(self,key,c,w,b,h,d):
        self.panel(c-w/2,c+w/2,b,b+h,'life_sign_'+key,d)
    def strip(self,l,r,d,z):
        self.panel(l,r,z,z+.075,'trim',d)
    def door(self,c,w,h,d=.07):
        self.panel(c-w/2,c+w/2,.15,h,'life_glass',d,max(1,round(w/3))/4,.25)
        for j in (-1,0,1):
            u=c+j*w/2
            self.box(u-.08,u+.08,d,d+.10,.16,h,'#293237')
    def canopy(self,c,w,h,d,m):
        self.box(c-w/2,c+w/2,0,d,h,h+.16,m)
        self.strip(c-w/2,c+w/2,d+.012,h)
        for x in (c-w*.38,c+w*.38):
            self.o.pipe(self.at(x,d-.1,h+.14),self.at(x,.08,h+1.3),.035,'#475157')

def _choose(edges,normal,minimum=0):
    return max((s for s in edges if s.L>=minimum),key=lambda s:s.v*normal[0]-s.u*normal[1])

def _parapet(o,g,h,mat):
    outline=g.difference(g.buffer(-.24,join_style='mitre'))
    o.cap(g,h,mat)
    o.sides(outline,h,h+.53,'#c4bdb4')
    o.cap(outline,h+.53,'#ede5dc')



def _gym(o,edges,H):
    west=_choose(edges,(-1,0))
    east=_choose(edges,(1,0))
    # 两端实测短边不同长，独立归一化，弧面连接对应截面。
    eave=H-6.15
    rise=5.38
    half=west.L*.5
    over=1.9/half
    def top(t):
        return eave+rise*(1-t*t)
    def pt(s,t,offset,z):
        return s.at((1+t)*.5*s.L,offset,z)
    for s in edges:
        w=s.L
        s.panel(0,w,.18,3.6,'life_brick',0,w/6,.57)
        s.panel(0,w,3.6,eave,'life_rib',0,w/6,(eave-3.6)/6)
        if s in (west,east):
            for j in range(32):
                a=j/16-1
                b=(j+1)/16-1
                # UV 与墙下半部一致，收口两端为三角形。
                def uv(t,z):return ((1+t)*w/12,(eave-z)/6)
                def vert(t,z):return pt(s,t,0,z)
                corners=[(a,eave),(b,eave),(b,top(b)),(a,top(a))]
                for ids in ((0,1,2),(0,2,3)):
                    points=[corners[n] for n in ids]
                    if len(set(points))==3:
                        o.tri('life_rib',*[vert(*q) for q in points],[uv(*q) for q in points])
            for c in (.14*w,.86*w):
                s.panel(c-5.4,c+5.4,3.55,6.4,'life_glass',.04,.75,.25)
                s.box(c-5.6,c+5.6,0,.33,6.4,6.6,'#884d2f')
        else:
            for x in (.2*w,.5*w,.8*w):
                l,r=x-.112*w,x+.112*w
                s.panel(l,r,5.02,7.85,'life_glass',.05,2.25,.25)
                s.box(l-.2,r+.2,0,.4,7.84,8.05,'#884d2f')
                for j in range(11):
                    u=l+(r-l)*j/11
                    s.panel(u,u+.82,1.61,2.38,'#352c26',.055)
                    s.panel(u,u+.82,2.80,3.50,'#514843',.055)
                    if j%3!=1:
                        s.o.quad('#706963',s.at(u,.48,1.94),s.at(u+.82,.48,1.94),
                                 s.at(u+.82,.06,2.38),s.at(u,.06,2.38))
    # 弧壳、侧面收边、前后突出阴影带及金属面横缝。
    def profile(t,front,skin):
        s=west if front else east
        return pt(s,t if front else -t,2.6,top(t)+skin)
    for j in range(40):
        a,b=((j+k-20)*(1+over)/20 for k in (0,1))
        roof=[profile(t,f,.77) for t,f in ((a,True),(b,True),(b,False),(a,False))]
        o.quad('life_shell',*roof,.5,20)
        underside=[profile(t,f,0) for t,f in ((a,True),(a,False),(b,False),(b,True))]
        o.quad('#888b90',*underside)
        for f in (True,False):
            x,y=(a,b) if f else (b,a)
            o.quad('#c4c6c7',profile(x,f,0),profile(y,f,0),profile(y,f,.77),profile(x,f,.77))
            if f:o.quad('trim',profile(x,f,-.08),profile(y,f,-.08),profile(y,f,0),profile(x,f,0))
    for t in (-1-over,1+over):
        f=t>0
        o.quad('#a6a8ac',profile(t,f,0),profile(t,not f,0),profile(t,not f,.77),profile(t,f,.77))
    c=west.L*.5
    for j in range(3):
        west.box(c-8.3,c+8.3,.02,2.9-j*.47,.06+j*.125,.185+j*.125,'#b6afa3')
    west.panel(c-7.6,c+7.6,.43,9.35,'life_glass',.12,1.25,.75)
    for dx in (-7.25,-4.12,4.12,7.25):
        x=c+dx
        west.box(x-.48,x+.48,0,.73,.43,9.45,'#a25d44')
    west.box(c-7.73,c+7.73,0,.73,9.33,10.12,'#ad7961')
    west.door(c,7.3,3.5,.17)
    west.canopy(c,11.7,3.60,3.32,'#475659')
    west.tag('gym',c,13.2,10.35,2.45,.085)
    o.data.update(eave_m=round(eave,2),roof_apex_m=H,entrance='西侧短边，IMG-05、16')


def _food(o,g,edges,key,H):
    n=3 if key=='45' else 2
    e=H-.53
    o.sides(g,.18,e,'life_'+key,n)
    _parapet(o,g,e,'#9c9993')
    normal={'123':(1,0),'45':(1,0),'6':(-1,1)}[key]
    s=_choose(edges,normal,25)
    c=s.L/2
    for edge in edges:
        edge.panel(0,edge.L,e-.3,e,'#c1bfb2',.035)
    if key=='123':
        s.box(.1,s.L-.1,0,.28,e-.3,e+.09,'#b16039')
        s.box(c-13,c+13,0,2.35,3.22,3.62,'#c1bfb2')
        s.strip(c-13,c+13,2.38,3.24)
        for k in range(-5,6):
            u=c+4.4*k
            s.box(u-.24,u+.24,0,.46,.15,e-.56,'#c1bfb2')
            s.box(u-.33,u+.33,0,.55,e-.65,e-.42,'#d9d6c9')
        for i in (-1,0,1):
            s.door(c+8.6*i,7.57,3.22,.51)
        for i in (-3,-1,1,3):
            u=c+4.18*i
            o.pipe(s.at(u,2,.14),s.at(u,2,3.22),.27,'#d9d6c9',10)
        s.box(.18,4.66,0,1.18,.17,H+.65,'#364445')
        s.panel(.23,4.61,.24,H+.55,'life_glass',1.2,.5,.75)
        s.tag('123',1.71,1.68,1.42,5.08,1.24)
    elif key=='45':
        s.box(c+5.1,c+13.1,0,.13,.17,e,'#e2d8cf')
        for z in (1.8,5.1,8.4):
            s.panel(c+5.15,c+13,z,z+.78,'life_glass',.17,.75,.25)
        s.panel(c-4.65,c+4.65,.16,6.76,'life_glass',.22,.75,.5)
        s.door(c,8,3.3,.31)
        s.canopy(c,11,3.57,2.71,'#81918f')
        for j in range(-4,5):
            x=c+j*1.17
            s.box(x-.055,x+.055,.04,2.74,3.49,3.78,'#494d4d')
        s.tag('45',c-5.32,.87,.46,5.1,.24)
    else:
        s.door(c,7.25,3.25)
        s.canopy(c,10.4,3.27,2.06,'#91a0bd')
        for dx in (-5.05,5.05):
            s.box(c+dx-.15,c+dx+.15,0,.31,.21,e-.32,'#d9d9d7')
        s.box(c-6,c+6,-.16,.18,e-.82,H+.88,'#bcbcbe')
        s.tag('6',c,9.3, e-.69,1.92,.21)
    o.data.update(eave_m=round(e,2),roof_apex_m=round(H+{'123':.65,'45':0,'6':.88}[key],2),
                  entrance='[推断补全] '+('西北长边' if key=='6' else '东侧临路'))



def _dorm(o,g,edges,k,H,n):
    from dorms import model
    model(o,g,edges,k,H,n)


def decorate_life(o,g,info,byid):
    k=int(info['osm_id'])
    levels=int(info['levels'])
    H=float(info['height_m'])
    o.cap(g,0,'#afa89f',down=True)
    o.sides(g,0,.18,'paving')
    edges=[Edge(o,a,b) for a,b in segments(g)]
    if k==GYM:
        _gym(o,edges,H)
    elif k in DINING:
        _food(o,g,edges,DINING[k],H)
    else:
        _dorm(o,g,edges,k,H,levels)
    o.data['body_apex_m']=o.data['roof_apex_m']
    return []
