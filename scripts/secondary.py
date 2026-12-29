"""Low-confidence elevations for three secondary blocks. No building names on walls."""
from meshkit import *
from recreation import Edge

def low_detail(o,g,H,n,info):
    residential=info['osm_id']==770815501
    pale='#e5e1d8'; band='#b6afa3';dark='#605957'
    main='#d5cec1' if residential else '#d2d2cb'
    z0=.23
    o.sides(g,0,z0,'paving')
    top=H-.55
    o.sides(g,z0,top,main)
    o.cap(g,top,'#889597')
    parapet=g.difference(g.buffer(-.25,join_style='mitre'))
    o.prism(parapet,top,H,pale)
    o.prism(parapet.buffer(.073,join_style='mitre'),H,H+.113,band)
    edges=[Edge(o,a,b) for a,b in segments(g)]
    door=max(edges,key=lambda e:e.u*e.L if residential else e.v*e.L*-1)
    story=(top-z0)/n
    for s in edges:
        L=s.L
        s.box(0,L,0,.155,top-.25,top,pale)
        if L<4.3:continue
        nb=round(L/3.76)
        if L>=28:nb=2*(nb//2)+1
        step=(L-.96)/nb
        stairs=[nb//2] if not residential else [nb//4,3*nb//4]
        for i in range(nb):
            mid=.48+(i+.5)*step
            bay=step*.334
            stair=i in stairs and (L>26 or s==door)
            if stair:
                s.box(mid-bay-.16,mid+bay+.16,0,.15,.22,top-.27,band)
                if s==door:
                    s.door(mid,2.8,2.9,.17)
                    s.canopy(mid,3.84,3.03,1.62,dark)
                    for sign in [-1,1]:
                        p=mid+sign*1.58
                        s.box(p-.093,p+.093,1.24,1.44,.125,3.04,pale)
                    s.box(mid-2.04,mid+2.04,.01,1.91,.031,.16,band)
            elif L<19 and residential and i not in (1,nb-2):continue
            for j in range(n):
                if stair and s==door and j==0:continue
                h=z0+j*story
                balcony=residential and j>0 and s.u>.95 and not stair
                y=h+(.19 if stair or balcony else .91)
                w=bay*(.72 if stair else 1)
                d=.174 if stair else .028
                s.panel(mid-w,mid+w,y,h+story-.64,'life_glass',d,.25,.25)
                s.box(mid-w-.1,mid+w+.1,0,d+.105,y-.093,y,pale)
                if balcony:
                    s.box(mid-step*.48,mid+step*.48,0,1.03,h-.12,h+.046,pale)
                    s.box(mid-step*.48,mid+step*.48,.935,1.03,h+.035,h+.56,main)
                    for z in [.58,.98]:
                        s.box(mid-step*.48,mid+step*.48,.93,1.04,h+z,h+z+.055,dark)
                    for p in [-.458,0,.458]:
                        k=mid+p*step
                        s.box(k-.038,k+.038,.94,1.03,h+.54,h+1.02,dark)
            if stair and L>26:
                p=Polygon([s.p(mid+x,y) for x,y in [(-2.2,-2.7),(-2.2,-6.8),(2.2,-6.8),(2.2,-2.7)]])
                if g.contains(p):
                    o.prism(p,top,H+1.44,main)
                    o.prism(p.buffer(.14,join_style='mitre'),H+1.44,H+1.59,pale)
        for j in range(1,n):
            h=z0+j*story
            s.box(.08,L-.08,0,.106,h-.18,h-.056,pale)
    o.data.update(eave_m=top,entrance='[推断补全] 无逐栋实景，门窗分布及屋面仅表示大致尺度。')
