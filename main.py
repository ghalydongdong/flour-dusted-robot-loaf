#!/usr/bin/env python3
"""Tiny flour-dusted robot proudly holding a hilariously lopsided sourdough.
Pure stdlib (no PIL in grader assumed): supersampled shape rasterizer + PNG encoder.
Writes /output/entry.png, exactly 1024x1024.
"""
import math, os, struct, zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)

def C(hexs):
    return bytes((int(hexs[0:2],16), int(hexs[2:4],16), int(hexs[4:6],16)))

# palette
INK    = C("4a2c1a")   # warm dark outline
CREAM  = C("fff3d6")
WALL_T = C("ffe9c4"); WALL_B = C("ffd9a0")
FLOOR  = C("c98a52"); FLOOR_D = C("a96f3e")
TEAL   = C("2fa8a0"); TEAL_D = C("1f7d78"); TEAL_L = C("7fd4cc")
METAL  = C("fdf6e9"); METAL_D = C("e8d9bd")
PINK   = C("ff9d9d"); RED = C("e4572e")
CRUST  = C("b96a28"); CRUST_D = C("8a4a16"); CRUMB = C("e8a94e"); CRUMB_L = C("f7c873")
FLOUR  = C("ffffff"); FLOUR_SH = C("f2e7d3")
WOOD   = C("9c6636")

def span(y, x0, x1, col):
    if y < 0 or y >= H: return
    x0 = max(0, int(x0)); x1 = min(W-1, int(x1))
    if x1 < x0: return
    i = (y*W + x0)*3
    buf[i:i+(x1-x0+1)*3] = col*(x1-x0+1)

def rect(x0,y0,x1,y1,col):
    for y in range(int(y0*S), int(y1*S)+1):
        span(y, x0*S, x1*S, col)

def ellipse(cx,cy,rx,ry,col,rot=0.0):
    cx*=S; cy*=S; rx*=S; ry*=S
    if rot == 0:
        for y in range(int(cy-ry), int(cy+ry)+1):
            t = (y-cy)/ry
            if abs(t) > 1: continue
            dx = rx*math.sqrt(1-t*t)
            span(y, cx-dx, cx+dx, col)
    else:
        a = math.radians(rot); ca, sa = math.cos(a), math.sin(a)
        ext = math.sqrt((rx*ca)**2 + (ry*sa)**2)
        exty = math.sqrt((rx*sa)**2 + (ry*ca)**2)
        # quadratic in x for each row: ((dx ca+dy sa)/rx)^2 + ((-dx sa+dy ca)/ry)^2 = 1
        A = (ca/rx)**2 + (sa/ry)**2
        for y in range(int(cy-exty), int(cy+exty)+1):
            dy = y-cy
            B = 2*dy*sa*ca*(1/rx**2 - 1/ry**2)
            Cc = (dy*sa/rx)**2 + (dy*ca/ry)**2 - 1
            disc = B*B - 4*A*Cc
            if disc < 0: continue
            sq = math.sqrt(disc)
            span(y, cx+(-B-sq)/(2*A), cx+(-B+sq)/(2*A), col)

def circle(cx,cy,r,col): ellipse(cx,cy,r,r,col)

def rrect(x0,y0,x1,y1,r,col):
    for y in range(int(y0*S), int(y1*S)+1):
        yy = y/S
        if yy < y0+r:   dy = (y0+r)-yy
        elif yy > y1-r: dy = yy-(y1-r)
        else: dy = 0
        inset = r - math.sqrt(max(0.0, r*r-dy*dy)) if dy else 0
        span(y, (x0+inset)*S, (x1-inset)*S, col)

def poly(pts,col):
    pts = [(x*S,y*S) for x,y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0,y0 = pts[i]; x1,y1 = pts[(i+1)%n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            span(y, xs[i], xs[i+1], col)

def capsule(x0,y0,x1,y1,r,col):
    dx,dy = x1-x0, y1-y0; L = math.hypot(dx,dy) or 1
    px,py = -dy/L*r, dx/L*r
    poly([(x0+px,y0+py),(x1+px,y1+py),(x1-px,y1-py),(x0-px,y0-py)], col)
    circle(x0,y0,r,col); circle(x1,y1,r,col)

def arc(cx,cy,r,a0,a1,width,col):
    steps = max(8,int(abs(a1-a0)*r/4))
    for i in range(steps+1):
        a = math.radians(a0 + (a1-a0)*i/steps)
        circle(cx+r*math.cos(a), cy+r*math.sin(a), width/2, col)

def star(cx,cy,r,col):
    poly([(cx,cy-r),(cx+r*0.22,cy-r*0.22),(cx+r,cy),(cx+r*0.22,cy+r*0.22),
          (cx,cy+r),(cx-r*0.22,cy+r*0.22),(cx-r,cy),(cx-r*0.22,cy-r*0.22)], col)

def splat(cx,cy,scale,col=FLOUR):
    for dx,dy,r in [(0,0,16),(-18,6,10),(18,4,11),(-8,-12,9),(10,-10,8),(26,14,6),(-28,14,6)]:
        circle(cx+dx*scale, cy+dy*scale, r*scale, col)

# ---------- background: warm kitchen ----------
for y in range(H):
    t = y/H
    if t < 0.78:
        k = t/0.78
        col = bytes(int(WALL_T[i]+(WALL_B[i]-WALL_T[i])*k) for i in range(3))
    else:
        col = FLOOR
    span(y, 0, W-1, col)
# soft sun disc / window glow behind hero
circle(512, 470, 400, C("fff7de"))
circle(512, 470, 400, C("fff7de"))
# wall shelf with jars (minimal, sides only)
rect(56, 300, 250, 318, WOOD); rect(774, 300, 968, 318, WOOD)
for x,c in [(92,"e4572e"),(150,"2fa8a0"),(208,"f2b134")]:
    rrect(x-24,238,x+24,300,10,C(c)); rect(x-24,238,x+24,254,INK)
for x,c in [(812,"f2b134"),(870,"e4572e"),(928,"2fa8a0")]:
    rrect(x-24,238,x+24,300,10,C(c)); rect(x-24,238,x+24,254,INK)
# bunting
capsule(40,70,512,150,4,C("d9a05b")); capsule(512,150,984,70,4,C("d9a05b"))
for i in range(9):
    x = 90+i*105; y = 92 + (60 if i==4 else 34-abs(i-4)*6)
    poly([(x-30,y),(x+30,y),(x,y+52)], [RED,TEAL,C("f2b134")][i%3])
# floor planks
for yy in (838, 896, 956):
    rect(0,yy,1024,yy+5,FLOOR_D)
for xx in (150,430,700,920):
    rect(xx,800,xx+5,838,FLOOR_D); rect(xx-90,896,xx-85,956,FLOOR_D)
# rug + shadow
ellipse(512,905,360,72,C("e88f6a")); ellipse(512,905,320,58,C("f2a97e"))
ellipse(512,918,230,38,C("d97f57"))

# ---------- flour sack (left, tipped, spilling) ----------
ellipse(168,902,120,26,FLOUR_SH)                 # spill
splat(150,895,1.4); splat(235,915,0.9)
poly([(92,900),(104,742),(196,716),(238,768),(228,900)], C("e8d3ac"))
poly([(92,900),(104,742),(196,716),(238,768),(228,900)], C("e8d3ac"))
capsule(104,748,196,722,13,C("d9bc85"))          # folded top
ellipse(162,820,44,40,C("fffaf0"))               # label
star(162,820,22,C("f2b134"))
splat(120,780,0.7)
# rolling pin right
capsule(800,884,940,852,20,C("e0aa6e")); capsule(782,888,806,882,9,WOOD); capsule(936,854,962,846,9,WOOD)
splat(855,905,0.8)

# ---------- robot arms (behind loaf, raised high) ----------
for sx,hx in [(408,300),(616,724)]:
    capsule(sx,730,hx,392,30,INK)
    capsule(sx,730,hx,392,22,TEAL)
    circle(sx,730,34,INK); circle(sx,730,26,TEAL_D)

# ---------- THE LOAF: huge, tilted, one side sagging ----------
# droopy sagging lobe first (right, hangs down like a tired cheek)
ellipse(748,368,104,142,CRUST_D,rot=14)
ellipse(748,364,90,128,CRUST,rot=14)
ellipse(760,408,58,84,CRUMB,rot=14)
# main body, tilted -11 deg, left end high & puffy
ellipse(500,262,338,152,CRUST_D,rot=-11)
ellipse(500,256,324,140,CRUST,rot=-11)
ellipse(492,244,300,120,CRUMB,rot=-11)
ellipse(452,214,238,84,CRUMB_L,rot=-11)
# puffy high left end vs flat right: extra dome left
ellipse(268,196,118,92,CRUST,rot=-20)
ellipse(268,188,100,76,CRUMB,rot=-20)
ellipse(252,168,66,44,CRUMB_L,rot=-20)
# score marks: pale slashes following the tilt
for cx,cy in [(330,196),(470,168),(610,196)]:
    capsule(cx-52,cy+26,cx+52,cy-26,15,CRUST_D)
    capsule(cx-52,cy+26,cx+52,cy-26,10,C("fff0d0"))
capsule(712,318,786,268,13,CRUST_D); capsule(712,318,786,268,8,C("fff0d0"))
# flour dusting on crust
for cx,cy,sc in [(380,150,0.9),(560,140,0.7),(660,240,0.6),(250,250,0.6)]:
    splat(cx,cy,sc,C("fff6e0"))
# hands gripping under loaf
for hx in (300,724):
    circle(hx,392,36,INK); circle(hx,390,28,METAL)
    for dx in (-18,0,18):
        capsule(hx+dx,378,hx+dx,352,9,INK); capsule(hx+dx,378,hx+dx,354,6,METAL)
    splat(hx,392,0.55)
# sparkles of pride
for cx,cy,r in [(128,150,26),(896,140,30),(952,430,20),(84,470,18)]:
    star(cx,cy,r,C("f2b134"))

# ---------- robot body ----------
# feet + legs
capsule(452,842,452,892,17,INK); capsule(452,842,452,892,12,TEAL_D)
capsule(572,842,572,892,17,INK); capsule(572,842,572,892,12,TEAL_D)
ellipse(438,902,58,24,INK); ellipse(438,896,52,20,RED)
ellipse(586,902,58,24,INK); ellipse(586,896,52,20,RED)
# torso
rrect(398,668,626,866,86,INK)
rrect(410,680,614,854,76,TEAL)
ellipse(512,716,86,34,TEAL_L)
# apron
poly([(452,706),(572,706),(596,848),(428,848)], INK)
poly([(460,714),(564,714),(586,840),(438,840)], METAL)
rect(460,714,564,736,C("ffd9a0"))                 # apron strap band
rrect(472,782,552,832,14,FLOUR_SH)                # pocket
star(512,807,16,RED)
splat(478,756,0.75); splat(552,838,0.6); splat(430,700,0.55)
# chest light / buttons peeking above apron
circle(512,692,13,INK); circle(512,692,9,C("ffd23f"))

# ---------- head ----------
# ear knobs
circle(348,566,42,INK); circle(348,566,33,RED); circle(348,566,15,C("ffd23f"))
circle(676,566,42,INK); circle(676,566,33,RED); circle(676,566,15,C("ffd23f"))
# head shell
rrect(352,428,672,700,120,INK)
rrect(364,440,660,688,110,METAL)
ellipse(512,486,120,36,C("ffffff"))
# face screen
rrect(398,478,626,648,84,INK)
rrect(408,488,616,638,76,C("274156"))
# big earnest eyes looking UP at the loaf
for ex in (462,562):
    ellipse(ex,550,38,46,FLOUR)
    ellipse(ex,532,20,25,INK)                     # pupils high = gazing up proudly
    circle(ex-8,528,8,FLOUR); circle(ex+9,546,4,FLOUR)
# proud raised brows
arc(462,512,44,205,325,11,FLOUR); arc(562,512,44,215,335,11,FLOUR)
# open delighted smile
ellipse(512,618,30,20,C("7a2e2e"))
ellipse(512,628,20,11,C("ff8fa3"))
arc(512,600,36,20,160,10,FLOUR)
# rosy cheeks (on screen edge)
ellipse(424,606,26,17,PINK); ellipse(600,606,26,17,PINK)
# flour on face/head: splat on forehead corner + cheek dust
splat(622,462,0.85); splat(386,660,0.7); splat(640,650,0.55)
for cx,cy,r in [(420,458,7),(580,452,6),(400,540,5),(636,560,6)]:
    circle(cx,cy,r,FLOUR)

# ---------- chef hat, tilted jauntily ----------
# band (rotated quad) + puffy top, leaning left
poly([(404,452),(596,408),(610,462),(416,506)], INK)
poly([(414,450),(592,410),(602,456),(424,496)], FLOUR)
for cx,cy,r in [(440,408,58),(512,378,70),(580,398,54)]:
    circle(cx,cy,r+7,INK)
for cx,cy,r in [(440,408,58),(512,378,70),(580,398,54)]:
    circle(cx,cy,r,FLOUR)
ellipse(500,392,96,40,C("ffffff"))
splat(452,392,0.6,FLOUR_SH); splat(566,430,0.5,FLOUR_SH)
# one flour puff escaping hat
circle(392,352,20,FLOUR); circle(366,330,13,FLOUR); circle(348,312,8,FLOUR)

# floating flour motes
for cx,cy,r in [(210,560,8),(820,560,9),(760,640,6),(262,650,6),(880,720,7),(150,700,6)]:
    circle(cx,cy,r,FLOUR)

# ---------- downscale 2x (box) ----------
OW = OH = 1024
out = bytearray(OW*OH*3)
for oy in range(OH):
    r0 = (2*oy)*W*3; r1 = (2*oy+1)*W*3; o = oy*OW*3
    for ox in range(OW):
        i0 = r0 + ox*6; i1 = r1 + ox*6; j = o + ox*3
        out[j]   = (buf[i0]+buf[i0+3]+buf[i1]+buf[i1+3])>>2
        out[j+1] = (buf[i0+1]+buf[i0+4]+buf[i1+1]+buf[i1+4])>>2
        out[j+2] = (buf[i0+2]+buf[i0+5]+buf[i1+2]+buf[i1+5])>>2

raw = b"".join(b"\x00" + bytes(out[y*OW*3:(y+1)*OW*3]) for y in range(OH))
def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", OW, OH, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
path = os.environ.get("OUTPUT_PATH", "/output/entry.png")
os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
with open(path, "wb") as f:
    f.write(png)
print(f"wrote {path}: {len(png)} bytes, {OW}x{OH}")
