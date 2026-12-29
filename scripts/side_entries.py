"""广严大道一侧入口。按照片册 3、23、42 和 IMG-10、12 推算构件大小。"""
from meshkit import *
from campus_halls import Face
CREAM,EDGE,DARK,BROWN,GLASS='#e9e5da','#b1aba2','#31363b','#503739','#3c5864'

def sidewall(g):
    # Only the west end is shown clearly. Do not mirror doors onto the east end.
    return max(((a,b) for a,b in segments(g) if (b[1]-a[1])/length(a,b)<-.98),key=lambda pair:length(*pair))

def glazed(f,x,w,d,light):
    r=w/2
    f.box(x-r-.11,x+r+.11,.4,3.47,d,DARK,d-.16)
    f.quad(x-r,x+r,.48,3.37,d+.012,light)
    for j in range(-2,3):
        a=x+j*w/4
        f.box(a-.034,a+.034,.47,3.4,d+.068,EDGE,d+.02)
    for z in (.49,2.68,3.39):f.box(x-r,x+r,z-.04,z+.04,d+.073,EDGE,d+.01)
    for s in (-1,1):
        a=x+.14*s
        f.line((a,1.18,d+.13),(a,1.98,d+.13),.026,'#c8af79')
        for h in (1.18,1.98):f.line((a,h,d+.06),(a,h,d+.13),.023,EDGE)
        f.box(x+s*(r+.15)-.12,x+s*(r+.15)+.12,.42,3.66,d+.21,DARK,d-.17)
    f.box(x-r-.29,x+r+.29,3.48,3.63,d+.24,EDGE,d-.13)
    for i in range(3):
        l=1.46-i*.33
        f.box(x-r-.33,x+r+.33,.024,.17+i*.133,d+l,'#bdb9b2',d-.08)

def add_side_entries(o,g,oid):
    f=Face(o,*sidewall(g))
    assert f.v<-.98 and f.L>22
    w=f.L/2
    xs=[]
    # The west-end roof is a low pale coping, with a continuous slim rainwater lip.
    f.box(-w-.11,w+.11,21.93,22.17,.63,EDGE,-.21)
    f.box(-w-.19,w+.19,22.15,22.34,.74,CREAM,-.23)
    if oid==770814728:
        # Two glass door sets flank the round stair. The gallery is open above.
        f.box(-w,w,.1,3.72,.52,'#60534f',.43)
        o.prism(Point(f.p(0,.15)).buffer(3.21,quad_segs=7),.1,3.84,'#625453')
        for s in (-1,1):
            x=s*5.09;xs.append(x)
            glazed(f,x,3.22,.73,'#547381')
            for j in range(5):
                h=4.4+3.72*j
                a=s*8.42
                f.quad(a-.6,a+.6,h,h+2.11,.492,GLASS)
                f.box(a-.76,a+.76,h-.13,h,.61,CREAM,.47)
                f.box(a-.69,a+.69,h+2.09,h+2.22,.61,CREAM,.47)
                f.line((a,h,.51),(a,h+2.11,.51),.037,EDGE,4)
                f.line((a-.6,h+1.47,.5),(a+.6,h+1.47,.5),.032,CREAM,4)
                l,r=sorted([3.12*s,6.84*s])
                f.quad(l,r,h,h+2.9,.55,'#464644')
                f.line((l,h+2.83,.59),(r,h+2.83,.59),.046,'trim')
            for j in range(5):
                z=4.8+3.72*j
                f.quad(s*8.42-.5,s*8.42+.5,z,z+.014,.532,CREAM)
            f.box(s*7-.12,s*7+.12,.2,21.6,.74,CREAM,.47)
            f.box(s*(w-.25)-.24,s*(w-.25)+.24,.2,21.87,.55,BROWN,.46)
    else:
        # Sparse end elevation with continuous dark floor bands and a small gable.
        f.box(-w,w,.11,21.95,.21,'#d2cbbf',-.01)
        for j in range(6):
            h=j*3.62
            f.box(-w,w,h+.25,h+.53,.42,BROWN,.17)
            for x in (0,w-1.62,-w+1.67):
                if not j and not x:continue
                r=1.54 if x==0 else .93
                f.quad(x-r,x+r,h+1.17,h+3.29,.244,'#60727a')
                for a in np.linspace(x-r,x+r,5 if not x else 3):
                    f.line((a,h+1.17,.26),(a,h+3.29,.26),.046,CREAM,4)
                f.line((x-r,h+2.69,.26),(x+r,h+2.69,.26),.045,CREAM,4)
                f.box(x-r-.09,x+r+.09,h+1.03,h+1.18,.36,CREAM,.22)
        for x in (-w+.61,w-.61):
            f.line((x,.48,.54),(x,21.94,.54),.067,'#856e6d',5)
        for x in (-w+.41,w-.41):f.box(x-.32,x+.32,.13,21.9,.48,BROWN,.21)
        xs=[0.]
        glazed(f,0,3.52,.45,GLASS)
        for s in (-1,1):
            x=s*2.33
            f.box(x-.23,x+.23,.11,3.7,2.27,CREAM,1.8)
            for z in (.08,3.48):f.box(x-.33,x+.33,z,z+.29,2.37,EDGE,1.7)
        f.pediment(0,4.06,2.84,1.27,2.67,CREAM,.2)
        f.pediment(0,4.07,2.23,.89,2.715,'#b7afa2',2.67)
        f.line((0,4.48,2.72),(0,4.48,2.79),.24,EDGE,12)
        f.line((-2.15,3.61,1.58),(2.15,3.61,1.58),.035,'trim')
    o.data['side_entries']=dict(side='广严大道侧',center=[f.x,-f.y],azimuth_deg=round(degrees(atan2(f.v,-f.u))%360,3),
        doors=[[f.p(x,.65)[0],-f.p(x,.65)[1]] for x in xs],dimensions='[推断补全]')
