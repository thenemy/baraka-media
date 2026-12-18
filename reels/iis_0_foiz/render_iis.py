"""IIS — 0% soliq. Light warm style, Donik voice only.
usage (cwd /home/claude/demo): python3 /home/claude/iis/render_iis.py out.mp4 | ... test t1 t2 ..."""
import math, subprocess, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/demo'); sys.path.insert(0, '/home/claude/fx')
import uzlat  # noqa
from render import F, tw
from chart_grow import chart_grow
from baraka_fx import price_tag

D = '/home/claude/iis'; VO = f'{D}/vo.mp3'
W, H, FPS = 1080, 1920, 30
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eoc(x): x = clamp(x); return 1 - (1 - x) ** 3
def backOut(x, s=1.9): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
BG_TOP, BG_BOT = (251, 246, 236), (243, 228, 208)
INK = (32, 38, 46); GREEN = (26, 84, 62); GREEN2 = (52, 168, 98); GOLD = (232, 182, 60); RED = (214, 52, 44)
PAPER = (255, 252, 244); GREY = (120, 124, 130); LINE = (232, 222, 204)

# ---------------- words ----------------
RAW = [w for w in json.load(open(f'{D}/words.json')) if not w['text'].startswith('[')]
WORDS = []
for w in RAW:
    if w['text'] in ('—', '-') and WORDS:
        s, a, b = WORDS[-1]; WORDS[-1] = (s + ' —', a, max(b, w['end'])); continue
    WORDS.append((w['text'], w['start'], w['end']))
VO_END = WORDS[-1][2]; TOTAL = round(VO_END + 1.4, 2)
def wt(word, after=0.0):
    for s, a, b in WORDS:
        if a >= after - 1e-6 and s.strip('.,:—! ').lower().startswith(word.lower()): return a
    raise KeyError(word)

# ---------------- helpers ----------------
def rr(d, box, r, fill, outline=None, w=0):
    x0, y0, x1, y1 = box
    if x1 - x0 < 1 or y1 - y0 < 1: return
    d.rounded_rectangle(box, max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2)), fill=fill, outline=outline, width=w)
def paste_c(cv, im, cx, cy, sc=1.0, rot=0.0, alpha=1.0):
    if sc <= 0.01 or alpha <= 0.01: return
    m = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC) if abs(sc - 1) > 1e-3 else im
    if rot: m = m.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: m = m.copy(); m.putalpha(m.getchannel('A').point(lambda v: int(v * alpha)))
    cv.alpha_composite(m, (int(cx - m.width / 2), int(cy - m.height / 2)))
def text_im(text, size, wg=700, col=INK, pad=10):
    f = F(size, wg); b = f.getbbox(text)
    L = Image.new('RGBA', (b[2] - b[0] + pad * 2, b[3] - b[1] + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((pad - b[0], pad - b[1]), text, font=f, fill=col); return L
def fit(text, maxw, size, wg=700):
    while size > 20 and tw(text, F(size, wg)) > maxw: size -= 2
    return size
def soft_shadow(cv, box, r=36, a=55, blur=26, off=18):
    x0, y0, x1, y1 = [int(v) for v in box]; p = blur * 2
    s = Image.new('RGBA', (x1 - x0 + 2 * p, y1 - y0 + 2 * p), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((p, p, p + x1 - x0, p + y1 - y0), r, fill=(90, 60, 30, a))
    cv.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)), (x0 - p, y0 - p + off))
def card(cv, box, a=1.0, fill=(255, 255, 255), border=None, bw=6, r=40):
    if a <= 0: return
    soft_shadow(cv, box, r, int(55 * a)); d = ImageDraw.Draw(cv)
    rr(d, box, r, fill + (int(255 * a),), outline=(border + (int(255 * a),)) if border else None, w=bw if border else 0)
def toggle(d, x, y, q, w=150, h=88):
    col = tuple(int(c0 + (c1 - c0) * q) for c0, c1 in zip((222, 222, 224), (52, 199, 89)))
    rr(d, (x, y, x + w, y + h), h / 2, col); kx = x + 7 + (w - h) * q
    d.ellipse((kx, y + 7, kx + h - 14, y + h - 7), fill=(255, 255, 255), outline=(205, 205, 205), width=2)
def stamp(cv, cx, cy, text, q, rot=-8, size=96, col=RED):
    if q <= 0: return
    s = lerp(1.9, 1, eoc(q)); a = clamp(q * 2.5)
    f = F(size, 700); w = tw(text, f) + 80; h = size + 60
    C = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [10, 10, w + 10, h + 10], 18, None, outline=col + (240,), w=10)
    d.text((w / 2 + 10, h / 2 + 10), text, font=f, fill=col + (240,), anchor='mm')
    paste_c(cv, C, cx, cy, s, rot, alpha=a)
def num(v): return f"{int(v):,}".replace(',', ' ')

# ---------------- background ----------------
_g = np.linspace(0, 1, H)[:, None, None]
BG = Image.fromarray((np.array(BG_TOP) * (1 - _g) + np.array(BG_BOT) * _g).repeat(W, 1).astype(np.uint8)).convert('RGBA')
rnd = np.random.default_rng(3)
BLOBS = []
for _ in range(6):
    x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(140, 300)
    c = [(255, 214, 170), (214, 232, 210), (250, 205, 185)][int(rnd.integers(3))]
    L = Image.new('RGBA', (int(r * 4), int(r * 4)), (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse([r, r, r * 3, r * 3], fill=c + (70,))
    BLOBS.append((x, y, r, L.filter(ImageFilter.GaussianBlur(r * .4))))
def background(t):
    cv = BG.copy()
    for x, y, r, L in BLOBS:
        cv.alpha_composite(L, (int(x + 40 * math.sin(t * .3 + y) - r * 2), int(y + 30 * math.cos(t * .25 + x) - r * 2)))
    return cv

# ---------------- stock video ----------------
import cv2
ST = '/mnt/user-data/uploads/stock/'; OS = '/mnt/user-data/uploads/Our stock/'
TEST = len(sys.argv) > 1 and sys.argv[1] == 'test'
class Src:
    """кадры клипа, обрезанного под 9:16; читает ffmpeg-пайпом последовательно (рендер) или по одному кадру (test)"""
    def __init__(self, path, ss, w, h, fx=.5, fy=.5, rate=1.0, post=''):
        self.path, self.ss, self.w, self.h, self.rate = path, ss, w, h, rate
        self.vf = f'scale=w={w}:h={h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})*{fx}:(ih-{h})*{fy}' + post
        self.p = None; self.i = -1; self.last = None; self.still = path.endswith('.jpg')
    def _one(self, lt):
        r = subprocess.run(['ffmpeg', '-v', 'error'] + ([] if self.still else ['-ss', str(self.ss + lt * self.rate)]) + ['-i', self.path, '-frames:v', '1', '-vf', self.vf,
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        return np.frombuffer(r, np.uint8)[:self.w * self.h * 3].reshape(self.h, self.w, 3)
    def at(self, lt):
        if self.still:
            if self.last is None: self.last = self._one(0)
            return self.last
        if TEST: return self._one(lt)
        k = int(lt * FPS)
        if self.p is None:
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.ss), '-i', self.path, '-vf',
                                       f'setpts=PTS/{self.rate},fps={FPS},{self.vf}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        n = self.w * self.h * 3
        while self.i < k:
            b = self.p.stdout.read(n)
            if len(b) < n: break
            self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3); self.i += 1
        return self.last
def wtt(*a):
    return wt(*a)
# sharp = полный кадр стока; back = размытый сток под графикой
CUTS = [  # (t0, t1, Src, подпись-пилюля)
    (0.0, wt('olinmasligi') - .05, Src(ST + 'counting money .mp4', 8.0, W, H), 'Oylikdan 12% soliq'),
    (wt('Bu') - .05, wt('Buning') - .05, Src(OS + 'scrolling in constitution.mp4', 1.0, W, H, .5, .3, post=',gblur=sigma=30,colorchannelmixer=rr=.75:gg=.75:bb=.75:ra=0,lutrgb=r=val+60:g=val+55:b=val+45'), None),
    (wt('Imtiyoz') - .05, wt('faqat') - .05, Src(ST + 'accountant computer screen.mp4', 12.0, W, H, .55, .5), 'Butun oylikka emas'),
    (wt('Oyiga', 21) - .1, wt('yiliga', 22) - .05, Src(ST + 'business growth chart statistics.mp4', 11.0, W, H, .62, .5), 'Oyiga 600 000 tejaysiz'),
    (wt('Birinchi') - .1, wt('oyiga', 26) - .05, Src(ST + '01_karta.mp4', 1.0, W, H, .55, .5), '1-shart'),
    (wt('Ikkinchi') - .1, wt('pul', 33) - .05, Src(ST + 'watch on the wall.jpg', 0, W, H), '2-shart'),
    (wt('Uchinchisi', 38) - .1, wt('bir', 39) - .05, Src(ST + '08_shartnoma.mp4', 2.0, W, H), '3-shart'),
]
BACKS = [  # (t0, t1, Src) — маленький кадр, размывается и тонируется
    (wt('Oylik', 14) - .25, wt('Oyiga', 21) - .1, Src(ST + 'accountant computer screen.mp4', 3.0, 270, 480, .55, .5)),
    (wt('yiliga', 22) - .05, wt('Birinchi') - .1, Src(ST + 'business growth chart statistics.mp4', 13.0, 270, 480, .62, .5)),
    (wt('oyiga', 26) - .05, wt('Va') - .1, Src(ST + 'office work documents.mp4', 2.0, 270, 480, .5, .5, rate=.6)),
    (wt('Va') - .1, wt('Saqlab') - .1, Src(ST + 'business growth chart statistics.mp4', 4.0, 270, 480, .62, .5)),
    (wt('Saqlab') - .1, 99, Src(ST + 'Tashkent city skyline.mp4', 0.0, 270, 480, .5, .5, rate=.5)),
]
def cut_at(t):
    for c in CUTS:
        if c[0] <= t < c[1]: return c
def back_at(t):
    for b in BACKS:
        if b[0] <= t < b[1]: return b
VEIL = np.array(BG_TOP, np.float32)
def backdrop(t):
    b = back_at(t)
    if b is None: return background(t)
    a = b[2].at(t - b[0])
    if a is None: return background(t)
    sm = cv2.GaussianBlur(a, (0, 0), 3)
    big = cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    v = .55 if b[1] < 90 else .42
    out = (big * (1 - v) + VEIL * v).astype(np.uint8)
    return Image.fromarray(out).convert('RGBA')
def pill(cv, text, cy, q, size=70, fg=INK, bg=(255, 252, 244)):
    if q <= 0: return
    L = text_im(text, size, 700, fg, 0); C = Image.new('RGBA', (L.width + 90, L.height + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, (0, 0, C.width, C.height), C.height / 2, bg + (245,)); C.alpha_composite(L, (45, 30))
    soft_shadow(cv, (W / 2 - C.width / 2, cy - C.height / 2, W / 2 + C.width / 2, cy + C.height / 2), int(C.height / 2), int(60 * q))
    paste_c(cv, C, W / 2, cy + 30 * (1 - eoc(q)), backOut(q, 1.4), alpha=clamp(q * 2))
def sharp(t, c):
    t0, t1, src, label = c; lt = t - t0
    a = src.at(lt * (1 if not src.still else 0))
    im = Image.fromarray(a)
    z = 1.0 + .06 * lt / max(.5, t1 - t0) + .08 * (1 - eoc(seg(lt, 0, .25)))
    if abs(z - 1) > 1e-3:
        k = 1 / z; im = im.transform((W, H), Image.AFFINE, (k, 0, W / 2 - k * W / 2, 0, k, H / 2 - k * H / 2), resample=Image.BILINEAR)
    cv = im.convert('RGBA')
    if label:
        big = label.endswith('shart')
        if big:
            circle_num(cv, W / 2, 1330, 130, label[0], GOLD if label[0] == '3' else GREEN, INK if label[0] == '3' else GOLD, backOut(seg(lt, .05, .35)))
        else:
            pill(cv, label, 760, seg(lt, .05, .35))
    if c is CUTS[1]:
        stamp(cv, W / 2, 820, 'QONUNIY', seg(t, wt('Bu'), wt('Bu') + .3))
        pill(cv, 'Soliq kodeksi · 378-modda', 1060, seg(t, wt('qonunda'), wt('qonunda') + .3), size=44)
    return cv

# ---------------- scenes ----------------
T_HOOK, T_3, T_PART, T_CALC, T_YEAR, T_COND, T_INV, T_CTA = 0, wt('Buning'), wt('Imtiyoz'), wt('Oylik', 14), wt('Oyiga', 21), wt('Birinchi'), wt('Va'), wt('Saqlab')
SCENES = [('hook', 0, T_3 - .05), ('three', T_3 - .05, T_PART - .1), ('part', T_PART - .1, T_CALC - .2), ('calc', T_CALC - .2, T_YEAR - .15),
          ('year', T_YEAR - .15, T_COND - .2), ('cond', T_COND - .2, T_INV - .1), ('inv', T_INV - .1, T_CTA - .1), ('cta', T_CTA - .1, TOTAL)]
def scene_at(t):
    for i, (n, a, b) in enumerate(SCENES):
        if a <= t < b: return i, n, a, b
    return len(SCENES) - 1, *SCENES[-1]

def s_hook(cv, t):
    d = ImageDraw.Draw(cv)
    tg = CUTS[0][1]
    q = eoc(seg(t, tg, tg + .3)); paste_c(cv, text_im('Oylikning bir qismiga', 66, 600), W / 2, 470 + 30 * (1 - q), alpha=q)
    t_s, t_0 = tg, wt('olinmasligi') + .1
    k = ease(seg(t, t_0, t_0 + .35))
    a12 = eoc(seg(t, tg, tg + .2))
    im12 = text_im('12%', 300, 700, RED)
    cx12, sc12 = lerp(W / 2, 250, k), lerp(1, .42, k)
    paste_c(cv, im12, cx12, lerp(820, 640, k), backOut(a12) * sc12, alpha=a12)
    sk = eoc(seg(t, t_s, t_s + .3))
    if sk > 0:
        hw = im12.width * sc12 / 2; cy = lerp(820, 640, k)
        d.line([(cx12 - hw, cy + 40 * sc12), (cx12 - hw + 2 * hw * sk, cy + 40 * sc12 - 80 * sc12 * sk)], fill=INK, width=int(22 * sc12) + 4)
    if k > 0:
        q0 = seg(t, t_0 + .1, t_0 + .5)
        paste_c(cv, text_im('0%', 380, 700, GREEN), W / 2 + 60, 900, backOut(q0, 2.2), alpha=clamp(q0 * 3))

def circle_num(cv, cx, cy, r, txt, fill, fg, s=1.0, alpha=1.0):
    if s <= .02: return
    C = Image.new('RGBA', (int(r * 2 + 40), int(r * 2 + 50)), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.ellipse((20, 34, 20 + 2 * r, 34 + 2 * r), fill=(90, 60, 30, 50)); d.ellipse((20, 20, 20 + 2 * r, 20 + 2 * r), fill=fill)
    d.text((20 + r, 20 + r), txt, font=F(int(r * 1.1), 700), fill=fg, anchor='mm')
    paste_c(cv, C, cx, cy, s, alpha=alpha)
def s_three(cv, t):
    q = eoc(seg(t, T_3, T_3 + .4)); paste_c(cv, text_im('3 ta shart', 96, 700, GREEN), W / 2, 560 + 30 * (1 - q), alpha=q)
    tu, tq = wt('uchta'), wt('Uchinchisini')
    for i in range(3):
        s = backOut(seg(t, tu + i * .14, tu + i * .14 + .35))
        cx = W / 2 + (i - 1) * 300
        if i == 2 and t >= tq:
            p = 1 + .06 * math.sin((t - tq) * 9) * math.exp(-(t - tq) * .8)
            circle_num(cv, cx, 880, 120, '?', GOLD, INK, s * p * lerp(1, 1.18, eoc(seg(t, tq, tq + .3))))
        else:
            circle_num(cv, cx, 880, 110, str(i + 1), GREEN, GOLD, s, alpha=lerp(1, .45, seg(t, tq, tq + .3)))
    q = eoc(seg(t, wt('koʻpchilik'), wt('koʻpchilik') + .35))
    paste_c(cv, text_im('koʻpchilik bilmaydi', 54, 600, INK), W / 2, 1130, alpha=q)

def s_part(cv, t):
    d = ImageDraw.Draw(cv)
    a = eoc(seg(t, CUTS[2][1], CUTS[2][1] + .3))
    x0, x1, y0 = 110, 970, 640
    paste_c(cv, text_im('Oylik', 60, 700, INK), W / 2, 540, alpha=a)
    card(cv, (x0, y0, x1, y0 + 200), a, fill=(236, 230, 218), r=44)
    d.text((W / 2, y0 + 100), '12% soliq', font=F(58, 700), fill=GREY + (int(255 * a),), anchor='mm')
    tf = CUTS[2][1] + .25; k = eoc(seg(t, tf, tf + .7))
    if k > 0:
        xm = x0 + (x1 - x0) / 2 * k
        rr(d, (x0, y0, xm, y0 + 200), 44, GREEN)
        if k > .6:
            rr(d, (x0 + (x1 - x0) / 2 - 2, y0, x0 + (x1 - x0) / 2 + 2, y0 + 200), 0, PAPER)
            d.text(((x0 + xm) / 2, y0 + 100), '0%', font=F(96, 700), fill=GOLD, anchor='mm')
            rr(d, (x0 + (x1 - x0) / 2 + 2, y0, x1, y0 + 200), 44, (236, 230, 218))
            rr(d, (x0 + (x1 - x0) / 2 + 2, y0, x0 + (x1 - x0) / 2 + 60, y0 + 200), 0, (236, 230, 218))
            d.text((x0 + (x1 - x0) * .75, y0 + 100), '12%', font=F(80, 700), fill=GREY, anchor='mm')
    ts = wt('shaxsiy'); q = eoc(seg(t, ts, ts + .4))
    if q > 0:
        xa = x0 + (x1 - x0) / 4; ya = y0 + 220
        d.polygon([(xa, ya + 10 * (1 - q)), (xa - 26, ya + 46), (xa + 26, ya + 46)], fill=GREEN + (int(255 * q),))
        L = text_im('Shaxsiy investitsiya', 56, 700, PAPER, 0); L2 = text_im('hisobiga', 56, 700, PAPER, 0)
        bw = max(L.width, L2.width) + 80
        C = Image.new('RGBA', (bw, 200), (0, 0, 0, 0)); cd = ImageDraw.Draw(C); rr(cd, (0, 0, bw, 200), 36, GREEN)
        C.alpha_composite(L, ((bw - L.width) // 2, 36)); C.alpha_composite(L2, ((bw - L2.width) // 2, 112))
        paste_c(cv, C, max(bw / 2 + 60, xa + 120), ya + 160 + 20 * (1 - q), backOut(q, 1.4), alpha=q)
    tb = wt('beriladi'); q = eoc(seg(t, tb, tb + .35))
    paste_c(cv, text_im('butun oylikka emas', 48, 600, RED), W / 2, 1290, alpha=q)

def s_calc(cv, t):
    d = ImageDraw.Draw(cv)
    a = eoc(seg(t, T_CALC - .1, T_CALC + .3))
    box = (90, 420, 990, 1080); card(cv, box, a)
    rows = [('Oylik', '10 000 000', wt('Oylik', 14), INK), ('Hisobga', '5 000 000', wt('besh'), GREEN), ('Soliq', '1 200 000', wt('Soliq', 17), RED)]
    for i, (lab, val, ta, col) in enumerate(rows):
        q = eoc(seg(t, ta, ta + .3)); y = 530 + i * 190
        if q <= 0: continue
        al = int(255 * q); dy = 24 * (1 - q)
        d.text((150, y + dy), lab, font=F(56, 600), fill=GREY + (al,), anchor='lm')
        d.text((930, y + dy), val, font=F(80, 700), fill=col + (al,), anchor='rm')
        if i < 2: d.line((150, y + 95, 930, y + 95), fill=LINE + (al,), width=3)
    te = wt('emas', 19); sk = eoc(seg(t, te, te + .3))
    if sk > 0:
        y = 530 + 2 * 190; x0 = 930 - tw('1 200 000', F(80, 700))
        d.line([(x0 - 10, y + 6), (x0 - 10 + (950 - x0) * sk, y + 6 - 10 * sk)], fill=INK, width=12)
    price_tag(cv, t, wt('olti', 20), 'SOLIQ', '600 000', 'soʻm, oyiga', (W / 2 + 120, 1250), rot=-5)

def s_year(cv, t):
    ty = CUTS[3][1]; a = eoc(seg(t, ty, ty + .3))
    paste_c(cv, text_im("Tejaysiz", 72, 700, GREEN), W / 2, 380, alpha=a)
    months = ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyn', 'Iyl', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek']
    chart_grow(cv, t, ty + .15, wt('ikki', 24) + .1, (90, 620, 990, 1290), [0.6 * (i + 1) for i in range(12)], months,
               fmt=lambda v: f"{v:.1f} mln".replace('.', ','), tag='yiliga 7,2 mln', tag_at=wt('ikki', 24) + .15)

CONDS = [('1', 'Oyiga 27,2 mln gacha', 'yiliga 136 mln soʻmgacha', 'Birinchi', 'soʻmgacha', None, None),
         ('2', 'Pul 12 oy turadi', 'oldin yechsangiz — soliq qaytadi', 'Ikkinchi', 'turadi', 'Oldinroq', RED),
         ('3', 'Qisman yechib boʻlmaydi', 'faqat hisobni yopib, hammasini birdan', 'Uchinchisi', 'boʻlmaydi', 'Pulni', RED)]
def s_cond(cv, t):
    a = eoc(seg(t, CUTS[4][1], CUTS[4][1] + .3))
    paste_c(cv, text_im('3 ta shart', 72, 700, GREEN), W / 2, 350, alpha=a)
    for i, (n, title, sub, w0, w1, w2, scol) in enumerate(CONDS):
        t0 = CUTS[4 + i][1]; q = eoc(seg(t, t0, t0 + .4))
        if q <= 0: continue
        y0 = 450 + i * 310 + 50 * (1 - q); box = (50, y0, 1030, y0 + 270)
        hot = i == 2
        card(cv, box, q, border=GOLD if hot else None)
        d = ImageDraw.Draw(cv); al = int(255 * q)
        d.ellipse((85, y0 + 85, 185, y0 + 185), fill=(GOLD if hot else GREEN) + (al,))
        d.text((135, y0 + 135), n, font=F(60, 700), fill=(INK if hot else GOLD) + (al,), anchor='mm')
        fs = fit(title, 640, 56); d.text((215, y0 + 105), title, font=F(fs, 700), fill=INK + (al,), anchor='lm')
        sq = 1.0 if w2 is None else eoc(seg(t, wt(w2, 25), wt(w2, 25) + .35))
        if sq > 0:
            ss = fit(sub, 640, 40, 600)
            d.text((215, y0 + 180), sub, font=F(ss, 600), fill=(scol or GREY) + (int(al * sq),), anchor='lm')
        toggle(d, 875, y0 + 95, eoc(seg(t, wt(w1, 25), wt(w1, 25) + .25)), 140, 84)

def s_inv(cv, t):
    d = ImageDraw.Draw(cv)
    a = eoc(seg(t, T_INV - .05, T_INV + .3))
    box = (90, 330, 990, 650); card(cv, box, a)
    al = int(255 * a)
    toff = wt('unutmang'); ton = wt('aksiya')
    d.text((150, 410), 'Jamgʻarma', font=F(58, 700), fill=lerp_col(INK, GREY, seg(t, toff, toff + .3)) + (al,), anchor='lm')
    toggle(d, 790, 366, 1 - eoc(seg(t, toff + .1, toff + .35)))
    d.line((150, 490, 930, 490), fill=LINE + (al,), width=3)
    d.text((150, 570), 'Investitsiya', font=F(58, 700), fill=INK + (al,), anchor='lm')
    toggle(d, 790, 526, eoc(seg(t, ton, ton + .25)))
    for j, (lab, w) in enumerate([('aksiya', 'aksiya'), ('obligatsiya', 'obligatsiyalarga')]):
        q = backOut(seg(t, wt(w, 44), wt(w, 44) + .3))
        if q <= 0: continue
        L = text_im(lab, 46, 700, GREEN, 0); C = Image.new('RGBA', (L.width + 70, 90), (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
        rr(cd, (0, 0, C.width, 90), 45, (214, 232, 210)); C.alpha_composite(L, (35, (90 - L.height) // 2))
        paste_c(cv, C, 330 + j * 420, 750, q)
    tb = wt('Bu', 47); k = seg(t, tb + .2, wt('mumkin', 50) + .3)
    if k > 0:
        cb = (90, 860, 990, 1360); card(cv, cb, eoc(seg(t, tb, tb + .3)))
        ys = [0.5, 0.42, 0.55, 0.3, 0.45, 0.2, 0.38, 0.62, 0.48, 0.7, 0.55, 0.35]
        pts = [(150 + 780 * i / (len(ys) - 1), 900 + 420 * y) for i, y in enumerate(ys)]
        n = (len(pts) - 1) * ease(k); m = int(n)
        P = pts[:m + 1] + ([(lerp(pts[m][0], pts[m + 1][0], n - m), lerp(pts[m][1], pts[m + 1][1], n - m))] if m + 1 < len(pts) else [])
        if len(P) > 1: d.line(P, fill=GREEN, width=10, joint='curve')
        hx, hy = P[-1]; d.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), fill=GOLD, outline=(255, 255, 255), width=4)
    for lab, w, col, x, up in [('↑ oshishi mumkin', 'oshishi', GREEN2, 285, True), ('↓ tushishi mumkin', 'tushishi', RED, 795, False)]:
        q = backOut(seg(t, wt(w, 48), wt(w, 48) + .3))
        if q <= 0: continue
        L = text_im(lab, 40, 700, PAPER, 0); C = Image.new('RGBA', (L.width + 60, 86), (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
        rr(cd, (0, 0, C.width, 86), 43, col); C.alpha_composite(L, (30, (86 - L.height) // 2))
        paste_c(cv, C, x, 1440, q)
def lerp_col(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))

def bookmark(cv, cx, cy, s):
    if s <= .02: return
    C = Image.new('RGBA', (260, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.polygon([(40, 20), (220, 20), (220, 300), (130, 220), (40, 300)], fill=GREEN); d.polygon([(40, 20), (220, 20), (220, 60), (40, 60)], fill=GREEN)
    paste_c(cv, C, cx, cy, s)
def plane(cv, cx, cy, s, rot=0):
    if s <= .02: return
    C = Image.new('RGBA', (320, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.polygon([(20, 140), (300, 20), (200, 280), (150, 170)], fill=GOLD); d.polygon([(150, 170), (300, 20), (200, 280)], fill=(206, 152, 40))
    paste_c(cv, C, cx, cy, s, rot)
def s_cta(cv, t):
    te = VO_END - .1; out = ease(seg(t, te, te + .4))
    ts, ty = wt('Saqlab'), wt('yuboring')
    a = 1 - out
    if a > 0:
        l1 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        bookmark(l1, 290, 800, backOut(seg(t, ts, ts + .35)))
        q = seg(t, ty, ty + .6)
        plane(l1, lerp(790, 790 + 260 * eoc(seg(t, ty + .5, te + .4)), 1), lerp(820, 820 - 300 * eoc(seg(t, ty + .5, te + .4)), 1), backOut(q), -10)
        q1 = eoc(seg(t, ts + .1, ts + .4)); paste_c(l1, text_im('Saqlab qoʻying', 54, 700, INK), 290, 1050, alpha=q1)
        q2 = eoc(seg(t, ty, ty + .3)); paste_c(l1, text_im('Yuboring', 54, 700, INK), 790, 1050, alpha=q2)
        if a < 1: l1.putalpha(l1.getchannel('A').point(lambda v: int(v * a)))
        cv.alpha_composite(l1)
    if out > 0:
        paste_c(cv, text_im('Kelajagingiz', 110, 700, GREEN), W / 2, 820, lerp(.9, 1, eoc(out)), alpha=out)
        paste_c(cv, text_im('barakasi', 110, 700, GOLD), W / 2, 960, lerp(.9, 1, eoc(out)), alpha=out)
        L = text_im('BARAKA EDU', 44, 700, GOLD, 0); C = Image.new('RGBA', (L.width + 90, 100), (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
        rr(cd, (0, 0, C.width, 100), 50, GREEN); C.alpha_composite(L, (45, (100 - L.height) // 2))
        paste_c(cv, C, W / 2, 1140, backOut(seg(t, te + .2, te + .55)))

DRAW = dict(hook=s_hook, three=s_three, part=s_part, calc=s_calc, year=s_year, cond=s_cond, inv=s_inv, cta=s_cta)

# ---------------- captions ----------------
CF = F(70, 700); CHUNKS = []; cur = []
for w in WORDS:
    cur.append(w)
    if len(cur) == 3 or w[0][-1] in '.,:—?!': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(cv, t):
    if t > VO_END + .05: return
    ck = None
    for k, c in enumerate(CHUNKS):
        end = CHUNKS[k + 1][0][1] if k + 1 < len(CHUNKS) else VO_END + .1
        if c[0][1] - .06 <= t < min(end, c[-1][2] + .6): ck = c
    if ck is None: return
    gap = tw(' ', CF); ws = [(w, tw(w[0], CF)) for w in ck]
    tot = sum(x for _, x in ws) + gap * (len(ws) - 1)
    if tot > 960: CFs = F(int(70 * 960 / tot), 700); ws = [(w, tw(w[0], CFs)) for w in ck]; tot = sum(x for _, x in ws) + gap * (len(ws) - 1)
    else: CFs = CF
    d = ImageDraw.Draw(cv); Y = 1640
    pop = eoc(seg(t, ck[0][1] - .06, ck[0][1] + .12))
    rr(d, [(W - tot) / 2 - 40, Y - 88 + 16 * (1 - pop), (W + tot) / 2 + 40, Y + 40 + 16 * (1 - pop)], 36, (255, 252, 244, int(235 * pop)))
    x = (W - tot) / 2; y = Y + 16 * (1 - pop)
    for w, ww in ws:
        if w[1] - .03 <= t < w[2] + .03:
            k = backOut(seg(t, w[1] - .03, w[1] + .12)); px, py = 16 * k, 10 * k
            rr(d, [x - px, y - 62 - py, x + ww + px, y + 16 + py], 20, GREEN)
            d.text((x, y), w[0], font=CFs, fill=PAPER, anchor='ls')
        else:
            d.text((x, y), w[0], font=CFs, fill=INK + (int(255 * (0.35 + 0.65 * pop)),), anchor='ls')
        x += ww + gap

# ---------------- frame ----------------
def frame(t):
    c = cut_at(t)
    if c is not None:
        cv = sharp(t, c); d = ImageDraw.Draw(cv)
        rr(d, [60, 70, 300, 128], 29, GREEN); d.text((180, 99), 'BARAKA EDU', font=F(28, 700), fill=GOLD, anchor='mm')
        captions(cv, t); return cv
    cv = backdrop(t)
    i, name, t0, t1 = scene_at(t)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); DRAW[name](L, t)
    z = 1 + .03 * (t - t0) / max(1, t1 - t0)
    if i > 0: z *= lerp(.92, 1, eoc(seg(t, t0, t0 + .4)))
    fo = 0.0
    if i + 1 < len(SCENES) and t1 - t < .25: fo = ease(seg(t, t1 - .25, t1)); z *= lerp(1, 1.12, fo)
    if abs(z - 1) > 1e-3:
        a = 1 / z; cx, cy = W / 2, 860
        L = L.transform((W, H), Image.AFFINE, (a, 0, cx - a * cx, 0, a, cy - a * cy), resample=Image.BICUBIC)
    if fo > 0: L.putalpha(L.getchannel('A').point(lambda v: int(v * (1 - fo))))
    if i > 0 and t - t0 < .4: L.putalpha(L.getchannel('A').point(lambda v, k=eoc(seg(t, t0, t0 + .4)): int(v * k)))
    cv.alpha_composite(L)
    d = ImageDraw.Draw(cv)
    rr(d, [60, 70, 300, 128], 29, GREEN); d.text((180, 99), 'BARAKA EDU', font=F(28, 700), fill=GOLD, anchor='mm')
    captions(cv, t)
    return cv

# ---------------- audio ----------------
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter, sosfilt
    SR = 44100; n = int(SR * TOTAL); out = np.zeros(n); rng = np.random.default_rng(7)
    def add(sig, ts, g):
        i = int(ts * SR); m = min(len(sig), n - i)
        if m > 0 and i >= 0: out[i:i + m] += sig[:m] * g
    def tt(d): return np.arange(int(d * SR)) / SR
    a = tt(.12); POP = np.sin(2 * np.pi * (500 + 2500 * a) * a) * np.exp(-a * 40)
    a = tt(.03); TICK = rng.normal(0, 1, len(a)) * np.exp(-a * 300) + np.sin(2 * np.pi * 2400 * a) * np.exp(-a * 200)
    a = tt(.5); nz = rng.normal(0, 1, len(a)); WH = np.zeros(len(a))
    for k in range(6):
        lo = 500 * 2 ** (k * .5); sos = butter(2, [lo, lo * 1.6], 'band', fs=SR, output='sos')
        WH += sosfilt(sos, nz) * np.exp(-((a - .05 * k - .1) / .08) ** 2)
    WH = WH / np.abs(WH).max() * np.sin(np.pi * a / .5) ** 2
    a = tt(.6); COIN = (np.sin(2 * np.pi * 1975 * a) + .7 * np.sin(2 * np.pi * 2637 * a) * (a > .07)) * np.exp(-a * 7)
    a = tt(.3); THUD = (np.sin(2 * np.pi * 70 * a) + .25 * rng.normal(0, 1, len(a)) * np.exp(-a * 50)) * np.exp(-a * 13)
    for _, t0, _ in SCENES[1:]: add(WH, t0 - .15, .22)
    for c in CUTS[1:]: add(WH, c[0] - .12, .2)
    for c in CUTS: add(WH, c[1] - .12, .14)
    for ts in [wt('olinmasligi') + .1, wt('uchta'), wt('uchta') + .14, wt('uchta') + .28, wt('Uchinchisini'), wt('shaxsiy'),
               wt('Oylik', 14), wt('besh'), wt('Soliq', 17), wt('yetti', 23) + .35, wt('Birinchi'), wt('Ikkinchi'), wt('Uchinchisi'),
               wt('aksiya'), wt('obligatsiyalarga'), wt('oshishi'), wt('tushishi'), wt('Saqlab')]: add(POP, ts, .28)
    for ts in [wt('soʻmgacha'), wt('turadi', 34), wt('boʻlmaydi', 40), wt('unutmang') + .1, wt('aksiya')]: add(TICK, ts, .35)
    add(THUD, wt('Bu'), .35); add(THUD, wt('emas', 19), .2)
    add(COIN, wt('olti', 20), .3); add(COIN, VO_END + .2, .22); add(WH, wt('faqat'), .2); add(WH, wt('yuboring') + .4, .2)
    wf.write(f'{D}/sfx.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))

def render(path):
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', VO, '-i', f'{D}/sfx.wav', '-stream_loop', '-1', '-i', '/home/claude/chess/calm.wav', '-filter_complex',
                          f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={TOTAL}[v];'
                          f'[2:a]aformat=channel_layouts=stereo,aresample=44100[s];'
                          f'[3:a]aformat=channel_layouts=stereo,aresample=44100,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 2}:d=2,volume=0.18[m];'
                          '[v][s][m]amix=inputs=3:normalize=0:duration=first[a]',
                          '-map', '0:v', '-map', '[a]', '-t', str(TOTAL), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', path)

if __name__ == '__main__':
    if sys.argv[1] == 'test':
        ims = [frame(float(x)).convert('RGB').resize((360, 640)) for x in sys.argv[2:]]
        sh = Image.new('RGB', (360 * len(ims), 640))
        for k, im in enumerate(ims): sh.paste(im, (360 * k, 0))
        sh.save(f'{D}/test.jpg'); sys.exit()
    render(sys.argv[1])
