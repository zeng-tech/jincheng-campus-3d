"""东区看台。只追加跑道网格的地上构件，不添加 GIS 基底。
IMG-31、v1_06 与航拍可辨东侧位置、三联棚、舞台和绿阶红梯。
各段尺度由球场相对比例估计，排数、桁架分格与背面细部均为推断。
"""
from math import hypot
from meshkit import Polygon, LineString, loc, parts

def add_grandstand(o,g,q,geos,occupied,lamp_blocks):
    if o.data['source']!='way/770814099':
        return
    # Use the long straight nearest the east dorms, aligned on the midfield line.
    pitch=geos[612460523]
    sides=[(a,b) for ln in parts(g,'LineString') for a,b in zip(ln.coords,list(ln.coords)[1:])
           if abs(a[1]-b[1])>.7*(pitch.bounds[3]-pitch.bounds[1])]
    if not sides:return
    a,b=max(sides,key=lambda p:p[0][0]+p[1][0])
    if a[1]<b[1]:a,b=b,a
    length=hypot(b[0]-a[0],b[1]-a[1])
    ux,uy=(b[0]-a[0])/length,(b[1]-a[1])/length
    line=LineString([a,b])
    c=line.interpolate(line.project(pitch.centroid))
    # x right as viewed from midfield, d away from pitch. Preserve all eight lanes.
    offset=o.data['symbol_width_m']*.5+1.6
    def p(x,d):return (c.x+x*ux-(d+offset)*uy,c.y+x*uy+(d+offset)*ux)
    def at(x,d,h):return loc(p(x,d),h)
    def quad(x,y,i,j):return Polygon([p(x,i),p(y,i),p(y,j),p(x,j)])
    half=min(46.5,length*.484)
    if half<35:return
    footprint=quad(-half-.19,half+.19,-.5,14.67)
    if not geos[612460513].covers(footprint) or footprint.intersects(q):return
    for oid,shape in geos.items():
        if oid not in (612460513,770814099) and shape.distance(footprint)<3.4:return
    occupied.append(footprint.buffer(4.4))
    lamp_blocks.append(footprint.buffer(1.6))
    stone='#e8e4da';trim='#b7baba';green='#267254';red='#9c4741'
    iron='#657377';floor='#956455';steel='#e3e6e6';skin='#e4ded0';dark='#30444b'
    def block(x,y,d,t,z,h,mat):o.prism(quad(x,y,d,t),z,h,mat)
    def pipe(a,b,r=.044,mat=steel,n=4):o.pipe(at(*a),at(*b),r,mat,n)
    def panel(x,y,d,z,h,mat):
        o.quad(mat,at(x,d,z),at(y,d,z),at(y,d,h),at(x,d,h))
    def span(side,x,y):return sorted((side*x,side*y))
    def rail(a,b,d,h):
        pipe((a,d,h+1),(b,d,h+1),.063,iron)
        pipe((a,d,h+.45),(b,d,h+.45),.032,iron)
        n=max(1,round((b-a)/1.65))
        for i in range(n+1):
            x=a+(b-a)*i/n
            pipe((x,d,h),(x,d,h+1),.044,iron)
    # Narrow glazed openings and brown front edge, stairways at both ends of the dais.
    block(-half,half,2.13,14.18,.025,1.39,stone)
    block(-half,half,2.08,14.2,1.39,1.51,floor)
    block(-14.5,14.5,8.13,14.08,1.51,4.32,stone)
    block(-16,16,6.56,14.1,4.31,4.71,trim)
    o.cap(quad(-16,16,6.56,14.1),4.318,trim,down=True)
    block(-16,16,6.52,14.1,4.71,4.81,stone)
    rail(-15.93,15.93,6.65,4.81)
    for k in range(10):
        x=(k-4.5)*3.07
        for j in (-1,0,1):
            a=x+j*.68
            panel(a-.3,a+.3,2.095,.47,1.21,dark)
    for s in (-1,1):
        for i in range(8):
            l,r=span(s,14.33+i*.36,14.69+i*.36)
            block(l,r,.09,2.16,.028,1.51-i*.184,trim)
        for d in (.12,2.07):
            pipe((s*14.33,d,2.36),(s*17.21,d,.886),.056,iron)
            for i in (0,4,8):
                x=s*(14.33+i*.36)
                pipe((x,d,1.5-i*.184),(x,d,2.36-i*.184),.044,iron)
        # Stepped banks with two vertical red aisles on each side.
        l,r=span(s,16,half)
        rail(*span(s,17.3,half),2.22,1.51)
        for j in range(10):
            d=3.28+j*1.058;z=1.51+.327*(j+1)
            block(l,r,d,d+1.058,1.5,z,green)
            panel(l,r,d-.01,z-.055,z,'#549678')
            for x in (23.55,half-5.33):
                u,v=span(s,x-.71,x+.71)
                block(u,v,d-.527,d+.003,z-.327,z-.147,red)
                block(u,v,d-.012,d+.522,z-.32,z+.014,red)
                o.cap(quad(u,v,d+.514,d+1.058),z+.014,red)
        block(l,r,13.86,14.18,1.46,5.65,stone)
        block(*span(s,15.47,16.07),6.8,14.11,1.49,4.8,stone)
        rail(l,r,13.91,5.61)
    # Three curved textile panels, silver triangulated edges and tied-back rafters.
    bay=11.13
    def curve(k,f,t,dz=0):
        x=(k+f-1.5)*bay
        z=11.62-2.56*t+1.37*(4*f*(1-f))+.27*(4*t*(1-t))
        return x,13.8*t,z+dz
    for k in range(3):
        for j in range(12):
            l,r=j/12,(j+1)/12
            for t in (0,.25,.5,.75):
                o.quad(skin,*[at(*curve(k,f,d)) for f,d in ((l,t),(r,t),(r,t+.25),(l,t+.25))])
            for t in (0.,1.):
                pipe(curve(k,l,t),curve(k,r,t),.066)
                pipe(curve(k,l,t,-.62),curve(k,r,t,-.62),.062)
                pipe(curve(k,l,t,-.62*(j%2)),curve(k,r,t,-.62*((j+1)%2)),.038)
        for pos in (.21,.78):
            x,d,z=curve(k,.5,pos,-.04)
            pipe((x,d,z),(x,d,z-.22),.037,iron)
            block(x-.24,x+.24,d-.22,d+.22,z-.63,z-.18,dark)
            o.cap(quad(x-.21,x+.21,d-.17,d+.17),z-.632,'lamp',down=True)
    for i in range(4):
        x=(i-1.5)*bay
        col=x*.937
        for d in (6.87,13.57):
            pipe((col,d,4.77),(col,d,9.3),.131,iron,7)
            pipe((col,d,7.19),(x,d-1.47,9.14 if d>10 else 10.08),.081)
        pipe((col,6.87,8.75),(col,6.87,14.48),.082,steel,5)
        pipe((col,6.87,14.19),(x,0,11.65),.046)
        pipe((col,6.87,14.19),(x,13.8,9.08),.046)
        for j in range(8):
            a,b=j/8,(j+1)/8
            pipe(curve(i,0,a),curve(i,0,b),.071)
            pipe(curve(i,0,a,-.65),curve(i,0,b,-.65),.057)
            pipe(curve(i,0,a,-.65*(j%2)),curve(i,0,b,-.65*((j+1)%2)),.045)
    pipe((-1.50*bay,13.57,8.55),(1.50*bay,13.57,8.55),.11,iron,6)
    pipe((-1.50*bay,6.87,9.98),(1.50*bay,6.87,9.98),.09,steel,6)
    pipe((-1.405*bay,6.87,14.17),(1.405*bay,6.87,14.17),.089)
    o.data['grandstand']=dict(side='东侧宿舍一边，正对球场中线',source_axis='way/770814099',
        evidence='IMG-31、补充实拍 v1_06、定位影像',centre_EN_m=[round(v,2) for v in p(0,7.1)],
        finish='三联弧棚、桁架、主席台、双侧绿阶与红色梯道',
        dimensions='[推断补全] 依据跑道和场地比例估算尺度、阶座排数与桁架分格，无独立测绘面。')
