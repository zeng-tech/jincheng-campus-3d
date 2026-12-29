"""User-approved independent reference, excluded from both GeoJSON and building count."""
from meshkit import *
from pyproj import Transformer
from textures import _facade,_WALL

red='#af574c'
limestone='#c3d2d7'
pale='#e2e4e1'
shadow='#823b34'
roof='#526775'
def reference_textures():
    _WALL['zh_window']=(red,'#ca715e','#302e2e',69,5,117,2)
    _WALL['zh_base']=(limestone,'#dfe4e0','#404852',61,10,117,2)
    textures={k:_facade(k,4310+i) for i,k in enumerate(('zh_window','zh_base'))}
    return textures

def reference(byid):
    # Coordinates read on a 3x enlarged 300px crop with top left at 790,550.
    # World Imagery export preserves aspect ratio using the larger projected span.
    ll=Transformer.from_crs(4326,3857,always_xy=True)
    xy=Transformer.from_crs(3857,read('data/projection.json')['proj'],always_xy=True)
    bbox=[103.94138,30.722526,103.95558,30.734794]
    x,y=ll.transform(bbox[0],bbox[3]);X,Y=ll.transform(bbox[2],bbox[1])
    step=max(X-x,y-Y)/1650
    def en(u,v):
        return np.array(xy.transform((X+x)/2+step*(790+u/3-825),(y+Y)/2-step*(550+v/3-825)))
    # In reading order around the parapet and across the two satellite wings
    trace=[[(260,450),(260,529),(435,700),(512,700),(576,636),(528,590),(513,598),(420,598),(370,550),(370,440),(380,426),(328,390)],
           [(344,365),(472,241),(520,287),(389,414)],[(545,566),(669,446),(720,490),(594,611)],
           [(518,218),(574,164),(814,403),(765,456)]]
    plots=[Polygon([en(*pt) for pt in ring]) for ring in trace]
    pf,pl,pr,pb=[list(p.exterior.coords) for p in plots]
    c=(np.add(pf[1],pf[2]))/2
    u=np.subtract(pf[2],pf[1])/length(pf[2],pf[1])
    v=np.array([-u[1],u[0]])
    def pos(w,d):return c+w*u+d*v
    def at(w,d,z):return loc(pos(w,d),z)
    def block(a,b,y,j):return Polygon([pos(a,y),pos(b,y),pos(b,j),pos(a,j)])
    width=length(pf[2],pf[1])/2
    half=width*.214
    leg=max(np.dot(q-c,u) for q in pr)
    chamfer=np.dot(pf[3]-c,v)
    depth=np.mean([np.dot(q-c,v) for q in [pf[7],pf[8]]])
    mid0,mid1=np.mean([np.dot(q-c,v) for q in [pl[0],pr[0]]]),np.mean([np.dot(q-c,v) for q in [pl[1],pr[1]]])
    inset=np.mean([abs(np.dot(q-c,u)) for q in [pl[2],pr[1]]])
    neck=np.dot(pf[4]-c,v)
    rear0,rear1=np.mean([np.dot(q-c,v) for q in [pb[0],pb[3]]]),np.mean([np.dot(q-c,v) for q in [pb[1],pb[2]]])
    # The imagery outlines discrete roof heights. The user confirms a single
    # building. The two wings continue across each apparent break in the roof.
    # Boolean operations in the local frame share exactly the same junction nodes.
    endL,endR=min(np.dot(q-c,u) for q in pb),max(np.dot(q-c,u) for q in pb)
    front_plan=Polygon([(-leg,chamfer),(-width,0),(width,0),(leg,chamfer),
        (leg,neck),(inset,neck),(.31*width,depth),(-.31*width,depth),(-inset,neck),(-leg,neck)])
    wing_plans=[Polygon([(-leg,neck),(-inset,neck),(-inset,rear0),(endL,rear0),(-leg,mid1)]),
                sh.box(inset,neck,leg,rear0)]
    rear_plan=sh.box(endL,rear0,endR,rear1)
    opening=Polygon([(-half*2.22,-.1),(half*2.22,-.1),(half,depth+.1),(-half,depth+.1)])
    upper_plan=sh.union_all([*wing_plans,rear_plan])
    ring_plan=front_plan.union(upper_plan)
    lower_plan=ring_plan.difference(opening)
    def world(plan):
        return sh.transform(plan,lambda a:c+a[:,:1]*u+a[:,1:]*v)
    front,rear,upper,ring,lower=map(world,[front_plan,rear_plan,upper_plan,ring_plan,lower_plan])
    wings=[world(w) for w in wing_plans]
    site=ring.convex_hull
    # The ground plan is a connected U around the court. The floor spanning the
    # entrance closes the ring. Reject hairline joints and a blocked passage.
    joints=[w.intersection(q).length for w in wing_plans for q in (front_plan,rear_plan)]
    assert min(joints)>8
    for section,voids in [(lower,0),(ring,1),(upper,0),(rear,0)]:
        assert section.is_valid and section.geom_type=='Polygon' and len(section.interiors)==voids
        assert section.buffer(-2).geom_type=='Polygon' and not section.buffer(-2).is_empty
    assert lower.disjoint(LineString([pos(0,-1),pos(0,rear0-1)]))
    assert ring.contains(LineString([pos(0,1),pos(0,depth-1)]))
    assert Polygon(ring.interiors[0]).contains(Point(en(540,390)))
    connections=dict(ground_parts=len(list(parts(lower))),overpass_parts=len(list(parts(ring))),
        upper_courtyards=len(ring.interiors),
        joint_widths_m=[round(a,2) for a in joints],court_area_m2=round(Polygon(ring.interiors[0]).area,2),
        former_roof_gaps_m=[round(float(mid0-neck),2),round(float(rear0-mid1),2)],
        method='依据现场反馈连续围合。两翼依相邻外墙延伸至门楼和后楼，转接处宽度与层高按实拍和影像估计。')
    assert byid['way/612460513'].covers(site)
    for key in read('docs/audit.json')['entries']:
        assert not site.intersects(byid[key]),key
    plaza=en(293,637);pool=en(540,390)
    notes=dict(source='Esri World Imagery · 1650 × 1650 · see 逐栋复原施工单.md',bbox=bbox,crs='EPSG:3857',
        crop=[790,550,300,300],magnification=3,roof_readings=trace,circles=[[293,637],[540,390]],
        front_mid_EN_m=c.tolist(),azimuth_deg=degrees(atan2(-v[0],-v[1]))%360,
        check_gym_corner_difference_m=round(length(en(704,667),min(byid['way/770814068'].exterior.coords,key=lambda t:length(t,en(704,667)))),2),
        continuity=connections,
        limits='屋面取点投影后按主轴归正。楼檐、影像偏移、视差均影响估计，不代表地面轮廓。')
    (root/'docs/reference.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2),encoding='utf8')
    o=Object('ref_zhishan','reference','ref/1607',catalog_id='Z1',name='至善大楼',function='独立参考层',radius=72,
        height_m=34.2,levels=9,confidence='外观高，定位中',height_source='[默认层高补全]',evidence='IMG-01、07、16 · VID-07 · 定位影像',
        flags=['[推断补全]','[独立参考层]','[按正面/侧面立面规律补全]'],finish='门楼经两翼连续接入后楼，围合内院。前楼约五层，侧翼约六层，后楼约九层。无独立 GIS 基底。',continuity=connections,
        center=[site.centroid.x,-site.centroid.y],entrance=[c[0],-c[1]],front_deg=notes['azimuth_deg'])
    disk=Point(plaza).buffer(length(plaza,en(325,637)),32)
    reflect=Point(pool).buffer(length(pool,en(560,390)),32)
    # Keep the circular entrance paving clear of the adjacent 8 m display road.
    curb=byid['way/612460514'].buffer(4.15)
    apron=disk.buffer(10).union(front).convex_hull.difference(curb)
    o.cap(apron,.14,'paving')
    for dist in [1.2,3.4,5.65]:
        o.cap(disk.buffer(dist).difference(disk.buffer(dist-.56)),.15,'#969e9e')
    o.prism(disk,.14,.31,'#d7d7cf');o.cap(disk.buffer(-.33),.32,'#779242')
    o.cap(site,.145,'paving')
    # The court retains its circular pool, axial walk and a cross walk (IMG-01).
    cross=np.dot(pool-c,v)
    yard=Polygon(ring.interiors[0]).buffer(-3.3).difference(reflect.buffer(2))
    for i in (-1,1):
        for d,e in [(depth+5,cross-3),(cross+3,rear0-7)]:
            bed=block(4*i,(inset-4)*i,d,e).intersection(yard)
            o.cap(bed,.16,'lawn',21)
            hedge=bed.buffer(-.38).difference(bed.buffer(-.76))
            o.prism(hedge,.18,.54,'#57703b')
            o.cap(bed.difference(bed.buffer(-.18)),.17,'#c9c8bd')
    from outdoors import _blob
    for x,d,b in [(inset*.54,depth+12,1),(-inset*.55,rear0-13,.78)]:
        t=pos(x,d)
        if not yard.contains(Point(t)):continue
        o.pipe(loc(t,.17),loc(t,4.3*b),.14,'#57483a')
        for k,m in enumerate(['#365837','#477040','#5f8045','#48713f']):
            _blob(o,m,at(x+b*cos(k*2),d+b*sin(k*2),b*(4.3+.52*k)),[1.9*b,2*b,1.9*b],1)
    o.prism(reflect,.145,.49,limestone)
    o.prism(reflect.buffer(-.28),.49,.53,'#2c3842')
    o.cap(reflect.buffer(-.48),.54,'#395365')
    for i in range(2):
        side=1-2*i
        for j in range(6):
            t=(j+.5)/6
            w=side*half*(2.22-1.22*t)
            pier=block(w-1.08,w+1.08,depth*t-.86,depth*t+.86)
            o.prism(pier,.14,4.21,limestone)
            o.prism(pier,4.21,15.6,red)
    def elevation(g,z,top,levels,plain=False):
        corners=set()
        for a,b in segments(g):
            span=length(a,b)
            if span<.01:continue
            aa,bb=np.subtract(a,c),np.subtract(b,c)
            # Keep the splayed reveals free of windows. The upper band crosses
            # the entire front; narrow piers divide the long exterior elevations.
            mouth=plain and max(abs(aa@u),abs(bb@u))<half*2.3 and max(aa@v,bb@v)<depth+.2
            n=max(1,round(span/3.62))
            mat=red if mouth or span<1.7 else 'zh_window'
            o.quad(mat,loc(a,z),loc(b,z),loc(b,top),loc(a,top),n/4,levels/4)
            if mat==red:continue
            axis=np.subtract(b,a)/span
            normal=np.array([axis[1],-axis[0]])
            for j in range(n+1):
                p=np.array(a)+axis*(span*j/n)
                key=tuple(np.round(p,4))
                if key in corners:continue
                corners.add(key)
                o.pipe(loc(p,z),loc(p,top),.29,'#bf594b',4)
                if 0<j<n:
                    edge=p+normal*.19-axis*.18
                    o.pipe(loc(edge,z),loc(edge,top),.076,'#873c32',4)
    def crown(g,z,next_g=None):
        # Cover only the exposed terrace. Clip projecting cornices and fascias
        # at the next storey, leaving no internal wall across a junction.
        def exposed(a):
            return a if next_g is None else a.difference(next_g.buffer(.002))
        o.prism(exposed(g.buffer(.4,join_style='mitre')),z,z+.37,pale)
        o.prism(g,z+.37,z+2.25,roof)
        o.prism(exposed(g.buffer(.13,join_style='mitre')),z+2.25,z+2.52,pale)
        o.cap(g.buffer(-.54,join_style='mitre'),z+2.53,'#bdc1c2')
        for a,b in segments(g):
            if next_g is not None and next_g.distance(LineString([a,b]).centroid)<.01:continue
            o.pipe(loc(a,z+.41),loc(b,z+.41),.078,'trim')
            for j in range(1,6):
                h=z+.38+.31*j
                o.pipe(loc(a,h),loc(b,h),.044,'#374752',4)
    # Extrude the union, not four independent blocks. The carmine walls and
    # stone plinth wrap all the way around; different roof heights step up behind.
    o.sides(lower,0,3.95,'zh_base',1)
    o.prism(lower.buffer(.26,join_style='mitre'),3.95,4.25,limestone)
    elevation(lower,4.25,15.25,3,True)
    o.cap(world(ring_plan.intersection(opening)),15.25,shadow,down=True)
    o.prism(ring.buffer(.16,join_style='mitre'),15.25,15.63,red)
    elevation(ring,15.63,19,1)
    elevation(upper,19,22.8,1)
    elevation(rear,22.8,34.2,3)
    crown(front,19,upper)
    for wing in wings:crown(wing,22.8,rear)
    crown(rear,34.2)
    # Shallow raised central bays along the front and rear parapets (IMG-01).
    for span,y,top in ((width*.46,0,21.52),(9.55,rear0,36.72)):
        o.prism(block(-span,span,y-.25,y+2.4),top-2.17,top+.43,roof)
        for x in np.arange(-span+.12,span,.24):
            o.pipe(at(x,y-.27,top-2.1),at(x,y-.27,top+.42),.04,'#445460',4)
        o.prism(block(-span-.14,span+.14,y-.33,y+2.53),top+.42,top+.61,pale)
    for plot,z in [(front,21.55),*( (wing,25.35) for wing in wings),(rear,36.75)]:
        rim=plot.buffer(-1.3,join_style='mitre')
        o.prism(rim.difference(rim.buffer(-.32,join_style='mitre')),z-.03,z+.65,pale)
        for a,b in segments(rim):
            span=length(a,b)
            if span<16:continue
            axis=np.subtract(b,a)/span
            inward=np.array([-axis[1],axis[0]])
            for j in range(1,int(span/10)):
                p=np.array(a)+axis*j*10+inward*3.2
                box=Polygon([p+axis*t+inward*d for t,d in [(-1,-.75),(1,-.75),(1,.75),(-1,.75)]])
                if rim.contains(box):
                    o.prism(box,z-.03,z+.8,limestone)
                    o.cap(box.buffer(-.14),z+.83,roof)
    from campus_halls import Face
    Face(o,pos(-width,0),pos(width,0)).glyphs('至善大楼',[t*width for t in [-.85,-.54,.54,.85]],21.74,2.08)
    # Raised ribs and shaded reveals on the two entrance returns.
    for side in (-1,1):
        for j in range(5):
            t=(j+.55)/5;w=side*(half*(2.22-1.22*t)-1.18)
            p=pos(w,t*depth)
            o.pipe(loc(p,.18),loc(p,4.26),.67,limestone,4)
            o.pipe(loc(p,4.26),loc(p,15.2),.59,'#bf5747',4)
            o.pipe(loc(pos(w-side*.64,t*depth),4.28),loc(pos(w-side*.64,t*depth),15.2),.11,shadow,5)
        for j in range(4):
            p=pos(side*(2.22*half+1.85+3.6*j),-.08)
            o.pipe(loc(p,.11),loc(p,4.26),.4,pale,4)
    # The clear width tapers with fractional depth along the passage.
    for i in range(8):
        fraction=(i+.5)/8
        t=depth*fraction
        w=half*(2.22-1.22*fraction)
        assert half<w<half*2.22 and front.covers(LineString([pos(-w,t),pos(w,t)]))
        o.pipe(at(-w,t,15.15),at(w,t,15.15),.12,'#6d342e',4)
    # The grey arcade has a darker recessed shopfront behind pale stone piers.
    for side in (-1,1):
        for i in range(3):
            lo=side*(half*2.22+.23+2.48*i)
            hi=lo+side*2.19
            o.quad('#31424a',at(lo,-.34,.18),at(hi,-.34,.18),at(hi,-.34,3.83),at(lo,-.34,3.83))
            o.pipe(at(lo,-.38,.18),at(lo,-.38,3.94),.28,pale,4)
            o.pipe(at(hi,-.38,.18),at(hi,-.38,3.94),.28,pale,4)
        o.pipe(at(side*half*2.22,-.33,4.06),at(side*width,-.33,4.06),.22,pale,4)
        # Side returns and pilasters project just beyond the bay glazing.
        for i in range(5):
            x=side*(half*2.22+(width-half*2.22)*i/5)
            o.prism(block(x-.34,x+.34,-.46,.06),4.25,15.25,'#b9594a')
    # A dark-framed entrance at the centre of the taller rear hall.
    o.prism(block(-9.5,9.5,rear0-.56,rear0+.2),.18,4.45,'#31404b')
    for x in (-9,-6,-3,0,3,6,9):
        o.prism(block(x-.17,x+.17,rear0-.83,rear0-.55),.18,4.47,limestone)
    o.prism(block(-10,10,rear0-2.2,rear0),4.45,4.86,pale)
    # Supplemental clip 01, 14–21 s. Retain one passable ground-level
    # arcade, with a dark inner line of glazing behind freestanding piers.
    def volume(x1,x2,y1,y2,z1,z2,m,ceiling=False):
        p=block(x1,x2,y1,y2)
        o.prism(p,z1,z2,m)
        if ceiling:o.cap(p,z1,'#afb4b8',down=True)
    def pier(x,d,h,w=.58):
        for a,b,r,m in ((.142,.42,w+.12,limestone),(.42,h-.25,w,pale),(h-.25,h,w+.1,limestone)):
            volume(x-r/2,x+r/2,d-r/2,d+r/2,a,b,m)
    from photo_dec import portico
    nways=max(3,round((rear0-neck)/4.1))
    ns=max(3,round((inset-10)/4.15))
    for sign in [-1,1]:
        ix=sign*inset
        span=(rear0-neck-2.2)/nways
        volume(ix-sign*2.73,ix,neck+.12,rear0-.18,3.84,4.19,pale,True)
        volume(ix-sign*2.78,ix-sign*2.58,neck+.12,rear0-.13,4.19,4.31,limestone)
        for j in range(nways+1):
            d=neck+span*j+.46
            pier(ix-sign*2.22,d,3.87)
            if j==nways:continue
            portico(o,at,ix-sign*2.22,d,span)
            g1=ix-sign*.36
            g2=ix-sign*.32
            volume(g1,g2,d+.11,d+span-.11,.2,3.69,'#354953')
            for t in (.06,.34,.66,.94):
                v1=d+span*t
                volume(g1-sign*.07,g2,v1-.041,v1+.041,.2,3.72,'#809092')
            volume(g1-sign*.085,g2,d,d+span,2.83,2.93,'#758183')
            volume(ix-sign*.62,ix,d-.27,d+.27,4.21,18.93,'#c3604b')
        # Continue the two arcades along the foot of the rear hall.
        volume(ix,sign*9.34,rear0-2.76,rear0,3.83,4.19,pale,True)
        for x in np.linspace(10.7,inset-5.3,ns):
            pier(x*sign,rear0-2.27,3.88)
        # Four short lights along the paved crosswalk and two larger court lamps.
        for k in (cross-2.06,cross+2.07):
            x=sign*(inset-5.34)
            o.pipe(at(x,k,.15),at(x,k,.75),.095,'#34494f',6)
            o.pipe(at(x,k,.75),at(x,k,.92),.082,'lamp',6)
        for d in (depth+5,rear0-7.28):
            x=sign*3.75
            o.pipe(at(x,d,.15),at(x,d,3.49),.073,'#2c3939',8)
            o.pipe(at(x,d,3.49),at(x,d,4.12),.156,'lamp',6)
            o.pipe(at(x,d,4.12),at(x,d,4.22),.292,'#394643',6)
            for v1 in (-1,1):
                o.pipe(at(x+.113*v1,d,3.4),at(x+.271*v1,d,4.16),.028,'#3a3b38',5)
    # The recessed central portico in the rear hall remains visible on axis.
    volume(-9.8,9.8,rear0-3.58,rear0-.12,4.46,4.91,pale,True)
    volume(-9.87,9.87,rear0-3.62,rear0-.14,4.88,5.03,limestone)
    for x in (-9.16,-3.08,3.08,9.16):pier(x,rear0-3,4.46,.747)
    for x in (-6,0,6):
        volume(x-2.78,x+2.78,rear0-.897,rear0-.48,.19,4.37,'#263b44')
        for s in np.linspace(-2.7,2.7,7):
            volume(x+s-.041,x+s+.041,rear0-.965,rear0-.882,.19,4.36,'#83959c')
        volume(x-2.78,x+2.78,rear0-1.01,rear0-.883,3.06,3.22,limestone)
    o.data['courtyard_camera']=[*pos(0,depth+3),*pos(0,rear0-5)]
    o.data['courtyard_camera'][1]*=-1
    o.data['courtyard_camera'][3]*=-1
    o.data['evidence']+=' · 新视频 01 第 9–21 秒'
    o.data['finish']+=' 院内两侧为白色柱廊，后楼门厅向院内出挑。'

    # #04–05. Rear centre rises above the main roof line, framed in light stone.
    o.data['evidence']+=' · 沙盘 04、05'
    # Rear arcade and slightly proud middle bays align with the actual rear slab.
    back=Face(o,pos(endR,rear1),pos(endL,rear1))
    w=back.L/2
    count=round(back.L/3.62)
    step=back.L/count
    for i in range(count+1):
        x=-w+i*step
        middle=abs(x)<8.4
        dx=.79 if middle else .43
        back.box(x-.31,x+.31,4.27,34.18,dx,'#813e39',.03)
        if i<count:
            for j in range(1,8):
                z=4.22+3.74*j
                back.box(x+.37,x+step-.37,z-.21,z+.08,.38,'#d4c8b9',.02)
        back.box(x-.27,x+.27,.155,3.91,2.05,pale,1.51)
        back.box(x-.39,x+.39,3.45,3.93,2.16,limestone,1.4)
    back.box(-w-.26,w+.26,3.83,4.17,2.24,pale,.08)
    back.box(-8.4,8.4,34.2,38.46,.86,roof,-4.28)
    back.box(-8.66,8.66,38.45,38.83,1,pale,-4.37)
    back.box(-8.42,8.42,34.36,34.82,1.05,pale,.38)
    for j in range(28):
        def arch(i,b):return back.vtx(4.32*cos(i*pi/28),34.77+2.93*sin(i*pi/28),b)
        for b in [.84,1.18]:o.tri(pale,arch(j,b),arch(j+1,b),back.vtx(0,34.76,b))
        o.quad(limestone,arch(j,.84),arch(j,1.18),arch(j+1,1.18),arch(j+1,.84))
        o.pipe(arch(j,1.2),arch(j+1,1.2),.12,'#bbb5a9',5)
    for k in range(20):
        a=k*pi/10;b=(k+1)*pi/10
        back.line((.84*cos(a),36.05+.84*sin(a),1.22),(.84*cos(b),36.05+.84*sin(b),1.22),.063,'#9b968b',4)
    # Circular medallion, colour and proportions only
    for i,(r,col) in enumerate([(1.26,'#c9a254'),(1.13,'#244778'),(.72,'#ecb44f'),(.4,'#ac3135')]):
        def edge(t):return at(r*cos(t),-.36-i*.03,20.66+r*sin(t))
        for k in range(32):o.tri(col,edge(k*tau/32),edge((k+1)*tau/32),at(0,-.36-i*.03,20.66))
    # Validate horizontal surfaces in the generated geometry as well as its plan.
    # Sample the stone cornice and overpass slab before and after the courtyard closes.
    for material,height,expected_holes in ((limestone,4.25,0),(red,15.63,1)):
        fs=np.asarray(o.batches[material],dtype='f4').reshape((-1,3,5))
        fs=fs[np.all(abs(fs[:,:,1]-height)<1.e-4,axis=1)]
        section=sh.union_all(sh.polygons(fs[:,:,[0,2]]*[1,-1]))
        assert section.geom_type=='Polygon' and len(section.interiors)==expected_holes, 'discontinuous slab'
    o.data['roof_apex_m']=round(float(max(t[1] for batch in o.batches.values() for t in batch)),3)
    bounds=site.union(apron)
    # Check all components, including overhead detail, against the observed envelope.
    vertices=np.asarray([row for batch in o.batches.values() for row in batch])
    envelope=bounds.buffer(2.5)
    assert np.all(sh.contains_xy(envelope,vertices[:,0],-vertices[:,2])), 'reference mesh exceeds site'
    return o,bounds
