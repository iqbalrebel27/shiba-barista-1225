#!/usr/bin/env python3
"""Tongue Out, Foam Face Landing - stdlib-only 1024x1024 PNG."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

def setp(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(col)

def blend(x, y, col, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i+k] = int(px[i+k] * (1-a) + col[k] * a)

def rect(x0, y0, x1, y1, col):
    for y in range(max(0,y0), min(H,y1)):
        for x in range(max(0,x0), min(W,x1)):
            setp(x, y, col)

def ellipse(cx, cy, rx, ry, col, a=1.0):
    for y in range(int(cy-ry), int(cy+ry)+1):
        for x in range(int(cx-rx), int(cx+rx)+1):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                if a >= 1: setp(x, y, col)
                else: blend(x, y, col, a)

def ring(cx, cy, rx, ry, wdt, col):
    for y in range(int(cy-ry-wdt), int(cy+ry+wdt)+1):
        for x in range(int(cx-rx-wdt), int(cx+rx+wdt)+1):
            d = math.sqrt(((x-cx)/rx)**2 + ((y-cy)/ry)**2)
            if abs(d-1) * min(rx, ry) <= wdt/2:
                setp(x, y, col)

def poly(pts, col):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                setp(x, y, col)

def line(x1, y1, x2, y2, wdt, col, a=1.0):
    n = max(2, int(math.hypot(x2-x1, y2-y1) * 2))
    for i in range(n+1):
        t = i/n
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, wdt/2, wdt/2, col, a)

def curve(pts, wdt, col, a=1.0):
    # quadratic-ish smoothing through points via Catmull-Rom sampling
    p = [pts[0]] + pts + [pts[-1]]
    for s in range(len(p)-3):
        for i in range(41):
            t = i/40; t2, t3 = t*t, t*t*t
            x = .5*((2*p[s+1][0]) + (-p[s][0]+p[s+2][0])*t + (2*p[s][0]-5*p[s+1][0]+4*p[s+2][0]-p[s+3][0])*t2 + (-p[s][0]+3*p[s+1][0]-3*p[s+2][0]+p[s+3][0])*t3)
            y = .5*((2*p[s+1][1]) + (-p[s][1]+p[s+2][1])*t + (2*p[s][1]-5*p[s+1][1]+4*p[s+2][1]-p[s+3][1])*t2 + (-p[s][1]+3*p[s+1][1]-3*p[s+2][1]+p[s+3][1])*t3)
            ellipse(x, y, wdt/2, wdt/2, col, a)

# palette
CREAM=C("fff3dd"); WALL=C("f7d9ae"); TEAL=C("176b63"); TEALD=C("0f4d47")
ORANGE=C("e8892e"); ORANGED=C("c96a1b"); TAN=C("f6b15c"); WHITE=C("fffaf0")
BROWN=C("5b3421"); DARK=C("2e1c12"); PINK=C("ff8fa3"); RED=C("d64541")
STEEL=C("cfd8dc"); STEELD=C("8fa3ad"); COFFEE=C("6b3a1e"); WOOD=C("9a5a30")
WOODD=C("77431f"); GOLD=C("f2b544")

# background: warm wall, big teal arch window, soft glow
for y in range(H):
    t = y/H
    col = tuple(int(WALL[k]*(1-t*.25) + CREAM[k]*t*.25) for k in range(3))
    rect(0, y, W, y+1, col)
ellipse(790, 330, 300, 330, C("bfe3d8"))
rect(490, 330, 1090, 700, C("bfe3d8"))
ring(790, 330, 300, 330, 18, TEALD)
line(790, 10, 790, 690, 12, TEALD); line(500, 360, 1024, 360, 12, TEALD)
ellipse(880, 180, 70, 70, GOLD, .85)  # morning sun in window
# shelves + cups left top (subordinate)
for sy in (150, 255):
    rect(35, sy, 300, sy+16, WOODD)
    for i, cx in enumerate((80, 145, 215, 270)):
        col = [TEAL, RED, GOLD, WHITE][i % 4]
        rect(cx-24, sy-42, cx+24, sy, col); ellipse(cx, sy-42, 24, 8, WHITE)
# pendant lamps
for lx in (430, 650):
    line(lx, 0, lx, 95, 7, DARK)
    poly([(lx-58,150),(lx+58,150),(lx+28,92),(lx-28,92)], TEALD)
    ellipse(lx, 158, 34, 16, GOLD); ellipse(lx, 185, 80, 42, GOLD, .18)

# counter
rect(0, 790, W, H, WOOD)
rect(0, 790, W, 828, WOODD)
for x in range(40, W, 150):
    line(x, 845, x+80, 845, 6, WOODD)

# ---- Shiba body / apron (behind counter line, big) ----
poly([(150,1024),(190,650),(520,650),(575,1024)], TEAL)          # apron
poly([(190,650),(520,650),(500,730),(215,730)], TEALD)
line(245, 655, 300, 560, 26, TEALD); line(470, 655, 415, 560, 26, TEALD)  # straps
rect(300, 860, 440, 970, TEALD); rect(300, 860, 440, 882, GOLD)  # pocket
poly([(190,730),(250,730),(225,1024),(150,1024)], TEALD)          # apron side shade
ellipse(262, 700, 14, 14, GOLD); ellipse(482, 700, 14, 14, GOLD)  # strap buttons
line(370, 745, 370, 845, 7, TEALD)                                # apron centre stitch
ellipse(370, 640, 95, 42, RED)                                    # neckerchief
poly([(330,660),(410,660),(370,735)], RED)
ellipse(370, 655, 26, 22, C("a92f2c"))

# ears (one up, one flopped by cap = gag)
poly([(150,300),(205,95),(320,235)], ORANGED)
poly([(185,270),(215,155),(285,235)], PINK)
poly([(470,230),(610,120),(585,320)], ORANGED)
poly([(500,240),(570,175),(555,285)], PINK)
# huge head
ellipse(360, 395, 265, 245, ORANGE)
ellipse(360, 395, 265, 245, ORANGE)
ellipse(255, 470, 150, 130, TAN)       # cheek shading
ellipse(360, 505, 175, 125, WHITE)     # cream muzzle/cheeks
ellipse(215, 500, 85, 70, WHITE); ellipse(505, 500, 85, 70, WHITE)
ellipse(360, 300, 150, 95, TAN)        # forehead blaze softening
ellipse(360, 505, 160, 112, WHITE)
# cap between ears, tilted
poly([(235,235),(485,205),(520,265),(205,300)], TEALD)
ellipse(360, 225, 150, 62, TEAL)
poly([(405,248),(565,228),(578,262),(420,285)], TEALD)  # brim joined to cap, toward cup
ellipse(492, 255, 88, 20, TEALD)
ellipse(360, 168, 24, 18, GOLD)
# brows raised, eyes locked down-right on the pour
curve([(215,365),(260,340),(310,360)], 15, BROWN)
curve([(415,350),(465,330),(510,355)], 15, BROWN)
ellipse(282, 422, 34, 42, DARK); ellipse(472, 412, 34, 42, DARK)
ellipse(296, 440, 12, 15, WHITE); ellipse(486, 430, 12, 15, WHITE)  # gaze down-right to cup
ellipse(270, 405, 8, 10, WHITE); ellipse(460, 395, 8, 10, WHITE)
# blush, nose, mouth, tongue tip out in concentration
ellipse(185, 520, 48, 28, PINK, .55); ellipse(540, 505, 48, 28, PINK, .55)
ellipse(375, 500, 42, 30, DARK); ellipse(362, 490, 14, 9, WHITE)
curve([(375,530),(375,560),(335,575)], 10, BROWN)
curve([(375,560),(420,578),(455,558)], 10, BROWN)
poly([(438,558),(488,570),(482,632),(446,628)], PINK)   # tongue tip out corner
ellipse(464, 632, 21, 16, PINK); ellipse(463, 568, 25, 13, PINK)
line(464, 582, 463, 624, 6, C("e56b84"))

# ---- arm + paw gripping pitcher handle ----
curve([(560,850),(680,760),(800,665)], 62, ORANGE)  # arm occluded by cup, ends under pitcher; paw grips handle
# pitcher: tilted steel, spout low-left over cup
poly([(665,505),(845,455),(880,620),(720,680)], STEEL)
poly([(665,505),(720,680),(760,665),(710,495)], STEELD)
ellipse(755, 482, 95, 34, STEELD)      # rim
ellipse(755, 482, 78, 25, WHITE)       # milk surface
poly([(665,505),(610,560),(665,585)], STEEL)  # spout
ring(875, 545, 52, 72, 24, STEELD)     # handle
# paw wrapped AROUND handle bar: palm behind, toes curling over front
ellipse(878, 580, 52, 56, ORANGE)
for i, dy in enumerate((-42, -14, 14, 42)):
    ellipse(905, 580+dy, 26, 17, TAN)          # toe pads over outer handle
    line(892, 580+dy, 918, 580+dy, 5, ORANGED)
ellipse(862, 580, 34, 44, WHITE)               # cream paw front

# ---- big cup foreground right ----
ellipse(745, 965, 265, 52, TEALD)      # saucer shadow/base
ellipse(745, 950, 265, 52, WHITE)
ellipse(745, 942, 205, 38, C("e8dcc4"))
poly([(545,800),(945,800),(885,955),(610,955)], WHITE)   # cup body
poly([(545,800),(640,800),(655,955),(610,955)], C("ead9bd"))  # shade
poly([(582,885),(910,885),(900,920),(592,920)], TEAL)     # cup band
ellipse(745, 902, 34, 15, GOLD)                            # simple medallion, no text
ring(950, 875, 62, 72, 30, WHITE)      # handle
ring(950, 875, 62, 72, 10, C("d9c6a3"))
ellipse(745, 800, 205, 82, WHITE)      # rim
ellipse(745, 800, 182, 68, COFFEE)     # coffee surface
ellipse(745, 800, 182, 68, COFFEE)
# foam Shiba face echo (differentiator, readable)
ellipse(745, 805, 92, 46, CREAM)
poly([(678,778),(692,748),(718,772)], CREAM)
poly([(772,772),(800,748),(812,780)], CREAM)
ellipse(712, 800, 9, 7, COFFEE); ellipse(778, 800, 9, 7, COFFEE)
ellipse(745, 818, 14, 9, COFFEE)
curve([(745,827),(735,836),(722,832)], 5, COFFEE)
curve([(745,827),(756,836),(768,832)], 5, COFFEE)
# rosetta leaves flanking foam face
for s in (-1, 1):
    for i in range(3):
        ellipse(745+s*(118+i*8), 782+i*22, 26-i*4, 11, CREAM, .92)
# milk stream: continuous, spout -> foam centre (drawn last, focal line)
for i in range(81):
    t = i/80
    x = 632 + (745-632)*t + math.sin(t*3.1)*5
    y = 565 + (778-565)*t
    r = 13 - 6*t
    ellipse(x, y, r, r+5, WHITE)
ellipse(745, 780, 28, 12, WHITE)  # lands on foam forehead, both foam eyes stay visible
# (no steam wisps: at this flat-vector scale they read as white hooks; scene stays clean)
# steadying paw on saucer + croissant plate left
ellipse(540, 940, 62, 38, ORANGE)
for dx in (-36, -12, 12, 36):
    line(540+dx, 918, 540+dx, 945, 6, ORANGED)
ellipse(150, 930, 120, 30, WHITE)
for i, cx in enumerate((95, 150, 205)):
    ellipse(cx, 905-abs(i-1)*-6, 48, 30, C("d98a3d"))
    curve([(cx-30,890),(cx,905),(cx+30,890)], 7, WOODD)
# scattered beans on counter
for bx, by in ((430,965),(475,990),(955,985),(90,985)):
    ellipse(bx, by, 20, 13, BROWN); curve([(bx-14,by),(bx,by+4),(bx+14,by)], 4, DARK)

def save(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        save(os.path.join(out, "entry.png"))
    elif os.path.isdir("/output"):
        save("/output/entry.png")
    elif os.path.isdir("output"):
        save(os.path.join("output", "entry.png"))
    else:
        save("entry.png")
