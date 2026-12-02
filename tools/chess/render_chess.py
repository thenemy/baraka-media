"""Nasiya yoki kredit — light warm style, voice only. usage: render_ac.py out.mp4 | render_ac.py test t1 t2 ..."""
import math, re, subprocess, sys, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, '/home/claude/demo')
import uzlat
from render import F, tw
V = sys.argv.pop(1)
D = '/home/claude/chess'; VO = f'{D}/vo_t.wav'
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
PH_A = [("Ikki kun.", 'h0', 0.0, 0.61), ("Ikkita g'alaba.", 'g2', 1.18, 1.89), ("Sindarov 400_000|to'rtyuzming dollar yutib oldi!", 's400', 2.13, 4.42), ("Beshinchi partiya.", 'p5', 4.88, 5.84), ("Kompyuter durang deb ko'rsatgan edi.", 'komp', 6.37, 8.11), ("Lekin jahon chempioni ferzlarni almashtirdi,", 'lek', 8.47, 11.28), ("va xato qildi.", 'xat', 11.50, 12.36), ("Oltinchi partiya.", 'p6', 12.76, 13.72), ("13-yurish.|o'nuchinchiyurish", 'y13', 13.87, 14.99), ("Sindarov ruxini qurbon qiladi.", 'rux', 15.17, 17.00), ("25-yurishda|yigirmabeshinchiyurishda Gukesh taslim bo'ldi.", 'y25', 17.37, 19.96), ("Hisob: 4:2!|to'rtikki", 'his', 20.34, 22.02), ("Birida — raqibning xatosi.", 'bir', 22.33, 24.08), ("Ikkinchisida — aniq hisob.", 'ikk', 24.44, 26.00), ("Hisobni bilgan yutadi.", 'hbu', 26.34, 27.65), ("Ikki oyda buxgalteriya va 1C|birC ni o'rganing,", 'kur', 27.91, 30.57), ("birinchi ishga tayyor bo'lasiz.", 'tay', 30.70, 32.33), ("Kommentga «HISOB» deb yozing,", 'kom', 32.62, 34.20), ("bepul darsni yuboraman.", 'bep', 34.43, 35.61), ("Sindarovga muxlislik qilayotgan do'stingizga yuboring.", 'yub', 35.87, 38.53)]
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

SCR = {k: Image.open(f'/home/claude/ios/{k}.png').convert('RGBA') for k in ('s1', 's2', 's3', 's4', 's5')}
PS = .48; PW, PH_ = int(1080 * PS), int(2340 * PS)
_mask = Image.new('L', (PW, PH_), 0); ImageDraw.Draw(_mask).rounded_rectangle([0, 0, PW - 1, PH_ - 1], 56, fill=255)
SCRS = {}
for k, im in SCR.items():
    s = im.resize((PW, PH_), Image.LANCZOS); s.putalpha(_mask); SCRS[k] = s
def phone(cv, cx, cy, scr_a, scr_b=None, k=0.0, s=1.0, rot=0.0, tap=None, tapq=0.0, shake=0.0):
    if s <= .02: return
    B = 22; C = Image.new('RGBA', (PW + 2 * B + 40, PH_ + 2 * B + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [26, 30, PW + 2 * B + 26, PH_ + 2 * B + 30], 80, (0, 0, 0, 70))
    rr(d, [12, 12, PW + 2 * B + 12, PH_ + 2 * B + 12], 78, (24, 24, 28))
    inner = Image.new('RGBA', (PW, PH_), (0, 0, 0, 0))
    if scr_b is None or k <= 0: inner.alpha_composite(SCRS[scr_a])
    else:
        e = ease(k); off = int(PW * e)
        a = SCRS[scr_a].copy(); b = SCRS[scr_b]
        inner.alpha_composite(a, (-off, 0)) if off < PW else None
        inner.alpha_composite(b, (PW - off, 0)) if PW - off < PW else None
        inner.putalpha(_mask)
    C.alpha_composite(inner, (12 + B, 12 + B))
    d.rounded_rectangle([12 + B + PW / 2 - 80, 12 + B + 18, 12 + B + PW / 2 + 80, 12 + B + 56], 19, fill=(10, 10, 12))
    if tap and tapq > 0:
        tx, ty = 12 + B + tap[0] * PS, 12 + B + tap[1] * PS; r = 30 + 40 * tapq
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(120, 120, 130, int(150 * (1 - tapq))))
        d.ellipse([tx - 26, ty - 26, tx + 26, ty + 26], fill=(80, 80, 90, int(170 * (1 - tapq * .7))))
    if shake: cx += 14 * math.sin(t_glob[0] * 60) * shake; rot += 2.5 * math.sin(t_glob[0] * 47) * shake
    paste_c(cv, C, cx, cy, s, rot)
t_glob = [0.0]
def warn(cv, cx, cy, s):
    if s <= .02: return
    C = Image.new('RGBA', (300, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.polygon([(150, 10), (290, 255), (10, 255)], fill=RED); d.polygon([(150, 50), (255, 235), (45, 235)], fill=(255, 214, 80))
    rr(d, [138, 100, 162, 185], 10, INK); d.ellipse([136, 198, 164, 226], fill=INK)
    paste_c(cv, C, cx, cy, s)
def news_bar(cv, t, a):
    if a <= 0: return
    d = ImageDraw.Draw(cv)
    rr(d, [0, 1690, W, 1790], 0, (180, 20, 24, int(255 * a)))
    rr(d, [0, 1690, 260, 1790], 0, (255, 255, 255, int(255 * a)))
    d.text((130, 1740), 'DIQQAT', font=F(48, 700), fill=(180, 20, 24, int(255 * a)), anchor='mm')
    msg = "  iPhone egalari uchun ogohlantirish  •  iOS'ni yangilang  •  eskirgan iOS — xavf  •"
    fw = tw(msg, F(44, 700)); x = 260 - (t * 220) % fw
    while x < W:
        d.text((x, 1740), msg, font=F(44, 700), fill=(255, 255, 255, int(255 * a)), anchor='lm'); x += fw
    rr(d, [0, 1690, 260, 1790], 0, (255, 255, 255, int(255 * a)))
    d.text((130, 1740), 'DIQQAT', font=F(48, 700), fill=(180, 20, 24, int(255 * a)), anchor='mm')
def quote(cv, cx, cy, s):
    if s <= .02: return
    w, h = 900, 430; C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [16, 20, w + 16, h + 20], 30, (0, 0, 0, 60)); rr(d, [6, 6, w + 6, h + 6], 30, PAPER)
    d.text((50, 90), '“', font=F(150, 700), fill=RED, anchor='lm')
    for i, l in enumerate(["iOS biroz eskirgan boʻlsa ham —", "barcha maʼlumotlaringiz", "xavf ostida."]):
        d.text((60, 160 + i * 66), l, font=F(52, 700), fill=INK, anchor='lm')
    d.text((60, 375), 'Pavel Durov, X · 27.11.2026', font=F(38, 600), fill=GREY, anchor='lm')
    paste_c(cv, C, cx, cy, s, -1.5)


import glob as _glob
FA = sorted(_glob.glob('/home/claude/stock/fA/*.jpg')); FB = sorted(_glob.glob('/home/claude/stock/fB/*.jpg'))
def footage(cv, t, frames, t0):
    i = min(len(frames) - 1, max(0, int((t - t0) * 30)))
    im = Image.open(frames[i]).convert('RGBA'); cv.alpha_composite(im, (0, 150))
    d = ImageDraw.Draw(cv); f = NF(28, 'Black'); txt = 'KADRLAR: BARAKA EDU'
    rr(d, [48, 172, 48 + tw(txt, f) + 36, 216], 0, (0, 0, 0, 170)); d.text((66, 194), txt, font=f, fill=NWHITE, anchor='lm')
SCENES = [(0.0, 'main')]
def scene_at(t):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t); t0 = SCENES[i][0]
    t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL
    return i, SCENES[i][1], t0, t1
LAND = .3
TAPS = {'s1': (540, 1080), 's2': (540, 480), 's3': (540, 1045)}
def world(t):
    t_glob[0] = t
    i, name, t0, t1 = scene_at(t)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if name != 'cta': news_bar(cv, t, 1.0 if t < T('tw') else 0)
    if name == 'hook':
        bignum(cv, 540, 300, "iPhone? iOS'ni yangilang!", .78 * (1 + .05 * math.exp(-5 * t) * math.sin(14 * t)), col=RED, fg=PAPER, size=84)
        phone(cv, 540, 900, 's1', s=.62, rot=-6, shake=1 if t < T('d2') else .3)
        warn(cv, 760, 640, backOut(seg(t, .05, .35)) * (1 + .08 * math.sin(t * 9)))
        if t > T('d2') - .1: quote(cv, 540, 1150, backOut(seg(t, T('d2') - .1, T('d2') + .3)))
        if t > T('d3') - .1: chip(cv, 540, 1400, 'faqat saytni ochish — yetarli', backOut(seg(t, T('d3') - .1, T('d3') + .25)), col=INK, fg=(255, 214, 80), size=52)
    elif name == 'steps':
        # timeline: d5 s1 tap, d6 slide to s2? -> tap Asosiy at d6, slide s2, tap at d7, slide s3, tap button at d8
        seq = [('s1', T('d5')), ('s2', T('d6') + .35), ('s3', T('d7', True) - .1), ('s4', T('tay') - .05)]
        cur = 's1'; nxt = None; k = 0
        for j in range(len(seq) - 1):
            if t >= seq[j + 1][1]: cur = seq[j + 1][0]
        for j in range(len(seq) - 1):
            st = seq[j + 1][1]
            if st <= t < st + .35: cur, nxt, k = seq[j][0], seq[j + 1][0], (t - st) / .35
        tap = None; tq = 0
        for scr, ta in (('s1', T('d6') - .05), ('s2', T('d7') + .3), ('s3', WT('d8', 3))):
            if ta <= t < ta + .4 and cur == scr and nxt is None: tap = TAPS[scr]; tq = (t - ta) / .4
        sc = .78; phone(cv, 540, 860, cur, nxt, k, s=sc * lerp(.85, 1, backOut(seg(t, t0, t0 + .35))), tap=tap, tapq=tq)
        lab = None
        for key, txt in (('d4', 'Hozir tekshiring'), ('d5', '1. Sozlamalar'), ('d6', '2. Asosiy'), ('d7', '3. Yangilanish'), ('d8', "4. Yangilash"), ('tay', 'Tayyor')):
            if t >= T(key) - .1: lab = (key, txt)
        if lab: chip(cv, 540, 210, lab[1], backOut(seg(t, T(lab[0]) - .1, T(lab[0]) + .2)), col=GREEN if lab[0] == 'tay' else INK, fg=GOLD if lab[0] == 'tay' else PAPER, size=60)
        d.text((540, 1440), 'Rus tilida: Настройки → Основные → Обновление ПО', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 32), fill=GREY, anchor='mm')
        if t > T('xav') - .1: check_badge(cv, 800, 470, seg(t, T('xav'), T('xav') + .35), 70)
    elif name == 'twist':
        q = seg(t, WT('tw', 3) - .1, WT('tw', 3) + .3)
        phone(cv, 540, 860, 's4', 's5', q, s=.78)
        if t < WT('tw', 3): chip(cv, 540, 210, 'Va endi...', backOut(seg(t, t0, t0 + .25)), col=INK, fg=PAPER, size=60)
        else: chip(cv, 540, 210, 'Bepul dars ochiq', backOut(seg(t, WT('tw', 3), WT('tw', 3) + .25)), col=GREEN, fg=GOLD, size=60)
    elif name == 'cta':
        phone(cv, 540, 660, 's5', s=.55, rot=-4)
        bignum(cv, 540, 1180, 'Izohga: DARS', backOut(seg(t, WT('kom', 1) - .1, WT('kom', 1) + .25)) * .85, col=GREEN, fg=GOLD, size=96)
        if t > T('yub') - .1: chip(cv, 540, 1340, "Hali yangilamagan do'stingizga", backOut(seg(t, T('yub') - .1, T('yub') + .3)), col=PAPER, fg=GREEN, size=50)
        if t > T('yub', True) - .2: chip(cv, 540, 210, 'Kelajagingiz barakasi', backOut(seg(t, T('yub', True) - .2, T('yub', True) + .2)), col=GREEN, fg=GOLD, size=56)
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

# --- NEWS STYLE OVERRIDES (appended) ---
from PIL import ImageFont as _IF
IP = '/usr/share/fonts/opentype/inter/'
def NF(s, w='Bold'):
    return _IF.truetype(IP + ('Inter-' if w in ('Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold', 'Black') else 'InterDisplay-') + w + '.otf', s)
NAVY = (10, 22, 48); NRED = (200, 16, 30); NWHITE = (245, 247, 250); NBLUE = (24, 64, 140)
_bg = np.zeros((H, W, 3))
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - 700) / H) ** 2)
for c, (a, b) in enumerate(zip((22, 48, 96), (4, 8, 22))): _bg[..., c] = a * (1 - r * 1.4) + b * (r * 1.4)
_bg = np.clip(_bg, 0, 255).astype(np.uint8)
NBG = Image.fromarray(_bg).convert('RGBA')
_dots = Image.new('RGBA', (W, H), (0, 0, 0, 0)); _dd = ImageDraw.Draw(_dots)
rnd2 = random.Random(3)
for gy in range(160, 1140, 26):
    for gx in range(0, W, 26):
        v = math.sin(gx / 140 + gy / 90) + math.cos(gx / 70 - gy / 160)
        if v > .6: _dd.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=(90, 140, 220, 60))
NBG.alpha_composite(_dots)
def background(t):
    cv = NBG.copy(); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k in range(3):
        x = ((t * 160 + k * 520) % (W + 900)) - 450
        d.polygon([(x, 0), (x + 120, 0), (x - 500, H), (x - 620, H)], fill=(120, 170, 255, 14))
    cv.alpha_composite(L); return cv
def news_chrome(cv, t, tag, head, tagcol=NRED):
    d = ImageDraw.Draw(cv)
    # bug
    rr(d, [48, 60, 108, 120], 8, NRED); d.text((78, 90), 'B', font=NF(44, 'Black'), fill=NWHITE, anchor='mm')
    d.text((124, 90), 'BARAKA', font=NF(40, 'Black'), fill=NWHITE, anchor='lm'); d.text((124 + tw('BARAKA', NF(40, 'Black')) + 10, 90), 'NEWS', font=NF(40, 'Medium'), fill=(170, 190, 220), anchor='lm')
    on = (t * 1.2) % 1 < .6
    rr(d, [W - 330, 66, W - 190, 114], 8, NRED); d.text((W - 260, 90), 'JONLI', font=NF(30, 'Black'), fill=NWHITE, anchor='mm')
    if on: d.ellipse([W - 322, 82, W - 306, 98], fill=NWHITE)
    d.text((W - 60, 90), '18:00', font=NF(38, 'Bold'), fill=NWHITE, anchor='rm')
    # lower third
    if tag:
        tf = NF(36, 'Black'); w1 = tw(tag, tf) + 60
        rr(d, [48, 1262, 48 + w1, 1318], 0, tagcol); d.text((78, 1290), tag, font=tf, fill=NWHITE, anchor='lm')
    if head:
        hf = NF(54, 'ExtraBold'); lines = [head] if tw(head, hf) < 930 else None
        if lines is None:
            words = head.split(); lines = ['']
            for w_ in words:
                if tw((lines[-1] + ' ' + w_).strip(), hf) > 930: lines.append(w_)
                else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        hh = 82 * len(lines) + 20
        rr(d, [48, 1318, W - 48, 1318 + hh], 0, NWHITE)
        for i, l in enumerate(lines): d.text((80, 1318 + 51 + i * 82), l, font=hf, fill=NAVY, anchor='lm')
    # ticker
    rr(d, [0, 1560, W, 1626], 0, (6, 12, 28)); rr(d, [0, 1560, 190, 1626], 0, NBLUE)
    d.text((95, 1593), 'XABARLAR', font=NF(28, 'Black'), fill=NWHITE, anchor='mm')
    msg = "   Jahon chempionati, Jeneva   •   Sindarov 4 : 2 Gukesh   •   har bir gʻalaba — 200 000 $ (FIDE)   •"
    tf2 = NF(34, 'SemiBold'); fw = tw(msg, tf2); x = 190 - (t * 200) % fw
    while x < W:
        d.text((x, 1593), msg, font=tf2, fill=NWHITE, anchor='lm'); x += fw
    rr(d, [0, 1560, 190, 1626], 0, NBLUE); d.text((95, 1593), 'XABARLAR', font=NF(28, 'Black'), fill=NWHITE, anchor='mm')
def _clean(s): return ' '.join(w.split('|')[0].replace('_', ' ') for w in s.split())
def captions(cv, t):
    cur = None
    for i, (txt, key, a, b) in enumerate(PH):
        if TIMES[i][0] - .05 <= t < TIMES[i][1] + .25: cur = _clean(txt)
    if not cur: return
    d = ImageDraw.Draw(cv); f = NF(44, 'SemiBold')
    words = cur.split(); lines = ['']
    for w_ in words:
        if tw((lines[-1] + ' ' + w_).strip(), f) > 900: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    y0 = 1200 - 58 * (len(lines) - 1)
    for i, l in enumerate(lines):
        ww = tw(l, f); y = y0 + i * 58
        rr(d, [(W - ww) / 2 - 16, y - 30, (W + ww) / 2 + 16, y + 28], 4, (0, 0, 0, 170))
        d.text((W / 2, y), l, font=f, fill=NWHITE, anchor='mm')
def big_head(cv, t, lines, s, col=NRED):
    if s <= .02: return
    d = ImageDraw.Draw(cv); f = NF(96, 'Black')
    for i, l in enumerate(lines):
        y = 300 + i * 120; ww = tw(l, f); xo = (1 - eoc(seg(s, i * .15, .7 + i * .15))) * -W
        rr(d, [60 + xo, y - 62, 60 + ww + 50 + xo, y + 58], 0, col if i == 0 else NWHITE)
        d.text((85 + xo, y), l, font=f, fill=NWHITE if i == 0 else NAVY, anchor='lm')
def nquote(cv, s):
    if s <= .02: return
    d = ImageDraw.Draw(cv); x0 = 60 - (1 - eoc(s)) * 300; a = int(255 * clamp(s * 2))
    rr(d, [x0, 560, x0 + 960, 1040], 0, (255, 255, 255, int(.10 * a)))
    rr(d, [x0, 560, x0 + 12, 1040], 0, NRED + (a,))
    d.text((x0 + 50, 620), 'PAVEL DUROV', font=NF(40, 'Black'), fill=(255, 120, 130, a), anchor='lm')
    d.text((x0 + 50, 668), 'Telegram asoschisi · X, 27.11.2026', font=NF(30, 'Medium'), fill=(170, 190, 220, a), anchor='lm')
    for i, l in enumerate(["«iOS biroz eskirgan boʻlsa", "ham — barcha", "maʼlumotlaringiz xavf ostida»"]):
        d.text((x0 + 50, 770 + i * 78), l, font=NF(60, 'Bold'), fill=(245, 247, 250, a), anchor='lm')
import glob as _g
FR = {k: sorted(_g.glob(f'/home/claude/chess/fr_{k}/*.jpg')) for k in ('h0','s400','p5','komp','lek','p6','y13','rux','y25','his','bir','ikk','hbu','kur')}
FR['les'] = sorted(_g.glob('/home/claude/chess/fr_les/*.jpg'))
ORDER = [('h0','h0'),('s400','s400'),('p5','p5'),('komp','komp'),('lek','lek'),('p6','p6'),('y13','y13'),('rux','rux'),('y25','y25'),('his','his'),('bir','bir'),('ikk','ikk'),('hbu','hbu'),('kur','les')]
CHESS = {'h0','s400','p5','komp','lek','p6','y13','rux','y25','his','bir','ikk','hbu'}
def seg_now(t):
    cur = ORDER[0]; st = 0.0
    for key, fr in ORDER:
        s = 0.0 if key == 'h0' else T(key) - .12
        if t >= s: cur, st = (key, fr), s
    return cur, st
HEADS = [('h0', 'Jahon chempionati', 'Sindarov 2 kunda 400 000 $ yutdi'), ('p5', '5-partiya', 'Gukesh 31-yurishda xato qildi'), ('p6', '6-partiya', 'Sindarov ruxini qurbon qildi'), ('his', 'Hisob', 'Sindarov 4 : 2 Gukesh'), ('bir', 'Xulosa', 'Hisobni bilgan yutadi'), ('kur', 'Baraka EDU', '2 oyda buxgalteriya va 1C'), ('kom', 'Baraka EDU', 'Izohga yozing: HISOB')]
SCENES = [(0.0, 'main')]
LAND = .25
def world(t):
    t_glob[0] = t
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    (key, fr), st = seg_now(t)
    frames = FR[fr]; i = min(len(frames) - 1, max(0, int((t - st) * 30)))
    cv.alpha_composite(Image.open(frames[i]).convert('RGBA'), (0, 150))
    if key in CHESS:
        f = NF(26, 'Black'); txt = 'Video: FIDE'
        rr(d, [W - 48 - tw(txt, f) - 30, 172, W - 48, 212], 0, (0, 0, 0, 170)); d.text((W - 63, 192), txt, font=f, fill=NWHITE, anchor='rm')
    if t < T('s400', True):
        big_head(cv, t, ['2 KUN', '400 000 $'], 1)
    tag, head = HEADS[0][1], HEADS[0][2]
    for k, tg, hd in HEADS:
        if t >= (0 if k == 'h0' else T(k) - .12): tag, head = tg, hd
    news_chrome(cv, t, tag, head, (20, 110, 60) if tag == 'BARAKA EDU' else NRED)
    return cv
def frame(t):
    cv = background(t); cv.alpha_composite(world(t))
    (key, fr), st = seg_now(t)
    if key != 'h0' and t - st < .1:
        a = int(160 * (1 - (t - st) / .1)); cv.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, a)))
    captions(cv, t)
    return cv

# --- LIGHT MINIMAL STYLE OVERRIDES ---
LBG = (247, 246, 242); LINK = (34, 38, 46); LGREY = (130, 136, 146); LACC = (26, 84, 62); LCARD = (255, 255, 255)
_wmask = Image.new('L', (1000, 905), 0); ImageDraw.Draw(_wmask).rounded_rectangle([0, 0, 999, 904], 36, fill=255)
def background(t):
    return Image.new('RGBA', (W, H), LBG + (255,))
def win_paste(cv, path):
    im = Image.open(path).convert('RGBA').resize((1000, 905), Image.LANCZOS); im.putalpha(_wmask)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([46, 456, 1046, 1361], 36, fill=(0, 0, 0, 28))
    cv.alpha_composite(sh); cv.alpha_composite(im, (40, 445))
def news_chrome(cv, t, tag, head, tagcol=None):
    d = ImageDraw.Draw(cv)
    d.text((60, 220), 'BARAKA', font=NF(34, 'Black'), fill=LINK, anchor='lm')
    d.text((60 + tw('BARAKA', NF(34, 'Black')) + 10, 220), 'NEWS', font=NF(34, 'Medium'), fill=LGREY, anchor='lm')
    if tag: d.text((W - 60, 220), tag.capitalize() if tag.isupper() else tag, font=NF(30, 'SemiBold'), fill=LACC, anchor='rm')
    d.line([(60, 260), (W - 60, 260)], fill=(225, 223, 216), width=2)
    if head:
        hf = NF(60, 'ExtraBold'); words = head.split(); lines = ['']
        for w_ in words:
            if tw((lines[-1] + ' ' + w_).strip(), hf) > 960: lines.append(w_)
            else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        y0 = 350 - 36 * (len(lines) - 1)
        for i, l in enumerate(lines): d.text((60, y0 + i * 72), l, font=hf, fill=LINK, anchor='lm')
def captions(cv, t):
    cur = None
    for i, (txt, key, a, b) in enumerate(PH):
        if TIMES[i][0] - .05 <= t < TIMES[i][1] + .25: cur = _clean(txt)
    if not cur: return
    d = ImageDraw.Draw(cv); f = NF(48, 'SemiBold'); words = cur.split(); lines = ['']
    for w_ in words:
        if tw((lines[-1] + ' ' + w_).strip(), f) > 920: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    for i, l in enumerate(lines): d.text((W / 2, 1440 + i * 62), l, font=f, fill=LINK, anchor='mm')
def world(t):
    t_glob[0] = t
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    (key, fr), st = seg_now(t)
    frames = FR[fr]; i = min(len(frames) - 1, max(0, int((t - st) * 30)))
    win_paste(cv, frames[i])
    if key in CHESS:
        f = NF(24, 'SemiBold'); txt = 'Video: FIDE'; ww = tw(txt, f)
        rr(d, [1040 - ww - 40, 1325, 1020, 1349], 12, (255, 255, 255, 200)); d.text((1020 - 20, 1337), txt, font=f, fill=LINK, anchor='rm')
    tag, head = HEADS[0][1], HEADS[0][2]
    for k, tg, hd in HEADS:
        if t >= (0 if k == 'h0' else T(k) - .12): tag, head = tg, hd
    if t < T('s400', True):
        head = None; d.text((60, 350), '2 kun —', font=NF(84, 'ExtraBold'), fill=LINK, anchor='lm')
        d.text((60 + tw('2 kun — ', NF(84, 'ExtraBold')), 350), '400 000 $', font=NF(84, 'ExtraBold'), fill=LACC, anchor='lm')
    news_chrome(cv, t, tag, head)
    return cv
def frame(t):
    cv = background(t); cv.alpha_composite(world(t)); captions(cv, t); return cv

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
    add(thud, LAND, .3); add(thud, T('his'), .25)   # hat lands, gavel
    wf.write(f'{D}/sfx.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
    t = np.arange(n) / SR; pad = np.zeros(n)
    _, jg = wf.read(f'{D}/calm.wav'); jg = jg.astype(float) / 32768
    if jg.ndim > 1: jg = jg.mean(1)
    jg = jg / np.abs(jg).max(); m = min(len(jg), n)
    tl = np.arange(m) / SR
    pad[:m] += jg[:m] * .14 * np.clip(tl / .3, 0, 1) * np.clip((TOTAL - tl) / 1.2, 0, 1)
    pad = pad / max(1e-6, np.abs(pad).max()) * .8 if np.abs(pad).max() > .8 else pad
    wf.write(f'{D}/pad.wav', SR, (np.clip(pad, -1, 1) * 32767).astype(np.int16))

def render(path):
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', VO, '-i', f'{D}/sfx.wav', '-i', f'{D}/pad.wav', '-filter_complex',
                          f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad=whole_dur={TOTAL}[v];[2:a]aformat=channel_layouts=stereo,aresample=44100[s];[3:a]aformat=channel_layouts=stereo,aresample=44100,volume=1.0[m];[v][s][m]amix=inputs=3:normalize=0:duration=first[a]',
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
