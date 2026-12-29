"""12 月 27 日沙盘与实拍。Face 的横坐标从观看者左至右，尺寸均为照片比例估计。"""
from meshkit import *
from campus_halls import Face
warm,stone,ivory,red,dark,iron,grey='#e9dfcd','#b6afa2','#faf6ec','#6d4241','#273239','#384146','#898781'

def grid(f,x,w,z,t,d,n,k,shade='#41585d',r=.046):
    l=x-w/2;b=x+w/2
    f.quad(l,b,z,t,d,shade)
    for a in np.linspace(l,b,n+1):
        f.line((a,z,d+.032),(a,t,d+.032),r,ivory,4)
    for h in np.linspace(z,t,k+1):
        f.line((l,h,d+.035),(b,h,d+.035),r,ivory,4)

def rail(f,l,b,h,d):
    for z in (h+.1,h+.95):
        f.line((l,z,d),(b,z,d),.042,iron,5)
    for i,x in enumerate(np.linspace(l,b,round((b-l)/.232)+1)):
        f.line((x,h,d),(x,h+.96,d),.031 if i%6==0 else .019,iron,4)

def lab(f,a,h):
    # #08 and #12. Only the farm side carries this sign, lift and latticework.
    f.o.data['west_entry']={'label':'创新创业学院  劳动学院','center':[f.x,-f.y],'source':'实拍 08、12 · 西端定位与构件尺寸推算'}
    f.box(-a,a,.15,h-.21,.2,warm,-.11)
    w=a*.56
    for s in (-1,1):
        x=s*(a-3.28)
        f.box(x-2.12,x+2.12,.18,h+.38,1.06,warm,.12)
        for z,t in [(.49,4),(4.3,8.2),(8.5,12.32),(12.59,h-.22)]:
            grid(f,x,3.58,z,t,1.095,4,round((t-z)/1.34),'#526567',.069)
            f.box(x-2.19,x+2.19,t,t+.135,1.19,stone,1)
        rail(f,x-2,x+2,h+.38,.94)
        for z in [4.27,8.39,12.46,16.21]:
            grid(f,s*(w+1.36),1.58,z,z+1.89,.235,2,2)
    lift=w+1.48
    f.box(lift-1.29,lift+1.29,.2,h+.39,1.97,iron,.19)
    grid(f,lift,2.52,.3,h+.36,2.01,2,14,'#314649',.09)
    for s in (-1,1):
        side=Face(f.o,f.p(lift+s*1.3,1.11+s*.87),f.p(lift+s*1.3,1.11-s*.87))
        grid(side,0,1.74,.24,h+.36,.025,1,14,'#365159',.078)
    f.box(lift-1.38,lift+1.38,h+.33,h+.55,2.11,ivory,.02)
    f.box(-w,w,.16,3.81,.27,'#292627',.15)
    for s in [-1,1]:
        grid(f,s*w*.44,w*.73,.18,3.46,.3,4,1,'#472c2b')
        for j in (0,1):
            x=s*(w-.28 if j else w*.36)
            f.box(x-.24,x+.24,.1,3.75,1.46,warm,.18)
    f.box(-w-.35,w+.35,3.58,5.54,1.75,warm,.15)
    f.box(-w-.38,w+.38,5.47,5.65,1.83,stone,1.37)
    f.quad(-w*.71,w*.71,3.78,5.32,1.79,'lab_sign')
    f.box(-w-.14,w+.14,5.62,11.74,1.51,stone,.18)
    grid(f,0,w*2,5.73,11.6,1.55,13,4,'#41545a',.06)
    f.box(-w-.25,w+.25,11.72,11.94,1.75,warm,.13)
    for z in [12.22,15.93]:
        for j in (-1,0,1):
            x=j*2*w/3
            grid(f,x,2*w/3-.39,z,z+1.63,.255,5,1,'#536369')
            f.box(x-w/3+.07,x+w/3-.07,z-.12,z,.44,ivory,.18)
            rail(f,x-w/3+.13,x+w/3-.13,z-.08,.39)
    for s in (-1,1):
        x=s*w/3
        f.line((x,11.92,.38),(x,h,.38),.095,ivory)
    rail(f,-a,a,h-.18,.09)
    f.box(-w-.6,w+.6,h+1.92,h+2.36,-.46,iron,-1.62)
    for x in np.linspace(-w,w,4):f.box(x-.23,x+.23,h-.46,h+1.95,-.71,warm,-1.36)
    # Triangular mast behind the right elevator.
    X=lift-1.05
    feet=[(X-1.37,-3.09),(X+1.37,-3.09),(X,-5.62)]
    for i,(x,d) in enumerate(feet):
        y,b=feet[i-1]
        f.line((x,h-.49,d),(x,h+13.9-i*.44,d),.053,iron)
        for j in range(4):
            z=h+.92+j*3.29
            for u in [z,z+.42]:f.line((x,u,d),(y,u,b),.039,iron,4)
            for k in range(6):
                def p(n):return (x+(y-x)*n/6,z+.42*(n%2),d+(b-d)*n/6)
                f.line(p(k),p(k+1),.028,iron,4)
            if j<3:f.line((x,z+.42,d),(y,z+3.29,b),.017,grey,4)

def stair(q,e):
    # #11. Faceted narrow openings follow the drum, including its curved head.
    p=Point(q.p(0,.15))
    def ring(r,z,t,m):q.o.prism(p.buffer(r,quad_segs=14),z,t,m)
    ring(3.18,.09,e+2.31,ivory)
    for z in [3.72,e-3.75,e-.52,e+2.02,e+2.33]:
        ring(3.27,z-.09,z+.09,stone)
        ring(3.37,z+.08,z+.18,ivory)
    for i in range(-6,7):
        a=i*pi/13
        def pt(r,t):return q.p(r*sin(a)+t*cos(a),.15+r*cos(a)-t*sin(a))
        f=Face(q.o,pt(3.2,-.37),pt(3.2,.37))
        f.quad(-.186,.186,e-.19,e+1.51,.018,dark)
        f.box(-.24,.24,e+1.48,e+1.57,.112,stone,-.06)
        for t in (-.29,.29):f.box(t-.047,t+.047,e+1.78,e+2.03,.14,stone,-.08)
    for j in range(7):
        z=4.03+j*1.95
        grid(q,-.66,.76,z,z+1.28,3.36,1,1,dark,.048)
        q.box(-1.13,-.18,z-.085,z,3.46,stone,3.)
    q.o.data['stair_evidence']='实拍 11 · 弧形窄窗、半层窗与挑檐'
    for s in [-1,1]:
        for j in range(1,6):
            z=3.72*j
            for x in np.linspace(3.25,6.86,9):
                q.line((x*s,z+.59,.88),(x*s,z+1.61,.88),.064,ivory,6)
                q.line((x*s,z+.77,.88),(x*s,z+1.09,.88),.099,ivory,6)
    q.box(-q.L/2,q.L/2,e-.29,e-.17,.64,stone,.38)

def corner(faces,e):
    q=next(f for f in faces if f.v<-.98 and f.L>22)
    end=next(f for f in faces if f.u>.99 and 15<f.L<17)
    q.o.data['photo_corner']='实拍 10 · 信义西翼转角为推断，保留原侧门'
    for f in (q,end):
        a=f.L/2
        rail(f,-a,a,e+.48,-.17)
        for j in range(6):
            z=.27+3.62*j
            for t in [z,z+.53]:f.box(-a,a,t,t+.105,.54,'#633f3e',.17)
        for x in (-a+.32,a-.32):f.box(x-.35,x+.35,.14,e+.1,.56,red,.13)
    for x in [-4.68,.34,4.8]:
        end.box(x-.27,x+.27,.12,e,.47,red,.04)
    x=end.L*.5-.96
    end.box(x-.7,x+.7,.6,e-.64,.66,iron,.12)
    for u in np.linspace(x-.67,x+.67,11):
        end.line((u,.63,.74),(u,e-.54,.74),.047,'#a9aeb0',4)
    for i in range(6):end.box(x-.74,x+.74,1.28+i*3.6,1.41+i*3.6,.78,grey,.47)

def rear_s(f,e):
    # #01. Three sets of doors under the vertical brick ribs of the swept gable.
    f.o.data['rear_source']='沙盘 01 · 背面中央门厅与屋脊延伸'
    f.box(-13,13,.16,4.06,.84,warm,.13)
    for x in [-8.18,0,8.18]:
        grid(f,x,6.84,.3,3.45,.89,6,1,'#29353d',.072)
        f.box(x-3.54,x+3.54,3.39,3.62,1.32,stone,.74)
    f.box(-13.3,13.3,3.85,e,.85,'#a9382b',.11)
    for x in np.arange(-10.5,11,3.5):
        for j in range(4):
            z=4.42+j*(e-4.4)/4
            grid(f,x,2.03,z,z+2.76,.89,2,2,'#32393c')
            f.box(x-1.21,x+1.21,z-.14,z,1.16,'#ce5b44',.77)
        for s in (-1,1):f.box(x+s*1.16-.1,x+s*1.16+.1,4.14,e,1.27,'#7c2e2b',.8)
    f.box(-13.4,13.4,e-.3,e+.87,1.56,'#812c24',-.47)
    f.box(-13.65,13.65,e+.81,e+1.39,1.67,iron,-.69)


def east_room(o,g):
    # #06. The nine measured segments around the outboard curve form one low bay.
    pts=list(g.exterior.coords)[:-1]
    head=max(range(len(pts)),key=lambda k:pts[k][0])
    # Derive both tangent breaks from the two long straight walls next to the curve.
    start=next(b for a,b in segments(g) if a[0]>70 and b[1]>a[1]+27)
    stop=next(a for a,b in segments(g) if a[0]>60 and b[0]<a[0]-30 and a[1]>50)
    i,j=pts.index(start),pts.index(stop)
    run=pts[i:j+1] if i<j else list(reversed(pts[j:i+1]))
    assert pts[head] in run and len(run)>=7
    # Complete the semicircular return over the edge of the full-height wing.
    k=(stop[0]-.24,start[1]-.12)
    plan=Polygon([*run,k])
    high=g.difference(plan)
    assert abs(high.area+plan.area-g.area)<.01 and high.is_valid
    o.prism(plan,.09,.54,stone)
    # Smooth the upper glazing through the measured vertices. Retain the exact GIS plinth.
    curve=[np.asarray(v) for v in run]
    smooth=[]
    for j,(p,q) in enumerate(zip(curve,curve[1:])):
        a=curve[j-1] if j else p*2-q
        b=curve[j+2] if j+2<len(curve) else q*2-p
        for t in [0,.25,.5,.75]:
            smooth.append(.5*(2*p+(q-a)*t+(2*a-5*p+4*q-b)*t*t+(3*p-a-3*q+b)*t**3))
    smooth.append(curve[-1])
    plan=Polygon([*smooth,k])
    assert plan.is_valid
    for a,b in zip(smooth,smooth[1:]):
        f=Face(o,a,b)
        grid(f,0,f.L,.53,10.74,.012,max(1,round(f.L/.85)),9,'#577177',.071)
        for z in (3.9,7.32):
            f.box(-f.L/2,f.L/2,z-.09,z+.09,.13,warm,-.04)
        f.line((-f.L/2,.41,.08),(-f.L/2,10.91,.08),.118,ivory,6)
    o.prism(plan.buffer(-.04),.54,10.73,'#455356')
    o.prism(plan.buffer(.16),10.73,11.04,warm)
    o.prism(plan,11.04,11.12,'#8e9497')
    o.prism(plan.difference(plan.buffer(-.32)),11.12,11.67,ivory)
    o.data['east_annex']='沙盘 06、07 · 东端低圆厅，三层玻璃窗格，层高推算'
    return high

def farm_pool(writer,g):
    # One display-only fishpond near the east edge of the farm. No new GIS feature.
    x,y=g.bounds[2]-11.3,g.bounds[1]+16.3
    c=(x,y)
    from shapely.affinity import scale
    pool=scale(Point(c).buffer(7.68,quad_segs=12),1,1.49)
    assert g.contains(pool.buffer(.6))
    obj=Object('farm_spray','water','display/farm_pool',name='农场喷泉水池（推算）',center=[x,-y],
               flags=['[推断补全]'],note='实拍 12 · 依据忠孝西侧入口方向估算，相对位置和水岸线待核。')
    obj.cap(pool,.27,'water',12)
    obj.prism(pool.buffer(.38).difference(pool),.14,.38,'#a9a18a')
    obj.prism(Point(c).buffer(.34),.24,.54,iron)
    for j in range(24):
        a=j*tau/24
        def v(t):
            r=(3.69+.48*sin(7*a))*t
            return loc((x+r*cos(a),y+r*sin(a)),.51-.24*t+(5.46+.91*cos(9*a))*t*(1-t))
        for i in range(11):
            obj.pipe(v(i/11),v((i+1)/11),.033-.0018*i,'#c5dede' if j%3 else '#94bbc5',4)
    for r in [3.91,4.29,4.94]:
        circle=Point(c).buffer(r,quad_segs=18)
        obj.cap(circle.difference(circle.buffer(-.045)),.282,'#94bdbc')
    writer.add(obj)
    return pool.buffer(.38)

def portico(o,at,u,v,span):
    # Shallow architrave between free-standing piers. Keep the passage open.
    def p(t,d):return at(u+d,v+span*t,2.84+.88*(1-(2*t-1)**2))
    for j in range(12):
        a=j/12;b=(j+1)/12
        for d in [-.23,.23]:
            o.quad(ivory,p(a,d),p(b,d),at(u+d,v+b*span,3.865),at(u+d,v+a*span,3.865))
            o.pipe(p(a,d),p(b,d),.065,stone,4)
        o.quad(stone,p(a,-.23),p(b,-.23),p(b,.23),p(a,.23))
