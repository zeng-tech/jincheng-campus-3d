"""[推断补全] 基于校园照片配色的程序化材质。只生成图像，不定义建筑位置或轮廓。

立面纹理宽 4 开间、高 4 层，开间与层高的 UV 标尺均为 3.8 m。
图片顶部朝上。颜色贴图和自发光图均为 RGB/sRGB，采用固定种子复现亮窗。
"""
from math import pi
from random import Random
import numpy as np
from PIL import Image, ImageDraw


# 墙面、檐线、窗框、窗洞宽度、窗顶、窗台、玻璃竖向分格数
_WALL = {
    'library':   ('#d7d8da', '#f7fbfe', '#dfdcd1', 62, 21, 100, 3),
    'stone':     ('#e8dcc5', '#fcf1da', '#65564e', 64, 15, 111, 3),
    'gym':       ('#a7bac4', '#e7e9e5', '#b2c4ce', 122, 8, 116, 3),
    'canteen':   ('#e5cfb3', '#f8e6cb', '#d9dcd7', 103, 23, 94, 4),
    'academy':   ('#d8cac2', '#f6e8d3', '#ede4d8', 102, 13, 98, 4),
    'brick':     ('#b4553c', '#f6e8d3', '#d0d2ce', 76, 19, 99, 3),
    'vermilion': ('#c74d34', '#eb7851', '#405260', 78, 12, 105, 3),
    'white':     ('#eadfd0', '#fff7ed', '#e7e7da', 84, 25, 98, 3),
    'dorm':      ('#e4d2b7', '#f8ebd4', '#dad8c9', 90, 19, 108, 3)
}


def _tone(col, value):
    if isinstance(col, str):
        col = bytes.fromhex(col[1:])
    return tuple(max(0, min(255, int(c + value))) for c in col)


def _bay(style, floor, bay, rng):
    """128×128 像素一格。亮窗贴图与框、遮阳帘、栏杆逐像素对齐。"""
    wall, lip, frame, width, y1, y2, panes = _WALL[style]
    x1 = (128 - width) // 2
    x2 = 127 - x1
    base = Image.new('RGB', (128, 128), wall)
    emissive = Image.new('RGB', (128, 128))
    d, e = ImageDraw.Draw(base), ImageDraw.Draw(emissive)

    def rect(l, t, r, b, col, glow=None):
        if l <= r and t <= b:
            bounds = (l, t, r, b)
            d.rectangle(bounds, fill=col)
            e.rectangle(bounds, fill=glow or (0, 0, 0))

    # 石材、砖缝与层间装饰带
    if style in ('brick', 'academy'):
        for j in range(32):
            for k in range(-1, 9):
                x = k * 16 + j % 2 * 8
                rect(x, j*4, x+14, j*4+2, _tone(wall, rng.randrange(-7, 8)))
    elif style in ('library', 'stone', 'white'):
        for j in range(8):
            for k in (-1, 0, 1):
                x = k*64 + 32*(j % 2)
                rect(x, 16*j, x+63, 16*j+15, _tone(wall, rng.randrange(-4, 3)))
                rect(x, 16*j, x+63, 16*j, _tone(wall, -14))
                rect(x, 16*j, x, 16*j+15, _tone(wall, -10))
    elif style == 'dorm':
        rect(0, 0, 127, 127, '#ddc5ab')
        rect(0, 9, 12, 124, '#c77e5b')
        rect(116, 9, 127, 124, '#c77e5b')
        rect(14, 10, 113, 114, '#796554')
        rect(14, 10, 113, 17, '#4f4743')
    elif style == 'vermilion':
        rect(22, 0, 105, 127, '#81372c')
        rect(22, 0, 28, 127, '#692c25')
        rect(0, 0, 4, 127, '#d75d3e')
    elif style == 'canteen':
        rect(0, 101, 127, 127, '#a55b41')
        rect(0, 100, 127, 103, '#c18768')
    rect(0, 0, 127, 3, _tone(wall, -49))
    rect(0, 4, 127, 7, _tone(wall, -19))
    rect(0, 124, 127, 127, lip)
    if style in ('library', 'academy', 'brick', 'stone'):
        rect(0, 0, 5, 127, _tone(lip, -7))
        rect(6, 0, 7, 127, _tone(lip, -42))
        rect(8, 0, 11, 127, _tone(wall, -27))
        rect(122, 0, 127, 127, lip)
        rect(120, 0, 121, 127, _tone(lip, -21))
    if style == 'library':
        rect(x1-8, y1-10, x2+8, y1-4, '#fffbed')
        rect(x1-4, y1-4, x2+5, y1, '#b6a793')
        rect(x1-10, 108, x2+10, 118, '#d9d0bf')
        rect(x1-8, 109, x2+8, 117, '#f7efe0')
    if style == 'stone':
        rect(x1-9, 0, x2+9, 127, '#b7a895')
        rect(x1-7, 0, x2+7, 127, '#d7c6ae')
        rect(x1-2, 0, x2+2, 127, '#947562')
    if style in ('brick', 'academy'):
        rect(x1-6, y1-6, x2+6, y1-1, lip)
        rect(x1-2, y1-1, x2+4, y1+6, '#603931')
    # 玻璃幕墙与内凹窗。反光由天光蓝、檐下暗部、树冠色与随机卷帘共同形成。
    rect(x1-3, y1-2, x2+3, y2+4, _tone(wall, -50))
    rect(x1, y1, x2, y2, frame)
    sky = rng.choice(['#56798e', '#7694a3', '#557c90', '#587688', '#618391'])
    if style == 'gym':
        sky = rng.choice(['#4b8095', '#5a869a', '#43748a'])
    if style in ('academy', 'dorm', 'vermilion'):
        sky = _tone(sky, -19)
    lit = rng.random() < (0.18 if style in ('dorm', 'library') else 0.09)
    light = rng.choice(['#ffeabf', '#ffd99e', '#ffca87', '#ffefcf', '#f2f8fa'])
    if style == 'gym':
        light = '#e3f2fd'
    for i in range(panes):
        l = x1+2 + i*(width-2)//panes
        r = x1-1 + (i+1)*(width-2)//panes
        pane = _tone(sky, rng.randint(-12, 9))
        shade = rng.choice([0, 0, 0, 0.1, 0.35, 0.52, 0.8])
        if style == 'gym':
            shade = 0
        c = _tone(light, rng.randint(-43, 2)) if lit else (0, 0, 0)
        for y in range(y1+2, y2-1):
            t = (y-y1)/(y2-y1)
            lum = -41 if t < 0.09 else (14-39*t if t < 0.75 else -30)
            cc = _tone(pane, round(lum/4)*4)
            glow = _tone(c, -int(39*t)) if lit else c
            if t < shade:
                cc = _tone(pane, 25 if y % 5 else 16)
                glow = tuple(v//2 for v in glow)
            rect(l, y, r, y, cc, glow)
        rect(l, y1+2, l+1, y2-1, _tone(pane, -38))
        rect(r, y1+2, r, y2-1, _tone(pane, 20))
    rail = y1 + int(0.26*(y2-y1))
    rect(x1, rail, x2, rail+2, frame)
    rect(x1+1, rail+3, x2-1, rail+4, _tone(sky, -39))
    if style in ('stone','gym'):
        rect(x1, y2-19, x2, y2-17, frame)
    if style in ('white', 'library','brick','academy','stone'):
        rect(x1-5, y2+3, x2+5, y2+8, _tone(wall, -41))
        rect(x1-7, y2+1, x2+7, y2+4, lip)
    if style == 'dorm':
        # 生活阳台上的栏板、金属扶手、百叶与外机
        rect(8, 102, 119, 122, '#b26a50')
        rect(8, 103, 119, 107, '#e5aa83')
        for xx in range(15, 115, 11):
            rect(xx, 80, xx+1, 102, '#484d50')
        rect(12, 79, 115, 81, '#e1d2b8')
        rect(12, 82, 115, 83, '#393e41')
        if rng.random() < 0.55:
            u = rng.randint(26, 75)
            rect(u, 80, u+17, rng.randint(93, 100),
                 rng.choice(['#718799', '#57809d', '#d8c5b8', '#b56e64']))
        if rng.random() < 0.87:
            rect(100, 55, 127, 76, '#645347')
            rect(99, 53, 126, 72, '#e0e0d4')
            rect(101, 55, 119, 70, '#9eaaa7')
            for y in range(56, 70, 3):
                rect(102, y, 118, y, '#d8dbd0')
    if style == 'vermilion':
        rect(0, 108, 127, 127, '#bd4634')
        rect(26, 105, 101, 108, '#e67253')
        rect(0, 0, 127, 4, '#a2352b')
    if style=='academy':
        # Climbing vines from the campus photographs. Fixed noise seed, matching night mask.
        rand=Random((floor*4+bay)*7)
        for i in range(410):
            t=rand.random()*128
            x,y=(t,115+4*np.sin(t/18)+rand.gauss(0,6)) if i<175 else (5+4*np.sin(t/14)+rand.gauss(0,[4,9,4,12][bay]),t)
            r=rand.uniform(1.1,5)
            d.ellipse([x-r,y-r,x+r,y+r],fill=_tone('#476e30',rand.randrange(-30,36)))
            e.ellipse([x-r,y-r,x+r,y+r],fill='black')
    return base, emissive


def _facade(style, seed):
    rng = Random(seed)
    pair = (Image.new('RGB', (512, 512)), Image.new('RGB', (512, 512)))
    for floor in range(4):
        for bay in range(4):
            patch = _bay(style, floor, bay, rng)
            for dest, src in zip(pair, patch):
                dest.paste(src, (128*bay, 128*floor))
    return pair


def _surface(key, seed):
    """周期场与重复纹样。函数两端共享噪声格点，避免 UV 平铺产生接缝。"""
    n = 512 if key == 'lawn' else 256
    y, x = np.indices((n, n)) / n
    rng = np.random.default_rng(seed)

    def noise(nx, ny=None):
        ny = ny or nx
        grid = rng.uniform(-1, 1, size=(ny, nx))
        ix, iy = (x*nx).astype(int), (y*ny).astype(int)
        u, v = x*nx-ix, y*ny-iy
        u, v = u*u*(3-2*u), v*v*(3-2*v)
        a = grid[iy, ix]*(1-u)+grid[iy, (ix+1)%nx]*u
        b = grid[(iy+1)%ny, ix]*(1-u)+grid[(iy+1)%ny, (ix+1)%nx]*u
        return a*(1-v) + b*v

    micro = rng.standard_normal((n, n))
    if key == 'lawn':
        # 40 m 草地，保留细微深浅变化，减弱高处重复纹理的影响
        color = (141, 177, 107)
        v = 6*noise(4)+8*noise(13)+6*noise(50)+3*noise(111)+5*micro
        v += 2*np.cos(2*pi*(5*x+2*y))
    elif key == 'asphalt':
        color = (105, 104, 99)
        v = 3*noise(5)+3*noise(31)+5*micro
    elif key == 'paving':
        color = (178, 172, 161)
        iy = (y*16).astype(int)
        xi = x*8 + (iy%2)*0.5
        v = rng.uniform(-7,7,(16,8))[iy,xi.astype(int)%8]
        v += 2*noise(12)+2.5*micro
        v -= 23*((xi%1 < 1/32) | (y*16%1 < 1/16))
        v += 8*((xi%1 == 1/32) | (y*16%1 == 1/16))
    elif key == 'tile':
        color = (136, 70, 57)
        v = 13*np.sin(2*pi*x*16)+4*np.sin(4*pi*x*16)-20*(y*12%1 < .08)
        v += 6*noise(16,12)+2*micro
    elif key == 'metal':
        color = (180, 193, 197)
        v = 4*np.sin(2*pi*x*8)-45*(x*8%1 < .06)+23*(x*8%1 == .0625)
        v += 3*noise(8,4)+2*micro
    elif key == 'slate':
        color = (69, 84, 123)
        v = 5*np.sin(2*pi*x*16)-14*(x*16%1 < .1)-16*(y*16%1 < .09)
        v += 4*noise(16,16)+1.8*micro
    elif key == 'water':
        color = (123, 130, 123)
        wave = 0.75*noise(16,79)+0.25*noise(30,104)
        v = 6*noise(6,12)+13*wave + 44*np.maximum(0,wave-.51)**0.6
        v += 3*np.sin(2*pi*(3*x+33*y)+noise(12,40)*3)
    elif key == 'farm':
        color = (126, 157, 65)
        row = np.sin(2*pi*x*12)
        v = 16*row+14*noise(21,42)+7*noise(4,6)+6*micro
        v -= 33*(row < -.84)
    else:
        raise ValueError(key)
    rgb = np.clip(np.array(color)+np.round(v[..., None]/2)*2, 0, 255)
    return Image.fromarray(rgb.astype('uint8')), None


def build_textures():
    """返回 {材质名: (基础色图, 发光图或 None)}，图像只保存在内存。"""
    result = {k: _facade(k, 4000+i) for i, k in enumerate(_WALL)}
    for i, key in enumerate(('lawn','asphalt','paving','tile','metal','slate','water','farm')):
        result[key] = _surface(key, 6100+i)
    from pathlib import Path
    for name in ('library_name','academy_name'):
        result[name]=(Image.open(Path(__file__).with_name(name+'.png')).convert('RGB'),None)
    return result
