"""外墙细节沿各自的 GIS 边展开。无照片的侧后立面参照已知开间做显示补全。
原始基座、屋顶高度、入口方向和各面主材来自 recreation。
"""
from recreation import Edge, GYM, DINING, _choose
from meshkit import segments

STONE='#d9d6c9'
SILL='#c1bfb2'
STEEL='#475659'
FRAME='#293237'
RED='#a25d44'
REDLIP='#ad7961'
BRICK='#884d2f'
GLASS='life_glass'
CREAM='#e2d8cf'
WHITE='#d9d9d7'
BLUE='#91a0bd'

def _grid(s,l,r,z,t,d,n,m=FRAME):
    for i in range(n+1):
        x=l+(r-l)*i/n
        s.panel(x-.04,x+.04,z,t,m,d)
    for y in (z+.04,z+(t-z)*.74,t-.04):
        s.panel(l,r,y-.04,y+.04,m,d+.005)

def _shades(s,c,width,z,d,depth,mat,drop):
    """Small tilted brow with folded leading edge and two supports."""
    l=c-width/2;r=c+width/2
    s.o.quad(mat,s.at(l,d,z),s.at(r,d,z),s.at(r,d+depth,z-drop),s.at(l,d+depth,z-drop))
    s.panel(l,r,z-drop-.12,z-drop,mat,d+depth)
    for x in (l+.08,r-.08):
        s.o.pipe(s.at(x,d,z+.56),s.at(x,d+depth-.06,z-drop),.033,STEEL,4)

def _service(s,c,w=3.22):
    # Service bays on unphotographed returns are inferred, including door leaves.
    s.box(c-w/2-.21,c+w/2+.21,.04,.33,.19,3.19,SILL)
    s.panel(c-w/2,c+w/2,.21,3.01,STEEL,.35)
    s.panel(c-w*.46,c+w*.46,2.24,2.88,GLASS,.38,.5,.25)
    _grid(s,c-w*.5,c+w*.5,.22,3,.415,2)
    for sign in (-1,1):
        x=c+sign*.13
        s.panel(x-.04,x+.04,.97,1.66,STONE,.434)
    s.box(c-w*.64,c+w*.64,.03,1.05,.05,.21,SILL)
    _shades(s,c,w+.95,3.42,.21,1.44,STEEL,.15)

def _gymnasium(o,edges,h):
    west=_choose(edges,(-1,0));east=_choose(edges,(1,0))
    # IMG-05/16. Split metal soffit joints under the long barrel roof.
    over=1.9/(west.L*.5)
    for end in (west,east):
        for i in range(41):
            t=(i/20-1)*(1+over)
            y=h-.77-5.38*t*t
            x=(1+t)*end.L/2
            o.pipe(end.at(x,2.615,y),end.at(x,2.615,y+.75),.026,STEEL,4)
            if 2<=i<=38 and i%2==0:
                o.pipe(end.at(x,.05,y-.03),end.at(x,2.61,y-.03),.035,STEEL,4)
        for c in (end.L*.14,end.L*.86):
            _grid(end,c-5.38,c+5.38,3.57,6.39,.092,9)
            end.box(c-5.51,c+5.51,.015,.24,3.42,3.57,BRICK)
            for k in range(-4,5):
                a=c+1.12*k
                for y in (1.57,2.65):
                    end.panel(a-.36,a+.36,y,y+.54,FRAME,.04)
                    if k%3:
                        o.quad(STEEL,end.at(a-.36,.04,y+.54),end.at(a+.36,.04,y+.54),
                              end.at(a+.36,.42,y+.18),end.at(a-.36,.42,y+.18))
    # Eaves, rain heads, clerestories and outward-opening hopper windows.
    for s in edges:
        if s in (west,east):continue
        w=s.L
        s.box(.05,w-.05,.04,.42,8.33,8.5,STEEL)
        s.box(.08,w-.08,.015,.15,3.49,3.61,BRICK)
        for j in (.2,.5,.8):
            c=w*j;half=.112*w
            s.panel(c-half-.34,c+half+.34,3.48,4.96,'life_brick',.064,4.7,.25)
            s.box(c-half-.34,c+half+.34,.015,.29,4.87,5.06,BRICK)
            for u in (c-half-.29,c+half+.29):
                s.box(u-.24,u+.24,.02,.28,.21,8.07,BRICK)
            _grid(s,c-half,c+half,5.06,7.84,.12,24)
            for k in range(11):
                a=c-half+2*k*half/11
                for y in (2.38,3.5):
                    s.panel(a-.034,a+.86,y,y+.068,BRICK,.097)
                if k%3==1:
                    o.quad(STEEL,s.at(a,.48,3.07),s.at(a+.82,.48,3.07),
                           s.at(a+.82,.06,3.5),s.at(a,.06,3.5))
        for ratio in (.041,.34,.66,.959):
            x=ratio*w
            s.box(x-.22,x+.22,0,.36,8.08,8.48,STEEL)
            o.pipe(s.at(x,.245,.32),s.at(x,.245,8.18),.101,STEEL,6)
        # Side bays are estimates, separate from the main name-bearing west portal.
        for j in (.35,.65):_service(s,w*j)
    # Framed entrance, stepped threshold, hanging glass canopy and steel pulls.
    c=west.L/2
    for a,b,n in ((-6.75,-4.59,2),(-3.64,3.64,6),(4.59,6.75,2)):
        _grid(west,c+a,c+b,.48,9.29,.266,n)
    for j in (-1,0,1):
        x=c+2.38*j
        west.panel(x-1.12,x+1.12,.48,3.42,GLASS,.34,.25,.25)
        _grid(west,x-1.12,x+1.12,.48,3.42,.387,2)
        for s in (-1,1):
            u=x+s*.14
            o.pipe(west.at(u,.47,1.2),west.at(u,.47,2.02),.034,STONE,5)
    for j in range(-4,5):
        x=c+1.4*j
        west.box(x-.048,x+.048,.19,3.4,3.53,3.63,FRAME)
    west.panel(c-5.9,c+5.9,3.52,3.69,FRAME,3.356)
    for x in (c-7.26,c+7.26):
        west.box(x-.65,x+.65,.17,.94,.43,1.09,REDLIP)
        west.panel(x-.49,x+.48,1.09,9.35,RED,.751)
    # Rear central service opening with a high strip of glazing.
    c=east.L*.5
    east.box(c-9.3,c+9.3,.01,.14,.2,4.47,BRICK)
    _service(east,c,4.54)
    for s in (-1,1):_service(east,c+s*6.34,3.16)
    east.panel(c-9.3,c+9.3,5.71,8.12,GLASS,.06,1.5,.25)
    _grid(east,c-9.32,c+9.32,5.71,8.13,.11,15)
    o.data['facade_detail']='IMG-05、16 · 弧壳接缝、砖红墙裙、侧面高窗和下悬小窗。侧后门位置及数量按开间推算。'

def _dining(o,edges,h,key):
    front=_choose(edges,(-1,1) if key=='6' else (1,0),25)
    e=h-.53
    mat={'123':SILL,'45':CREAM,'6':WHITE}[key]
    # Cladding joints and slim projected sills follow the source window rhythm.
    for s in edges:
        w=s.L
        s.box(.01,w-.01,.01,.17,e-.41,e-.29,mat)
        if w<7:continue
        n=round(w/3.8)
        for x in (.28,w-.28):s.box(x-.108,x+.108,.01,.22,.24,e-.37,mat)
        levels=3 if key=='45' else 2
        for j in range(1,levels):
            z=.18+(e-.18)*j/levels
            if s is not front:s.box(.13,w-.13,.01,.18,z-.15,z+.03,mat)
        if s is front:continue
        for i in range(1,n,2 if key=='123' else 3):
            x=w*i/n
            s.box(x-.17,x+.17,0,.26,.19,e-.32,mat)
            s.box(x-.25,x+.25,.02,.31,e-.56,e-.34,mat)
        if w<19:continue
        if key=='45':
            x=w*.24
            s.box(x-3.24,x+3.24,.01,.34,.23,e-.41,CREAM)
            for i in range(3):
                z=1.84+i*(e-.18)/3
                s.panel(x-3,x+3,z,z+.93,GLASS,.38,.75,.25)
                _grid(s,x-3,x+3,z,z+.93,.416,6,WHITE)
        if w>=26:
            x=w*.53
            _service(s,x)
            # IMG-08 and IMG-06 show facade utilities. Keep inferred ducts on secondary sides.
            r=w*.79
            for j in (-1,1):
                u=r+.4*j
                s.box(u-.26,u+.26,.035,.6,1.27,e+.39,SILL)
                for k in range(1,int(e/1.5)):
                    s.panel(u-.29,u+.29,1.5*k,1.5*k+.077,STEEL,.624)
            s.box(r-.82,r+.82,.02,.72,e+.17,e+.47,STEEL)
            if key=='123':
                s.panel(.28,w-.28,e-.12,e+.14,'#b16039',.21)
    s=front;c=s.L/2
    if key=='123':
        # IMG-07: suspended, flat entrance canopy, light moulded capitals and a glazed stair.
        for i in (-1,0,1):
            x=c+8.6*i
            _grid(s,x-3.66,x+3.66,.2,3.16,.64,6)
            s.panel(x-3.78,x+3.78,2.78,3.16,'#973d44',.649)
        for i in (-3,-1,1,3):
            x=c+4.18*i
            for z in (.15,2.84):
                s.box(x-.38,x+.38,1.58,2.39,z,z+.33,STONE)
        for i in (-2,-1,0,1,2):
            x=c+i*4.4
            s.box(x-.33,x+.33,.09,.58,3.61,e-.63,STONE)
        s.box(.09,4.76,-.08,1.31,h+.41,h+.62,STEEL)
        for x in (.29,3.09,4.54):s.box(x-.07,x+.07,1.21,1.32,.23,h+.4,FRAME)
    elif key=='45':
        # IMG-08: tall pale-framed front windows beside the steel and glass canopy.
        s.panel(c-12.96,c-5.94,.23,e-.42,'#785352',.053)
        for i in range(3):
            x=c-7.12-2.34*i
            s.box(x-1.08,x+1.08,.01,.15,.22,e-.45,'#785352')
            for z in (1.,4.23,7.46):
                s.panel(x-.78,x+.78,z,z+2.7,GLASS,.19,.25,.25)
                _grid(s,x-.79,x+.79,z,z+2.71,.21,2,WHITE)
        _grid(s,c-4.51,c+4.51,3.82,6.74,.35,6,STEEL)
        for z in (1.8,5.1,8.4):_grid(s,c+5.16,c+12.97,z,z+.78,.21,8,WHITE)
    else:
        # IMG-06: recessed gray-tile panels, split windows, blue sloping fabric awning.
        s.panel(.08,s.L-.08,3.72,e-.43,'#bcbcbe',.105)
        for i in range(13):
            x=s.L*(i+.5)/13
            z=3.98
            s.box(x-1.25,x+1.25,.015,.235,z-.16,6.22,WHITE)
            s.panel(x-1.11,x+1.11,z,6.08,GLASS,.261,.25,.25)
            _grid(s,x-1.12,x+1.12,z,6.1,.32,2)
        _shades(s,c,10.39,3.52,.35,2.18,BLUE,.34)
        for x in (c-7.51,c+7.51):
            o.pipe(s.at(x,.33,.3),s.at(x,.33,e-.25),.091,WHITE)
        _grid(s,c-3.51,c+3.51,.18,3.21,.215,6)
    o.data['facade_detail']={'123':'IMG-07 · 三入口、转角玻璃梯厅和浅柱列','45':'IMG-08 · 竖窗、白砖带、侧窗及外露管道','6':'IMG-06 · 细框灰墙、分格窗、蓝色斜篷'}[key]+'。侧后门窗、管道位置按可见开间估计。'

def decorate_detail(o,g,entry,byid):
    """Called after decorate_life. All parts are above the GIS slab."""
    oid=int(entry['osm_id'])
    h=float(entry['height_m'])
    edges=[Edge(o,a,b) for a,b in segments(g)]
    if oid==GYM:_gymnasium(o,edges,h)
    elif oid in DINING:_dining(o,edges,h,DINING[oid])
