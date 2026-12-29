"""学生公寓分区立面。所有局部尺寸为影像比例估计，基底、层数和楼名沿用 GIS 与施工单。"""
from random import Random
from PIL import Image, ImageDraw
from meshkit import Polygon, parts, segments

MILK = '#efe8dc'
SAND = '#c5b9aa'
RED = '#96534d'
IRON = '#414d50'
STONE = '#897b70'

def build_dorm_textures():
    # One 4 x 4 repeat per elevation type. Recesses, curtains and condensers
    # are drawn here. Slabs, rails, dividers and pilasters are actual geometry.
    def atlas(style):
        rng=Random('JC '+style)
        paint={'east':'#f0e5dc','west':'#99594f','stair':'#a35b4c',
               'hall':'#bcb6a9','room':'#e8dfd0','attic':'#573d3c',
               'balcony':'#a3998c','south':'#f0ece1'}
        base=Image.new('RGB',(512,512),paint[style])
        light=Image.new('RGB',base.size)
        d,e=ImageDraw.Draw(base),ImageDraw.Draw(light)
        for j in range(4):
            for i in range(4):
                x,y=i*128,j*128
                def block(l,t,r,b,color,glow='black'):
                    rect=x+l,y+t,x+r,y+b
                    d.rectangle(rect,color)
                    e.rectangle(rect,glow)
                def window(l,t,r,b,panes,frame):
                    block(l-3,t-4,r+2,b+2,'#755f56')
                    block(l-2,t-2,r+2,b+1,frame)
                    lit=rng.random()<.21
                    for a in range(panes):
                        u=l+(r-l)*a//panes
                        v=l+(r-l)*(a+1)//panes-2
                        color=rng.choice(('#273032','#38484b','#2d4148','#52636a','#465359'))
                        light=rng.choice(('#f6db97','#ffe2bb','#f5bb78')) if lit else 'black'
                        block(u,t,v,b,color,light)
                        block(u,t,v,t+5,'#20313a')
                        block(u,t+6,u,b,'#a4abaa')
                        if rng.random()<.38:
                            block(u+1,t+6,v,rng.randint(t+8,b-7),rng.choice(('#6e726c','#918579','#8d918a')))
                    block(l,t+13,r,t+15,frame)
                    block(l-3,b+2,r+3,b+4,'#dfd9cd')
                    block(l-3,b+5,r+3,b+6,'#80776e')
                def condenser(a,b):
                    block(a+1,b+2,a+28,b+20,'#574e46')
                    block(a,b,a+26,b+17,'#ddd9ce')
                    block(a+2,b+2,a+16,b+15,'#6a6c66')
                    for u in range(3,16,3):block(a+u,b+2,a+u,b+15,'#b7b7ac')
                    block(a+20,b+3,a+25,b+5,'#53778b')
                block(0,0,127,3,'#c2b9ac' if style in ('room','south','east') else '#65574c')
                if style=='east':
                    window(21,27,107,90,3,IRON)
                    if i%2:window(5,54,15,80,1,IRON)
                if style=='west':
                    block(0,101,127,106,'#7a4037')
                    block(0,107,127,127,MILK)
                    window(12,18,89,91,3,'#c8bfae')
                    condenser(96,72)
                if style=='stair':
                    window(8,12,120,94,3,IRON)
                    block(0,100,127,106,'#71382f')
                if style in ('room','south','attic'):
                    # The older wings have narrow paired lights, with wider
                    # cream piers at the stairs. The top floor is brick-faced.
                    window(13,21,76,93,3,'#bfbeb5')
                    window(91,27,114,63,1,'#c8c2b7')
                    if (i+j)%3!=1:condenser(89,76)
                    if style=='attic':
                        block(0,0,6,127,MILK)
                        block(121,0,127,127,MILK)
                if style in ('balcony','hall'):
                    block(0,0,127,11,'#695a52')
                    block(0,12,127,20,'#897b70')
                    window(14,23,49,119,2,IRON)
                    window(59,23,115,88,3,'#c6c5ba')
                    block(40,76,48,78,'#d0bd8d')
                    if style=='balcony':
                        condenser(83,97)
                        for u in range(12,120,7):block(u,91,u+1,118,'#555653')
                        block(10,90,118,92,'#424545')
        return base,light
    return {'dorm_'+key:atlas(key) for key in ('east','west','stair','room','attic','south','hall','balcony')}


def relief(s,l,r,d,b,t,color,back=0,cap=True):
    """Projection attached to an existing face. Omit the concealed back panel."""
    s.panel(l,r,b,t,color,d)
    q=s.at
    for x in (l,r):
        s.o.quad(color,q(x,back,b),q(x,d,b),q(x,d,t),q(x,back,t))
    if cap:
        for z in (b,t):
            s.o.quad(color,q(l,back,z),q(r,back,z),q(r,d,z),q(l,d,z))


def entry(s,c,w,story,plaque=None):
    # Glazed access doors, transom, stone jambs, receiver and metal canopy.
    b=story*.80
    left,right=c-w/2,c+w/2
    s.panel(left,right,.18,b,IRON,.39)
    s.panel(left+.28,right-.28,.21,b-.08,'life_glass',.42,.50,.25)
    for x in (left,right):
        relief(s,x-.25,x+.25,.69,.18,b+.45,SAND)
    for x in (c-w*.21,c,c+w*.21):s.panel(x-.055,x+.055,.21,b,IRON,.44)
    for x in (c-.1,c+.1):s.panel(x-.03,x+.03,.97,1.48,MILK,.47)
    s.panel(left,right,b-.56,b-.48,IRON,.48)
    s.panel(right-.21,right+.04,1.1,1.48,IRON,.70)
    s.panel(right-.17,right,1.34,1.38,'trim',.715)
    relief(s,left-.69,right+.69,1.96,b,b+.23,IRON)
    s.strip(left-.66,right+.66,1.98,b+.03)
    for x in (left+.34,right-.34):
        q=s.at
        s.o.quad(IRON,q(x-.05,1.92,b+.21),q(x+.05,1.92,b+.21),
                 q(x+.05,.13,b+.83),q(x-.05,.13,b+.83))
    if plaque:
        relief(s,c-1.69,c+1.69,.55,b+.22,b+1.14,RED)
        s.tag(plaque,c,3.22,b+.24,.88,.57)
    for i in range(2):
        relief(s,left-.33,right+.33,1.51-i*.52,.025+i*.085,.11+i*.085,SAND)


def balcony(s,story,n,nbays,style,offset):
    # Continuous slab edges plus true projecting partitions cast shadows
    # across the recessed door/window plane. No pipes on individual windows.
    L=s.L
    start=.18+story
    top=.18+story*n
    left,right=.45,L-.45
    depth=.88 if style=='hall' else .77
    s.panel(0,L,start,top,'dorm_'+style,.0,nbays/4,(n-1)/4)
    for j in range(1,n):
        z=.18+j*story
        relief(s,left,right,depth,z-.15,z+.18,MILK)
        s.panel(left,right,z+.18,z+(.56 if style=='hall' else .42),SAND,depth-.06)
        for y in (.69,1.04):s.panel(left,right,z+y,z+y+.072,IRON,depth-.03)
    # The same thin upright supports all stacked guardrails.
    for j in range(nbays+1):
        x=max(left+.065,min(right-.065,j*L/nbays))
        if j in (0,nbays) or (style=='balcony' and j%2==offset):
            relief(s,x-.085,x+.085,depth+.02,start-.16,top,MILK,cap=False)
        else:
            s.panel(x-.048,x+.048,start,top,IRON,depth-.04)
    relief(s,left-.12,right+.12,depth+.14,top-.21,top+.01,MILK)

def tower_edge(s,east,story,n,H):
    # IMG-31 and addendum v1_06-08: interrupted terracotta fins,
    # a slender stair light on the end wall, and an open roof screen.
    L=s.L
    roof=.18+story*n
    c=L*.5
    bays=max(3,round(L/3.68))
    if L<28:
        s.panel(0,L,.18,roof,MILK,0)
        relief(s,c-1.46,c+1.46,.13,.18,roof,RED)
        s.panel(c-1.31,c+1.31,.18,roof,'dorm_stair',.15,.25,n/4)
        for i,x in enumerate((L*.052,L*.948)):
            for j in range(3):
                z=story*(i*.8+j*4.1)
                relief(s,x-.24,x+.24,.115,z+.44,min(z+story*3.18,roof-.51),RED)
    else:
        if east:
            # One long face looks out from the corridor, the opposite face
            # contains deeper bays. Return the pattern on the angled towers.
            if s.u<-.6:
                balcony(s,story,n,bays,'balcony',0)
                s.panel(0,L,.18,.18+story,'dorm_east',0,bays/4,.25)
            else:
                s.panel(0,L,.18,roof,'dorm_east',0,bays/4,n/4)
            for j in range(2,bays-1,3):
                x=L*j/bays
                d=.93 if s.u<-.6 else .29
                for m in range(3):
                    z=story*(m*4+.34*(j%2))
                    relief(s,x-.39,x+.39,d,z+.28,min(z+story*3.55,roof),RED)
            for x in (L*.028,L*.972):
                relief(s,x-.18,x+.18,.24,.18,roof,MILK)
        else:
            s.panel(0,L,.18,roof,'dorm_west',0,bays/4,n/4)
            for j in range(1,n):
                z=.18+j*story
                relief(s,.06,L-.06,.31,z-.25,z+.08,MILK)
                s.panel(.27,L-.27,z+.63,z+.72,IRON,.24)
            for j in range(0,bays+1):
                x=max(.19,min(L-.19,L*j/bays))
                relief(s,x-.13,x+.13,.34,.19,roof,MILK if j%4==0 else RED,cap=False)
        relief(s,.06,L-.06,.32,roof-.38,roof,MILK)
    # Rectangular grilles around the parapets, following the true footprint.
    count=max(2,round(L/1.86))
    relief(s,0,L,-.02,H+1.27,H+1.55,MILK,-.33)
    for j in range(count):
        x=j*L/count
        relief(s,x,x+.18,-.035,H,H+1.27,MILK,-.21,False)


def low_edge(s,story,n,inner,court,east,offset):
    L=s.L
    roof=.18+story*n
    att=roof-story
    bays=max(2,round(L/3.74))
    if L<23:
        s.panel(0,L,.18,roof,MILK,0)
        s.panel(0,L,.18,1.05,'#674548',.02)
        s.panel(0,L,att,roof,'#563a3a',.02)
        c=L*.5
        if court or east:
            relief(s,c-1.49,c+1.49,.25,.18,roof,RED)
            s.panel(c-1.15,c+1.15,.18,roof,'dorm_stair',.27,.25,n/4)
        else:
            for j in range(n):
                z=.18+j*story+story*.23
                s.panel(c-.48,c+.48,z,z+1.45,'#364245',.054)
                relief(s,c-.57,c+.57,.13,z-.1,z,MILK)
                s.panel(c-.48,c+.48,z+1.02,z+1.1,STONE,.064)
        for x in (1.11,L-1.11):
            relief(s,x-.073,x+.073,.18,.18,roof,SAND,cap=False)
    else:
        # Double courtyards: small paired openings on the public side
        # (v2_03-05), continuous open galleries turned inward.
        if inner:
            gallery='hall'
        elif court:
            gallery=None
        elif east:
            gallery='hall' if s.u>.53 else ('balcony' if s.v>.52 else None)
        else:
            gallery='balcony' if s.u>.53 or s.v>.52 else None
        if gallery:
            s.panel(0,L,.18,.18+story,'dorm_room',0,bays/4,.25)
            balcony(s,story,n,bays,gallery,offset)
        else:
            style='dorm_south' if court else 'dorm_room'
            s.panel(0,L,.18,roof if court else att,style,0,bays/4,(n if court else n-1)/4)
            if not court:
                s.panel(0,L,att,roof,'dorm_attic',0,bays/4,.25)
                relief(s,.02,L-.02,.26,att-.12,att+.06,MILK)
            for j in range(4,bays,5):
                x=L*j/bays
                relief(s,x-.19,x+.19,.17,.18,roof,MILK,cap=False)
                relief(s,x-.03,x+.04,.21,.18,roof,SAND,.17,False)
            for j in range(1,n):
                z=.18+j*story
                s.panel(.03,L-.03,z-.074,z+.044,SAND,.05)
    relief(s,0,L,.32,roof-.27,roof+.07,MILK)
    s.panel(0,L,roof-.36,roof-.27,STONE,.115)


def entry_points(outside,k,court):
    from recreation import _choose, EAST, WEST
    east,west=k in EAST,k in WEST
    back_row=k in (1015738902,1015738903)
    target=(-1,0) if west or back_row else ((1,0) if k in (770814074,770814075) else (0,-1))
    front=_choose(outside,target,30)
    # Service cores in the long slabs, repeated only where the block is long.
    positions=[(front,t*front.L) for t in ((.25,.75) if front.L>=83 else (.5,))]
    if court:
        other=_choose(outside,(0,1) if court else (-1,0),30)
        if other is not front:positions.append((other,other.L*.5))
    if east and len(outside)>4:
        other=max((s for s in outside if s.L>30 and abs(s.v)>.3),key=lambda e:-e.u)
        if other is not front:positions.append((other,other.L*.5))
    return positions

def model(o,g,edges,k,H,n):
    from recreation import _choose, _parapet, EAST, WEST
    roof=H-.53
    story=(roof-.18)/n
    east,west=k in EAST,k in WEST
    tower=east or west
    back_row=k in (1015738902,1015738903)
    court=any(len(p.interiors) for p in parts(g))
    east_low=k in (770814106,770814107)
    _parapet(o,g,roof,'#b6b5b5' if tower else '#847b76')
    # Identify the outer ring by segment identity. A courtyard never receives
    # a road entrance. Do not use the bounding box on an L, E or bent plan.
    outer_keys={(a,b) for p in parts(g) for a,b in segments(Polygon(p.exterior))}
    outside=[s for s in edges if (s.a,s.b) in outer_keys]
    for s in edges:
        if tower:tower_edge(s,east and not back_row,story,n,H)
        else:low_edge(s,story,n,s not in outside,court,east_low,k%2)
    positions=entry_points(outside,k,court)
    front=positions[0][0]
    for s,x in positions:
        entry(s,x,4.98 if tower else 4.05,story,
              ('18' if k==1490150447 else '17') if west else None)
    # Twin roof stair enclosures and slim ventilation plant, fitted only to
    # areas that are fully covered by the slab, including the recessed returns.
    apex=H+(1.55 if tower else 0)
    used=[]
    layout=[(front,t) for t in ((.2,.8) if front.L>=52 else (.43,))]
    if tower or court:layout.append((max((s for s in outside if s is not front),key=lambda s:s.L),.51))
    for s,t in layout:
        x=s.L*t
        def rect(l,r,b,a):return Polygon([s.p(u,v) for u,v in ((l,b),(r,b),(r,a),(l,a))])
        slab=rect(x-2.7,x+2.7,-2.35,-6.85)
        roofplate=slab.buffer(.16,join_style='mitre')
        if not g.contains(roofplate) or any(roofplate.intersects(v) for v in used):continue
        used.append(roofplate)
        o.prism(slab,roof,H+1.92,MILK if tower or court or east_low else '#674744')
        o.prism(roofplate,H+1.92,H+2.09,STONE)
        s.panel(x-.55,x+.55,roof,H+1.49,IRON,-2.33)
        for j in range(4):
            z=H+.7+j*.14
            s.panel(x+1,x+2.23,z,z+.086,IRON,-2.32)
        if tower:
            o.prism(rect(x-1.77,x+.16,-3.3,-5.25),H+2.09,H+2.64,SAND)
        apex=H+(2.64 if tower else 2.09)
    design=('东区后排红墙高层与浅色横带' if back_row else '东区暖白高层与断续红竖带' if east else '西区红墙高层与浅色横带' if west else
            '双院内廊与浅色小窗' if court else '独栋公寓与敞廊' if east_low else '浅墙、深色顶层与分户阳台')
    o.data.update(eave_m=round(roof,2),roof_apex_m=round(apex,2),dorm_design=design,
                  entrance='[推断补全] 外缘单元门与雨篷，位置及数量未实测',
                  dorm_entry_centres=[[round(s.p(x)[0],2),round(-s.p(x)[1],2)] for s,x in positions],
                  dorm_detail_note='[推断补全] 开间、分户栏板、外廊朝向、空调机位及楼梯间位置。')
