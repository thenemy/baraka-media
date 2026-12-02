"""B1 · Non 8 yilda qimmatlamagan — light warm style (as A1 'Pomidor'), voice only.
usage: python3 render_b1.py A|B out.mp4   |   python3 render_b1.py A test 1.0 5.0 ..."""
import math, re, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/demo')
from render import F, tw

V = sys.argv[1]
W, H, FPS = 1080, 1920, 30
D = '/home/claude/b1'
VO = f'{D}/vo{V}_t.wav'

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eoc(x): x = clamp(x); return 1 - (1 - x) ** 3
def backOut(x, s=1.9): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

BG_TOP, BG_BOT = (251, 246, 236), (243, 228, 208)
INK = (32, 38, 46); GREEN = (26, 84, 62); GREEN_L = (52, 132, 98); GOLD = (232, 182, 60)
RED = (214, 52, 44); PAPER = (255, 252, 244); KRAFT = (222, 196, 150); KRAFT_D = (188, 158, 110); GREY = (110, 116, 124)

# ---------------- phrases (caption text; "shown|spoken" tokens set timing weight) ----------------
COMMON = [
    ("2018-yil.|ikkimingo'nsakkizinchiyil", 'y18'),
    ("Bitta buxanka non 650|oltiyuzellik so'm.", 'b18'),
    ("O'rtacha oylik 1,5|biryarim mln.|million", 'w18'),
    ("Hozir buxanka 3 000.|uchming", 'b26'),
    ("O'rtacha oylik esa 7|yetti milliondan oshdi.", 'w26'),
    ("Hisoblab ko'ramiz.", 'calc'),
    ("O'shanda bitta non 4|to'rt daqiqalik ish edi.", 'c1'),
    ("Hozir ham 4|to'rt daqiqa.", 'c2'),
    ("Demak, non qimmatlamagan. Pul arzonlashgan.", 'i1'),
    ("Buni inflyatsiya deyishadi.", 'i2'),
    ("Shuning uchun narxni so'mda emas, ish vaqtida o'lchang.", 'tip'),
    ("Shunda ko'p narsa boshqacha ko'rinadi.", 'end'),
]
if V == 'A':
    HEAD = [("Ishonasizmi?", 'h0'), ("Non 8|sakkiz yildan beri qimmatlamagan.", 'h1')]
    TIMES = [(0.00, .80), (1.22, 3.36), (3.92, 5.41), (5.84, 8.24), (8.67, 10.48), (11.01, 12.51), (12.91, 15.37),
             (15.87, 17.32), (17.79, 20.65), (21.05, 22.48), (23.53, 26.69), (27.11, 28.56), (28.93, 31.96), (32.44, 35.08)]
    TOTAL = 36.0
else:
    HEAD = [("Bugun non 8|sakkiz yil oldingidek arzon.", 'h0')]
    TIMES = [(0.00, 2.71), (3.09, 4.48), (4.93, 7.27), (7.71, 9.56), (10.06, 11.58), (11.95, 14.53),
             (15.02, 16.42), (16.82, 19.64), (20.06, 21.47), (22.69, 25.70), (26.08, 27.63), (28.04, 31.19), (32.25, 34.24)]
    TOTAL = 35.2
PH = HEAD + COMMON
assert len(PH) == len(TIMES)
K = {key: i for i, (_, key) in enumerate(PH)}
def T(key, end=False): return TIMES[K[key]][1 if end else 0]
VO_END = TIMES[-1][1]

def voiced():
    r = subprocess.run(['ffmpeg', '-i', VO, '-af', 'silencedetect=noise=-38dB:d=0.10', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ev = [(m.group(1), float(m.group(2))) for m in re.finditer(r'silence_(start|end): ([\d.]+)', r)]
    v = []; t = 0.0
    for k, x in ev:
        if k == 'start':
            if x > t: v.append((t, x))
        else: t = x
    v.append((t, 99)); return v
VOI = voiced(); WORDS = []
for gi, ((txt, _), (a, b)) in enumerate(zip(PH, TIMES)):
    iv = [(max(x, a), min(y, b)) for x, y in VOI if y > a and x < b and min(y, b) - max(x, a) > 0.04] or [(a, b)]
    tot = sum(y - x for x, y in iv)
    toks = txt.split()
    shown = [tk.split('|')[0] for tk in toks]; spoken = [tk.split('|')[-1] for tk in toks]
    wts = [len(re.sub(r"[^\w']", '', s)) + 1.5 for s in spoken]; Wt = sum(wts); acc = 0
    def at(fr):
        rem = fr * tot
        for x, y in iv:
            if rem <= y - x: return x + rem
            rem -= y - x
        return iv[-1][1]
    for s, wt in zip(shown, wts):
        WORDS.append((s, at(acc / Wt), at((acc + wt) / Wt), gi)); acc += wt
def WT(key, j):   # start time of j-th word of a phrase
    ws = [w for w in WORDS if w[3] == K[key]]; return ws[min(j, len(ws) - 1)][1]

# ---------------- helpers ----------------
def rr(d, box, r, fill, outline=None, w=0):
    x0, y0, x1, y1 = box
    if x1 - x0 < 1 or y1 - y0 < 1: return
    d.rounded_rectangle(box, max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2)), fill=fill, outline=outline, width=w)

def paste_c(cv, im, cx, cy, sc=1.0, rot=0.0, alpha=1.0, sqx=1.0, sqy=1.0):
    if sc <= 0.01 or alpha <= 0.01: return
    w, h = max(1, int(im.width * sc * sqx)), max(1, int(im.height * sc * sqy))
    m = im.resize((w, h), Image.BICUBIC)
    if rot: m = m.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: m.putalpha(m.getchannel('A').point(lambda v: int(v * alpha)))
    cv.alpha_composite(m, (int(cx - m.width / 2), int(cy - m.height / 2)))

def shadow(cv, cx, cy, rx, ry, a=60):
    if rx < 2: return
    L = Image.new('RGBA', (int(rx * 2.6), int(ry * 2.6) + 2), (0, 0, 0, 0))
    ImageDraw.Draw(L).ellipse([rx * .3, ry * .3, rx * 2.3, ry * 2.3], fill=(90, 60, 30, a))
    L = L.filter(ImageFilter.GaussianBlur(max(1, ry * .35))); cv.alpha_composite(L, (int(cx - rx * 1.3), int(cy - ry * 1.3)))

def fmt_int(n): return f"{int(round(n)):,}".replace(',', ' ')

# ---------------- background ----------------
_g = np.linspace(0, 1, H)[:, None, None]
BG = Image.fromarray((np.array(BG_TOP) * (1 - _g) + np.array(BG_BOT) * _g).repeat(W, 1).astype(np.uint8)).convert('RGBA')
rnd = random.Random(4)
BLOBS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(120, 300), rnd.choice([(255, 214, 170), (214, 232, 210), (250, 200, 180)])) for _ in range(7)]
BLOB_L = []
for (x, y, r, c) in BLOBS:
    L = Image.new('RGBA', (int(r * 4), int(r * 4)), c + (0,)); ImageDraw.Draw(L).ellipse([r, r, r * 3, r * 3], fill=c + (110,))
    BLOB_L.append(L.filter(ImageFilter.GaussianBlur(r * .4)))
_rk = Image.open(f'{D}/rack.png').convert('RGB'); _cw = int(_rk.height * 9 / 16)
_rk = _rk.crop(((_rk.width - _cw) // 2, 0, (_rk.width + _cw) // 2, _rk.height)).resize((W + 120, H + 214), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7))
RACK = Image.blend(_rk, Image.new('RGB', _rk.size, BG_TOP), .5).convert('RGBA')
def background(t):
    cv = BG.copy()
    for (x, y, r, c), L in zip(BLOBS, BLOB_L):
        cv.alpha_composite(L, (int(x + 40 * math.sin(t * .3 + y) - r * 2), int(y + 30 * math.cos(t * .25 + x) - r * 2)))
    hk = 1 - seg(t, T(PH[1][1]) - .35 if V == 'B' else T('y18') - .35, T('y18'))
    if hk > 0:   # shop shelf behind the hook, slow drift
        R = RACK.copy(); R.putalpha(int(255 * hk)); cv.alpha_composite(R, (int(-60 + 40 * t / 3), -107))
    return cv

# ---------------- elements ----------------
BREAD = Image.open(f'{D}/bread_cut.png').convert('RGBA')
def bread(cv, cx, cy, h, t, appear, sc=1.0, drop=False, alpha=1.0):
    q = seg(t, appear, appear + .45)
    if q <= 0: return
    a = t - appear - .45
    sq = math.exp(-7 * max(0, a)) * math.sin(15 * max(0, a)) * .08 if a > 0 else 0
    if drop: y = lerp(cy - 900, cy, eoc(q) if q < 1 else 1); s = 1
    else: y = cy; s = backOut(q, 2.0)
    fl = 6 * math.sin(t * 2.2 + cx)
    s *= sc * h / BREAD.height
    shadow(cv, cx, cy + h * .46 * sc, h * .78 * s * BREAD.height / h, h * .09 * s * BREAD.height / h)
    paste_c(cv, BREAD, cx, y + fl - 20 * sq, s, alpha=alpha, sqx=1 + sq, sqy=1 - sq)

def tag(cv, cx, cy, s, price, rot=0.0, strike=0.0, flip=1.0, face='price', alpha=1.0):
    """yellow shelf price tag, like in Uzbek shops. flip: horizontal scale (for card-flip)."""
    if s <= .02: return
    w, h = 470, 300
    C = Image.new('RGBA', (w + 60, h + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [36, 50, w + 36, h + 50], 26, (120, 90, 50, 70))
    if face == 'price':
        rr(d, [30, 40, w + 30, h + 40], 26, (255, 226, 92))
        rr(d, [30, 40, w + 30, 112], 26, GREEN); d.rectangle([30, 86, w + 30, 112], fill=GREEN)
        d.text((w / 2 + 30, 77), "NON · BUXANKA", font=F(36, 700), fill=PAPER, anchor='mm')
        d.text((w / 2 + 30, 205), price, font=F(118, 700), fill=INK, anchor='mm')
        d.text((w / 2 + 30, 292), "so'm", font=F(46, 700), fill=INK, anchor='mm')
        if strike > 0:
            d.line([(60, 260 - 0), (60 + (w - 60) * eoc(strike), 260 - 150 * eoc(strike))], fill=RED, width=18)
    else:   # back face: time price
        rr(d, [30, 40, w + 30, h + 40], 26, GREEN)
        cx_, cy_, r = 140, 190, 78
        d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=PAPER)
        d.pieslice([cx_ - r + 10, cy_ - r + 10, cx_ + r - 10, cy_ + r - 10], -90, -66, fill=GOLD)
        d.line([(cx_, cy_), (cx_, cy_ - r + 18)], fill=INK, width=8); d.line([(cx_, cy_), (cx_ + 36, cy_ + 10)], fill=INK, width=10)
        d.text((350, 160), "4", font=F(130, 700), fill=GOLD, anchor='mm')
        d.text((350, 262), "daqiqa", font=F(50, 700), fill=PAPER, anchor='mm')
    d.ellipse([w / 2 + 14, 4, w / 2 + 46, 36], outline=(150, 150, 150), width=6)
    paste_c(cv, C, cx, cy, s, rot, alpha=alpha, sqx=max(.02, flip))

def chip(cv, cx, cy, text, s, col=GREEN, fg=GOLD, size=64):
    if s <= .02: return
    f = F(size, 700); w = tw(text, f) + 80; h = size + 44
    C = Image.new('RGBA', (w + 10, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [4, 10, w + 4, h + 10], h // 2, (90, 60, 30, 60)); rr(d, [0, 0, w, h], h // 2, col)
    d.text((w / 2, h / 2 - 2), text, font=f, fill=fg, anchor='mm')
    paste_c(cv, C, cx, cy, s)

def envelope(cv, cx, cy, s, amount, glow=0.0):
    if s <= .02: return
    w, h = 470, 310
    E = Image.new('RGBA', (w + 40, h + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(E)
    rr(d, [26, 34, w + 26, h + 34], 24, (120, 90, 50, 60)); rr(d, [20, 20, w + 20, h + 20], 24, KRAFT)
    d.polygon([(26, 26), (w / 2 + 20, h * .5 + 20), (w + 14, 26)], fill=KRAFT_D)
    d.text((w / 2 + 20, h * .42 + 20), "OYLIK", font=F(40, 700), fill=PAPER, anchor='mm')
    rr(d, [50, h * .62 + 20, w - 10, h * .62 + 112], 20, PAPER)
    d.text((w / 2 + 20, h * .62 + 66), amount, font=F(66, 700), fill=GREEN, anchor='mm')
    paste_c(cv, E, cx, cy, s)

def clock(cv, cx, cy, r, prog, label_k, title):
    """wall clock; prog 0..1 sweeps a 4-minute wedge."""
    if r < 4: return
    d = ImageDraw.Draw(cv)
    shadow(cv, cx, cy + r * 1.02, r * .8, r * .12)
    d.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], fill=GREEN)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PAPER)
    for k in range(60):
        a = k * math.tau / 60 - math.pi / 2; l = .14 if k % 5 == 0 else .06; wd = 8 if k % 5 == 0 else 3
        d.line([(cx + math.cos(a) * r * (.92 - l), cy + math.sin(a) * r * (.92 - l)), (cx + math.cos(a) * r * .92, cy + math.sin(a) * r * .92)], fill=INK, width=wd)
    ang = 24 * eoc(prog)
    if ang > .3: d.pieslice([cx - r * .86, cy - r * .86, cx + r * .86, cy + r * .86], -90, -90 + ang, fill=GOLD + (230,))
    a = math.radians(-90 + ang)
    d.line([(cx, cy), (cx + math.cos(a) * r * .8, cy + math.sin(a) * r * .8)], fill=INK, width=int(r * .06))
    a2 = math.radians(-90 + 300 + ang / 12)
    d.line([(cx, cy), (cx + math.cos(a2) * r * .5, cy + math.sin(a2) * r * .5)], fill=INK, width=int(r * .09))
    d.ellipse([cx - r * .07, cy - r * .07, cx + r * .07, cy + r * .07], fill=RED)
    if label_k > 0:
        q = backOut(label_k); f = F(max(8, int(64 * q)), 700)
        rr(d, [cx - 170 * q, cy + r + 50, cx + 170 * q, cy + r + 50 + 100 * q], 50, GOLD)
        d.text((cx, cy + r + 50 + 50 * q), "4 daqiqa", font=f, fill=INK, anchor='mm')
    d.text((cx, cy - r - 70), title, font=F(70, 700), fill=GREEN, anchor='mm')

def coin(cv, cx, cy, r, t):
    if r < 3: return
    d = ImageDraw.Draw(cv)
    shadow(cv, cx, cy + r * 1.05, r * .8, r * .14)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(206, 160, 52)); d.ellipse([cx - r * .86, cy - r * .86, cx + r * .86, cy + r * .86], fill=GOLD)
    d.text((cx, cy), "so'm", font=F(max(8, int(r * .55)), 700), fill=(120, 84, 20), anchor='mm')

def check_badge(cv, cx, cy, q):
    if q <= 0: return
    d = ImageDraw.Draw(cv); r = 70 * backOut(q)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(56, 170, 96))
    if q > .5: d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .38)], fill=PAPER, width=int(r * .2), joint='curve')

def arrow_down(cv, cx, cy, q):
    if q <= 0: return
    d = ImageDraw.Draw(cv); s = backOut(q)
    d.rectangle([cx - 18 * s, cy - 90 * s, cx + 18 * s, cy + 20 * s], fill=RED)
    d.polygon([(cx - 60 * s, cy + 10 * s), (cx + 60 * s, cy + 10 * s), (cx, cy + 90 * s)], fill=RED)

def ring(cv, cx, cy, t, t0, col=GREEN, maxr=420):
    k = seg(t, t0, t0 + .7)
    if k <= 0 or k >= 1: return
    d = ImageDraw.Draw(cv); r = 60 + maxr * eoc(k)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (int(200 * (1 - k)),), width=int(14 * (1 - k)) + 2)

def roll(v0, v1, k): return lerp(v0, v1, eoc(k))

# ---------------- captions ----------------
CF = F(76, 700)
CHUNKS = []
for gi in range(len(PH)):
    ws = [w for w in WORDS if w[3] == gi]; i = 0
    while i < len(ws):
        n = 3 if len(ws) - i != 4 else 2
        CHUNKS.append(ws[i:i + n]); i += n
def captions(cv, t):
    ck = None
    for k, c in enumerate(CHUNKS):
        end = CHUNKS[k + 1][0][1] if k + 1 < len(CHUNKS) else VO_END + .5
        if c[0][1] - .06 <= t < min(end, c[-1][2] + .7): ck = c
    if ck is None: return
    gap = tw(' ', CF); widths = [tw(w[0], CF) for w in ck]
    lines = [[]]; lw = 0
    for w, ww in zip(ck, widths):
        if lw + ww > 940 and lines[-1]: lines.append([]); lw = 0
        lines[-1].append((w, ww)); lw += ww + gap
    d = ImageDraw.Draw(cv); Y = 1470
    pop = eoc(seg(t, ck[0][1] - .06, ck[0][1] + .12))
    bw = max(sum(ww for _, ww in ln) + gap * (len(ln) - 1) for ln in lines)
    rr(d, [(W - bw) / 2 - 40, Y - 92 + 20 * (1 - pop), (W + bw) / 2 + 40, Y + 40 + (len(lines) - 1) * 100 + 20 * (1 - pop)], 36, (255, 252, 244, int(230 * pop)))
    for li, line in enumerate(lines):
        tot = sum(ww for _, ww in line) + gap * (len(line) - 1); x = (W - tot) / 2; y = Y + li * 100 + 20 * (1 - pop)
        for (w, ww) in line:
            if w[1] - .03 <= t < w[2] + .03:
                k = backOut(seg(t, w[1] - .03, w[1] + .12)); padx, pady = 18 * k, 10 * k
                rr(d, [x - padx, y - 66 - pady, x + ww + padx, y + 18 + pady], 22, GREEN)
                d.text((x, y), w[0], font=CF, fill=PAPER, anchor='ls')
            else:
                d.text((x, y), w[0], font=CF, fill=INK + (int(255 * (0.35 + 0.65 * pop)),), anchor='ls')
            x += ww + gap

# ---------------- scenes ----------------
SCENES = [(0.0, 'hook'), (T('y18') - .15, 'years'), (T('calc') - .15, 'calc'), (T('i1') - .15, 'infl'), (T('tip') - .15, 'tip')]
def scene_at(t):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t); t0 = SCENES[i][0]
    t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL
    return i, SCENES[i][1], t0, t1
HOOK_END = T('y18') - .15
LAND = .5

def world(t):
    i, name, t0, t1 = scene_at(t)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if name == 'hook':
        bread(cv, 540, 780, 470, t, .05, sc=1.25, drop=True)
        ring(cv, 540, 860, t, LAND, GOLD, 520)
        # year + price roll together while the voice says "not more expensive"
        rk = seg(t, .6, HOOK_END - .6)
        yr = int(round(roll(2018, 2026, rk)))
        chip(cv, 540, 330, str(yr), backOut(seg(t, .3, .7)), size=78)
        price = roll(650, 3000, rk)
        tag(cv, 800, 1150, backOut(seg(t, .45, .85)) * .95, fmt_int(round(price / 50) * 50), rot=4 * math.sin(t * 3))
        if t > HOOK_END - .9:
            q = backOut(seg(t, HOOK_END - .9, HOOK_END - .5))
            d.text((250, 1110), "?!", font=F(int(200 * q) + 1, 700), fill=GREEN, anchor='mm')
    elif name == 'years':
        now = T('b26') - .05; flip = seg(t, now, now + .5)
        # year chip flips 2018 -> 2026
        sx = abs(math.cos(flip * math.pi)); yr = '2018' if flip < .5 else '2026'
        cs = backOut(seg(t, t0, t0 + .4))
        if cs > .02:
            f = F(84, 700); w = tw(yr, f) + 90
            C = Image.new('RGBA', (w, 132), (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
            rr(cd, [0, 0, w, 132], 66, GREEN if flip < .5 else GOLD); cd.text((w / 2, 64), yr, font=f, fill=GOLD if flip < .5 else GREEN, anchor='mm')
            paste_c(cv, C, 540, 330, cs, sqx=max(.03, sx))
        # bread + its tag (left)
        bread(cv, 300, 760, 300, t, T('b18') - .1)
        pk = seg(t, now + .2, now + 1.1)
        shake = 6 * math.sin(t * 40) * (1 - pk) * (pk > 0)
        tag(cv, 300 + shake, 1090, backOut(seg(t, WT('b18', 3) - .1, WT('b18', 3) + .3)) * .82, fmt_int(round(roll(650, 3000, pk) / 50) * 50), rot=-3)
        if 0 < pk < 1 or t > now + 1.1:
            if t < now + 1.6:
                q = seg(t, now + 1.0, now + 1.6); d.text((300, 1300), "×4,6", font=F(int(90 * backOut(q)) + 1, 700), fill=RED, anchor='mm')
            else: d.text((300, 1300), "×4,6", font=F(90, 700), fill=RED, anchor='mm')
        # salary envelope (right)
        wk = seg(t, WT('w26', 4) - .1, WT('w26', 4) + .9)
        amt = roll(1.5, 7.27, wk); amt_s = (f"{amt:.1f}" if wk < .99 else "7,27").replace('.', ',') + " mln"
        if wk <= 0: amt_s = "1,5 mln"
        es = backOut(seg(t, WT('w18', 2) - .15, WT('w18', 2) + .3)) * lerp(.95, 1.12, eoc(wk))
        envelope(cv, 770, 900, es, amt_s)
        if wk > .3:
            q = seg(t, WT('w26', 4) + .5, WT('w26', 4) + 1.1)
            d.text((770, 1160), "×4,7", font=F(int(90 * backOut(q)) + 1, 700), fill=GREEN, anchor='mm')
    elif name == 'calc':
        # two columns: 2018 | 2026
        hk = eoc(seg(t, t0, t0 + .5))
        d.line([(540, 300), (540, 300 + 1000 * hk)], fill=(214, 200, 176), width=6)
        chip(cv, 270, 300, '2018', backOut(seg(t, t0, t0 + .4)), size=64)
        chip(cv, 810, 300, '2026', backOut(seg(t, t0 + .1, t0 + .5)), col=GOLD, fg=GREEN, size=64)
        fk1 = seg(t, t0 + .5, t0 + 1.1); fk2 = seg(t, t0 + .8, t0 + 1.4)
        if fk1 > 0: d.text((270, 430), "650 so'm", font=F(52, 700), fill=INK + (int(255 * fk1),), anchor='mm'); d.text((270, 495), "÷ 1,5 mln", font=F(46, 600), fill=GREY + (int(255 * fk1),), anchor='mm')
        if fk2 > 0: d.text((810, 430), "3 000 so'm", font=F(52, 700), fill=INK + (int(255 * fk2),), anchor='mm'); d.text((810, 495), "÷ 7,27 mln", font=F(46, 600), fill=GREY + (int(255 * fk2),), anchor='mm')
        c1 = T('c1'); c2 = T('c2')
        r1 = 190 * backOut(seg(t, c1 - .2, c1 + .25)); r2 = 190 * backOut(seg(t, c2 - .2, c2 + .25))
        clock(cv, 270, 840, r1, seg(t, WT('c1', 3), WT('c1', 3) + 1.0), seg(t, WT('c1', 4), WT('c1', 4) + .35), '' if r1 < 5 else '')
        clock(cv, 810, 840, r2, seg(t, WT('c2', 2), WT('c2', 2) + .8), seg(t, WT('c2', 3), WT('c2', 3) + .35), '')
        if t > T('c2', True) - .1:
            q = backOut(seg(t, T('c2', True) - .1, T('c2', True) + .3))
            rr(d, [540 - 70 * q, 820 - 22 * q, 540 + 70 * q, 820 - 4 * q], 8, GREEN); rr(d, [540 - 70 * q, 850 + 4 * q, 540 + 70 * q, 850 + 22 * q], 8, GREEN)
            ring(cv, 540, 840, t, T('c2', True) - .1, GREEN, 380)
    elif name == 'infl':
        pul = WT('i1', 3)
        bread(cv, 330, 800, 300, t, t0 + .05)
        check_badge(cv, 470, 640, seg(t, WT('i1', 2) - .05, WT('i1', 2) + .3))
        cr = 150 * backOut(seg(t, pul - .2, pul + .2)) * lerp(1, .55, eoc(seg(t, pul + .3, pul + 1.2)))
        coin(cv, 790, 820, cr, t)
        arrow_down(cv, 960, 700, seg(t, pul + .4, pul + .8))
        q = seg(t, WT('i2', 1) - .1, WT('i2', 1) + .3)
        if q > 0: chip(cv, 540, 1180, 'INFLYATSIYA', backOut(q), col=GOLD, fg=INK, size=72)
    elif name == 'tip':
        emas = WT('tip', 5); vaq = WT('tip', 7)
        fl = seg(t, vaq - .1, vaq + .4)
        face = 'price' if fl < .5 else 'time'
        tag(cv, 540, 840, backOut(seg(t, t0, t0 + .45)) * 1.5, "3 000", rot=-3 * (1 - fl) + 2 * fl,
            strike=seg(t, emas - .05, emas + .35) if face == 'price' else 0, flip=abs(math.cos(fl * math.pi)), face=face)
        if t > T('end') - .1:
            bread(cv, 540, 470, 210, t, T('end') - .1)
            ring(cv, 540, 840, t, T('end'), GOLD, 520)
    return cv

def camera(t):
    i, name, t0, t1 = scene_at(t); lt = t - t0
    z = 1.0 + .035 * lt / max(1, t1 - t0)
    if i > 0: z *= lerp(.9, 1, eoc(seg(lt, 0, .45)))
    if t1 - t < .3 and i + 1 < len(SCENES): z *= lerp(1, 1.5, ease(seg(t, t1 - .3, t1)))
    if LAND + 1.2 > t > LAND: z *= 1 + .02 * math.exp(-6 * (t - LAND)) * math.sin(30 * (t - LAND))
    return z

def frame(t):
    cv = background(t)
    wl = world(t); z = camera(t)
    if abs(z - 1) > 1e-3:
        a = 1 / z; cx, cy = W / 2, 820
        wl = wl.transform((W, H), Image.AFFINE, (a, 0, cx - a * cx, 0, a, cy - a * cy), resample=Image.BICUBIC)
    cv.alpha_composite(wl)
    i, name, t0, t1 = scene_at(t)
    if i > 0 and t - t0 < .2:
        cv.alpha_composite(Image.new('RGBA', (W, H), (255, 252, 244, int(150 * (1 - (t - t0) / .2)))))
    d = ImageDraw.Draw(cv)
    rr(d, [60, 70, 300, 128], 29, GREEN); d.text((180, 99), 'BARAKA EDU', font=F(28, 700), fill=GOLD, anchor='mm')
    captions(cv, t)
    return cv

# ---------------- audio: metallic swoosh at the start + soft thud, chord pad ----------------
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter, sosfilt
    SR = 44100; n = int(SR * TOTAL); out = np.zeros(n); rng = np.random.default_rng(7)
    def add(sig, ts, g):
        i = int(ts * SR); m = min(len(sig), n - i)
        if m > 0: out[i:i + m] += sig[:m] * g
    L = int(.7 * SR); tt = np.arange(L) / SR
    noise = rng.normal(0, 1, L); env = np.sin(np.pi * np.clip(tt / .7, 0, 1)) ** 2 * np.exp(-tt * 1.5)
    sw = np.zeros(L)
    for k in range(8):   # moving band-pass = swoosh
        lo = 600 * 2 ** (k * .45); sos = butter(2, [lo, lo * 1.6], 'band', fs=SR, output='sos')
        part = sosfilt(sos, noise); w8 = np.exp(-((tt - .07 * k - .1) / .09) ** 2); sw += part * w8
    metal = sum(np.sin(2 * np.pi * f * tt + p) * np.exp(-tt * dmp) for f, p, dmp in ((1870, 0, 6), (2630, 1, 7), (3410, 2, 8), (4980, .5, 10)))
    sig = sw / np.abs(sw).max() * env + .25 * metal * np.clip(tt / .05, 0, 1) * np.exp(-tt * 3)
    add(sig / np.abs(sig).max(), .02, .32)
    L = int(.3 * SR); t6 = np.arange(L) / SR
    thud = (np.sin(2 * np.pi * 70 * t6) + .25 * rng.normal(0, 1, L) * np.exp(-t6 * 50)) * np.exp(-t6 * 13)
    add(thud, LAND, .3)
    wf.write(f'{D}/sfx{V}.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
    t = np.arange(n) / SR; pad = np.zeros(n)
    chords = [(261.6, 329.6, 392.0), (220.0, 277.2, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    for ci, ch in enumerate(chords * 4):
        a0 = ci * 2.6; env = np.clip((t - a0) / 1.2, 0, 1) * np.clip((a0 + 3.6 - t) / 1.2, 0, 1)
        for f in ch: pad += env * (np.sin(2 * np.pi * f * t) * .5 + .25 * np.sin(2 * np.pi * f * 2 * t + 1)) * .08
    pad += .03 * np.sin(2 * np.pi * 65.4 * t) * (.6 + .4 * np.sin(t * .8))
    pad *= np.clip(t / 1.0, 0, 1) * np.clip((TOTAL - t) / 1.5, 0, 1)
    wf.write(f'{D}/pad{V}.wav', SR, (np.clip(pad / np.abs(pad).max() * .8, -1, 1) * 32767).astype(np.int16))

def render(path):
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', VO, '-i', f'{D}/sfx{V}.wav', '-i', f'{D}/pad{V}.wav', '-filter_complex',
                          f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad=whole_dur={TOTAL}[v];[2:a]aformat=channel_layouts=stereo,aresample=44100[s];[3:a]aformat=channel_layouts=stereo,aresample=44100,volume=0.18[m];[v][s][m]amix=inputs=3:normalize=0:duration=first[a]',
                          '-map', '0:v', '-map', '[a]', '-t', str(TOTAL), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', path)

if __name__ == '__main__':
    if sys.argv[2] == 'test':
        ims = [frame(float(x)).convert('RGB').resize((270, 480)) for x in sys.argv[3:]]
        sh = Image.new('RGB', (270 * len(ims), 480))
        for k, im in enumerate(ims): sh.paste(im, (270 * k, 0))
        sh.save(f'{D}/test{V}.jpg'); sys.exit()
    render(sys.argv[2])
