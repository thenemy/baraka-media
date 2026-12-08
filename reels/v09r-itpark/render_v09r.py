"""Trial: IT Park перезалив — «Men ham, doʻstim ham 8 million olamiz…» (07.12.2026). Голос Donik vo.mp3 62.4 с.
Запуск: python3 render_v09r.py test 0 5 8 15 24 32 38 47 52 55 60 | python3 render_v09r.py out.mp4"""

import sys, os, math, subprocess, numpy as np
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
from PIL import Image, ImageDraw, ImageFilter
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GREEN2, GOLD, RED, GREY, seg, eoc, eio, backOut, Page, shadow, price_tag, glass
from chart_grow import chart_grow
import uzlat
U = uzlat.uz
W, H, FPS = 1080, 1920, 30
D = '/home/claude/v09r'; M = '/mnt/user-data/uploads/Baraka Marketing'; ST = f'{M}/stock'; SFX = f'{M}/sfx'
GRID = (236, 229, 214)

def cover_vf(w, h): return f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}'
class JClip:
    def __init__(self, name, path, ss, dur):
        self.dir = f'{D}/fr_{name}'; os.makedirs(self.dir, exist_ok=True)
        if not os.listdir(self.dir):
            subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', path, '-vf', f'{cover_vf(W, H)},fps=30',
                            '-q:v', '2', f'{self.dir}/%04d.jpg'], check=True)
        self.n = len(os.listdir(self.dir))
    def at(self, t):
        i = min(max(int(t * 30), 0), self.n - 1); return Image.open(f'{self.dir}/{i+1:04d}.jpg').convert('RGB')
def bg():
    im = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=GRID, width=2)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=2)
    return im
BG = bg()
def layer(): L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
def paste(cv, L, dx=0, dy=0, a=1.0):
    if a <= 0: return
    if a < 1: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    cv.alpha_composite(L, (int(dx), int(dy)))
def pill(d, x, y, text, fg, bgc, sz=32, h=62, outline=None, anchor='l'):
    f = F(IB, sz); w = f.getlength(text) + 56
    if anchor == 'm': x -= w / 2
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=bgc, outline=outline, width=3)
    d.text((x + w / 2, y + h / 2), text, font=f, fill=fg, anchor='mm'); return w
def top_pills(cv, right='SOLIQ · OYLIK'):
    d = ImageDraw.Draw(cv); pill(d, 60, 90, 'BARAKA EDU', GOLD, GREEN)
    pill(d, 1020 - F(IB, 32).getlength(right) - 56, 90, right, GREEN, CREAM, outline=GREEN)

def vid(clip, t, t0, z0=1.0, z1=1.08, dur=4.0):
    """видео с медленным наездом + лёгкий «пунш» на входе"""
    lt = t - t0; f = clip.at(lt)
    z = z0 + (z1 - z0) * eio(lt / dur) + 0.05 * (1 - eoc(seg(lt, 0, 0.25)))
    cw, ch = W / z, H / z
    return f.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BICUBIC).convert('RGBA')
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0))
_g = ImageDraw.Draw(SHADE)
for y in range(0, 820): _g.line([(0, y), (W, y)], fill=(16, 14, 10, int(165 * (1 - y / 820) ** 1.3)))
def head(cv, t, t0, lines, y=300, sz=76, col=(255, 255, 255), dur=0.3):
    """заголовок сверху; lines = [(текст, цвет|None)]"""
    q = eoc(seg(t, t0, t0 + dur))
    if q <= 0: return
    L, d = layer()
    for i, (s, c) in enumerate(lines):
        d.text((W / 2, y + i * sz * 1.22), U(s), font=F(IX, sz), fill=c or col, anchor='mm')
    paste(cv, L, 0, 30 * (1 - q), q)
def rowcard(cv, box, a=1.0, fill=(255, 255, 255)):
    shadow(cv, box, 40, alpha=int(70 * a)); L, d = layer(); d.rounded_rectangle(box, 40, fill=fill); paste(cv, L, 0, 0, a)
def line_in(cv, t, t0, x, y, text, font, col, anchor='la'):
    q = eoc(seg(t, t0, t0 + 0.28))
    if q <= 0: return
    L, d = layer(); d.text((x, y), U(text), font=font, fill=col, anchor=anchor); paste(cv, L, -40 * (1 - q), 0, q)
def stamp(cv, t, t0, text, xy, rot=-7, sz=96, col=RED):
    q = seg(t, t0, t0 + 0.3)
    if q <= 0: return
    s = 1.6 - 0.6 * eoc(q); f = F(IX, sz); tw = f.getlength(U(text))
    L = Image.new('RGBA', (int(tw + 70), int(sz * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((4, 4, L.width - 5, L.height - 5), 22, outline=col, width=9)
    d.text((L.width / 2, L.height / 2), U(text), font=f, fill=col, anchor='mm')
    L = L.rotate(rot, expand=True, resample=Image.BICUBIC); L = L.resize((int(L.width * s), int(L.height * s)), Image.LANCZOS)
    L.putalpha(L.getchannel('A').point(lambda v: int(v * min(1, q * 3))))
    cv.alpha_composite(L, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2)))
def fmt(n): return f'{int(round(n)):,}'.replace(',', ' ')

CUTS = [6.95, 9.2, 20.7, 28.85, 34.4, 40.15, 48.7, 53.2, 56.1]
T = 62.6
cWork = JClip('work', f'{ST}/team work.mp4', 2.0, 2.6)
cDoc = JClip('doc', f'{ST}/office work documents.mp4', 9.0, 11.8)
cCalc = JClip('calc', f'{ST}/02_pul_stol.mp4', 4.0, 8.4)
cCash = JClip('cash', f'{ST}/salary money cash.mp4', 1.0, 5.8)
cLap = JClip('lap', f'{ST}/remote work laptop.mp4', 2.0, 8.8)
cAcc = JClip('acc', f'{ST}/accountant working computer.mp4', 1.0, 4.8)
cCount = JClip('count', f'{ST}/counting money .mp4', 2.0, 6.8)

# --- фото с двумя телефонами (от Аббоса) ---
PH = Image.open(f'{D}/phones_pay.jpg').convert('RGB')
PH_FG = PH.crop((690, 0, 1850, 1568)).resize((1080, int(1568 * 1080 / 1160)), Image.LANCZOS)   # 1080x1460
PH_BG = PH.resize((int(PH.width * 1920 / PH.height), 1920), Image.LANCZOS).crop((1000, 0, 2080, 1920)).filter(ImageFilter.GaussianBlur(28))
def photo(t, dur=6.95):
    z = 1.0 + 0.07 * eio(t / dur); cv = PH_BG.copy().convert('RGBA')
    fg = PH_FG.resize((int(1080 * z), int(PH_FG.height * z)), Image.LANCZOS)
    y = 300 + (1460 - fg.height) / 2
    cv.alpha_composite(fg.convert('RGBA'), (int((1080 - fg.width) / 2), int(y))); return cv
def tagpill(cv, t, t0, text, xy, fg=INK, bgc=GOLD, sz=46):
    q = seg(t, t0, t0 + 0.3)
    if q <= 0: return
    L, d = layer(); pill(d, xy[0], xy[1], U(text), fg, bgc, sz=sz, h=int(sz * 1.9), anchor='m')
    paste(cv, L, 0, 30 * (1 - backOut(q)), min(1, q * 2))

def s_hook(t):  # 0–6.95
    cv = photo(t); cv.alpha_composite(SHADE)
    head(cv, t, -1, [('Men ham, doʻstim ham', None), ('8 000 000 olamiz', GOLD)], y=250, sz=78)
    tagpill(cv, t, 0.6, 'MEN · 8 mln', (300, 1110), fg=(255, 255, 255), bgc=GREEN)
    tagpill(cv, t, 1.6, 'DOʻSTIM · 8 mln', (800, 1330), fg=(255, 255, 255), bgc=GREEN)
    price_tag(cv, t, 4.2, U('U YILIGA'), '+4 320 000', U('soʻm koʻproq oladi'), (600, 1640), rot=-5)
    return cv

def s_same(t):  # 6.95–9.2
    t0 = 6.95; cv = vid(cWork, t, t0, 1.0, 1.06, 2.25); cv.alpha_composite(SHADE)
    a = eoc(seg(t, t0, t0 + 0.3))
    rowcard(cv, (110, 1150, 970, 1560), a, fill=CREAM)
    line_in(cv, t, 7.2, 180, 1210, '✓  Ish bir xil', F(IX, 72), INK)
    line_in(cv, t, 8.15, 180, 1380, '✓  Tajriba bir xil', F(IX, 72), INK)
    head(cv, t, t0, [('Bir xil ish', None)], y=300, sz=90)
    return cv

OPTS = [('A', 'U kechqurun qoʻshimcha ishlaydi', 11.37), ('B', 'U yillik bonus oladi', 14.04), ('C', 'Uning kompaniyasi boshqacha', 16.57)]
def s_quiz(t):  # 9.2–20.7
    t0 = 9.2; cv = vid(cDoc, t, t0, 1.0, 1.08, 11.5); cv.alpha_composite(SHADE); cv.alpha_composite(SHADE)
    head(cv, t, 9.3, [('Nega?', GOLD), ('Uchta variant', None)], y=290, sz=96)
    for i, (k, txt, ta) in enumerate(OPTS):
        q = eoc(seg(t, ta, ta + 0.3))
        if q <= 0: continue
        y = 720 + i * 230; L, d = layer()
        d.rounded_rectangle((80, y, 1000, y + 190), 40, fill=(255, 255, 255))
        d.ellipse((115, y + 40, 225, y + 150), fill=GREEN); d.text((170, y + 95), k, font=F(IX, 64), fill=GOLD, anchor='mm')
        d.text((260, y + 95), U(txt), font=F(IB, 44), fill=INK, anchor='lm')
        shadow(cv, (80, y, 1000, y + 190), 40, alpha=int(60 * q)); paste(cv, L, -60 * (1 - q), 0, q)
    q = seg(t, 18.9, 19.2)
    if q > 0:  # таймер
        L, d = layer(); cx, cy, r = 540, 1600, 95
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=INK)
        p = seg(t, 19.0, 20.7); d.pieslice((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), -90, -90 + 360 * (1 - p), fill=GOLD)
        d.ellipse((cx - r + 26, cy - r + 26, cx + r - 26, cy + r - 26), fill=INK)
        d.text((cx, cy), str(max(1, 3 - int(p * 3))), font=F(IX, 80), fill=(255, 255, 255), anchor='mm')
        d.text((cx, cy + 150), U('Javobni izohga yozing'), font=F(IX, 54), fill=(255, 255, 255), anchor='mm')
        paste(cv, L, 0, 0, min(1, q * 2))
    return cv

def calc_card(cv, t, t0, who, tax_txt, tax_at, net, net_at, rate_txt):
    a = eoc(seg(t, t0 + 0.1, t0 + 0.4))
    if a <= 0: return
    rowcard(cv, (80, 980 + int(40 * (1 - a)), 1000, 1420 + int(40 * (1 - a))), a, fill=CREAM)
    line_in(cv, t, t0 + 0.15, 140, 1040, who, F(IS, 48), GREY)
    line_in(cv, t, t0 + 0.3, 940, 1030, '8 000 000', F(IX, 66), INK, 'ra')
    line_in(cv, t, tax_at - 0.6, 140, 1170, rate_txt, F(IS, 48), GREY)
    line_in(cv, t, tax_at, 940, 1160, tax_txt, F(IX, 66), RED, 'ra')
    if t >= tax_at + 0.3:
        L, d = layer(); d.line([(140, 1280), (940, 1280)], fill=(214, 204, 184), width=4); paste(cv, L, 0, 0, eoc(seg(t, tax_at + 0.3, tax_at + 0.5)))
    price_tag(cv, t, net_at, U('QOʻLGA TEGADI'), net, U('soʻm · har oy'), (560, 1600), rot=-4)

def s_me(t):  # 20.7–28.85
    t0 = 20.7; cv = vid(cCalc, t, t0, 1.0, 1.08, 8.15); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Mening oyligim', None)], y=300, sz=88)
    calc_card(cv, t, t0, 'Oylik', '−960 000', 25.03, '7 040 000', 26.57, 'Soliq 12%')
    return cv

def s_friend(t):  # 28.85–34.4
    t0 = 28.85; cv = vid(cCash, t, t0, 1.0, 1.06, 5.55); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Doʻstimning oyligi', GOLD)], y=300, sz=84)
    calc_card(cv, t, t0, 'Oylik', '−600 000', 30.52, '7 400 000', 32.01, 'Soliq — atigi')
    return cv

MONTHS = ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyn', 'Iyl', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek']
def s_chart(t):  # 34.4–40.15
    cv = BG.copy(); top_pills(cv, 'FARQ')
    head(cv, t, 34.4, [('Farq: oyiga 360 000', INK), ('yil oxirida-chi?', GREEN)], y=300, sz=76)
    chart_grow(cv, t, t0=37.1, t1=39.6, box=(70, 560, 1010, 1300), values=[0.36 * (i + 1) for i in range(12)], labels=MONTHS,
               fmt=lambda v: fmt(v * 1_000_000), tag=U('4 320 000 soʻm'), tag_at=39.65)
    q = seg(t, 38.2, 38.5)
    if q > 0:
        L, d = layer(); pill(d, 540, 1420, U('Doʻstim koʻproq olib ketadi'), INK, GOLD, sz=50, h=96, anchor='m')
        paste(cv, L, 0, 40 * (1 - backOut(q)), min(1, q * 2))
    return cv

def s_reveal(t):  # 40.15–48.7
    t0 = 40.15; cv = vid(cLap, t, t0, 1.0, 1.08, 8.55); cv.alpha_composite(SHADE); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Toʻgʻri javob — C', GOLD)], y=290, sz=88)
    stamp(cv, t, 40.6, 'C', (540, 640), rot=-8, sz=150, col=GOLD)
    a = eoc(seg(t, 41.9, 42.2))
    if a > 0:
        rowcard(cv, (80, 940 + int(40 * (1 - a)), 1000, 1560 + int(40 * (1 - a))), a, fill=CREAM)
        line_in(cv, t, 42.0, 540, 1000, 'Doʻstimning kompaniyasi —', F(IS, 48), GREY, 'ma')
        line_in(cv, t, 43.0, 540, 1080, 'IT Park rezidenti', F(IX, 76), GREEN, 'ma')
        line_in(cv, t, 45.3, 540, 1240, 'Daromad soligʻi', F(IS, 48), GREY, 'ma')
        q = seg(t, 46.8, 47.1)
        if q > 0:
            L, d = layer(); f = F(IX, 110)
            d.text((330, 1400), '12%', font=f, fill=(190, 182, 168), anchor='mm'); d.line([(230, 1405), (430, 1395)], fill=RED, width=10)
            d.text((540, 1400), '→', font=F(IX, 90), fill=INK, anchor='mm')
            paste(cv, L, 0, 0, min(1, q * 2))
        q = seg(t, 47.4, 47.7)
        if q > 0:
            s = backOut(q, 2.0); L, d = layer(); d.text((770, 1400), '7,5%', font=F(IX, int(120 * s)), fill=GREEN, anchor='mm'); paste(cv, L, 0, 0, min(1, q * 2))
    q = seg(t, 42.5, 42.8)
    if q > 0:
        L, d = layer(); d.text((W / 2, 1760), U('Manba: Soliq kodeksi · it-park.uz'), font=F(IM, 32), fill=(255, 255, 255, 220), anchor='mm'); paste(cv, L, 0, 0, q)
    return cv

def s_advice(t):  # 48.7–53.2
    t0 = 48.7; cv = vid(cAcc, t, t0, 1.0, 1.06, 4.5); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Ish taklifini', None), ('solishtirganda', None)], y=280, sz=84)
    a = eoc(seg(t, 49.0, 49.3))
    if a > 0:
        rowcard(cv, (80, 1060 + int(40 * (1 - a)), 1000, 1500 + int(40 * (1 - a))), a, fill=CREAM)
        L, d = layer(); d.text((540, 1170), U('Oylik qancha?'), font=F(IX, 70), fill=(190, 182, 168), anchor='mm')
        d.line([(275, 1175), (805, 1165)], fill=RED, width=9); paste(cv, L, 0, 0, eoc(seg(t, 50.3, 50.6)))
        line_in(cv, t, 51.3, 540, 1300, 'Qoʻlga qancha tegadi?', F(IX, 74), GREEN, 'ma')
    return cv

PAGE = Page([U('Oylikka qarab farq'), U('qancha boʻlishini'), U('bilmoqchimisiz? Izohga'), U('FARQ deb yozing.')], 'FARQ', size=80)
def s_match(t):  # 53.2–56.1
    lt = t - 53.2; z = 1 + 4.5 * (seg(lt, 1.0, 2.9) ** 2.2)
    return PAGE.frame(z, blur=6 * seg(lt, 2.5, 2.9))

JAD = Image.open(f'{D}/farq_jadval.jpg').convert('RGBA')
JS = JAD.resize((int(1080 * 0.44), int(1920 * 0.44)), Image.LANCZOS).rotate(-3, expand=True, resample=Image.BICUBIC)
def s_end(t):  # 56.1–62.6
    t0 = 56.1; lt = t - t0
    cv = vid(cCount, t, t0, 1.04, 1.0, 6.5).filter(ImageFilter.GaussianBlur(14))
    veil = Image.new('RGBA', (W, H), CREAM + (205,)); cv.alpha_composite(veil); top_pills(cv, 'FARQ')
    head(cv, t, t0, [('Oylikka qarab', INK), ('farq qancha?', RED)], y=290, sz=78)
    q = seg(lt, 0.1, 0.45)
    if q > 0:
        s = backOut(q, 1.4); L = JS.resize((max(1, int(JS.width * s)), max(1, int(JS.height * s))), Image.LANCZOS)
        cx, cy = 540, 860
        shadow(cv, (int(cx - L.width / 2), int(cy - L.height / 2), int(cx + L.width / 2), int(cy + L.height / 2)), 30, alpha=int(80 * min(1, q * 2)))
        paste(cv, L, cx - L.width / 2, cy - L.height / 2, min(1, q * 2))
    q = seg(t, 56.2, 56.5)
    if q > 0:
        L, d = layer()
        f1 = F(IX, 62); a1 = U('Izohga '); a2 = 'FARQ'; a3 = U(' deb yozing')
        w1, w2, w3 = f1.getlength(a1), f1.getlength(a2) + 56, f1.getlength(a3); x = (W - w1 - w2 - w3) / 2; y = 1330
        d.text((x, y), a1, font=f1, fill=INK, anchor='lm')
        d.rounded_rectangle((x + w1, y - 52, x + w1 + w2, y + 52), 26, fill=GREEN); d.text((x + w1 + 28, y), a2, font=f1, fill=GOLD, anchor='lm')
        d.text((x + w1 + w2, y), a3, font=f1, fill=INK, anchor='lm')
        paste(cv, L, 0, 30 * (1 - backOut(q)), min(1, q * 2))
    line_in(cv, t, 57.9, 540, 1410, 'jadvalni Direct\'ga yuboramiz', F(IB, 50), GREEN, 'ma')
    q = seg(t, 60.05, 60.4)
    if q > 0:
        L, d = layer(); box = (70, 1560, 1010, 1760); d.rounded_rectangle(box, 40, fill=INK)
        d.text((W / 2, 1625), U('Ish qidirayotgan'), font=F(IS, 42), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, 1695), U('doʻstingizga yuboring'), font=F(IX, 50), fill=GOLD, anchor='mm')
        paste(cv, L, 0, 40 * (1 - eoc(q)), q)
    return cv

def frame(t):
    for c, fn in zip(CUTS + [99], [s_hook, s_same, s_quiz, s_me, s_friend, s_chart, s_reveal, s_advice, s_match, s_end]):
        if t < c: return fn(t)

def audio():
    import scipy.io.wavfile as wf
    SR = 44100; n = int(T * SR); sfx = np.zeros(n)
    def load(name):
        p = f'{D}/{name}.wav'
        if not os.path.exists(p):
            src = [f for f in os.listdir(SFX) if f.startswith(name)][0]
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{SFX}/{src}', '-ar', str(SR), '-ac', '1', p], check=True)
        return wf.read(p)[1].astype(np.float32) / 32768
    def add(sig, at, g):
        a = int(at * SR); b = min(n, a + len(sig)); sfx[a:b] += sig[:b - a] * g
    pop, wh, click, ok, coin = load('dragon-studio-pop'), load('soundreality-whoosh-velocity'), load('matthewvakaliuk'), load('dragon-studio-correct'), load('u_oepgi4ep3v')
    for c in CUTS: add(wh, c - 0.18, 0.35)
    for a in [0.0, 0.6, 1.6, 11.37, 14.04, 16.57, 38.2, 56.2, 60.05]: add(pop, a, 0.4)
    for a in [7.2, 8.15, 25.03, 30.52, 42.0, 51.3]: add(click, a, 0.45)
    add(coin, 4.2, 0.4); add(coin, 26.57, 0.35); add(coin, 32.01, 0.35); add(pop, 40.6, 0.55); add(ok, 39.65, 0.4); add(ok, 47.4, 0.4)
    for i in range(3): add(click, 19.0 + i * 0.57, 0.3)
    tt = np.arange(int(.07 * SR)) / SR; tick = np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 70)
    for i in range(12): add(tick, 37.1 + i * 2.5 / 11, 0.1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/vo.mp3', '-ar', str(SR), '-ac', '1', f'{D}/vo.wav'], check=True)
    wf.write(f'{D}/sfx.wav', SR, (np.clip(sfx, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/vo.wav', '-stream_loop', '-1', '-i', '/home/claude/chess/light.wav', '-i', f'{D}/sfx.wav', '-filter_complex',
        f'[0:a]loudnorm=I=-15:TP=-1.5,aresample=44100,apad=whole_dur={T}[v];[1:a]aresample=44100,volume=0.13,atrim=0:{T},afade=t=out:st={T-1.2}:d=1.2[m];[2:a]aresample=44100,volume=0.7[s];'
        f'[v][m][s]amix=inputs=3:normalize=0:duration=first[o]', '-map', '[o]', '-t', str(T), '-ac', '2', f'{D}/a.wav'], check=True)

if __name__ == '__main__':
    if sys.argv[1] == 'test':
        ims = [frame(float(x)).convert('RGB').resize((270, 480)) for x in sys.argv[2:]]
        c = Image.new('RGB', (270 * min(6, len(ims)), 480 * math.ceil(len(ims) / 6)), 'white')
        for i, im in enumerate(ims): c.paste(im, (270 * (i % 6), 480 * (i // 6)))
        c.save(f'{D}/t.jpg'); print('T=', T); sys.exit()
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{D}/a.wav', '-map', '0:v', '-map', '1:a',
        '-t', str(T), '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE)
    for k in range(int(T * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', T)
