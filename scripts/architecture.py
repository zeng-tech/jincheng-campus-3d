"""Components are derived solely from rings of the projected footprint.
Decorations above the footprint are [推断补全]. No building corner constants."""
from meshkit import *

def roof(o,p,h,material,rise,vault=False):
    # Subdivide a constrained polygon mesh; evaluate the height as distance from the ring.
    # Every sample is inside the input including concave corners and courtyard rings.
    tris=horiz(p)
    vertices,idx=trimesh.remesh.subdivide_to_size(np.column_stack([tris.reshape(-1,2),np.zeros(len(tris)*3)]),np.arange(3*len(tris)).reshape(-1,3),max_edge=5.5,max_iter=8)
    xy=vertices[:,:2]
    if vault:
        rect=p.minimum_rotated_rectangle
        a,b=max(segments(rect),key=lambda pair:length(*pair))
        axis=LineString([a,b])
        t=sh.distance(sh.points(xy),axis)/(rect.area/axis.length)
        dz=rise*np.maximum(0,4*t*(1-t))
    else:
        dz=np.minimum(rise,sh.distance(sh.points(xy),p.boundary)*(.98 if o.data["style"]=="library" else .37))
    v=np.column_stack([xy[:,0],dz+h,-xy[:,1]])
    u=np.column_stack((v[:,0]/4,v[:,2]/4))
    o.batches[material]=np.concatenate([v,u],axis=1)[idx.ravel()].tolist()
    if vault:
        for a,b in segments(p):
            line=LineString([a,b]);n=ceil(line.length/3)
            pts=[line.interpolate(i/n,normalized=True) for i in range(n+1)]
            for l,r in zip(pts,pts[1:]):
                def top(q):
                    t=axis.distance(q)/(rect.area/axis.length)
                    return h+rise*max(0,4*t*(1-t))
                o.quad('#bbbfc4',loc(l.coords[0],h),loc(r.coords[0],h),loc(r.coords[0],top(r)),loc(l.coords[0],top(l)))
from landmarks import library,academy
def decorate(o,g,info,roundhall):
    style=info['style'];h=info['height_m'];num=info['levels']
    plain=style in ('dorm','white','canteen')
    facade='#e7d5be' if style!='vermilion' else '#913c2e'
    eave=h-(.88 if plain else 2.95)
    if style=='academy':eave=h-.62
    if style=='gym':eave=h*.67
    # The foundation bottom is the exact footprint. No buffer or offsets here.
    o.cap(g,0,'#afa89f',down=True)
    if style=='academy':
        tops=academy(o,g,roundhall,h)
        o.data.update(eave_m=h-.7,dome_nodes=[t.name for t in tops],roof_apex_m=max(t.data['roof_apex_m'] for t in tops))
        return tops
    if style=='white':
        from secondary import low_detail
        low_detail(o,g,h,num,info)
        return []
    if style=='library':
        facade='#d7d8da'
        from library_back import prepare_library
        g,library_datum=prepare_library(o,g,h,eave)
    o.sides(g,0,1.02,'paving')
    o.sides(g,1.02,eave-.56,style,4 if style=="library" else num)
    o.sides(g,eave-.56,eave,facade)
    # Roof parapets contract toward the interior, preserving open courts.
    inner=g.buffer(-.52,join_style='mitre')
    trim=g.difference(inner)
    if plain or style=='academy':
        o.cap(g,eave,'#899599')
        o.sides(trim,eave,h,facade);o.cap(trim,h,'#eee3d2')
        for a,b in (segments(g) if plain else []):
            if length(a,b)<22:continue
            u=(b[0]-a[0])/length(a,b);v=(b[1]-a[1])/length(a,b)
            for frac in (.27,.69):
                c=(a[0]+(b[0]-a[0])*frac-v*3.8,a[1]+(b[1]-a[1])*frac+u*3.8)
                q=Point(c).buffer(1.25,quad_segs=1).minimum_rotated_rectangle
                if inner.contains(q):
                    o.prism(q,eave,h+.35,'#c5c7c0')
                    o.prism(q.buffer(-.34),h+.35,h+.47,'#59646a')
    else:
        material=info['roof_shape'] or ('tile' if style=='stone' else 'metal' if style=='gym' else 'slate')
        if material not in ['tile','metal','slate']:material='slate'
        for part in parts(g):roof(o,part,eave,material,h-eave,style=='gym')
        o.prism(trim,eave-.02,eave+.18,'trim')
    for a,b in segments(g):
        l=length(a,b);ux,uy=(b[0]-a[0])/l,(b[1]-a[1])/l
        if l<6.4:continue
        def at(t,inset):return (a[0]+ux*l*t-uy*inset,a[1]+uy*l*t+ux*inset)
        if not plain:
            # Finishes at the actual wall planes. Columns intersect the wall by half a radius.
            for k in (1.05,eave-.54):
                o.pipe(loc(at(.01,0),k),loc(at(.99,0),k),.16,'trim' if k>2 else '#e5d9c6')
            bays=max(2,round(l/3.8))
            for j in range(0,bays+1,2):
                p=at(j/bays,0)
                o.pipe(loc(p,.7),loc(p,eave-.12),.26,facade,6)
        else:
            for j in range(1,int(num)):
                k=1.02+j*(eave-1.58)/num
                o.pipe(loc(a,k),loc(b,k),.104,'#d3b7a0',4)
    if style in ('brick','stone','vermilion'):
        for part in parts(g):
            a,b=max(segments(part),key=lambda q:length(*q))
            line=LineString((a,b))
            for j in range(1,6):
                c=line.interpolate(j/6,normalized=True).coords[0]
                o.pipe(loc(c,.95),loc(c,eave-.28),.49,'#faf0da' if style!='vermilion' else '#ac422b',8)

    o.data['eave_m']=round(eave,3)
    tops=[]
    if style=='library':
        tops=library(o,library_datum,h,eave)
    if tops:
        o.data['dome_nodes']=[part.name for part in tops]
        o.data['body_apex_m']=round(max(v[1] for rows in o.batches.values() for v in rows),3)
        o.data['roof_apex_m']=max(t.data['roof_apex_m'] for t in tops)
    return tops
