"""Photo-guided upper structures [推断补全]. No footprint is constructed here.
Source of the bases is exclusively 04_build.py and architecture.decorate.
Each dome is its own toggleable glTF node with an OSM parent."""
from meshkit import *
from shapely.ops import nearest_points

ivory='#d7d8da'
cream='#f7fbfe'
brick='#794649'
glass='#395365'
steel='#606d76'

def disk(c,r):
    return Point(c).buffer(r,quad_segs=12)

def shell(host,tag,c,r,base,rise,tint,detail,ribs=16):
    """Surface of revolution fitted to the sourced wall or roof component."""
    x,y=c
    o=Object('dome_'+str(host.data['osm_id'])+'_'+tag,'dome',host.data['source'],
        parent_mesh=host.name, name=host.data['name']+' · '+tag,
        height_source='[推断补全]',vr_url=host.data['vr_url'],
        roof_center=[x,-y],spring_m=base,span_m=2*r,rise_m=rise,
        finish=detail,flags=['[推断补全]'])
    sides=max(32,ribs*2)
    def pt(i,j,extra=0):
        a=tau*i/sides;t=pi*j/24
        return loc((x+(r+extra)*cos(t)*cos(a),y+(r+extra)*cos(t)*sin(a)),base+(rise+extra)*sin(t))
    ribcol={'中央':'#878b8c','主顶':'#233945'}.get(tag,'#a7967f')
    for i in range(sides):
        for j in range(12):
            o.quad(tint,pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1))
            if i%(sides//ribs)==0:
                o.pipe(pt(i,j,.035),pt(i,j+1,.035),min(.135,r*.015),("trim" if tag=="主顶" else ribcol),5)
    apex=base+rise
    lantern=tag=='主顶'
    rad=r*(.125 if lantern else .049)
    o.prism(disk(c,rad),apex-.13,apex+.11,ribcol)
    if lantern:
        for i in range(8):
            a=tau*i/8
            q=x+.88*rad*cos(a),y+.88*rad*sin(a)
            o.pipe(loc(q,apex+.11),loc(q,apex+1.32),.087,cream)
        o.prism(disk(c,rad*1.12),apex+1.31,apex+1.54,ivory)
        apex+=1.54
        # #09: segmented lantern cap with a round crown and fine finial.
        def bulb(i,j):
            t=pi*j/14;angle=tau*i/32
            return loc((x+rad*cos(t)*cos(angle),y+rad*cos(t)*sin(angle)),apex+.77*rad*sin(t))
        for i in range(32):
            for j in range(7):
                o.quad(tint,bulb(i,j),bulb(i+1,j),bulb(i+1,j+1),bulb(i,j+1))
                if i%4==0:o.pipe(bulb(i,j),bulb(i,j+1),.035,ivory,4)
        o.prism(disk(c,rad*.225),apex+rad*.72,apex+rad*.88,ivory)
        o.data['lantern_source']='实拍 09 · 透空灯亭与弧形小穹顶'
    for i in range(0 if lantern else 24):
        def edge(k):return loc((x+rad*cos(tau*k/24),y+rad*sin(tau*k/24)),apex+(.11 if not lantern else 0))
        o.tri(tint,edge(i),edge(i+1),loc(c,apex+rad*.74+.14))
    o.pipe(loc(c,apex+.09),loc(c,apex+max(.92,r*(.32 if lantern else .235))),.055,steel)
    o.data['roof_apex_m']=round(max(v[1] for rows in o.batches.values() for v in rows),3)
    return o

def arch(o,a,b,base,h):
    # A red brick spandrel with a real void under the arch, on the square tower.
    w=length(a,b);r=w*.286;spring=base+h-r-.42
    def pt(t,z):return loc((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])),z)
    for l,u in ((0,.214),(.786,1)):
        o.quad(brick,pt(l,base),pt(u,base),pt(u,base+h),pt(l,base+h))
        o.pipe(pt(l,base),pt(l,base+h),.13,cream)
        o.pipe(pt(u,base),pt(u,spring),.095,cream)
    def arc(i):return .5-.286*cos(i*pi/12),spring+r*sin(i*pi/12)
    for j in range(12):
        l,z=arc(j);u,y=arc(j+1)
        o.quad(brick,pt(l,z),pt(u,y),pt(u,base+h),pt(l,base+h))
        o.pipe(pt(l,z),pt(u,y),.11,cream,5)
    o.pipe(pt(0,spring),pt(.214,spring),.11,ivory)
    o.pipe(pt(.786,spring),pt(1,spring),.11,ivory)

def academy(o,g,roundhall,h):
    """IMG-20/24 and p20-21,31-38. Curved galleries, one shallow cap, four small domes."""
    center=roundhall.centroid;c=np.asarray(center.coords[0]);r=center.distance(roundhall.boundary)
    assert g.covers(roundhall)
    o.data['component_source']='way/770814725'
    o.data['centre_design']='退进玻璃门厅、两层敞廊、米白弧顶、四角塔与侧面平顶拱塔，参照 IMG-20、24 和 PDF 第20、21、31至38页'
    tops=[]
    a,b=max(segments(g.minimum_rotated_rectangle),key=lambda e:length(*e))
    axis=np.subtract(b,a)/length(a,b)
    if axis[0]<0:axis=-axis
    normal=np.array([-axis[1],axis[0]])
    def local(q):return np.array([np.dot(np.subtract(q,c),v) for v in (axis,normal)])
    def xy(x,y):return c+axis*x+normal*y
    def at(x,y,z):return loc(xy(x,y),z)
    def rect(x,y,w,d):return Polygon([xy(i,j) for i,j in [(x,y),(w,y),(w,d),(x,d)]])
    def box(x,y,width,depth,z0,z1,m):
        o.prism(rect(x-width/2,y-depth/2,x+width/2,y+depth/2),z0,z1,m)
    # The surveyed inner wing corners locate the tower axes. Anchor their street
    # faces near the corresponding parapet edges rather than deep inside the roof.
    pts=[local(p) for p in list(g.exterior.coords)[:-1]]
    anchors={}
    for sy in (1,-1):
        for sx in (1,-1):
            anchors[sx,sy]=min((p for p in pts if sx*p[0]>.72*r and sy*p[1]>1.18*r),key=lambda p:abs(p[0]))
    lx=min(anchors[-1,k][0] for k in (-1,1))
    rx=max(anchors[1,k][0] for k in (-1,1))
    mid=(lx+rx)/2; half=(rx-lx)/2
    void=rect(lx,-2*r,rx,2*r).union(roundhall)
    # Constrain the light well to the mapped circular opening.
    wings=g.difference(void)
    from photo_dec import east_room,lab,grid
    wing_parts=list(parts(wings))
    east=max(wing_parts,key=lambda g:g.centroid.x)
    wings=sh.union_all([east_room(o,p) if p is east else p for p in wing_parts])
    o.sides(wings,0,.8,'paving')
    o.sides(wings,.8,h-.7,'academy',5)
    o.prism(wings,h-.7,h-.54,'#939799')
    o.prism(wings.difference(wings.buffer(-.42,join_style='mitre')),h-.54,h,ivory)
    surface=g.intersection(void)
    o.cap(surface,.123,'paving')
    warm='#ede2d1'; trim='#694549'; stone='#c3b8ad'
    foliage=['#20472e','#2c5836','#32663e','#255138','#427744']
    randomizer=random.Random(10691911)
    def leaves(a,b,thick=.32,amount=1):
        # Broken ivy edges, predominantly horizontal growth along the concrete lips.
        n=max(3,round(np.linalg.norm(np.subtract(a,b))/.17))
        for i in range(n):
            if randomizer.random()>amount:continue
            x,z,y=np.add(a,np.subtract(b,a)*(i+.5)/n)
            rad=thick*randomizer.uniform(.42,1.25)
            z+=randomizer.uniform(-.48,.48)*rad
            m=randomizer.choice(foliage)
            p=np.array([x,z,y])+[randomizer.uniform(-.12,.12),0,randomizer.uniform(-.11,.11)]
            for s in (-1,1):
                v=np.array([rad*.77,.02,s*rad*.54])
                o.quad(m,p+[0,rad,0],p+v,p-[.05,rad*1.2,0],p-v)
    # Broad curved edge beams and railings follow the outer measured arc. The arc
    # is interpolated between the wing returns for a continuous curved fascia.
    decks=(4.08,8.08,12.08,16.08)
    band=surface.difference(roundhall)
    for z in decks:
        o.prism(band,z-.59,z,warm)
        o.cap(band,z-.59,stone,down=True)
        for p,q in segments(roundhall):
            o.pipe(loc(p,z+.9),loc(q,z+.9),.055,cream,5)
            o.pipe(loc(p,z),loc(p,z+.9),.066,cream,5)
            if z!=decks[-1]:o.pipe(loc(p,z),loc(p,z+3.43),.19,warm,6)
            for i in range(1,10):
                v=np.add(p,np.subtract(q,p)*i/10)
                o.pipe(loc(v,z),loc(v,z+.9),.025,ivory,4)
    # Photos p20/21,31-34 reveal a shallow ribbed cap inside the gallery.
    # Use the mapped rotunda for its axis. Keep both surveyed courtyards open.
    R=min(r*1.085,center.distance(g.boundary)-.36)
    base=17.21;rise=5.15
    canopy=Object('dome_'+str(o.data['osm_id'])+'_中央','dome',o.data['source'],
        parent_mesh=o.name,name=o.data['name']+' · 中央弧顶',height_source='[推断补全]',
        vr_url=o.data['vr_url'],roof_center=[c[0],-c[1]],spring_m=base,span_m=2*R,
        rise_m=rise,finish='米白色分肋弧顶与细尖针',flags=['[推断补全]'])
    canopy.prism(disk(c,R-.36).difference(roundhall),16.03,base-.22,'#c2b59f')
    canopy.prism(disk(c,R+.11).difference(roundhall),base-.22,base,'#a79988')
    # A circular segment, not a hemisphere. Each seam follows a meridian.
    sphere=(R*R+rise*rise)/(2*rise)
    apex=base+rise
    def polar(k,rad,z):
        a=tau*k/96
        return at(rad*cos(a),rad*sin(a),z)
    def roofpt(k,j):
        rad=R*(1-j/12)
        return polar(k,rad,apex-sphere+sqrt(sphere*sphere-rad*rad))
    for k in range(96):
        for j in range(12):
            a,b=roofpt(k,j),roofpt(k+1,j)
            if j==11:canopy.tri('#ded3bf',a,b,loc(c,apex))
            else:canopy.quad('#ded3bf',a,b,roofpt(k+1,j+1),roofpt(k,j+1))
            if not k%2:canopy.pipe(a,roofpt(k,j+1),.047,'#978c78',5)
    profile=[(1.10,-.09),(.84,.51),(.84,.72),(.57,.85),(.50,1.37),(.32,1.59),(.22,2.12),(.067,4.34)]
    for (v,z),(w,t) in zip(profile,profile[1:]):
        for k in range(0,96,6):
            canopy.quad('#a49c8f',polar(k,v,apex+z),polar(k+6,v,apex+z),
                        polar(k+6,w,apex+t),polar(k,w,apex+t))
    canopy.pipe(loc(c,apex+4.30),loc(c,apex+4.98),.048,steel,6)
    canopy.data['roof_apex_m']=round(apex+4.98,3)
    tops.append(canopy)
    # Continuous tower shafts carry the dark red arched upper stages. All four
    # dome bases remain within their original wing polygons.
    for index,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        corner=anchors[sx,sy]
        hh=r*.207
        tx=(lx if sx<0 else rx)+sx*(hh+.16)
        ty=corner[1]-sy*(hh+.22)
        while hh>2:
            sq=rect(tx-hh,ty-hh,tx+hh,ty+hh)
            if wings.covers(sq):break
            hh-=.045
        assert wings.covers(sq) and sq.disjoint(roundhall)
        # The white tower walls and brick reveals widen the shafts beneath the arches.
        o.prism(sq,h-.57,h+2.13,warm)
        o.prism(sq.buffer(.155,join_style='mitre'),h+2.13,h+2.31,cream)
        for p,q in segments(sq):arch(o,p,q,h+2.31,3.78)
        o.prism(sq,h+6.09,h+6.86,warm)
        o.prism(sq.buffer(.18,join_style='mitre'),h+6.86,h+7.09,ivory)
        for ortho in (0,1):
            # visible sides of tower shafts, with recessed sash and stone sill
            plane=corner[1]*sy+.24 if not ortho else -(lx if sx<0 else rx)*sx+.28
            def face(x,d,z):
                return at(tx+x,sy*(plane+d),z) if not ortho else at(-sx*(plane+d),ty+x,z)
            def panel(a,b,z,t,d,color):
                o.quad(color,face(a,d,z),face(b,d,z),face(b,d,t),face(a,d,t))
            panel(-hh,hh,.08,h,.01,brick)
            panel(-hh*.59,hh*.59,.08,h,.04,warm)
            for j in range(5):
                z=.88+j*3.65
                l=hh*(.52 if j!=2 else .84)
                panel(-l,l,z,z+2.57,.10,glass)
                for i in range(4):
                    x=l*(i/1.5-1)
                    o.pipe(face(x,.16,z),face(x,.16,z+2.57),.055,cream,4)
                for y in [z,z+1.73,z+2.57]:
                    o.pipe(face(-l,.16,y),face(l,.16,y),.056,cream,4)
            panel(-hh,hh,h-.12,h+2.11,.01,warm)
            # Stone trim and a fanlight on the central bay of the tower.
            span=hh*.84
            for j in range(14):
                a,b=pi*j/14,pi*(j+1)/14
                def fan(t):return face(span*cos(t),.195,10.72+1.27*sin(t))
                o.tri(glass,fan(a),fan(b),face(0,.195,10.69))
                o.pipe(fan(a),fan(b),.087,warm,4)
                if j%3==1:o.pipe(face(0,.213,10.67),fan(a),.05,cream,4)
            panel(-hh*.54,hh*.54,h+1.66,h+2.94,.12,ivory)
            for x in [-hh,hh]:
                o.pipe(face(x,.1,0),face(x,.1,h+2.12),.115,warm,4)
            vines=[(-sx*.82,16),(sx*.74,18.5),(-sx*.49,8.5)]
            for q,t in vines:
                a=face(hh*q,.39,.15);b=face(hh*q,.39,t)
                o.pipe(a,b,.23,foliage[3],5);leaves(a,b,.51)
            for j in (0,1,2,4):
                a=face(-hh,.4,3.77+j*3.62);b=face(hh,.4,3.8+j*3.62)
                leaves(a,b,.46,.91)
        p=xy(tx,ty);rt=hh*.95
        for i in range(8):
            t=i*tau/8;col=xy(tx+.83*hh*cos(t),ty+.83*hh*sin(t))
            o.pipe(loc(col,h+7.09),loc(col,h+8.28),.129,warm,7)
        o.prism(disk(p,rt*1.06),h+8.25,h+8.51,steel)
        tops.append(shell(o,'角塔'+str(index+1),p,rt,h+8.51,.79*rt,'#f4edd0','浅色角塔分肋小顶',8))
    for s in (1,-1):
        peak=max(p[1]*s for p in pts if abs(p[0])<r*.52)
        def arc(x):return s*(peak+.21-5.04*((x-mid)/half)**2)
        def AP(x,extra,z):return at(x,arc(x)+s*extra,z)
        def ribbon(x1,x2,y1,y2,z,t,m):
            o.quad(m,AP(x1,y1,z),AP(x2,y1,z),AP(x2,y2,t),AP(x1,y2,t))
        def sash(x1,x2,z,t,d):
            ribbon(x1,x2,d,d,z,t,'#2d4147')
            for j in range(5):
                x=x1+(x2-x1)*j/4
                o.pipe(AP(x,d+.04,z),AP(x,d+.04,t),.051,ivory,4)
            for y in (z,t-.82,t):
                o.pipe(AP(x1,d+.04,y),AP(x2,d+.04,y),.057,ivory,4)
        # Recessed ground and main level entrance, set under the upper galleries.
        for i in range(8):
            xa=lx+i*half/4;xb=xa+half/4
            ribbon(xa,xb,-2.04,-2.04,.09,7.52,stone)
            for z in [.23,4.1]:sash(xa+.15,xb-.15,z,z+3.08,-1.92)
            box(xa,arc(xa)-s*1.8,.36,.57,0,7.63,warm)
            if abs((xa+xb)/2-mid)>half*.57:
                ribbon(xa,xb,-3.43,-3.43,8.03,15.51,warm)
                for z in [8.08,12.08]:sash(xa+.17,xb-.17,z+.21,z+3.12,-3.32)
        # More deeply set double doors and warm piers at the top of the split stair.
        if s==1:
            for x in (mid-4.28,mid,mid+4.28):
                box(x,arc(x)-1.48,.73,.67,4.08,7.56,warm)
                box(x,arc(x)-1.4,.85,.74,7.32,7.57,ivory)
            for x in (mid-2.17,mid+2.17):
                box(x,arc(x)-1.48,3.45,.27,4.08,6.84,'#22373d')
                for offset in [-1.72,0,1.72]:
                    box(x+offset,arc(x)-1.32,.105,.14,4.08,6.85,cream)
                box(x,arc(x)-1.32,3.49,.14,6.73,6.84,cream)
                for offset in (-.18,.18):box(x+offset,arc(x)-1.23,.056,.12,5.04,5.54,ivory)
        for j,z in enumerate(decks):
            for i in range(48):
                a=lx+2*half*i/48;b=lx+2*half*(i+1)/48
                # Return the lip far enough through the source polygon facets.
                ribbon(a,b,-2.29,.62,z+.018,z+.018,warm)
                ribbon(a,b,-2.29,.62,z-.604,z-.604,stone)
                ribbon(a,b,.62,.62,z-.604,z+.018,warm)
                ribbon(a,b,.64,.64,z-.105,z+.12,trim if j==3 else ivory)
                if j==3:
                    ribbon(a,b,.65,.65,z+.12,z+.25,'#553a3d')
                    if abs((a+b)/2-mid)<2.19 or abs((a+b)/2-mid)>.84*half:
                        leaves(AP(a,.75,z-.47),AP(b,.75,z-.47),.33,.89)
                    continue
                if j==0 and s==1 and abs((a+b)/2-mid)<half*.47:continue
                for y,rad in [(z+.158,.046),(z+.963,.061)]:
                    o.pipe(AP(a,.42,y),AP(b,.42,y),rad,cream,5)
                for t in (0,.33,.66):
                    x=a+(b-a)*t
                    o.pipe(AP(x,.42,z+.07),AP(x,.42,z+.96),.021 if t else .043,cream,4)
                if j in (0,1,2):
                    o.pipe(AP(a,.72,z-.31),AP(b,.72,z-.31),.26,foliage[3],5)
                    leaves(AP(a,.89,z-.31),AP(b,.89,z-.31),.4 if j!=2 else .3)
                    if randomizer.random()<.34:
                        l=randomizer.uniform(.52,1.31)
                        o.pipe(AP(b,.83,z-.37),AP(b-.09,.86,z-l),.053,foliage[1],4)
        for q in [-.955,-.73,-.27,.27,.73,.955]:
            x=mid+q*half;yy=arc(x)
            box(x,yy,.58,.69,0,15.71,warm)
            for j,z in enumerate(decks):
                box(x,yy,.79,.94,z-.86,z-.57,ivory)
            a=AP(x,.43,.18);b=AP(x,.43,15.72 if abs(q)>.86 else 12.15)
            o.pipe(a,b,.27,foliage[0],5);leaves(a,b,.49)
            if abs(q)<.32:box(x,yy,.78,.81,12.1,15.58,cream)
        # The cornice is closed where the curved edge returns to the corner towers.
        for x in (lx,rx):
            for z in decks:
                o.quad(warm,AP(x,-2.29,z-.604),AP(x,.62,z-.604),AP(x,.62,z+.018),AP(x,-2.29,z+.018))
    # The lettering sits above the dark top cornice, held by its visible supports.
    d=max(p[1] for p in pts if abs(p[0])<.55*r)+.21
    from campus_halls import Face
    w=half*.455
    support=rect(mid-w*1.1,d-1.85,mid+w*1.1,d+.47)
    o.prism(support,15.78,16.12,trim)
    o.cap(support,15.78,stone,down=True)
    label=Face(o,xy(mid+w,d+.29),xy(mid-w,d+.29))
    letters=[.485*w*i for i in (-1.5,-.5,.5,1.5)]
    label.glyphs('忠孝大楼',letters,16.65,2.36)
    for x in letters:
        label.line((x,16.17,-1.56),(x,18.59,.03),.036,steel,4)
    label.line((-w,16.58,.075),(w,16.58,.075),.052,steel,4)
    # The photographed end elevation (p35-38) has open arches with flat
    # copings. Use the straight end wall on each wing, stopping at the rotunda.
    def panes(face,x,w,z,t,d,m=glass):
        face.quad(x-w/2,x+w/2,z,t,d,m)
        for j in range(5):
            u=x+w*(j/4-.5)
            face.line((u,z,d+.036),(u,t,d+.036),.052,ivory,4)
        for v in (z,t-.68,t):
            face.line((x-w/2,v,d+.04),(x+w/2,v,d+.04),.053,ivory,4)
    for sx in (-1,1):
        p,q=max(((a,b) for a,b in segments(g) if sx*local(a)[0]>3.5*r
                  and sx*(local(b)[1]-local(a)[1])>r and abs(local(b)[0]-local(a)[0])<1),key=lambda e:length(*e))
        end=Face(o,p,q)
        hh=4.01 if sx<0 else 3.47
        ext=end.L/2
        inner=ext-2*hh-.37
        for side in (-1,1):
            tx=side*(inner+hh)
            sq=Polygon([end.p(tx+x,y) for x,y in
                       [(-hh,-.28),(hh,-.28),(hh,-2*hh-.28),(-hh,-2*hh-.28)]])
            assert wings.covers(sq)
            o.prism(sq,h-.57,h+1.49,warm)
            for a,b in segments(sq):
                arch(o,a,b,h+1.49,3.65)
                upper=Face(o,a,b)
                for x in [-hh+.18,hh-.18]:
                    upper.box(x-.18,x+.18,h+1.46,h+5.18,.064,warm,-.15)
                upper.box(-1.87,1.87,h+.87,h+2.09,.47,warm,-.18)
                upper.box(-1.98,1.98,h+.76,h+.91,.53,stone,-.18)
                upper.box(-1.95,1.95,h+2.08,h+2.17,.52,ivory,-.18)
                upper.box(-.13,.13,h+4.61,h+5.12,.17,warm,-.09)
            o.prism(sq,h+5.14,h+5.85,warm)
            o.cap(sq,h+5.14,stone,down=True)
            o.prism(sq.buffer(.21,join_style='mitre'),h+5.85,h+6.13,ivory)
            o.cap(sq,h+6.14,'#797878')
            # Carry the red return and ivory window grids down both faces.
            for facade in [Face(o,end.p(tx-hh,0),end.p(tx+hh,0)),
                           Face(o,end.p(side*ext,-hh+side*hh),end.p(side*ext,-hh-side*hh))]:
                facade.box(-hh,hh,.21,h-.64,.27,'#674444',-.09)
                facade.box(-hh,hh,h-.64,h+1.46,.29,warm,-.45)
                for j in range(5):
                    if sx>0:panes(facade,0,4.45,.98+3.63*j,2.95+3.63*j,.31)
                    else:
                        for k in (-1,1):
                            x=k*1.39;z=1.09+3.62*j
                            grid(facade,x,2.29,z,z+1.46,.33,3,1,'#577475')
                            for y in [z-.09,z+1.46]:facade.box(x-1.23,x+1.23,y,y+.095,.49,warm,.23)
                facade.box(-.12,.12,.22,h+1.46,.46,stone,.25)
                for x in (-hh+.38,hh-.38):
                    leaves(facade.vtx(x,.33,.51),facade.vtx(x,h-3.7,.51),.61,.89)
        if sx<0:
            lab(end,inner,h)
            continue
        end.box(-inner,inner,h+1.79,h+2.33,-.7,'#403b3a',-1.42)
        for x in (-inner+.25,-inner*.38,inner*.38,inner-.25):
            end.box(x-.21,x+.21,h-.56,h+1.79,-.82,warm,-1.35)
        end.box(-inner,inner,.19,h-.39,.19,warm,-.13)
        span=inner*.67
        for sign in (-1,1):
            x=sign*(inner+span)/2
            for j in range(5):panes(end,x,inner-span-.32,.48+3.65*j,3.94+3.65*j,.28)
        panes(end,0,2*span-.31,.19,3.92,.24,'#22363c')
        end.box(-span,span,3.89,4.25,2.34,ivory,.11)
        end.box(-span,span,4.25,5.78,.6,cream,.12)
        for j in range(3):
            panes(end,(j-1)*span*.64,span*.62,5.84,11.58,.26,'#61777b')
            for z in (12.79,16.26):panes(end,(j-1)*span*.64,span*.62,z,z+1.79,.27)
    # Dark lintels join the small roof piers over the long classroom elevations.
    for p,q in segments(g):
        if length(p,q)<2.5*r or abs(local(p)[1])<1.21*r:continue
        fac=Face(o,p,q)
        L=fac.L/2-6.98
        fac.box(-L,L,h+1.74,h+2.28,-1.02,'#403b3a',-1.68)
        for x in np.linspace(-L+.27,L-.27,max(4,round(L/4.4))):
            fac.box(x-.18,x+.18,h-.56,h+1.74,-1.18,warm,-1.54)
    # Landing and split stair. The planted beds follow each step's rise.
    landing=rect(mid-half*.53,d-2.65,mid+half*.53,d+1.14).difference(band)
    o.prism(landing,3.44,4.08,ivory)
    o.cap(landing,3.44,ivory,down=True)
    for j in range(22):
        y=d+9.5-j*.392;lev=(j+1)*4.08/22
        gap=half*(.107-.046*j/21)
        width=half*(.48-.044*j/21)
        for i in (-1,1):
            o.prism(rect(mid+i*gap,y-.393,mid+i*width,y),0,lev,'#b9aba5')
            o.pipe(at(mid+i*gap,y,lev),at(mid+i*width,y,lev),.023,'#756965',4)
            box(mid+i*(width+.14),y-.196,.31,.395,0,lev+.32,warm)
            box(mid+i*(width+1.73),y-.19,2.86,.395,0,lev+.18,stone)
        box(mid,y-.195,2*gap,.392,0,lev+.12,stone)
    for i in range(6):
        y=d+8.73-i*1.43;z=(i+.85)*4.08/6
        box(mid,y,half*(.205-.018*i),1.49,z-.79 if i else .12,z+.43,'#627c32' if i%2 else '#546d37')
        for s in (-1,1):
            box(mid+s*half*(.58-.007*i),y,2.72,1.52,max(.12,z-.8),z+.57,'#864953' if i%3!=1 else '#5b773a')
    o.cap(rect(mid-13.5,d+9.3,mid+13.5,d+23.65),.041,'paving',4.4)
    # Side planting at the entrance hides the structural stair returns.
    for s in (-1,1):
        for k in range(8):
            x=mid+s*(half*.66+1.23*(k%4))
            y=d-2.4+2.34*(k//4)
            for j in range(3):
                z=1.08+.49*j
                start=at(x-.74,y,z)
                end=at(x+.72,y,z)
                leaves(start,end,1.02-.12*j)
    return tops

def library(o,g,h,eave):
    # Find the central facade on the plaza side from oriented OSM edges.
    front=[(p,q) for p,q in segments(g) if q[1]>p[1] and q[0]<p[0]]
    a,b=max(front,key=lambda e:length(*e));l=length(a,b)
    def facade(p,q):
        along=np.subtract(q,p)
        normal=np.array([along[1],-along[0]])/length(p,q)
        return lambda t,d,z:loc(p+t*along+normal*d,z)
    face=facade(a,b)
    def band(t,u,z,w,d,m,units=1):
        o.quad(m,face(t,d,z),face(u,d,z),face(u,d,w),face(t,d,w),units,1)
    band(0,1,1,h,.16,ivory)
    band(.15,.85,4.06,eave-2.25,.19,'gym',2.25)
    band(.405,.595,4.06,7.95,.28,glass)
    for z in (4.06,8.1,12.66,17.21):
        band(.11,.89,z,z+.48,.34,cream)
    band(.1,.90,eave-2.11,h-.96,.92,'paving',8)
    band(.314,.686,eave-1.66,h-1.35,.99,'library_name')
    for i in range(2):
        j=.1+i*.79
        band(j-.05*(i==1),j+.05*(i==0),4,eave-2.1,.73,cream)
    for z in (4.08,eave-2.21,h-.9):
        o.pipe(face(.09,1,z),face(.91,1,z),.21,'trim')
    for j in range(4):
        t=.304+.392*j/3
        o.pipe(face(t,.83,4.06),face(t,.83,eave-2.25),.64,cream,16)
        o.pipe(face(t,1.47,4.42),face(t,1.47,eave-2.55),.093,'trim')
        for z in (4.06,eave-2.95):
            o.pipe(face(t,.83,z),face(t,.83,z+.7),.87,ivory,14)
    # Stair relief stays on the entrance wall, without adding a footprint or plaza.
    for i in range(23):
        z=.17+i*.17;d=1+(23-i)*.356
        bottom=0 if i==0 else z
        band(.225,.775,bottom,z+.17,d,'#c0bbb2')
        o.quad(cream,face(.225,d,z+.17),face(.775,d,z+.17),face(.775,d-.356,z+.17),face(.225,d-.356,z+.17))
        for t in (.225,.775):
            o.quad(ivory,face(t,1,bottom),face(t,d,bottom),face(t,d,z+.17),face(t,1,z+.17))
            o.pipe(face(t,d,z+.33),face(t,d-.356,z+.50),.21,ivory,8)
    # White dormers on the two measured wing edges, gables and mullions.
    for p,q in front:
        if p==a or length(p,q)<l*.6:continue
        pt=facade(p,q)
        o.quad(ivory,pt(0,.33,1.02),pt(1,.33,1.02),pt(1,.33,8.47),pt(0,.33,8.47))
        o.pipe(pt(0,.48,eave),pt(1,.48,eave),.16,'trim')
        o.pipe(pt(0,.36,8.61),pt(1,.36,8.61),.24,cream)
        for k in range(5):
            mid=(k+.5)/5
            def frame(i,base=False):
                return pt(mid-.084*cos(i*pi/16),.4,1.23 if base else 4.98+2.59*sin(i*pi/16))
            for i in range(16):
                o.quad(glass,frame(i,True),frame(i+1,True),frame(i+1),frame(i))
                o.pipe(frame(i),frame(i+1),.17,cream,5)
            for i in (0,5,8,11,16):o.pipe(frame(i,True),frame(i),.079,cream,5)
            o.pipe(frame(0),frame(16),.16,cream)
        for k in range(8):
            mid=(k+.5)/8;left=mid-.032;right=mid+.032
            z=eave+.15;top=z+2.52
            def rect(i,j,y,w,d,mat):o.quad(mat,pt(i,d,y),pt(j,d,y),pt(j,d,w),pt(i,d,w))
            rect(left,right,z,top,-.23,cream)
            rect(left+.005,right-.005,z+.17,top-.12,-.19,glass)
            rect(mid-.0013,mid+.0013,z+.17,top-.12,-.16,cream)
            o.tri(cream,pt(left,-.23,top),pt(right,-.23,top),pt(mid,-.23,top+.67))
            for t in (left,right):
                o.quad('#ddd8cb',pt(t,-.23,z),pt(t,-.23,top),pt(t,-6,top),pt(t,-6,z))
                o.quad(steel,pt(t,-.29,top),pt(mid,-.29,top+.67),pt(mid,-6,top+.67),pt(t,-6,top))
    # Project the maximal inscribed-circle centre onto the front wall's normal.
    mic=sh.maximum_inscribed_circle(g,tolerance=.07)
    u=np.subtract(b,a)/l
    c0=np.asarray(mic.coords[0]);c=tuple(c0+u*np.dot((np.add(a,b)/2-c0),u))
    radius=min(Point(c).distance(g.boundary)*.67,l*.219)
    base=disk(c,radius*1.24)
    assert g.covers(base)
    o.prism(base,h-.15,h+1.93,'library')
    o.prism(base.buffer(.18),h+1.93,h+2.2,ivory)
    drum=disk(c,radius*1.045)
    o.prism(drum,h+2.2,h+7.33,cream)
    for i in range(20):
        def radial(t,z,d=1.049):
            a=t*tau/20
            return loc((c[0]+d*radius*cos(a),c[1]+d*radius*sin(a)),h+z)
        o.pipe(radial(i-.5,2.2),radial(i-.5,6.98),.154,ivory,7)
        for j in range(6):
            def head(k):return radial(i-.165*cos(pi*k/6),4.67+.56*sin(pi*k/6))
            o.quad(glass,radial(i-.165*cos(pi*j/6),2.55),radial(i-.165*cos(pi*(j+1)/6),2.55),head(j+1),head(j))
    for z in (5.77,6.04,7.2):o.prism(drum.buffer(.2),h+z,h+z+.145,ivory)
    for z in (2.15,7.24):
        for p,q in segments(drum.buffer(.22)):
            o.pipe(loc(p,h+z),loc(q,h+z),.107,'trim')
    return [shell(o,'主顶',c,radius,h+7.345,radius*.819,'#5b738c','深青灰肋顶与灯亭',16)]
