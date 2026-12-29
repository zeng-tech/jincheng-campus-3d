from meshkit import *
from shapely.ops import unary_union
from outdoors import build_site_textures, stone_bridge, pavilion, farm, plant, streetlights, patch
import random
def court(o,p,t,height):
    # Markings use the measured long and short axes, clipped to the tagged polygon.
    r=p.minimum_rotated_rectangle
    a,b=max(segments(r),key=lambda q:length(*q));L=length(a,b);D=r.area/L
    ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L
    x,y=p.centroid.coords[0]
    def at(u,v):return (x+ux*u-uy*v,y+uy*u+ux*v)
    # The rectangular southern compound is two court widths across. Only
    # paint is subdivided, never the surveyed sports feature or its record.
    if (t.get('sport')=='basketball' and D>27) or (t.get('sport')=='badminton' and D>16):
        rows=2 if t.get('sport')=='basketball' else 3
        for i in range(rows):
            region=patch(at,0,((i+.5)/rows-.5)*D,L+.01,D/rows)
            for q in parts(region.intersection(p)):court(o,q,t,height)
        return
    def stripe(q):
        o.cap(q.intersection(p),height+.024,'#faf6da')
    def line(*pts):stripe(LineString([at(*q) for q in pts]).buffer(.128 if soccer else .085,cap_style='square'))
    sport=t.get('sport');soccer=sport=='soccer'
    o.cap(p,height,'#4d5942' if soccer else '#447d79' if sport=='basketball' else '#4f8fa0')
    if soccer:
        for i in range(0,14,2):
            u0=(i/14-.5)*L;u1=u0+L/14
            o.cap(Polygon([at(u0,-D/2),at(u1,-D/2),at(u1,D/2),at(u0,D/2)]).intersection(p),height+.012,'#687853')
    n=max(1,round(L/(16 if sport=='badminton' else 32))) if not soccer else 1
    seg=L/n
    for j in range(n):
        u=(j+.5)*seg-L/2
        h,w=seg*.45,D*.45
        if sport=='basketball':
            o.cap(Point(at(u,0)).buffer(1.83,quad_segs=10).intersection(p),height+.011,'#c57643')
        line((u-h,-w),(u+h,-w),(u+h,w),(u-h,w),(u-h,-w))
        line((u,-w),(u,w))
        if sport in ('soccer','basketball'):
            stripe(Point(at(u,0)).buffer(min(w*.27,seg*.087) if soccer else 1.82,quad_segs=10).boundary.buffer(.126 if soccer else .075,quad_segs=2))
            for k in (-1,1):
                z=u+h*k
                for frac,deep in ([(.65,.16),(.31,.055)] if soccer else [(.33,.2)]):
                    a0=z-deep*seg*k
                    line((z,-w*frac),(a0,-w*frac),(a0,w*frac),(z,w*frac))
                if soccer:
                    for v in (-w*.117,w*.117):o.pipe(loc(at(z,v),height),loc(at(z,v),2.52),.093,'#faf9ee')
                    o.pipe(loc(at(z,-w*.117),2.52),loc(at(z,w*.117),2.52),.086,'#faf9ee')
                else:
                    q=patch(at,(a0+z)*.5,0,abs(a0-z),w*.66)
                    o.cap(q.intersection(p),height+.011,'#aa5346')
                    stripe(Point(at(a0,0)).buffer(1.76,quad_segs=9).boundary.buffer(.064,quad_segs=2))
                    arc=[(z-k*(1.35+6.31*cos(ang)),6.31*sin(ang)) for ang in np.linspace(-pi/2,pi/2,21)]
                    line((z,-6.31),*arc,(z,6.31))
                    base=at(z+k*.55,0)
                    tip=at(z-k*1.12,0)
                    o.pipe(loc(base,height),loc(base,3.25),.091,'#183f42')
                    o.pipe(loc(base,3.22),loc(tip,3.22),.073,'#183f42')
                    o.prism(patch(at,z-k*1.12,0,.084,1.72),3.16,4.11,'#d9dcd2')
                    o.cap(Point(at(z-k*1.43,0)).buffer(.271,quad_segs=5).boundary.buffer(.042,quad_segs=2),3.28,'#d85924')
        else:
            for d in (-1,1):
                line((u-h,d*w*.76),(u+h,d*w*.76))
                line((u+d*h*.54,-w*.76),(u+d*h*.54,w*.76))
def width(t):
    if t.get('osm_id')==849768170:return 4.25
    try:return float(str(t['width']).replace('m','').strip())
    except (KeyError,ValueError):pass
    if t.get('name')=='广严大道':return 14
    return dict(primary=12,secondary=11,residential=8,footway=2.9,service=5.4,path=2.4,unclassified=6,tertiary=9).get(t.get('highway'),4)
def place_site(writer,records,field,exclusions=None):
    lawn=Object('terrain_612460513','base','way/612460513',name='成都锦城学院')
    lawn.cap(field,0,'lawn',40)
    lawn.sides(field,-8.6,0,'#59776c');lawn.sides(field,-10,-8.6,'#324f4b')
    lawn.cap(field,-10,'#324f4b',down=True)
    lawn.cap(field.difference(field.buffer(-1)),.03,'#e3ddc2')
    writer.add(lawn)
    # 67 m neutral display surround, separate from the authoritative campus boundary.
    surround=Object('presentation_base','base','way/612460513',name='展示底座（校界外缓冲）')
    plinth=field.buffer(67,quad_segs=8)
    surround.cap(plinth.difference(field),-.26,'#a9bfae')
    surround.sides(plinth,-12,-.26,'#637e76')
    surround.sides(plinth,-14,-12,'#394e50')
    surround.cap(plinth,-14,'#526765',down=True)
    writer.add(surround)
    from residences import GROUPS,slabs
    geos={t['osm_id']:g for k,t,g in records}
    bars={k:slabs(geos[k],k) for k in GROUPS}
    records=[(key,t,sh.union_all(bars[t['osm_id']]) if t['kind']=='building' and t['osm_id'] in bars else g)
             for key,t,g in records]
    occupied=[g.buffer(3.75) for k,t,g in records if t['kind']=='building']
    occupied.extend([g.buffer(3) for g in exclusions or []])
    lamp_blocks=occupied.copy()
    solid_masks=[g for _,t,g in records if t['scope']=='campus' and t['kind']=='building']
    occupied.append(geos[965288627].intersection(field.boundary).buffer(26))
    exit_point=geos[612460516].intersection(field.boundary)
    occupied.append(exit_point.buffer(24))
    lamp_blocks.append(exit_point.buffer(14))
    occupied.append(geos[770815498].buffer(8))
    occupied.extend([geos[849768658].buffer(13),geos[770814729].buffer(6)])
    willows=[]
    # Keep the axial view open by tracing the actual road to the library centroid.
    main=next(g for k,t,g in records if k=='way/965288627')
    library=next(g for k,t,g in records if k=='way/770814066')
    sight=LineString([main.coords[0],library.centroid.coords[0]])
    occupied.extend([sight.buffer(27),library.buffer(9)])
    # Decorative paving at photo-confirmed entries. Distances refer only to visual finishes.
    # All patches are aligned by the corresponding OSM wall and masked by source GIS.
    finishes=Object('entrance_finishes','road',name='入口地面饰面',flags=['[推断补全]'],evidence='IMG-01、16、19、20、22、27、29、30')
    lamp_positions_extra=[];aprons=[];hedges=[]
    barriers=unary_union([g for k,t,g in records if t['kind'] in ('building','sports','water','green','plaza') and g.area])
    for oid,az,width_m,depth,clear in [(770814066,45,48,91,93),(770814067,225,77,59,129),(849768658,225,98,55,147),
            (770814728,180,39,28,79),(770814729,0,19,6,92),(770814068,270,40,14,78)]:
        n=(sin(radians(az)),cos(radians(az)))
        front=[(a,b) for a,b in segments(geos[oid]) if np.dot(np.subtract(b,a)/length(a,b),[-n[1],n[0]])>.97]
        a,b=(min if oid==770814067 else max)(front,key=lambda t:length(*t))
        pivot=np.add(a,b)/2;axis=np.subtract(b,a)/length(a,b);normal=np.array([axis[1],-axis[0]])
        def rect(half,start,end):
            return Polygon([pivot+axis*u+normal*v for u,v in [(-half,start),(half,start),(half,end),(-half,end)]])
        occupied.append(rect(max(width_m*.52,35),-2,clear))
        if oid in (770814067,849768658,770814068):
            lamp_blocks.append(rect(13,0,clear))
        slab=rect(width_m/2,0,depth).intersection(field).difference(barriers)
        aprons.append(slab)
        finishes.cap(slab,.042,'paving',4.6)
        finishes.cap(slab.difference(slab.buffer(-.93,join_style='mitre')),.046,'#888882')
        for j in np.arange(4.5,depth,7):
            finishes.cap(rect(width_m*.39,j,j+.32).intersection(slab),.047,'#7f8482')
        if oid in (770814066,770814728,770814067,849768658):
            for sign in [-1,1]:
                for j in np.arange(7.1,depth-1,2.42):
                    p=pivot+axis*sign*(width_m*.5+1.75)+normal*j
                    if field.contains(Point(p)) and Point(p).distance(barriers)>1.22:
                        hedges.append((loc(p,0),[1.56,1.22+.29*cos(j),1.53]))
        if oid==770814066:
            q=Point(pivot+normal*depth*.8)
            for j in (3,6,10):
                finishes.cap(q.buffer(j).difference(q.buffer(j-.55)).intersection(slab),.048,'#e7e7df')
            for sign in [-1,1]:
                for j in np.arange(10,depth,16):
                    p=pivot+axis*sign*width_m*.45+normal*j
                    if slab.contains(Point(p)):lamp_positions_extra.append((loc(p,0),[1,1,1]))
    from side_entries import sidewall
    for oid,half in [(770814728,8.25),(770814729,4.55)]:
        a,b=sidewall(geos[oid])
        axis=np.subtract(b,a)/length(a,b)
        n=np.array([axis[1],-axis[0]])
        p=np.add(a,b)/2
        reach=geos[757270186].distance(Point(p))-3.7
        slab=Polygon([p+axis*x+n*d for x,d in [(-half,0),(half,0),(half,reach),(-half,reach)]])
        clear=LineString([p,p+44*n])
        lamp_blocks.append(clear.buffer(half))
        occupied.append(clear.buffer(half+4))
        slab=slab.difference(barriers)
        aprons.append(slab)
        finishes.cap(slab,.043,'paving',4.3)
        finishes.cap(slab.difference(slab.buffer(-.47,join_style='mitre')),.046,'#939796')
    # Clear the sightline between the Siwei side plaque and Guangyan Avenue.
    A,B=max(((a,b) for a,b in segments(geos[849768658]) if min(np.subtract(b,a)/length(a,b))>.62),key=lambda ab:length(*ab))
    u=np.subtract(B,A)/length(A,B);n=np.array([u[1],-u[0]])
    p=np.add(A,B)/2
    corridor=LineString([p,p+58*n])
    occupied.append(corridor.buffer(12))
    lamp_blocks.append(corridor.buffer(7))
    depth=geos[965288627].distance(Point(p))-3.98
    apron=Polygon([p+u*x+n*d for x,d in [(-5.45,0),(5.45,0),(5.45,depth),(-5.45,depth)]])
    apron=apron.difference(barriers)
    finishes.cap(apron,.041,'paving',4.5)
    finishes.cap(apron.difference(apron.buffer(-.31,join_style='mitre')),.045,'#8c8981')
    # Project the side landings from the same building edges as the doors.
    def entry_apron(a,b,half,extent,pad):
        p=np.add(a,b)*.5
        t=np.subtract(b,a)/length(a,b);n=np.array([t[1],-t[0]])
        tile=Polygon([p+x*t+d*n for x,d in [(-half,0),(half,0),(half,extent),(-half,extent)]])
        tile=tile.intersection(field).difference(barriers)
        finishes.cap(tile,.037,'paving',4.1)
        finishes.cap(tile.difference(tile.buffer(-.29,join_style='mitre')),.039,'#939799')
        occupied.append(tile.buffer(pad));lamp_blocks.append(tile)
        return tile
    extra=[]
    # Photo 01 / 08 / 12. Keep existing plant locations away from the doors.
    photo_clear=[]
    for oid,half,depth in [(849768658,48.9,30.4),(10691911,11.9,14.8)]:
        for a,b in segments(geos[oid]):
            L=length(a,b);u=np.subtract(b,a)/L
            if oid==849768658 and not(u[0]<-.65 and u[1]>.65 and L>90):continue
            if oid==10691911 and not(u[1]<-.98 and L>46):continue
            p=np.add(a,b)*.5;n=np.array([u[1],-u[0]])
            def tile(w,t):
                return Polygon([p+x*u+y*n for x,y in [(-w,0),(w,0),(w,t),(-w,t)]])
            slab=tile(half,depth).intersection(field).difference(barriers)
            extra.append(slab);finishes.cap(slab,.042,'paving',4.25)
            finishes.cap(slab.difference(slab.buffer(-.37)),.048,'#a59b90')
            if oid==849768658:
                for v in (4.3,12.3,20.3,28.3):
                    finishes.cap(tile(half,v).difference(tile(half,v-.21)).intersection(slab),.05,'#928c84')
            photo_clear.append(tile(half+1.1,depth+2 if oid==849768658 else 37))
            lamp_blocks.append(tile(half,depth if oid==849768658 else 34))
    for k in (770814067,849768658,770814729,770815500,770814723,770815501):
        for a,b in segments(geos[k]):
            L=length(a,b)
            ux,uy=np.subtract(b,a)/L
            if k==770814067 and min(ux,-uy)>.62 and L>40:
                extra.append(entry_apron(a,b,8.1,31,4))
                occupied.append(LineString([np.add(a,b)/2,np.add(a,b)/2+np.array([uy,-ux])*41]).buffer(10.3))
            if k==849768658 and min(ux,-uy)>.62 and 27<L<30:
                extra.append(entry_apron(a,b,15.2,27,5))
            if k==770814729 and ux<-.96 and 10<L<10.6:
                extra.append(entry_apron(a,b,4.84,16,3))
            if k in (770815500,770814723) and uy<-.96 and L>19:
                extra.append(entry_apron(a,b,4.22,9,4))
            if k==770815501 and ux>.98:
                extra.append(entry_apron(a,b,36,4,2))
    # Stone entry surfaces extend to the street-facing doors of all three dining halls.
    for k,normal,half,reach in ((770814071,(1,0),17,8),(770814073,(1,0),9,8),(770815499,(-1,1),8.6,8)):
        sides=[(a,b) for a,b in segments(geos[k]) if length(a,b)>25]
        a,b=max(sides,key=lambda ab:np.dot(np.subtract(ab[1],ab[0]),[-normal[1],normal[0]])/length(*ab))
        extra.append(entry_apron(a,b,half,reach,3.9))
    hedges[:]=[(v,s) for v,s in hedges if all(t.distance(Point(v[0],-v[2]))>1.55 for t in extra)]
    # Thresholds and apron surfaces only, never new GIS footways.
    from recreation import Edge
    from dorms import entry_points
    pads=[]
    def add_landing(foot,k,levels):
        # Each separated slab has its own entrance surface.
        outside=[Edge(None,a,b) for part in parts(foot) for a,b in segments(Polygon(part.exterior))]
        for s,x in entry_points(outside,k,False):
            hw=3.69 if levels>=10 else 3.22
            p=Polygon([s.p(x+i,j) for i,j in [(-hw,0),(hw,0),(hw,3.83),(2.35,5.17),(2.35,7.3),(-2.35,7.3),(-2.35,5.17),(-hw,3.83)]])
            pads.append(p)
            occupied.append(p.buffer(2.5));lamp_blocks.append(p)
        pads.append(foot.buffer(.93,join_style='mitre').difference(foot))
        for part in parts(foot):
            for ring in part.interiors:
                yard=Polygon(ring)
                pads.append(yard.difference(yard.buffer(-2.55,join_style='mitre')))
    for r in read('docs/audit.json')['entries'].values():
        if r['style']!='dorm':continue
        k=r['osm_id']
        for foot in bars.get(k,[geos[k]]):
            add_landing(foot,k,r['levels'])
    # Keep a cross path clear of steps through each newly opened inter-row passage.
    for group in bars.values():
        for north,south in zip(group,group[1:]):
            x0=min(north.bounds[0],south.bounds[0]);x1=max(north.bounds[2],south.bounds[2])
            y=(north.bounds[1]+south.bounds[3])/2
            path=LineString([(x0,y),(x1,y)]).buffer(1.19,cap_style='flat')
            pads.append(path)
            occupied.append(path.buffer(1.35))
    landing=unary_union(pads).intersection(field).difference(barriers)
    finishes.cap(landing,.035,'paving',3.48)
    finishes.cap(landing.difference(landing.buffer(-.13,join_style='mitre')),.036,'#a29e92')
    writer.add(finishes)
    # Entry views are a planting constraint only. They are never used as paths.
    occupied.append(geos[849768170].centroid.buffer(35.5))
    occupied.append(LineString([geos[10691911].centroid,geos[770814728].centroid]).buffer(22))
    occupied.append(LineString([geos[770815498].centroid,geos[612460514].interpolate(geos[612460514].project(geos[770815498].centroid))]).buffer(27))
    if exclusions:
        zh=exclusions[-1]
        vec=np.array([1.,1.])/sqrt(2)
        occupied.append(LineString([zh.centroid,zh.centroid.coords[0]-190*vec]).buffer(23))
    trees,lights=[],[];lines=[];roadgeoms=[];rims=[]
    misc=Object('markings','road',name='路标与灯具',flags=['[推断补全]'])
    rng=random.Random(1905)
    border=field.buffer(59)
    pcount=0
    for idx,(fid,t,g) in enumerate(records):
        kind=t['kind'];sc=t['scope'];oid=t['osm_id']
        if kind not in ('sports','road','plaza','parking','green','water'):continue
        if sc!='campus' and (kind!='road' or t.get('name')!='西源大道') and not (kind=='water' and t.get('natural')=='water'):continue
        name=t.get('name') or t.get('sport') or t.get('highway') or kind
        if oid==770815498:continue  # Old parking symbol would occupy the Zhishan reference site.
        if oid==972874849:name='清水河'
        if oid==770814099:name='东区运动场'
        if oid==1008049169:name='西区足球场'
        if not g.area:g=g.intersection(border if kind=='water' or sc=='context' else (border if kind=='road' and t.get('highway')=='residential' else field))
        if g.is_empty:continue
        c=g.centroid
        group='road' if kind in ('plaza','parking') else kind
        obj=Object(group+'_'+str(oid),group,fid,name=name,center=[c.x,-c.y],symbol=kind,flags=['[推断补全]'])
        if kind=='water':
            q=g if g.area else g.buffer(6.4)
            if sc=='context':q=q.intersection(border)
            if q.is_empty:continue
            # Clip the displayed canal ribbon at the river bank to prevent coplanar faces.
            if oid==218595307:q=q.difference(geos[972874849])
            solid_masks.append(q)
            c=q.centroid
            obj.data['center']=[c.x,-c.y]
            body={849768169:'taoli_pool',770814721:'apple_pool'}.get(oid,'water')
            obj.cap(q,.13,body,24)
            if oid==972874849:obj.data['sources']=[fid,'way/682710210']
            if t.get('water')=='lake':
                collar=q.buffer(.61,quad_segs=2).difference(q)
                obj.prism(collar,.01,.36,'#aca88d')
                obj.cap(q.difference(q.buffer(-.65)),.141,'#819e88')
                obj.cap(q.buffer(1.39,quad_segs=2).difference(q.buffer(.61,quad_segs=2)),.082,'#6a863a')
                rim=q.buffer(3.71,quad_segs=3).exterior
                for d in np.arange(3,rim.length-1,11.7):
                    willows.append(rim.interpolate(d))
                if oid==770814721:pavilion(writer,q)
            else:
                obj.cap(q.difference(q.buffer(-1.25)),.145,'#739b90')
                bank=q.buffer(1.6).difference(q)
                if oid==218595307:bank=bank.difference(geos[972874849])
                if oid==972874849:bank=bank.difference(geos[218595307].buffer(6.4))
                obj.cap(bank,.105,'#b7b49d')
            occupied.append(q.buffer(1.35))
            lamp_blocks.append(q.buffer(1.2))
            if not g.area:obj.data['symbol_width_m']=12.8
        elif kind=='road':
            if t.get('highway')=='construction':continue
            w=width(t)
            obj.data['symbol_width_m']=w
            obj.data['width_source']='width' if 'width' in t else 'display_only'
            for line in parts(g,'LineString'):
                if line.length<.01:continue
                bridge='bridge' in t
                deck=line.buffer(w/2,quad_segs=4,cap_style='round')
                if oid==849768170:
                    stone_bridge(obj,line,geos[849768169],w)
                    occupied.append(deck.buffer(7.8))
                elif bridge:
                    obj.prism(deck,.065,.31,'asphalt')
                    for k in [-1,1]:
                        rail=line.offset_curve(k*(w/2-.25))
                        obj.prism(rail.buffer(.088,quad_segs=2),.31,1.24,'#d2cfc7')
                else:
                    # Resolve intersections once by dissolving overlapping ribbons.
                    roadgeoms.append(deck)
                    rims.append(line.buffer(w/2+1.7,quad_segs=4))
                    lines.append((line,w,t.get('name')))
                occupied.append(deck.buffer(2.45))
        elif kind=='sports':
            sports_area=g if g.area else g.buffer(4.32,cap_style='flat').convex_hull
            lamp_blocks.append(sports_area.buffer(.8))
            solid_masks.append(sports_area)
            if t['leisure']=='track':
                q=g.buffer(4.32,join_style='round',cap_style='flat') if not g.area else g
                obj.cap(q,.202,'#875951')
                obj.data.update(references=['IMG-31'],lanes=8)
                obj.cap(q.convex_hull.difference(q),.176,'#61774e')
                if not g.area:
                    obj.data['symbol_width_m']=8.64
                    for offset in np.linspace(-4.15,4.15,9):
                        obj.cap(sh.offset_curve(g,offset).buffer(.056,quad_segs=2).intersection(q),.23,'#f8e3d2')
                occupied.append(q.convex_hull.buffer(7))
                if oid==770814099:
                    from grandstand import add_grandstand
                    add_grandstand(obj,g,q,geos,occupied,lamp_blocks)
            else:
                for p in parts(g):court(obj,p,t,.256+pcount*.002)
                pcount+=1;occupied.append(g.buffer(2))
        elif kind=='green':
            if oid==770814070:
                junction=geos[757270186].intersection(geos[757270187])
                gate=farm(writer,obj,g,junction)
                occupied.append(gate.buffer(10))
                lamp_blocks.append(gate.buffer(6))
            else:obj.cap(g,.154,'farm',10)
            occupied.append(g.buffer(1))
        else:
            obj.cap(g,.148,'paving',5.2)
            occupied.append(g)
        writer.add(obj)
    road=Object('road_network','road',name='OSM 道路并集',sources=[k for k,t,g in records if t['kind']=='road' and (t['scope']=='campus' or t.get('name')=='西源大道')],flags=['[推断补全]'])
    # Trim the inferred width only. Bridge decks are separate and keep their crossings.
    edge_mask=unary_union(solid_masks)
    road.cap(unary_union(rims).difference(edge_mask),.052,'paving',6)
    pavement=unary_union(roadgeoms).difference(edge_mask)
    road.cap(pavement,.093,'asphalt',8)
    road.cap(pavement.difference(pavement.buffer(-.12,quad_segs=2)),.112,'#b0aea4')
    writer.add(road)
    lamp_exclusion=unary_union(lamp_blocks+[pavement.buffer(.57),geos[770814070].buffer(.7),geos[965288627].intersection(field.boundary).buffer(14)])
    sh.prepare(lamp_exclusion)
    lamp_positions=[]
    for line,w,name in lines:
        if w>=8:
            for d in np.arange(3,line.length-2,6):
                dash=LineString([line.interpolate(d-1.48),line.interpolate(d+1.48)])
                misc.cap(dash.buffer(.098,cap_style='flat'),.119,'#f7e6ad')
        if w<5:continue
        for k in [-1,1]:
            for l in parts(line.offset_curve(k*(w*.5+4.8)),'LineString'):
                for d in np.arange(2,l.length,8.6):trees.append(l.interpolate(d))
            for l in parts(line.offset_curve(k*(w*.5+1.24)),'LineString'):
                for d in np.arange(8,l.length,27):
                    p=l.interpolate(d);a=p.coords[0]
                    if not field.contains(p) or lamp_exclusion.contains(p):continue
                    lamp_positions.append((loc(a,0),[1,1,1]))

    for item in lamp_positions_extra:
        if pavement.distance(Point(item[0][0],-item[0][2]))>1:
            lamp_positions.append(item)
    clear=[]
    for p,s in lamp_positions:
        if all((p[0]-q[0])**2+(p[2]-q[2])**2>=4 for q,_ in clear):
            clear.append((p,s))
    lamp_positions=clear
    lights=[[p[0],5.49,p[2]] for p,_ in lamp_positions]
    from outdoors import _blob
    border_plants=Object('hedges','green',name='入口灌木',flags=['[推断补全]'])
    _blob(border_plants,'#375c2c',[0,.45,0],[1,.57,1],1)
    _blob(border_plants,'#5b7e3e',[.22,.72,.05],[.6,.39,.72],0)
    writer.add(border_plants,[(p,s) for p,s in hedges if pavement.distance(Point(p[0],-p[2]))>2.5])
    streetlights(writer,lamp_positions)
    misc.data['lamps']=lights;writer.add(misc)
    # Procedural planting is restricted to residual unoccupied land. No synthetic forest polygon.
    exclude=unary_union(occupied).buffer(1.6)
    sh.prepare(exclude);sh.prepare(field)
    small=field.buffer(-3.5);sh.prepare(small)
    bounds=field.bounds
    for j in range(6300):
        p=Point(rng.uniform(bounds[0],bounds[2]),rng.uniform(bounds[1],bounds[3]))
        trees.append(p)
    taken=set();species=defaultdict(list);n=0
    for j,p in enumerate(willows+trees):
        if not small.contains(p) or exclude.contains(p):continue
        x,y=p.coords[0];cell=(int(x//5),int(y//5))
        if cell in taken:continue
        taken.add(cell)
        h=rng.uniform(4.8,10.4);r=rng.uniform(.32,.46)*h
        if j<len(willows):
            h=rng.uniform(7.1,10.8)
            r=h*.37
            species[6].append(([x,0,-y],[r,h,r]))
        else:
            species[rng.randrange(6)].append(([x,0,-y],[r,h,r]))
        n+=1
    # Keep the door and canopy visible from nearby foot traffic. Filtering
    # after seeding leaves every unrelated tree exactly as previously placed.
    approach=photo_clear.copy()
    for k,normal,half,reach in ((770815501,(0,-1),34,19),(770815499,(-1,1),12,25)):
        sides=[(a,b) for a,b in segments(geos[k]) if length(a,b)>25]
        a,b=max(sides,key=lambda ab:np.dot(np.subtract(ab[1],ab[0]),[-normal[1],normal[0]])/length(*ab))
        p=np.add(a,b)*.5;t=np.subtract(b,a)/length(a,b);d=np.array([t[1],-t[0]])
        approach.append(Polygon([p+x*t+y*d for x,y in [(-half,0),(half,0),(half,reach),(-half,reach)]]))
    clear_zone=unary_union(approach)
    for j in species:
        species[j]=[(p,s) for p,s in species[j] if clear_zone.distance(Point(p[0],-p[2]))>s[0]]
    n=sum(map(len,species.values()))
    plant(writer,species)
    print('树木实例',n,' 路灯',len(lights))
    return dict(trees=n,willows=len(species.get(6,[])),lights=len(lights),suppressed_display=['way/770815498'],road_widths=[dict(source=k,width_m=width(t),tagged='width' in t) for k,t,g in records if t['kind']=='road' and (t['scope']=='campus' or t.get('name')=='西源大道')])
