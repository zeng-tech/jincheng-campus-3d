"""Correct four multi-wing outlines using the owner's confirmation of separate low blocks.
Keep all coordinates in the projected campus frame. GeoJSON remains the original survey layer.
"""
from meshkit import *
# New display catalogue IDs, ordered north to south. Retain existing links.
GROUPS={10691904:('01','47','48'),10691905:('02','49','50'),
        770814106:('30','51'),770814107:('31','52','53')}

def slabs(g,k):
    if k not in GROUPS:return [g]
    # Each opposing pair of long edges bounds a residential bar. The middle
    # cross-section finds its true length, including the short staggered row.
    pairs=[(np.array(a),np.array(b)) for a,b in segments(g) if abs(b[0]-a[0])>25]
    assert len(pairs)==2*len(GROUPS[k])
    u=sum((b-a)*np.sign(b[0]-a[0]) for a,b in pairs)
    u=u/np.linalg.norm(u);v=np.array([-u[1],u[0]])
    sides=sorted([(min(p@v,q@v),max(p@v,q@v)) for p,q in pairs],reverse=True)
    def point(x,y):return x*u+y*v
    rows=[]
    for i in range(0,len(sides),2):
        top,bottom=sides[i][0]-.04,sides[i+1][1]+.04
        assert 9<top-bottom<21
        y=(bottom+top)/2
        cut=g.intersection(LineString([point(-1000,y),point(1000,y)]))
        assert cut.geom_type=='LineString'
        a,b=sorted([np.dot(p,u) for p in cut.coords])
        # Contract each free end by the smallest amount that keeps both corners in bounds.
        ends=[]
        for x,s in [(a,1),(b,-1)]:
            for d in np.arange(.05,1.6,.05):
                z=x+s*d
                if g.covers(LineString([point(z,bottom),point(z,top)])):
                    ends.append(z);break
        l,r=ends
        plan=Polygon([point(l,bottom),point(r,bottom),point(r,top),point(l,top)])
        assert g.covers(plan) and r-l>40
        assert all(other.distance(plan)>15 for other in rows)
        rows.append(plan)
    return rows

def buildings(audit,byid):
    for fid,source in audit['entries'].items():
        k=source['osm_id']
        for i,plan in enumerate(slabs(byid[fid],k)):
            e=source.copy()
            if e['style']=='dorm' and k not in (1490150447,1490150448):
                e['name']='学生公寓'
            if k in (1015738902,1015738903):
                e.update(name='东区后排建筑',function='东区建筑',finish='砖红墙面和浅色横带')
            if k==770814723:e.update(name='医疗用房',finish='两翼外墙与端面窗列')
            if k in GROUPS:
                e.update(catalog_id=GROUPS[k][i],holes=0,finish='独栋公寓，浅色外墙与深色顶层',
                    block_index=i,block_count=len(GROUPS[k]),source_catalog_id=source['catalog_id'],
                    display_outline=[[x,-y] for x,y in plan.exterior.coords],
                    evidence='沙盘 07 和用户现场校正，楼间无连接体')
            yield fid,e,plan
