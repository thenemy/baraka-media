"""Nasiya yoki kredit — light warm style, voice only. usage: render_ac.py out.mp4 | render_ac.py test t1 t2 ..."""
import math, re, subprocess, sys, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/demo')
import uzlat
from render import F, tw
V = sys.argv.pop(1)
D = '/home/claude/n7'; VO = f'{D}/vo_t.wav'
W, H, FPS = 1080, 1920, 30
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eoc(x): x = clamp(x); return 1 - (1 - x) ** 3
def backOut(x, s=1.9): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
BG_TOP, BG_BOT = (251, 246, 236), (243, 228, 208)
INK = (32, 38, 46); GREEN = (26, 84, 62); GOLD = (232, 182, 60); RED = (214, 52, 44); PAPER = (255, 252, 244)
KRAFT = (222, 196, 150); KRAFT_D = (188, 158, 110); GREY = (110, 116, 124); CHAR = (52, 54, 62); NEWS = (246, 240, 226)

CUTS = json.load(open(f'{D}/cuts.json'))
def M(t): return (t - sum(min(b, max(a, t)) - a for a, b in CUTS))
PH_A = [("Men nasiyaga olsam, 1-yanvardan|birinchiyanvardan nimasi o'zgaradi?", 'h0', 0, 3.52), ("2027-yil|ikkimingyigirmayettinchiyil 1-yanvardan|birinchiyanvardan nasiya savdosiga yangi qoidalar kiradi.", 'h1', 3.90, 9.30), ("Beshtasini eslab qoling.", 'b5', 9.94, 10.89), ("Birinchi_— muddat:", 'p1', 11.44, 12.84), ("eng ko'pi bilan 12_oy.|o'nikkioy", 'p1b', 13.10, 14.52), ("Ikkinchi_— summa:", 'p2', 14.96, 16.24), ("250|ikkiyuzellik BHMdan|bazaviyhisoblashmiqdoridan oshmaydi.", 'p2b', 16.51, 19.43), ("Bu taxminan 110_mln|biryuzo'nmillion so'm.", 'p2c', 19.72, 22.32), ("Uchinchi:", 'p3', 22.68, 23.15), ("agar sotuvchi ustama qo'ysa, u shartnomada alohida ko'rsatilishi shart.", 'p3b', 23.50, 27.64), ("To'rtinchi:", 'p4', 28.03, 28.58), ("muddatidan oldin uzsangiz_— hech qanday jarima yo'q.", 'p4b', 28.91, 31.70), ("Beshinchi:", 'p5', 32.04, 32.60), ("kechiktirsangiz ham, jarima va penya bir yilda summaning 50%idan|ellikfoizidan oshmaydi.", 'p5b', 32.90, 37.91), ("Esingizda bo'lsin:", 'es', 38.30, 39.20), ("haqiqiy nasiya_— bu ustamasiz, foizsiz bo'lib to'lash.", 'hq', 39.46, 43.43), ("Ustama va penya qo'yilsa_— bu nasiya emas,", 'us', 43.79, 46.31), ("kreditga o'xshab qoladi.", 'kr', 46.54, 47.57), ("Imzolashdan oldin tekshirish uchun 5_ta|besh savol tayyorladim.", 'imz', 47.95, 50.93), ("Kommentga «NASIYA» deb yozing_— Directʼga yuboraman.", 'kom', 51.18, 53.96), ("Nasiyaga olmoqchi bo'lgan do'stingizga yuboring.", 'yub', 54.24, 56.35)]
PH_B = PH_A
PH = PH_A if V == 'A' else PH_B
TIMES = [(M(a), M(b)) for *_, a, b in PH]
K = {p[1]: i for i, p in enumerate(PH)}
def T(key, end=False): return TIMES[K[key]][1 if end else 0]
VO_END = TIMES[-1][1]; TOTAL = round(VO_END + 1.1, 2)

def voiced():
    r = subprocess.run(['ffmpeg', '-i', VO, '-af', 'silencedetect=noise=-38dB:d=0.08', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ev = [(m.group(1), float(m.group(2))) for m in re.finditer(r'silence_(start|end): ([\d.]+)', r)]
    v = []; t = 0.0
    for k, x in ev:
        if k == 'start':
            if x > t: v.append((t, x))
        else: t = x
    v.append((t, 99)); return v
VOI = voiced(); WORDS = []
for gi, ((txt, *_), (a, b)) in enumerate(zip(PH, TIMES)):
    iv = [(max(x, a - .05), min(y, b + .05)) for x, y in VOI if y > a - .05 and x < b + .05 and min(y, b) - max(x, a) > 0.03] or [(a, b)]
    tot = sum(y - x for x, y in iv); toks = txt.split()
    shown = [tk.split('|')[0].replace('_', ' ') for tk in toks]; spoken = [tk.split('|')[-1] for tk in toks]
    wts = [len(re.sub(r"[^\w']", '', s)) + 1.5 for s in spoken]; Wt = sum(wts); acc = 0
    def at(fr):
        rem = fr * tot
        for x, y in iv:
            if rem <= y - x: return x + rem
            rem -= y - x
        return iv[-1][1]
    for s, wt in zip(shown, wts):
        WORDS.append((s, at(acc / Wt), at((acc + wt) / Wt), gi)); acc += wt
def WT(key, j):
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
def chip(cv, cx, cy, text, s, col=GREEN, fg=GOLD, size=64, rot=0):
    if s <= .02: return
    f = F(size, 700); w = tw(text, f) + 80; h = size + 44
    C = Image.new('RGBA', (w + 10, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [4, 10, w + 4, h + 10], h // 2, (90, 60, 30, 60)); rr(d, [0, 0, w, h], h // 2, col)
    d.text((w / 2, h / 2 - 2), text, font=f, fill=fg, anchor='mm')
    paste_c(cv, C, cx, cy, s, rot)
def stamp(cv, cx, cy, text, q, rot=-12, size=70, col=RED):
    if q <= 0: return
    s = lerp(1.8, 1, eoc(q)); a = clamp(q * 2)
    f = F(size, 700); w = tw(text, f) + 70; h = size + 50
    C = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [10, 10, w + 10, h + 10], 14, None, outline=col + (235,), w=9)
    d.text((w / 2 + 10, h / 2 + 8), text, font=f, fill=col + (235,), anchor='mm')
    paste_c(cv, C, cx, cy, s, rot, alpha=a)
def ring(cv, cx, cy, t, t0, col=GREEN, maxr=420):
    k = seg(t, t0, t0 + .7)
    if k <= 0 or k >= 1: return
    d = ImageDraw.Draw(cv); r = 60 + maxr * eoc(k)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (int(200 * (1 - k)),), width=int(14 * (1 - k)) + 2)
def check_badge(cv, cx, cy, q, r0=70):
    if q <= 0: return
    d = ImageDraw.Draw(cv); r = r0 * backOut(q)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(56, 170, 96))
    if q > .5: d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .38)], fill=PAPER, width=int(r * .2), joint='curve')
def cross_badge(cv, cx, cy, q, r0=60):
    if q <= 0: return
    d = ImageDraw.Draw(cv); r = r0 * backOut(q)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    if q > .5:
        k = r * .4; d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=PAPER, width=int(r * .2)); d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=PAPER, width=int(r * .2))
def money(v): return f"${int(round(v)):,}".replace(',', ' ')

# ---------------- objects ----------------
def card(cv, cx, cy, s, title, col, fg, rot=0, strike=0.0, sub=None):
    if s <= .02: return
    w, h = 400, 250
    C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [16, 20, w + 16, h + 20], 30, (120, 90, 50, 60)); rr(d, [6, 6, w + 6, h + 6], 30, col)
    d.text((w / 2 + 6, h / 2 + (-18 if sub else 6)), title, font=F(70, 700), fill=fg, anchor='mm')
    if sub: d.text((w / 2 + 6, h / 2 + 52), sub, font=F(36, 600), fill=fg, anchor='mm')
    if strike > 0: d.line([(40, h - 40), (40 + (w - 60) * eoc(strike), 50 + (h - 90) * (1 - eoc(strike)))], fill=RED, width=16)
    paste_c(cv, C, cx, cy, s, rot)

def ptag(cv, cx, cy, s, head, price, hcol=GREEN, rot=0.0, body=(255, 226, 92), pcol=INK, alpha=1.0):
    if s <= .02: return
    w, h = 440, 290
    C = Image.new('RGBA', (w + 60, h + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [36, 50, w + 36, h + 50], 26, (120, 90, 50, 70)); rr(d, [30, 40, w + 30, h + 40], 26, body)
    rr(d, [30, 40, w + 30, 112], 26, hcol); d.rectangle([30, 86, w + 30, 112], fill=hcol)
    d.text((w / 2 + 30, 77), head, font=F(40, 700), fill=PAPER, anchor='mm')
    d.text((w / 2 + 30, 200), price, font=F(72, 700), fill=pcol, anchor='mm')
    d.text((w / 2 + 30, 282), "so'm", font=F(44, 700), fill=INK, anchor='mm')
    d.ellipse([w / 2 + 14, 4, w / 2 + 46, 36], outline=(150, 150, 150), width=6)
    paste_c(cv, C, cx, cy, s, rot, alpha=alpha)

def eq_sign(cv, cx, cy, q, col=GREEN, neq=0.0):
    if q <= 0: return
    d = ImageDraw.Draw(cv); s = backOut(q)
    rr(d, [cx - 60 * s, cy - 34 * s, cx + 60 * s, cy - 12 * s], 8, col); rr(d, [cx - 60 * s, cy + 12 * s, cx + 60 * s, cy + 34 * s], 8, col)
    if neq > 0: d.line([(cx + 30, cy - 70), (cx + 30 - 60 * eoc(neq), cy - 70 + 140 * eoc(neq))], fill=RED, width=16)

def blocks(cv, cx, cy, k, n=10):
    """10 mln split into monthly blocks."""
    d = ImageDraw.Draw(cv); bw = 80; gap = 10 * eoc(k); tot = n * bw + (n - 1) * gap; x0 = cx - tot / 2
    for i in range(n):
        a = clamp(k * n * 1.2 - i * 1.0) if k < 1 else 1
        x = x0 + i * (bw + gap); y = cy - 8 * math.sin(i * .8 + k * 6) * (1 - k)
        rr(d, [x, y - 60, x + bw, y + 60], 14, GOLD if i % 2 == 0 else (240, 200, 90))
        d.text((x + bw / 2, y), "1", font=F(48, 700), fill=GREEN, anchor='mm')
    d.text((cx, cy + 110), "mln × 10 oy", font=F(44, 700), fill=GREY, anchor='mm')

def row(cv, x, y, text, q, ok=True):
    if q <= 0: return
    d = ImageDraw.Draw(cv); s = eoc(q); xo = x - 120 * (1 - s)
    rr(d, [xo, y - 70, xo + 760, y + 70], 35, PAPER + (int(255 * s),))
    d.text((xo + 50, y), text, font=F(64, 700), fill=INK + (int(255 * s),), anchor='lm')
    (check_badge if ok else cross_badge)(cv, xo + 680, y, seg(q, .3, 1), 46)

def contract(cv, cx, cy, s, t, pen_k=0.0):
    if s <= .02: return
    w, h = 600, 780
    C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [18, 22, w + 18, h + 22], 18, (120, 90, 50, 60)); rr(d, [6, 6, w + 6, h + 6], 18, PAPER)
    d.text((w / 2 + 6, 80), "SHARTNOMA", font=F(54, 700), fill=GREEN, anchor='mm')
    for i in range(8): d.line([(60, 170 + i * 52), (w - 50 - (90 if i % 3 == 2 else 0), 170 + i * 52)], fill=(214, 200, 176), width=12)
    d.line([(60, 680), (300, 680)], fill=INK, width=4); d.text((60, 720), "Imzo", font=F(32, 600), fill=GREY, anchor='ls')
    paste_c(cv, C, cx, cy, s, -2 + 1.2 * math.sin(t * 1.3))
    if pen_k > 0:
        px = cx - 160 + 180 * pen_k; py = cy + 300 - 20 * math.sin(pen_k * 12)
        dd = ImageDraw.Draw(cv); dd.line([(px, py), (px + 150, py - 150)], fill=GREEN, width=22); dd.polygon([(px - 6, py + 6), (px + 10, py - 14), (px + 14, py - 10)], fill=INK)

def bubble(cv, cx, cy, s, text, size=84):
    if s <= .02: return
    f = F(size, 700); w = tw(text, f) + 120; h = size + 90
    C = Image.new('RGBA', (w + 20, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [10, 18, w + 10, h + 18], 46, (90, 60, 30, 60)); rr(d, [4, 4, w + 4, h + 4], 46, PAPER, outline=GREEN, w=6)
    d.polygon([(90, h), (150, h), (80, h + 70)], fill=PAPER); d.line([(90, h + 2), (80, h + 70), (150, h + 2)], fill=GREEN, width=6)
    d.text((w / 2 + 4, h / 2 + 2), text, font=f, fill=INK, anchor='mm')
    paste_c(cv, C, cx, cy, s)

# ---------------- background ----------------
_g = np.linspace(0, 1, H)[:, None, None]
BG = Image.fromarray((np.array(BG_TOP) * (1 - _g) + np.array(BG_BOT) * _g).repeat(W, 1).astype(np.uint8)).convert('RGBA')
rnd = random.Random(4)
BLOBS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(120, 300), rnd.choice([(255, 214, 170), (214, 232, 210), (250, 200, 180)])) for _ in range(7)]
BLOB_L = []
for (x, y, r, c) in BLOBS:
    L = Image.new('RGBA', (int(r * 4), int(r * 4)), c + (0,)); ImageDraw.Draw(L).ellipse([r, r, r * 3, r * 3], fill=c + (110,))
    BLOB_L.append(L.filter(ImageFilter.GaussianBlur(r * .4)))
def background(t):
    cv = BG.copy()
    for (x, y, r, c), L in zip(BLOBS, BLOB_L):
        cv.alpha_composite(L, (int(x + 40 * math.sin(t * .3 + y) - r * 2), int(y + 30 * math.cos(t * .25 + x) - r * 2)))
    return cv

# ---------------- captions ----------------
CF = F(76, 700); CHUNKS = []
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
    d = ImageDraw.Draw(cv); Y = 1560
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

# ---------------- items ----------------
def _item(kind):
    C = Image.new('RGBA', (240, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    if kind == 'non':
        d.ellipse([20, 120, 220, 250], fill=(196, 128, 60)); d.ellipse([30, 110, 210, 230], fill=(222, 160, 84))
        for k in range(4): d.arc([50 + k * 38, 140, 90 + k * 38, 200], 200, 340, fill=(170, 100, 40), width=6)
        lab = 'non'
    elif kind == 'sut':
        d.polygon([(60, 70), (180, 70), (200, 110), (40, 110)], fill=(70, 130, 200)); rr(d, [40, 105, 200, 285], 10, (250, 250, 250), outline=(200, 200, 205), w=4)
        d.rectangle([40, 150, 200, 210], fill=(70, 130, 200)); d.text((120, 180), 'SUT', font=F(44, 700), fill=PAPER, anchor='mm'); lab = None
    elif kind == 'shakar':
        rr(d, [30, 60, 210, 290], 40, (246, 244, 236), outline=(200, 196, 186), w=5); d.polygon([(60, 60), (120, 20), (180, 60)], fill=(246, 244, 236))
        d.text((120, 180), 'SHAKAR', font=F(36, 700), fill=(200, 60, 60), anchor='mm'); lab = None
    else:
        rr(d, [95, 20, 145, 70], 8, GREEN); rr(d, [70, 60, 170, 110], 20, (240, 196, 60)); rr(d, [50, 100, 190, 290], 34, (246, 206, 70))
        d.rectangle([50, 160, 190, 230], fill=GREEN); d.text((120, 195), "YOG'", font=F(40, 700), fill=GOLD, anchor='mm'); lab = None
    return C
ITEMS = {k: _item(k) for k in ['non', 'sut', 'shakar', 'yog']}
def bag(cv, cx, cy, s, fill_k=0.0):
    if s <= .02: return
    C = Image.new('RGBA', (420, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.arc([130, 0, 290, 160], 180, 360, fill=KRAFT_D, width=16)
    d.polygon([(40, 80), (380, 80), (350, 450), (70, 450)], fill=KRAFT); d.polygon([(40, 80), (380, 80), (370, 120), (50, 120)], fill=KRAFT_D)
    paste_c(cv, C, cx, cy, s)
def shelf(cv, y, s=1.0):
    d = ImageDraw.Draw(cv)
    rr(d, [60, y, 1020, y + 26], 10, (150, 110, 70)); rr(d, [70, y + 26, 1010, y + 40], 6, (120, 86, 52))
def bignum(cv, cx, cy, text, s, col=GREEN, fg=PAPER, size=140):
    if s <= .02: return
    f = F(size, 700); C = Image.new('RGBA', (tw(text, f) + 120, size + 100), (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
    rr(cd, [0, 0, C.width, C.height], 50, col); cd.text((C.width / 2, C.height / 2), text, font=f, fill=fg, anchor='mm')
    paste_c(cv, C, cx, cy, s)
def fmt(v): return f"{int(round(v / 1000) * 1000):,}".replace(',', ' ')
def notebook(cv, cx, cy, s, t, stamp_k=0.0):
    if s <= .02: return
    w, h = 520, 420
    C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [18, 22, w + 18, h + 22], 14, (120, 90, 50, 60)); rr(d, [6, 6, w + 6, h + 6], 14, PAPER)
    rr(d, [6, 6, 50, h + 6], 14, GREEN); d.text((w / 2 + 30, 60), 'DAFTAR', font=F(48, 700), fill=GREEN, anchor='mm')
    for i in range(6): d.line([(80, 120 + i * 50), (w - 20, 120 + i * 50)], fill=(200, 216, 232), width=3)
    paste_c(cv, C, cx, cy, s, 2)
    stamp(cv, cx, cy + 30, "YOZILMAGAN", stamp_k, rot=-12, size=58)

# ---------------- scenes ----------------
def ledger2(cv, cx, cy, s, t, n_rows=0.0, title='QARZ DAFTARI'):
    if s <= .02: return
    w, h = 560, 620
    C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [18, 22, w + 18, h + 22], 14, (120, 90, 50, 60)); rr(d, [6, 6, w + 6, h + 6], 14, PAPER)
    rr(d, [6, 6, 56, h + 6], 14, RED); d.text((w / 2 + 30, 64), title, font=F(46, 700), fill=RED, anchor='mm')
    names = ['Aziz aka', 'Malika opa', 'Sardor', "Dilnoza", 'Bobur aka', 'Nodira', 'Jasur', 'Gulnora opa']
    for i in range(9): d.line([(80, 150 + i * 52), (w - 20, 150 + i * 52)], fill=(200, 216, 232), width=3)
    for i, nm in enumerate(names):
        a = clamp(n_rows * len(names) - i)
        if a <= 0: break
        y = 140 + i * 52; al = int(255 * a)
        d.text((90, y), nm, font=F(32, 600), fill=INK + (al,), anchor='ls'); d.text((w - 30, y), '100 000', font=F(32, 700), fill=RED + (al,), anchor='rs')
    paste_c(cv, C, cx, cy, s, 2)

def calendar(cv, cx, cy, s, rot=0):
    if s <= .02: return
    w, h = 460, 500
    C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [18, 22, w + 18, h + 22], 30, (120, 90, 50, 60)); rr(d, [6, 6, w + 6, h + 6], 30, PAPER)
    rr(d, [6, 6, w + 6, 140], 30, RED); d.rectangle([6, 100, w + 6, 140], fill=RED)
    d.text((w / 2 + 6, 74), 'YANVAR', font=F(64, 700), fill=PAPER, anchor='mm')
    d.text((w / 2 + 6, 300), '1', font=F(230, 700), fill=INK, anchor='mm')
    d.text((w / 2 + 6, 450), '2027', font=F(56, 700), fill=GREY, anchor='mm')
    for x in (130, w - 118): rr(d, [x, -4, x + 24, 50], 10, CHAR)
    paste_c(cv, C, cx, cy, s, rot)
def months(cv, cx, cy, k):
    d = ImageDraw.Draw(cv); bw, bh, g = 190, 120, 22
    for i in range(12):
        a = clamp(k * 14 - i)
        if a <= 0: break
        r_, c_ = divmod(i, 4); x = cx - (4 * bw + 3 * g) / 2 + c_ * (bw + g); y = cy - (3 * bh + 2 * g) / 2 + r_ * (bh + g)
        s = backOut(a); xm, ym = x + bw / 2, y + bh / 2
        rr(d, [xm - bw / 2 * s, ym - bh / 2 * s, xm + bw / 2 * s, ym + bh / 2 * s], 20, GOLD if i % 2 == 0 else (240, 206, 110))
        if a > .5: d.text((xm, ym), f'{i + 1}-oy', font=F(46, 700), fill=GREEN, anchor='mm')
def meter(cv, cx, cy, k):
    d = ImageDraw.Draw(cv); w, h = 820, 120; x0 = cx - w / 2
    rr(d, [x0, cy - h / 2, x0 + w, cy + h / 2], 60, (228, 214, 190))
    f = w * .5 * eoc(k)
    if f > 30: rr(d, [x0, cy - h / 2, x0 + f, cy + h / 2], 60, RED)
    xm = x0 + w * .5; d.line([(xm, cy - h / 2 - 40), (xm, cy + h / 2 + 40)], fill=INK, width=8)
    d.text((xm, cy - h / 2 - 70), 'max 50%', font=F(56, 700), fill=INK, anchor='mm')
    d.text((x0, cy + h / 2 + 60), '0', font=F(44, 700), fill=GREY, anchor='lm'); d.text((x0 + w, cy + h / 2 + 60), '100%', font=F(44, 700), fill=GREY, anchor='rm')
def checklist(cv, cx, cy, s, k):
    if s <= .02: return
    w, h = 720, 640
    C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [18, 22, w + 18, h + 22], 22, (120, 90, 50, 60)); rr(d, [6, 6, w + 6, h + 6], 22, PAPER)
    rr(d, [6, 6, w + 6, 120], 22, GREEN); d.rectangle([6, 90, w + 6, 120], fill=GREEN)
    d.text((w / 2 + 6, 64), 'IMZOLASHDAN OLDIN', font=F(48, 700), fill=GOLD, anchor='mm')
    for i in range(5):
        y = 190 + i * 95; a = clamp(k * 6 - i)
        rr(d, [50, y - 32, 114, y + 32], 12, None, outline=GREEN, w=6)
        if a > 0:
            d.line([(62, y), (78, y + 18), (104, y - 20)], fill=(56, 170, 96), width=10)
        d.text((140, y), f'{i + 1}-savol', font=F(46, 700), fill=INK, anchor='lm')
        d.line([(330, y + 10), (w - 40, y + 10)], fill=(214, 200, 176), width=10)
    paste_c(cv, C, cx, cy, s, -1.5)

SCENES = [(0.0, 'hook'), (T('b5') - .15, 'five'), (T('p1') - .15, 'r1'), (T('p2') - .15, 'r2'), (T('p3') - .15, 'r3'), (T('p4') - .15, 'r4'), (T('p5') - .15, 'r5'), (T('es') - .15, 'truth'), (T('imz') - .15, 'cta')]
def scene_at(t):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t); t0 = SCENES[i][0]
    t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL
    return i, SCENES[i][1], t0, t1
LAND = .5
def rule_chip(cv, t, t0, n, txt):
    chip(cv, 540, 300, f'{n} · {txt}', backOut(seg(t, t0, t0 + .35)), col=GREEN, fg=GOLD, size=66)
    for j in range(5):
        x = 540 - 2 * 70 + j * 70; d = ImageDraw.Draw(cv)
        d.ellipse([x - 18, 430 - 18, x + 18, 430 + 18], fill=GOLD if j < n else (222, 206, 180))

def world(t):
    i, name, t0, t1 = scene_at(t)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if name == 'hook':
        ptag(cv, 540, 560, backOut(seg(t, 0, .4)), 'NASIYA', '?', rot=-4)
        ring(cv, 540, 560, t, LAND, GOLD, 480)
        if t > WT('h0', 3) - .1: chip(cv, 540, 820, "nima o'zgaradi?", backOut(seg(t, WT('h0', 3) - .1, WT('h0', 3) + .25)), col=RED, fg=PAPER, size=64)
        calendar(cv, 540, 1170, backOut(seg(t, .15, .55)) * .8, rot=3 * math.sin(t * 1.4))
    elif name == 'five':
        bignum(cv, 540, 520, '5 ta qoida', backOut(seg(t, t0, t0 + .4)), col=GREEN, fg=GOLD, size=120)
        for j in range(5):
            q = backOut(seg(t, t0 + .2 + j * .1, t0 + .45 + j * .1)); x = 540 - 2 * 170 + j * 170
            if q > .02:
                r = 62 * q; d.ellipse([x - r, 900 - r, x + r, 900 + r], fill=GOLD); d.text((x, 900), str(j + 1), font=F(int(70 * q) + 1, 700), fill=GREEN, anchor='mm')
        chip(cv, 540, 1180, 'eslab qoling', backOut(seg(t, WT('b5', 1) - .1, WT('b5', 1) + .25)), col=PAPER, fg=GREEN, size=56)
    elif name == 'r1':
        rule_chip(cv, t, t0, 1, 'MUDDAT')
        months(cv, 540, 820, seg(t, T('p1b') - .2, WT('p1b', 3) + .1))
        if t > WT('p1b', 3) - .1: bignum(cv, 540, 1250, 'max 12 oy', backOut(seg(t, WT('p1b', 3) - .1, WT('p1b', 3) + .25)) * .85, col=RED, size=110)
    elif name == 'r2':
        rule_chip(cv, t, t0, 2, 'SUMMA')
        bignum(cv, 540, 720, 'max 250 BHM', backOut(seg(t, WT('p2b', 0) - .1, WT('p2b', 0) + .25)) * .85, col=GREEN, fg=GOLD, size=110)
        if t > WT('p2b', 0): chip(cv, 540, 900, "1 BHM = 440 000 so'm", backOut(seg(t, WT('p2b', 1), WT('p2b', 1) + .3)), col=PAPER, fg=GREY, size=46)
        if t > T('p2c') - .1: card(cv, 540, 1200, backOut(seg(t, WT('p2c', 2) - .1, WT('p2c', 2) + .25)), '≈ 110 mln', RED, PAPER, rot=-2, sub="so'm")
    elif name == 'r3':
        rule_chip(cv, t, t0, 3, 'USTAMA')
        contract(cv, 540, 930, backOut(seg(t, T('p3b') - .2, T('p3b') + .2)) * .8, t)
        if t > WT('p3b', 2) - .1:
            q = backOut(seg(t, WT('p3b', 2) - .1, WT('p3b', 2) + .25))
            chip(cv, 540, 900, "Ustama: ___ so'm", q, col=GOLD, fg=INK, size=58, rot=-3)
        if t > WT('p3b', 6) - .1: chip(cv, 540, 1380, 'alohida yoziladi', backOut(seg(t, WT('p3b', 6) - .1, WT('p3b', 6) + .25)), col=GREEN, fg=GOLD, size=56)
        check_badge(cv, 820, 1180, seg(t, WT('p3b', 7), WT('p3b', 7) + .35), 70)
    elif name == 'r4':
        rule_chip(cv, t, t0, 4, 'OLDIN UZISH')
        months(cv, 540, 760, 1 if t > T('p4b') - .2 else 0)
        if t > WT('p4b', 1) - .1:
            q = seg(t, WT('p4b', 1) - .1, WT('p4b', 2) + .2)
            d.line([(540 - 440, 760 - 220), (540 - 440 + 880 * eoc(q), 760 - 220 + 440 * eoc(q))], fill=GREEN, width=0)
            stamp(cv, 540, 760, "UZILDI", q, rot=-8, size=90, col=GREEN)
        if t > WT('p4b', 5) - .1: bignum(cv, 540, 1220, 'Jarima: 0', backOut(seg(t, WT('p4b', 5) - .1, WT('p4b', 5) + .25)) * .9, col=GREEN, fg=GOLD, size=120)
    elif name == 'r5':
        rule_chip(cv, t, t0, 5, 'KECHIKSA')
        chip(cv, 540, 640, 'jarima + penya', backOut(seg(t, WT('p5b', 3) - .1, WT('p5b', 3) + .25)), col=RED, fg=PAPER, size=60)
        meter(cv, 540, 900, seg(t, WT('p5b', 6), WT('p5b', 8) + .2))
        if t > WT('p5b', 8) - .1: chip(cv, 540, 1180, "bir yilda, summaning yarmi", backOut(seg(t, WT('p5b', 8) - .1, WT('p5b', 8) + .25)), col=PAPER, fg=INK, size=50)
    elif name == 'truth':
        card(cv, 540, 520, backOut(seg(t, T('hq') - .1, T('hq') + .3)), 'NASIYA', GREEN, GOLD, rot=-2, sub='0% ustama, 0 penya')
        check_badge(cv, 760, 390, seg(t, WT('hq', 5), WT('hq', 5) + .35), 56)
        if t > T('us') - .1:
            eq_sign(cv, 540, 760, seg(t, WT('us', 4) - .1, WT('us', 4) + .2), col=GREY, neq=seg(t, WT('us', 6), WT('us', 6) + .2))
            card(cv, 540, 990, backOut(seg(t, T('us') - .1, T('us') + .3)), '+ ustama', RED, PAPER, rot=2, sub='+ penya')
        if t > T('kr') - .1: stamp(cv, 540, 1230, '= KREDIT', seg(t, WT('kr', 0) - .1, WT('kr', 0) + .25), rot=-6, size=84, col=RED)
        if t < T('hq') - .1: bignum(cv, 540, 800, "Esingizda bo'lsin", backOut(seg(t, t0, t0 + .35)), col=GREEN, fg=GOLD, size=84)
    elif name == 'cta':
        checklist(cv, 540, 680, backOut(seg(t, t0, t0 + .45)) * .95, seg(t, WT('imz', 4), T('imz', True) + .3))
        if t > T('kom') - .1: bignum(cv, 540, 1130, 'Izohga: NASIYA', backOut(seg(t, WT('kom', 1) - .1, WT('kom', 1) + .25)) * .85, col=GREEN, fg=GOLD, size=84)
        if t > T('yub') - .1: chip(cv, 540, 1330, "Do'stingizga yuboring", backOut(seg(t, T('yub') - .1, T('yub') + .3)), col=PAPER, fg=GREEN, size=54)
        if t > T('yub', True) - .2: chip(cv, 540, 250, 'Kelajagingiz barakasi', backOut(seg(t, T('yub', True) - .2, T('yub', True) + .2)), col=GREEN, fg=GOLD, size=60)
    return cv

def camera(t):
    i, name, t0, t1 = scene_at(t); lt = t - t0
    z = 1.0 + .035 * lt / max(1, t1 - t0)
    if i > 0: z *= lerp(.9, 1, eoc(seg(lt, 0, .45)))
    if t1 - t < .3 and i + 1 < len(SCENES): z *= lerp(1, 1.5, ease(seg(t, t1 - .3, t1)))
    if LAND + 1.2 > t > LAND: z *= 1 + .02 * math.exp(-6 * (t - LAND)) * math.sin(30 * (t - LAND))
    return z

def frame(t):
    cv = background(t); wl = world(t); z = camera(t)
    if abs(z - 1) > 1e-3:
        a = 1 / z; cx, cy = W / 2, 820
        wl = wl.transform((W, H), Image.AFFINE, (a, 0, cx - a * cx, 0, a, cy - a * cy), resample=Image.BICUBIC)
    cv.alpha_composite(wl)
    i, name, t0, t1 = scene_at(t)
    if i > 0 and t - t0 < .2: cv.alpha_composite(Image.new('RGBA', (W, H), (255, 252, 244, int(150 * (1 - (t - t0) / .2)))))
    d = ImageDraw.Draw(cv)
    rr(d, [60, 70, 300, 128], 29, GREEN); d.text((180, 99), 'BARAKA EDU', font=F(28, 700), fill=GOLD, anchor='mm')
    captions(cv, t)
    return cv

def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter, sosfilt
    SR = 44100; n = int(SR * TOTAL); out = np.zeros(n); rng = np.random.default_rng(7)
    def add(sig, ts, g):
        i = int(ts * SR); m = min(len(sig), n - i)
        if m > 0: out[i:i + m] += sig[:m] * g
    L = int(.7 * SR); tt = np.arange(L) / SR
    noise = rng.normal(0, 1, L); env = np.sin(np.pi * np.clip(tt / .7, 0, 1)) ** 2 * np.exp(-tt * 1.5); sw = np.zeros(L)
    for k in range(8):
        lo = 600 * 2 ** (k * .45); sos = butter(2, [lo, lo * 1.6], 'band', fs=SR, output='sos')
        sw += sosfilt(sos, noise) * np.exp(-((tt - .07 * k - .1) / .09) ** 2)
    metal = sum(np.sin(2 * np.pi * f * tt + p) * np.exp(-tt * dmp) for f, p, dmp in ((1870, 0, 6), (2630, 1, 7), (3410, 2, 8), (4980, .5, 10)))
    sig = sw / np.abs(sw).max() * env + .25 * metal * np.clip(tt / .05, 0, 1) * np.exp(-tt * 3)
    add(sig / np.abs(sig).max(), .02, .32)
    L = int(.3 * SR); t6 = np.arange(L) / SR
    thud = (np.sin(2 * np.pi * 70 * t6) + .25 * rng.normal(0, 1, L) * np.exp(-t6 * 50)) * np.exp(-t6 * 13)
    add(thud, LAND, .3); add(thud, WT('p2c', 2), .28); add(thud, WT('kr', 0), .26)   # hat lands, gavel
    wf.write(f'{D}/sfx.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
    t = np.arange(n) / SR; pad = np.zeros(n)
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7), (164.8, 207.7, 246.9)]
    for ci, ch in enumerate(chords * 4):
        a0 = ci * 2.6; env = np.clip((t - a0) / 1.2, 0, 1) * np.clip((a0 + 3.6 - t) / 1.2, 0, 1)
        for f in ch: pad += env * (np.sin(2 * np.pi * f * t) * .5 + .25 * np.sin(2 * np.pi * f * 2 * t + 1)) * .08
    pad += .03 * np.sin(2 * np.pi * 55 * t) * (.6 + .4 * np.sin(t * .8))
    pad *= np.clip(t / 1.0, 0, 1) * np.clip((TOTAL - t) / 1.5, 0, 1)
    wf.write(f'{D}/pad.wav', SR, (np.clip(pad / np.abs(pad).max() * .8, -1, 1) * 32767).astype(np.int16))

def render(path):
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', VO, '-i', f'{D}/sfx.wav', '-i', f'{D}/pad.wav', '-filter_complex',
                          f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad=whole_dur={TOTAL}[v];[2:a]aformat=channel_layouts=stereo,aresample=44100[s];[3:a]aformat=channel_layouts=stereo,aresample=44100,volume=0.18[m];[v][s][m]amix=inputs=3:normalize=0:duration=first[a]',
                          '-map', '0:v', '-map', '[a]', '-t', str(TOTAL), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', path)

if __name__ == '__main__':
    if sys.argv[1] == 'test':
        ims = [frame(float(x)).convert('RGB').resize((270, 480)) for x in sys.argv[2:]]
        sh = Image.new('RGB', (270 * len(ims), 480))
        for k, im in enumerate(ims): sh.paste(im, (270 * k, 0))
        sh.save(f'{D}/test.jpg'); sys.exit()
    render(sys.argv[1])
