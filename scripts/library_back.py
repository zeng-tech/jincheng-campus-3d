"""IMG-23 – low rectangular reading wing and the rear facade below the dome.
Only wall + roof geometry is split. The GIS slab is emitted once by architecture.
"""
from meshkit import *
from campus_halls import Face

stone='#d6d5d3'
light='#ebe8de'
grey='#999598'
dark='#47535b'
glass='#364852'
metal='#64717d'

def prepare_library(o,g,h,eave):
    front=max(((a,b) for a,b in segments(g) if a[0]>b[0] and a[1]<b[1]),key=lambda q:length(*q))
    u=np.subtract(front[1],front[0])/length(*front)
    v=np.array([-u[1],u[0]])
    def pos(i,j):return front[0]+i*u+j*v
    def depth(pt):return np.dot(np.subtract(pt,front[0]),v)
    def dist(pt):return np.dot(np.subtract(pt,front[0]),u)
    maxdepth=max(map(depth,g.exterior.coords))
    def cut(depth_m):
        x0=min(map(dist,g.exterior.coords))-1
        x1=max(map(dist,g.exterior.coords))+1
        return Polygon([pos(x0,depth_m),pos(x1,depth_m),pos(x1,maxdepth+1),pos(x0,maxdepth+1)])
    # Preserve the approved front facade + dome. The prior split remains a
    # datum for landmarks.library's inscribed-circle solver only.
    old=Polygon([pos(-150,maxdepth*.545),pos(180,maxdepth*.545),pos(180,maxdepth+5),pos(-150,maxdepth+5)])
    datum=g.difference(old)
    c0=np.asarray(sh.maximum_inscribed_circle(datum,tolerance=.07).coords[0])
    c=c0+u*np.dot(np.add(*front)/2-c0,u)
    rad=min(Point(c).distance(datum.boundary)*.67,length(*front)*.219)
    # The central high section ends just beyond the rear of the dome drum.
    # Only a short projection past the two side wings remains.
    split=depth(c)+rad*1.24+.62
    high=g.difference(cut(split));low=g.intersection(cut(split))
    assert high.covers(Point(c).buffer(rad*1.24))
    assert abs(high.area+low.area-g.area)<.0001
    o.data.update(rear_evidence='IMG-23 · PDF 27、39、40',rear_levels=2,rear_roof_m=9.88,
                  rear_start_depth_m=round(split,2),rear_depth_m=round(maxdepth-split,2),
                  rear_treatment='主楼在穹顶基座后收口，附楼两层、平屋面、端部收窄、双门与上层横窗。')
    # Two levels, a recessed roof terrace and a small coping, matching the
    # lower silhouette in the rear night photograph.
    o.sides(low,0,.47,grey)
    o.sides(low,.47,9.03,stone)
    o.prism(low,9.03,9.36,'#939597')
    rim=low.difference(low.buffer(-.27,join_style='mitre'))
    o.prism(rim,9.36,9.84,stone)
    inset=low.buffer(-1.3,join_style='mitre')
    o.cap(inset,9.374,'#aaa6a5')
    for a,b in segments(low):
        f=Face(o,a,b);w=f.L*.5
        if abs(depth(a)-split)<.01 and abs(depth(b)-split)<.01:continue
        is_end=min(depth(a),depth(b))>maxdepth-.35
        # Slender continuous shadow line below the projecting eave.
        f.box(-w,w,8.38,8.55,.34,metal)
        f.box(-w,w,8.55,8.88,.46,light)
        f.box(-w,w,9.77,9.88,.12,light)
        if is_end:
            o.data['rear_end_width_m']=round(f.L,2)
            bay=(f.L-3.18)/10
            left=-5*bay
            # The low end wall has two glazed entrances under one shared brow.
            f.box(left-.52,-left+.52,5.04,5.45,1.45,light)
            f.box(left-.54,-left+.54,4.91,5.04,1.46,dark)
            for i in range(10):
                l=left+i*bay+.18;r=l+bay-.36
                door=i in (1,8)
                base=.44 if door else .94
                f.quad(l,r,base,4.81,.051,'#24333a' if door else glass)
                for j in range(1,4):
                    x=l+(r-l)*j/4
                    f.line((x,base,.12),(x,4.83,.12),.052,light,4)
                for y in (base,3.29,4.78):f.line((l,y,.15),(r,y,.15),.064,light,4)
                if door:
                    for x in ((l+r)/2-.14,(l+r)/2+.14):
                        f.line((x,1.4,.22),(x,2.44,.22),.036,'#d8bd84',5)
                    for k in range(3):
                        f.box(l-.76,r+.76,0,.46-.145*k,1.18+.38*k,stone,1.17+.38*(k-1) if k else 0)
                    for x in (l-.68,r+.68):
                        f.box(x-.095,x+.095,0,.56,2.03,'#adaaaa')
                f.box(l-.42,l-.06,0,5.03,.69,light)
            f.box(-left-.24,-left+.14,0,5.03,.69,light)
            f.quad(left,-left,5.86,7.75,.055,glass)
            for x in np.linspace(left,-left,29):
                f.line((x,5.86,.11),(x,7.75,.11),.043,light,4)
            f.box(left-.48,-left+.48,5.6,5.85,.45,stone)
            f.box(left-.58,-left+.58,7.78,8.06,1.15,light)
            f.box(left-.48,-left+.48,7.66,7.78,1.14,dark)
            for x in (left,-left):
                f.box(x-.108,x+.108,5.81,7.77,.34,stone)
        elif f.L>8:
            n=max(2,round(f.L/4.35))
            for j in range(n):
                l=-w+.58+j*f.L/n;r=l+f.L/n-1.16
                f.quad(l,r,1.05,4.71,.063,glass)
                f.quad(l,r,5.99,7.61,.063,dark)
                for x in np.linspace(l,r,4):
                    f.line((x,1.02,.13),(x,4.72,.13),.047,light,4)
                    f.line((x,5.99,.13),(x,7.62,.13),.043,light,4)
                f.line((l,3.96,.13),(r,3.96,.13),.048,light,4)
                f.box(l-.14,r+.14,4.71,4.88,.31,light)
                f.box(l-.14,r+.14,7.61,7.78,.31,light)
                f.box(l-.91,l-.26,.24,8.49,.315,light)
            f.box(-w,w,5.31,5.48,.25,light)
    # V2/01-04, V4/01-10: pale flat decks behind blue mansard edges, grey
    # centre, ribbed low rectangle on the annex. Leave the lit dome untouched.
    plate=high.buffer(-3.14,join_style='mitre')
    def rect(x1,x2,y1,y2):return Polygon([pos(x1,y1),pos(x2,y1),pos(x2,y2),pos(x1,y2)])
    core=rect(-.58,length(*front)+.58,-2,split+1)
    for p in parts(plate.difference(core)):
        o.prism(p,h+.012,h+.061,'#c8c1b4')
        rim=p.difference(p.buffer(-.29,join_style='mitre'))
        o.prism(rim,h+.061,h+.27,grey)
    o.cap(plate.intersection(core),h+.079,grey)
    mid=(min(map(dist,low.exterior.coords))+max(map(dist,low.exterior.coords)))*.5
    q=rect(mid-11,mid+11,split+6,maxdepth-5.3)
    assert low.covers(q)
    o.prism(q,9.39,9.99,metal)
    o.cap(q.buffer(-.39,join_style='mitre'),10.012,'#a19e99')
    for j in range(15):
        y=split+6.4+j*(maxdepth-12.2-split)/14
        o.prism(rect(mid-10.84,mid+10.84,y,y+.09),10.013,10.061,'#c8c1b4')
    for s in [-1,1]:
        x=mid+s*17.12
        row=rect(x-2.52,x+2.52,split+7,split+10.25)
        if low.covers(row):
            o.prism(row,9.39,10.64,dark)
            o.prism(row.buffer(.11,join_style='mitre'),10.64,10.82,light)
            for k in range(5):
                a=x-2.47+1.2*k
                o.prism(rect(a,a+.088,split+6.94,split+7.1),9.4,10.64,stone)
    o.data['deck_evidence']='v2 01–04、v4 01–10 · 浅色翼楼平台、灰色主楼屋面和后附楼顶分区，尺寸按画面估计。'
    # Rear of the reading room above the low part, plus the two rear wings.
    for a,b in segments(high):
        if dist(a)-dist(b)<length(*front)*.5:continue
        f=Face(o,a,b);w=f.L*.5
        if abs(depth(a)-split)<.01:
            # Central curtain wall split by pale piers and a wide cornice.
            f.box(-w,w,9.23,h-.35,.57,stone)
            f.box(-w-.16,w+.16,h-.48,h+.03,.82,light)
            f.box(-w*.68,w*.68,h-.16,h+.41,1.05,stone,-1.8)
            span=w*.64
            for j in range(6):
                l=-span+span*j/3;r=l+span/3
                for z in (10.14,14.67):
                    f.quad(l+.64,r-.64,z,z+3.34,.66,'gym',.25,.25)
                    f.box(l+.5,r-.5,z-.12,z+.03,.91,light,.54)
            for x in np.linspace(-span,span,7):
                f.box(x-.33,x+.33,9.52,h-1.83,1.19,light,.5)
            for z in (10.07,14.24,18.32,h-1.89):
                f.box(-span-.65,span+.65,z,z+.24,1.22,light,.54)
            for z in (18.41,h+.02):
                f.line((-w,z,.87),(w,z,.87),.077,'trim',5)
        else:
            # Both returns in IMG-23 carry the same rhythm of arches and dormers.
            f.quad(-w,w,1.19,8.3,.31,stone)
            for i in range(5):
                x=(i-2)*2*w/5;rr=.162*w
                f.arch(x,5.19,rr,3.96,.41,glass)
                for dx in (-.55,0,.55):
                    f.line((x+dx*rr,1.23,.46),(x+dx*rr,5.19+rr*.68*sqrt(1-dx*dx),.46),.052,light,4)
                f.line((x-rr,5.19,.46),(x+rr,5.19,.46),.075,light,4)
            for i in range(8):
                x=(i-3.5)*w/4;d=.066*w;z=eave+.16;top=z+2.44
                f.quad(x-d,x+d,z,top,-.23,light)
                f.quad(x-d+.15,x+d-.15,z+.17,top-.13,-.19,glass)
                f.line((x,z+.08,-.17),(x,top,-.17),.046,light,4)
                o.tri(light,f.vtx(x-d,top,-.23),f.vtx(x+d,top,-.23),f.vtx(x,top+.69,-.23))
                for t in (x-d,x+d):
                    o.quad(stone,f.vtx(t,z,-.23),f.vtx(t,top,-.23),f.vtx(t,top,-5),f.vtx(t,z,-5))
                    o.quad(metal,f.vtx(t,top,-.23),f.vtx(x,top+.69,-.23),f.vtx(x,top+.69,-5),f.vtx(t,top,-5))
                    f.line((t,top,-.16),(x,top+.69,-.16),.062,'trim',4)
                    f.line((t,z,-.16),(t,top,-.16),.049,'trim',4)
            for z in (8.5,eave):
                f.line((-w,z,.43),(w,z,.43),.105,'trim',5)
    flank_gallery(o,high,u,eave)
    return high,datum

def flank_gallery(o,high,axis,eave):
    # Field photos 27/39/40: three stacked shallow balconies, flower troughs
    # and differently sized dormers on each short return of the high wing.
    for a,b in segments(high):
        if abs(np.dot(np.subtract(a,b),axis))>1.1 or length(a,b)<18:continue
        f=Face(o,a,b);w=f.L*.5
        f.box(-w,w,.23,9.39,.34,'#b2aeaa')
        f.box(-w,w,9.39,eave-.25,.34,'#e3ddd2')
        f.box(-w,w,9.29,9.55,.57,light)
        f.box(-w,w,eave-.37,eave+.04,.61,light)
        # Fenestration and three side balconies. The opposite return follows
        # the same pattern where the trees and roof hide architectural details.
        for i in range(4):
            z=.54+4.71*i
            for x,r in [(-w*.79,.9),(-w*.31,1.14),(.02,2.06),(w*.31,1.14)]:
                f.quad(x-r,x+r,z,z+3.23,.43,glass)
                for dx in np.linspace(-r,r,3 if r<2 else 6):
                    f.line((x+dx,z,.47),(x+dx,z+3.23,.47),.053,light,4)
                for y in (z,z+2.39,z+3.23):
                    f.line((x-r,y,.48),(x+r,y,.48),.071,light,4)
            if i==0:continue
            # PDF 27: shadowed glass reveals, a raised planter and slim balcony rails.
            for m in (-1,1):
                x=m*w*.31
                f.box(x-1.25,x+1.25,z+3.23,z+3.38,.61,light,.31)
                f.line((x-1.12,z+2.37,.51),(x+1.12,z+2.37,.51),.05,light,4)
            r=w*.427
            f.box(-r,r,z-.47,z+.17,2.34,stone)
            f.box(-r,r,z+.11,z+.25,2.46,light)
            f.box(-r,r,z+.25,z+.49,2.32,grey,1.82)
            f.box(-r,r,z+.45,z+.58,2.41,light,1.77)
            f.line((-r,z+1.05,2.37),(r,z+1.05,2.37),.054,metal,4)
            for u in np.linspace(-r,r,14):
                f.line((u,z+.53,2.37),(u,z+1.06,2.37),.034,metal,4)
            for s in (-1,1):
                f.line((s*r,z+1.05,.39),(s*r,z+1.05,2.37),.045,metal,4)
            for j in range(14):
                x=r*(-.92+j*.142)
                plant=['#57683b','#495c35','#7e5451','#486539'][j%4]
                f.line((x-.31,z+.68,2.09),(x+.34,z+.71+.09*cos(j*4),2.09),.22,plant,5)
        for x,r in [(-w*.66,1.15),(0.,2.04),(w*.66,1.15)]:
            z=eave+.15;top=z+2.5
            f.quad(x-r,x+r,z,top,-.21,light)
            f.quad(x-r+.15,x+r-.15,z+.17,top-.13,-.13,glass)
            for dx in np.linspace(-r+.2,r-.2,4 if r>1.3 else 3):
                f.line((x+dx,z+.08,-.08),(x+dx,top,-.08),.047,light,4)
            f.line((x-r,top-.84,-.08),(x+r,top-.84,-.08),.062,light,4)
            o.tri(light,f.vtx(x-r,top,-.23),f.vtx(x+r,top,-.23),f.vtx(x,top+.7,-.23))
            for t in (x-r,x+r):
                o.quad(stone,f.vtx(t,z,-.23),f.vtx(t,top,-.23),f.vtx(t,top,-5),f.vtx(t,z,-5))
                o.quad(metal,f.vtx(t,top,-.23),f.vtx(x,top+.7,-.23),f.vtx(x,top+.7,-5),f.vtx(t,top,-5))
                f.line((t,top,-.16),(x,top+.7,-.16),.066,light,4)
                f.line((t,z,-.16),(t,top,-.16),.062,light,4)
