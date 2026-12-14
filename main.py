#!/usr/bin/env python3
"""Loaf Achieved — a flour-dusted robot's first sourdough.

Pure-stdlib procedural illustration. Drawn at 2x with scanline shapes,
box-downsampled to 1024x1024, written as PNG to /output/entry.png
(or ./output/entry.png when /output is not writable, for local runs).
"""
import math, os, random, struct, zlib

S = 2                      # supersample factor
W = H = 1024 * S
random.seed(20261214)

def C(hexs, a=255):
    h = hexs.lstrip('#')
    return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

buf = bytearray(W*H*3)
_tabs = {}

def blend_px(x, y, col):
    if x < 0 or y < 0 or x >= W or y >= H: return
    a = col[3]
    i = (y*W + x)*3
    if a >= 255:
        buf[i], buf[i+1], buf[i+2] = col[0], col[1], col[2]
    elif a > 0:
        ia = 255 - a
        buf[i]   = (col[0]*a + buf[i]*ia)//255
        buf[i+1] = (col[1]*a + buf[i+1]*ia)//255
        buf[i+2] = (col[2]*a + buf[i+2]*ia)//255

def span(y, x0, x1, col):
    """Fill horizontal span on row y (canvas coords, already scaled)."""
    if y < 0 or y >= H: return
    x0 = max(0, int(round(x0))); x1 = min(W-1, int(round(x1)))
    if x1 < x0: return
    a = col[3]; base = y*W*3
    if a >= 255:
        buf[base+x0*3:base+(x1+1)*3] = bytes(col[:3])*(x1-x0+1)
    elif a > 0:
        ia = 255-a; r,g,b = col[0]*a, col[1]*a, col[2]*a
        if x1-x0 > 90:  # channel translate tables beat per-pixel loops on wide spans
            key = col
            tabs = _tabs.get(key)
            if tabs is None:
                tabs = tuple(bytes((c*a + v*ia)//255 for v in range(256)) for c in col[:3])
                _tabs[key] = tabs
            for ch in range(3):
                lo = base + x0*3 + ch; hi = base + x1*3 + ch + 1
                buf[lo:hi:3] = bytes(buf[lo:hi:3]).translate(tabs[ch])
            return
        for x in range(x0, x1+1):
            i = base + x*3
            buf[i] = (r + buf[i]*ia)//255
            buf[i+1] = (g + buf[i+1]*ia)//255
            buf[i+2] = (b + buf[i+2]*ia)//255

def lerp(c1, c2, t):
    return tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3)) + (c1[3],)

def vgrad(y0, y1, c_top, c_bot, x0=0, x1=1024):
    for yy in range(int(y0*S), int(y1*S)):
        t = (yy/S - y0)/max(1.0, y1-y0)
        span(yy, x0*S, x1*S-1, lerp(c_top, c_bot, min(1,max(0,t))))

def ellipse(cx, cy, rx, ry, col, c_bot=None):
    for yy in range(int((cy-ry)*S), int((cy+ry)*S)+1):
        dy = (yy/S - cy)/ry
        if abs(dy) >= 1: continue
        dx = rx*math.sqrt(1-dy*dy)
        c = lerp(col, c_bot, (dy+1)/2) if c_bot else col
        span(yy, (cx-dx)*S, (cx+dx)*S, c)

def poly(points, col, c_bot=None):
    ys = [p[1] for p in points]
    y_lo, y_hi = min(ys), max(ys)
    n = len(points)
    for yy in range(int(y_lo*S), int(y_hi*S)+1):
        y = yy/S; xs = []
        for i in range(n):
            x1,y1 = points[i]; x2,y2 = points[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        c = lerp(col, c_bot, (y-y_lo)/max(1.0,y_hi-y_lo)) if c_bot else col
        for i in range(0, len(xs)-1, 2):
            span(yy, xs[i]*S, xs[i+1]*S, c)

def blob(cx, cy, rx, ry, rot_deg, col, c_bot=None, wobble=0.0, phase=0.0, sag=0.0):
    rot = math.radians(rot_deg); pts = []
    for i in range(72):
        t = i/72*2*math.pi
        r = 1 + wobble*math.sin(3*t+phase) + wobble*0.6*math.sin(5*t+phase*2)
        x, y = rx*r*math.cos(t), ry*r*math.sin(t)
        if sag and x > 0: y += sag*(x/rx)**2      # right side droops
        pts.append((cx + x*math.cos(rot)-y*math.sin(rot),
                    cy + x*math.sin(rot)+y*math.cos(rot)))
    poly(pts, col, c_bot)
    return pts

def capsule(x1, y1, x2, y2, r, col, c_bot=None):
    steps = max(2, int(math.hypot(x2-x1, y2-y1)/4))
    for i in range(steps+1):
        t = i/steps
        c = lerp(col, c_bot, t) if c_bot else col
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, r, r, c)

def arc(cx, cy, rx, ry, a0, a1, thick, col):
    steps = max(90, int(max(rx,ry)*abs(a1-a0)/3))
    for i in range(steps+1):
        t = a0 + (a1-a0)*i/steps
        ellipse(cx+rx*math.cos(t), cy+ry*math.sin(t), thick, thick, col)

def soft_ellipse(cx, cy, rx, ry, col, layers=7):
    for i in range(layers, 0, -1):
        f = i/layers
        ellipse(cx, cy, rx*f, ry*f, (col[0], col[1], col[2], int(col[3]/layers*1.6)))

def rrect(x0, y0, x1, y1, r, col, c_bot=None):
    poly([(x0+r,y0),(x1-r,y0),(x1,y0+r),(x1,y1-r),(x1-r,y1),(x0+r,y1),(x0,y1-r),(x0,y0+r)], col, c_bot)
    for cx,cy in [(x0+r,y0+r),(x1-r,y0+r),(x1-r,y1-r),(x0+r,y1-r)]:
        ellipse(cx, cy, r, r, col if cy < (y0+y1)/2 else (c_bot or col))

def speckle(cx, cy, rx, ry, n, col, rmax=5):
    for _ in range(n):
        t = random.random()*2*math.pi; d = math.sqrt(random.random())
        x, y = cx+rx*d*math.cos(t), cy+ry*d*math.sin(t)
        r = 1.5 + random.random()*rmax
        ellipse(x, y, r, r*0.75, (col[0],col[1],col[2], random.randint(90,220)))

def sparkle(cx, cy, r, col):
    poly([(cx,cy-r),(cx+r*0.22,cy-r*0.22),(cx+r,cy),(cx+r*0.22,cy+r*0.22),
          (cx,cy+r),(cx-r*0.22,cy+r*0.22),(cx-r,cy),(cx-r*0.22,cy-r*0.22)], col)

# ---------------------------------------------------------------- kitchen
vgrad(0, 1024, C('#f7d9ae'), C('#d98a5a'))
# arched window glow behind hero
soft_ellipse(512, 470, 460, 460, C('#fff0cd', 90), 9)
blob(512, 500, 405, 455, 0, C('#fbe3b8', 120))
blob(512, 500, 405, 455, 0, C('#000000', 0))
# window mullions (very faint, uncluttered)
for x in (300, 512, 724):
    capsule(x, 90, x, 700, 7, C('#e8b07e', 70))
arc(512, 500, 405, 455, math.pi, 2*math.pi, 8, C('#e8b07e', 90))
# hanging lamp, top-left
capsule(150, 0, 150, 92, 5, C('#8a5638'))
poly([(92,150),(208,150),(178,92),(122,92)], C('#b6543c'), C('#8f3d2a'))
soft_ellipse(150, 185, 95, 60, C('#ffd98a', 110), 7)
ellipse(150, 152, 34, 16, C('#ffe9a8'))
# shelf with two jars, top-right
rrect(770, 168, 985, 186, 8, C('#9c6238'), C('#7c4a28'))
for jx, jw, jh, jc in [(800,52,78,'#c96f4a'), (880,64,96,'#7fa08a')]:
    rrect(jx, 168-jh, jx+jw, 168, 12, C(jc), C('#000000',0) if False else C(jc))
    rrect(jx+4, 168-jh-14, jx+jw-4, 168-jh+4, 6, C('#8a5638'))
    ellipse(jx+jw*0.32, 168-jh*0.55, 7, jh*0.28, C('#ffffff', 70))
# counter
vgrad(838, 1024, C('#a96a3e'), C('#7e4a26'))
vgrad(838, 858, C('#c98a52'), C('#b57a44'))
for i in range(5):
    capsule(60+i*210, 905+ (i%2)*34, 240+i*210, 900+(i%2)*34, 3, C('#6e3f20', 110))
soft_ellipse(512, 918, 330, 52, C('#5d3418', 120), 8)   # hero shadow

# ------------------------------------------------- flour sack, lost fight
blob(150, 862, 105, 72, -14, C('#e8dcc4'), C('#c9b48e'), wobble=0.05)
blob(150, 838, 88, 46, -14, C('#f4ead2'), C('#dcc9a4'), wobble=0.05)
ellipse(150, 812, 58, 26, C('#fffaf0'))                    # flour bursting out
speckle(150, 812, 70, 30, 40, C('#ffffff'), 6)
blob(262, 905, 92, 26, 0, C('#fff6e6'), C('#ecd9b8'), wobble=0.10)  # spill
speckle(262, 898, 95, 24, 46, C('#ffffff'), 5)
arc(150, 862, 42, 34, 0.3, 2.8, 5, C('#b6543c', 200))     # sack stamp ring
capsule(150, 838, 150, 884, 4, C('#b6543c', 200))         # wheat stalk
for dy in (-16,-4,8):
    capsule(150, 862+dy, 134, 848+dy, 4, C('#b6543c', 200))
    capsule(150, 862+dy, 166, 848+dy, 4, C('#b6543c', 200))
# mixing bowl, right
blob(888, 892, 88, 44, 0, C('#5f8a8b'), C('#40666a'))
ellipse(888, 862, 88, 24, C('#7fa8a9'))
ellipse(888, 860, 72, 17, C('#fff6e6'))
speckle(888, 858, 66, 14, 26, C('#ffffff'), 4)

# ------------------------------------------------------------------- arms
# raised arms first (behind head/board): left arm high, right arm
# dragged low by the sliding loaf, so the board tips down to the right
capsule(352, 726, 262, 338, 40, C('#3f7d7a'), C('#24504d'))
capsule(672, 726, 700, 424, 40, C('#3f7d7a'), C('#24504d'))
capsule(336, 696, 268, 382, 17, C('#7fc4bb', 190))        # sleeve highlights
capsule(660, 696, 682, 462, 17, C('#7fc4bb', 190))
capsule(372, 716, 292, 372, 13, C('#1e4441', 150))        # sleeve core shadow
capsule(700, 716, 722, 452, 13, C('#1e4441', 150))
ellipse(262, 348, 50, 42, C('#f6e7ce'), C('#c9a877'))     # palms under board
ellipse(694, 434, 50, 42, C('#f6e7ce'), C('#c9a877'))
speckle(262, 340, 40, 32, 22, C('#ffffff'), 5)            # floury hands
speckle(694, 426, 40, 32, 22, C('#ffffff'), 5)

# ------------------------------------------------------------------- body
blob(512, 838, 205, 150, 0, C('#4b8a86'), C('#234f4c'), wobble=0.02)
ellipse(512, 770, 150, 95, C('#5ea39d', 90))
blob(648, 842, 62, 132, -6, C('#173d3a', 130), C('#173d3a', 60), wobble=0.03)
blob(378, 842, 48, 122, 6, C('#8fd0c7', 90), C('#8fd0c7', 30), wobble=0.03)
soft_ellipse(512, 958, 190, 34, C('#102e2c', 110), 6)     # ground contact shade
# apron
poly([(398,742),(626,742),(664,952),(360,952)], C('#fdf3df'), C('#e8d3ac'))
capsule(430, 742, 512, 700, 13, C('#fdf3df'))             # apron straps
capsule(594, 742, 512, 700, 13, C('#fdf3df'))
poly([(398,742),(626,742),(632,786),(392,786)], C('#f3e2c2'))
rrect(452, 848, 572, 936, 16, C('#f3e2c2'), C('#e2c896')) # pocket
arc(512, 852, 58, 12, 0, math.pi, 4, C('#d9b87e'))
# flour handprint on apron
ellipse(452, 826, 26, 30, C('#ffffff', 215))
for fx, fy in [(424,792),(444,782),(466,784),(484,796)]:
    ellipse(fx, fy, 9, 15, C('#ffffff', 215))
speckle(512, 845, 130, 95, 70, C('#ffffff'), 6)
# feet
ellipse(412, 972, 72, 30, C('#37474f'), C('#263238'))
ellipse(612, 972, 72, 30, C('#37474f'), C('#263238'))
ellipse(392, 960, 34, 12, C('#546e7a', 160))
ellipse(592, 960, 34, 12, C('#546e7a', 160))
speckle(430, 958, 60, 16, 18, C('#ffffff'), 4)

# ------------------------------------------------------------------- head
ellipse(272, 580, 46, 66, C('#c96f4a'), C('#a04e30'))     # ear caps
ellipse(752, 580, 46, 66, C('#c96f4a'), C('#a04e30'))
ellipse(272, 580, 24, 40, C('#e59a6e'))
ellipse(752, 580, 24, 40, C('#e59a6e'))
blob(512, 568, 242, 212, 0, C('#fff4e0'), C('#ecd3ab'), wobble=0.015)
ellipse(420, 452, 130, 74, C('#ffffff', 110))             # enamel highlight
arc(512, 568, 236, 206, 0.15*math.pi, 0.85*math.pi, 10, C('#d9b87e', 120))
# antenna bent sideways out from under the board, floury bulb clear of loaf
capsule(392, 398, 322, 352, 10, C('#8a9ba3'))
capsule(392, 398, 322, 352, 4, C('#d7e3e8'))
soft_ellipse(312, 346, 44, 44, C('#ffd166', 130), 6)
ellipse(312, 346, 25, 25, C('#ffd166'), C('#f0a840'))
ellipse(303, 337, 9, 9, C('#fff3c4'))
speckle(312, 340, 22, 20, 12, C('#ffffff'), 4)
# face screen inset (soft warm dark) — eyes glow on it
blob(512, 572, 196, 162, 0, C('#4a3a34'), C('#33261f'), wobble=0.01)
ellipse(428, 478, 104, 52, C('#ffffff', 36))
# brows: raised, hopeful
arc(424, 512, 56, 34, 1.15*math.pi, 1.85*math.pi, 11, C('#f6e7ce'))
arc(606, 506, 52, 32, 1.15*math.pi, 1.85*math.pi, 11, C('#f6e7ce'))
# left eye: big glowing amber, looking up at loaf
soft_ellipse(424, 566, 58, 66, C('#ffb84d', 130), 7)
ellipse(424, 566, 40, 48, C('#ffc95e'), C('#f08c1e'))
ellipse(424, 558, 24, 30, C('#5d3418'))
ellipse(412, 540, 11, 14, C('#ffffff'))
ellipse(438, 578, 6, 7, C('#ffe9a8'))
# right eye: squinting with pride — glowing crescent
soft_ellipse(606, 562, 56, 40, C('#ffb84d', 120), 7)
arc(606, 548, 44, 34, 0.08*math.pi, 0.92*math.pi, 17, C('#ffc95e'))
arc(606, 548, 44, 34, 0.08*math.pi, 0.92*math.pi, 8, C('#fff0b8'))
# cheeks
soft_ellipse(356, 636, 46, 28, C('#ff9d8a', 150), 6)
soft_ellipse(668, 632, 46, 28, C('#ff9d8a', 150), 6)
# open proud smile
blob(512, 646, 52, 40, 0, C('#7c3b2e'), C('#5d2a20'), wobble=0.02)
ellipse(512, 668, 34, 18, C('#e57373'))                   # tongue
rrect(478, 616, 546, 638, 9, C('#ffffff'))                # top teeth
arc(512, 632, 58, 44, 0.05*math.pi, 0.95*math.pi, 7, C('#f6e7ce', 200))
# flour dusted all over face + head
blob(398, 414, 82, 32, -16, C('#ffffff', 190), C('#ffffff', 110), wobble=0.16)
blob(648, 442, 58, 27, 18, C('#ffffff', 170), C('#ffffff', 100), wobble=0.16)
blob(330, 560, 40, 74, 8, C('#ffffff', 170), C('#ffffff', 110), wobble=0.18)
blob(688, 600, 34, 58, -8, C('#ffffff', 160), C('#ffffff', 100), wobble=0.18)
speckle(512, 540, 215, 185, 80, C('#ffffff'), 5)
speckle(424, 500, 60, 40, 16, C('#ffffff'), 4)            # dust on brow/eye rim
# a floury fingerprint smear across the chin
arc(560, 706, 60, 26, 0.1*math.pi, 0.8*math.pi, 9, C('#ffffff', 190))
# 3D turn on the head: lit left cheek of the shell, deep shade right side
blob(712, 592, 32, 146, -8, C('#b98d5a', 110), C('#8a653c', 60), wobble=0.04)
blob(336, 540, 34, 128, 8, C('#ffffff', 105), C('#ffffff', 35), wobble=0.04)
# flour-cloud punchline, part 1: big puffs bursting round the face,
# kept off the eyes and mouth so the proud face stays readable
for px, py, pr in [(238,452,86),(196,548,66),(792,470,88),(838,578,62),
                   (286,376,58),(742,392,54)]:
    for ox, oy, of in [(-0.45,0.1,0.62),(0.4,-0.15,0.7),(0,0.3,0.8),(-0.1,-0.35,0.55)]:
        soft_ellipse(px+ox*pr, py+oy*pr, pr*of, pr*of*0.72, C('#ffffff', 120), 9)
    speckle(px, py, pr*0.95, pr*0.72, 34, C('#ffffff'), 6)

# ------------------------------------------------------------- board+loaf
# board tipping DOWN to the right under the loaf's weight: left end
# hoisted high, right end dragged low, loaf sliding toward the drop
soft_ellipse(540, 402, 380, 42, C('#7c4a28', 90), 7)      # board shadow on head
poly([(132,272),(884,368),(868,424),(148,332)], C('#c98a52'), C('#8a5638'))
poly([(132,272),(884,368),(880,390),(140,296)], C('#eec084'))   # lit top face
poly([(148,332),(868,424),(864,438),(154,348)], C('#6e3f20'))   # dark front edge
for t in (0.18, 0.42, 0.66):
    capsule(190+640*t, 300+82*t, 300+560*t, 314+72*t, 3, C('#8a5638', 130))
ellipse(196, 296, 21, 13, C('#8a5638', 180))              # board hole end
ellipse(196, 296, 11, 6, C('#5d3418'))
# contact shadow where the loaf belly presses the board
blob(600, 352, 290, 34, 7, C('#5d3418', 150), C('#5d3418', 40), wobble=0.06)
# THE LOAF, far more lopsided: a small high dome on the left, then a
# huge sagging belly that stretches, droops over the front edge and
# hangs past the right end of the board, one slide from falling
blob(560, 232, 300, 126, 10, C('#e8a54b'), C('#9c5418'), wobble=0.05, phase=1.2, sag=64)
blob(372, 178, 152, 98, 8, C('#f0b45c'), C('#c47a2c'), wobble=0.05, phase=0.4, sag=18)
blob(712, 288, 172, 122, 14, C('#e09a3e'), C('#8f4c14'), wobble=0.06, phase=2.1, sag=88)
blob(838, 378, 78, 112, 10, C('#d98a34'), C('#7c3f10'), wobble=0.07, sag=22)  # droop past board end
blob(782, 330, 92, 84, 16, C('#e8a54b'), C('#a85a20'), wobble=0.06, sag=40)   # stretched neck
# 3D shading: hot highlight top-left, midtone, burnt-dark sagging underside
blob(452, 150, 196, 62, 8, C('#fbe0a0', 215), C('#f2bc66', 90), wobble=0.05)
blob(368, 138, 104, 40, 6, C('#fff0c0', 220), C('#f8d18a', 80), wobble=0.06)
blob(646, 340, 228, 40, 10, C('#6e3410', 120), C('#6e3410', 20), wobble=0.08)
blob(836, 428, 62, 66, 8, C('#5d2a0c', 140), C('#5d2a0c', 30), wobble=0.08)
blob(782, 300, 58, 92, 14, C('#8f4c14', 110), C('#8f4c14', 30), wobble=0.06)
arc(560, 246, 286, 118, 0.18*math.pi, 0.82*math.pi, 9, C('#7c3f10', 130))
# crust crackle
for cx0, cy0, cx1, cy1 in [(330,238,402,262),(486,282,566,300),(612,214,676,248),
                           (700,368,772,392),(420,196,470,178)]:
    capsule(cx0, cy0, cx1, cy1, 4, C('#8f4c14', 150))
# scoring slashes: big tapered lenses, dark-rimmed and pale-open,
# readable at thumbnail size without looking like sausages on top
for sx, sy, dx, dy, wd in [(392,182,52,-38,17),(548,184,58,-42,19),(692,226,52,-36,16)]:
    ln = math.hypot(dx, dy); nx, ny = -dy/ln, dx/ln
    for scale, col, off in [(1.0, C('#7c3f10'), 3), (0.68, C('#f7dfae'), 0),
                            (0.34, C('#fff8e2'), -3)]:
        pts = []
        for i in range(17):
            t = i/16; wdt = wd*scale*math.sin(math.pi*t)**0.7
            pts.append((sx-dx+2*dx*t+nx*(wdt+off), sy-dy+2*dy*t+ny*(wdt+off)))
        for i in range(16, -1, -1):
            t = i/16; wdt = wd*scale*math.sin(math.pi*t)**0.7
            pts.append((sx-dx+2*dx*t-nx*(wdt-off), sy-dy+2*dy*t-ny*(wdt-off)))
        poly(pts, col)
    capsule(sx-dx, sy-dy-15, sx+dx*0.7, sy+dy*0.7-15, 5, C('#a85a20', 200))  # lifted ear
# flour dusting on crust + falling flour
blob(470, 132, 132, 28, 8, C('#ffffff', 150), C('#ffffff', 60), wobble=0.14)
speckle(560, 220, 270, 100, 70, C('#ffffff'), 4)
speckle(810, 520, 110, 80, 40, C('#ffffff'), 5)           # flour raining off droop
speckle(300, 420, 90, 70, 28, C('#ffffff'), 4)
# flour-cloud punchline, part 2: burst puffs at both board ends and
# a puff kicked up where the droop hangs, framing loaf and face
for px, py, pr in [(168,286,78),(902,330,82),(866,470,64),(238,368,56),
                   (128,404,50)]:
    for ox, oy, of in [(-0.45,0.1,0.62),(0.4,-0.15,0.7),(0,0.3,0.8),(-0.1,-0.35,0.55)]:
        soft_ellipse(px+ox*pr, py+oy*pr, pr*of, pr*of*0.72, C('#ffffff', 130), 9)
    speckle(px, py, pr, pr*0.75, 36, C('#ffffff'), 6)
# robot fingers CLEARLY gripping the board's front edge: three
# segmented fingers plus a thumb each side, drawn over board and loaf,
# dark-outlined so they read at thumbnail size
for gx, gy, tilt in [(228,332,-6),(268,338,-2),(308,344,3),
                     (638,402,-5),(678,408,0),(718,414,5)]:
    capsule(gx, gy-30, gx+tilt, gy+36, 19, C('#5d4030'))          # outline
    capsule(gx, gy-30, gx+tilt, gy+36, 15, C('#f6e7ce'), C('#d9b98a'))
    capsule(gx-12, gy-4, gx+12, gy-2, 3, C('#8a6a48'))            # joint lines
    capsule(gx-12, gy+18, gx+12, gy+20, 3, C('#8a6a48'))
    ellipse(gx+tilt, gy+36, 14, 12, C('#fdf3df'), C('#d9b98a'))    # fingertip pad
    speckle(gx, gy-14, 11, 14, 6, C('#ffffff'), 3)
for tx, ty in [(192,352),(754,432)]:                              # side thumbs
    ellipse(tx, ty, 20, 26, C('#5d4030'))
    ellipse(tx, ty, 16, 22, C('#f6e7ce'), C('#d9b98a'))
# steam curls of fresh bread
for sx in (420, 560, 690):
    for i in range(26):
        t = i/25
        ellipse(sx + 26*math.sin(t*4.2), 118 - t*78, 9-4*t, 13-5*t,
                C('#ffffff', int(120*(1-t)+20)))
# pride sparkles
for sx, sy, r in [(168,250,30),(884,150,34),(920,420,24),(110,470,22),(838,560,20)]:
    sparkle(sx, sy, r, C('#ffd166', 235))
    sparkle(sx, sy, r*0.45, C('#fff3c4'))

# ------------------------------------------------------------------- output
def downsample():
    out = bytearray(1024*1024*3)
    for y in range(1024):
        r0 = (2*y)*W*3; r1 = (2*y+1)*W*3; o = y*1024*3
        for x in range(1024):
            i0 = r0 + 6*x; i1 = r1 + 6*x; j = o + 3*x
            out[j]   = (buf[i0]+buf[i0+3]+buf[i1]+buf[i1+3])//4
            out[j+1] = (buf[i0+1]+buf[i0+4]+buf[i1+1]+buf[i1+4])//4
            out[j+2] = (buf[i0+2]+buf[i0+5]+buf[i1+2]+buf[i1+5])//4
    return out

def write_png(path, rgb, w=1024, h=1024):
    raw = b''.join(b'\x00' + bytes(rgb[y*w*3:(y+1)*w*3]) for y in range(h))
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f: f.write(png)
    return len(png)

def main():
    rgb = downsample()
    wrote = False
    for d in ('/output', 'output'):
        try:
            os.makedirs(d, exist_ok=True)
            n = write_png(os.path.join(d, 'entry.png'), rgb)
            print(f'wrote {d}/entry.png 1024x1024 {n} bytes')
            wrote = True
        except OSError:
            continue
    if not wrote:
        raise SystemExit('no writable output directory')

if __name__ == '__main__':
    main()
