"""Перезалив Trial A1: «Oyligim 8 million — qoʻlimga qancha tegdi?» (03.12.2026)
Запуск: python3 render_v04r.py test 0 6 15 20 28 35 43 48   |   python3 render_v04r.py out.mp4"""
import sys, math, subprocess, numpy as np
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
from PIL import Image, ImageDraw, ImageFilter
import baraka_fx as X
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GREEN2, GOLD, RED, GREY, seg, eoc, eio, backOut, Clip, Page, shadow, price_tag
import uzlat
U = uzlat.uz
W, H, FPS = 1080, 1920, 30
D = '/home/claude/v04r'; ST = '/mnt/user-data/uploads/Baraka Marketing/stock'
SPLIT, G = 15.66, 2.8                     # вставка паузы под таймер
def o(x): return x if x < SPLIT else x + G
T = round(o(47.31) + 0.9, 2)
GRID = (236, 229, 214)

# ---- сцены (выходное время) ----
S1, S2, S4, S5, S6, S7, S8 = 0, 4.9, o(15.8), o(23.7), o(26.9), o(38.4), o(44.35)
TM0, TM1 = 13.7, 18.5                      # таймер
OPT_T = [5.05, 7.88, 10.19]
B_HI = o(24.86)

def cover_vf(w, h): return f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}'
import os
class JClip:
    def __init__(self, path, ss, dur, vf, w, h, fps=30):
        self.dir = f'{D}/fr_' + os.path.basename(path).split('.')[0].replace(' ', '_'); os.makedirs(self.dir, exist_ok=True)
        if not os.listdir(self.dir):
            subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', path, '-vf', f'{vf},fps={fps}', '-q:v', '2', f'{self.dir}/%04d.jpg'], check=True)
        self.n = len(os.listdir(self.dir)); self.fps = fps
    def at(self, t):
        i = min(max(int(t * self.fps), 0), self.n - 1); return Image.open(f'{self.dir}/{i+1:04d}.jpg').convert('RGB')
Clip = JClip
c01 = Clip(f'{ST}/01_pul.mp4', 0.0, 5.5, cover_vf(W, H), W, H)
c03 = Clip(f'{ST}/counting money .mp4', 1.0, 8.5, cover_vf(W, H), W, H)
c02 = Clip(f'{ST}/02_pul_stol.mp4', 5.2, 11.8, cover_vf(W, H), W, H)

def bg():
    im = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=GRID, width=2)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=2)
    return im
BG = bg()
def pill(d, x, y, text, fg, bgc, sz=32, h=62, outline=None, anchor='l'):
    f = F(IB, sz); w = f.getlength(text) + 56
    if anchor == 'm': x -= w / 2
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=bgc, outline=outline, width=3)
    d.text((x + w / 2, y + h / 2), text, font=f, fill=fg, anchor='mm'); return w
def layer(): L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
def paste(cv, L, dx=0, dy=0, a=1.0):
    if a <= 0: return
    if a < 1: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    cv.alpha_composite(L, (int(dx), int(dy)))
def fmt(n): return f'{int(round(n)):,}'.replace(',', ' ')
def card(d, box, r=40, fill=(255, 255, 255)): d.rounded_rectangle(box, r, fill=fill)
def push(clip, t, z0=1.0, z1=1.08, dur=6):
    f = clip.at(t); z = z0 + (z1 - z0) * eio(t / dur); cw, ch = W / z, H / z
    return f.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BICUBIC).convert('RGBA')
def top_pills(cv, right='KVIZ · 5 SONIYA'):
    d = ImageDraw.Draw(cv); pill(d, 60, 90, 'BARAKA EDU', GOLD, GREEN); pill(d, 1020 - F(IB, 32).getlength(right) - 56, 90, right, GREEN, CREAM, outline=GREEN)

# ---- готовые слои ----
OPTS = [('A', '6 960 000'), ('B', '7 040 000'), ('C', '7 200 000')]
def opt_layer(i, state):  # state: n — обычный, ok — верный, dim
    L, d = layer(); y = 660 + i * 165; l, v = OPTS[i]
    if state == 'ok': card(d, (150, y, 930, y + 132), 34, fill=GREEN2)
    else: d.rounded_rectangle((150, y, 930, y + 132), 34, fill=(255, 255, 255), outline=(222, 214, 196), width=3)
    d.rounded_rectangle((174, y + 22, 262, y + 110), 24, fill=(255, 255, 255) if state == 'ok' else GREEN)
    d.text((218, y + 66), l, font=F(IX, 54), fill=GREEN if state == 'ok' else GOLD, anchor='mm')
    d.text((300, y + 66), v, font=F(IB, 66), fill=(255, 255, 255) if state == 'ok' else INK, anchor='lm')
    if state == 'ok':
        d.ellipse((820, y + 31, 890, y + 101), fill=(255, 255, 255)); d.line([(835, y + 68), (850, y + 83), (876, y + 50)], fill=GREEN2, width=9, joint='curve')
    return L
OL = {(i, s): opt_layer(i, s) for i in range(3) for s in ('n', 'ok')}
def q_header(L=None):
    L, d = layer()
    d.text((W / 2, 300), U('Oyligim 8 000 000 soʻm.'), font=F(IB, 62), fill=INK, anchor='mm')
    d.text((W / 2, 420), U('Qoʻlimga qancha tegdi?'), font=F(IX, 80), fill=RED, anchor='mm')
    return L
QH = q_header()
MAOSH_IMG = Image.open(f'{D}/maosh_jadval.jpg').convert('RGBA')
PAGE = Page([U('Har xil oylik uchun tayyor jadval:'), U('3 mln dan 20 mln gacha — qoʻlga'), U('qancha tegadi va ish beruvchi'),
             U('qancha toʻlaydi. Izohga MAOSH deb'), U('yozing — Direct\'ga yuboramiz.')], 'MAOSH', size=50)

def scene_hook(t):
    cv = push(c01, t, 1.0, 1.1, 5.0)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(top)
    for y in range(0, 760): g.line([(0, y), (W, y)], fill=(20, 18, 14, int(120 * (1 - y / 760))))
    cv.alpha_composite(top)
    price_tag(cv, t, -0.22, U('OYLIGIM'), '8 000 000', U('soʻm · har oy'), (540, 560), rot=-5)
    L, d = layer(); box = (90, 1240, 990, 1450); card(d, box, 44, fill=CREAM)
    d.text((W / 2, 1345), U('Qoʻlimga qancha tegdi?'), font=F(IX, 72), fill=INK, anchor='mm')
    shadow(cv, box, 44, alpha=70); paste(cv, L)
    q = seg(t, 3.7, 4.0)
    if q > 0:
        L, d = layer(); pill(d, 540, 1490, U('Topa olasizmi?'), INK, GOLD, sz=46, h=86, anchor='m')
        s = backOut(q); paste(cv, L, 0, 40 * (1 - s), min(1, q * 2))
    return cv

def scene_quiz(t, reveal=False):
    cv = BG.copy(); top_pills(cv); paste(cv, QH)
    for i in range(3):
        if not reveal:
            a = OPT_T[i]; q = seg(t, a - .05, a + .3)
            paste(cv, OL[(i, 'n')], -140 * (1 - eoc(q)), 0, q)
        else:
            if i == 1:
                q = seg(t, B_HI, B_HI + .25)
                paste(cv, OL[(1, 'n')], 0, 0, 1 - q)
                if q > 0:
                    L = OL[(1, 'ok')]; s = 1 + .06 * math.sin(math.pi * q)
                    if abs(s - 1) > .002:
                        L = L.resize((int(W * s), int(H * s)), Image.LANCZOS); cy = 660 + 165 + 66
                        paste(cv, L, -(W * s - W) / 2, -(cy * s - cy), q)
                    else: paste(cv, L, 0, 0, q)
            else:
                paste(cv, OL[(i, 'n')], 0, 0, 1 - .65 * seg(t, B_HI, B_HI + .3))
    d = ImageDraw.Draw(cv)
    if not reveal and t >= TM0 - .3:
        k = backOut(seg(t, TM0 - .3, TM0)); cx, cy, r = 540, 1330, 130 * k
        rem = max(0, 5 - (t - TM0) * 5 / (TM1 - TM0)); frac = rem / 5
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(222, 214, 196), width=3)
        if frac > 0 and r > 10: d.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], -90, -90 + 360 * frac, fill=GREEN2 if rem > 2 else RED, width=max(1, int(18 * k)))
        n = math.ceil(rem) if rem > 0 else 0; pulse = 1 + .14 * max(0, 1 - ((t - TM0) % 1) * 4)
        d.text((cx, cy), str(n), font=F(IX, max(1, int(120 * k * pulse))), fill=INK if rem > 2 else RED, anchor='mm')
        q = seg(t, 14.1, 14.4)
        d.text((W / 2, 1560 + 20 * (1 - q)), U('Izohga yozing: A, B yoki C'), font=F(IB, 50), fill=GREEN + (int(255 * q),), anchor='mm')
    if reveal:
        q = seg(t, S5 + .05, S5 + .35)
        L, d2 = layer(); pill(d2, 540, 1250, U('Toʻgʻri javob'), GOLD, GREEN, sz=48, h=92, anchor='m'); paste(cv, L, 0, 30 * (1 - eoc(q)), q)
        if t >= B_HI:  # конфетти
            rng = np.random.default_rng(7); k = t - B_HI
            for j in range(60):
                x0 = 540 + rng.normal(0, 60); y0 = 830; vx = rng.normal(0, 520); vy = -rng.uniform(700, 1300)
                x = x0 + vx * k; y = y0 + vy * k + 1400 * k * k
                if y < H and k < 1.6:
                    c = [GOLD, GREEN2, RED, GREEN][j % 4]; s = 10 + j % 3 * 4
                    d.rectangle([x, y, x + s, y + s * 1.6], fill=c)
    return cv

def scene_twist(t):
    tt = t - S4; cv = push(c03, tt, 1.05, 1.15, 8)
    cv.alpha_composite(Image.new('RGBA', (W, H), (250, 246, 236, 60)))
    L, d = layer(); box = (80, 260, 1000, 820)
    q = seg(t, S4 + .05, S4 + .4)
    card(d, box, 44)
    d.text((140, 330), U('Ish beruvchi bu oylik uchun toʻlaydi:'), font=F(IS, 42), fill=GREY)
    d.text((140, 420), '8 000 000', font=F(IX, 120), fill=INK)
    q2 = seg(t, o(19.0), o(19.4))
    if q2 > 0:
        s = backOut(q2); f = F(IX, int(120 * max(.05, s)))
        d.text((780, 480), '+ ?', font=f, fill=RED + (int(255 * min(1, q2 * 2)),), anchor='lm')
    q3 = seg(t, o(21.32), o(21.62))
    if q3 > 0:
        d.rounded_rectangle((140, 640, 940, 760), 30, fill=(253, 232, 228, int(255 * q3)))
        d.text((540, 700), U('Lekin bu pul menga yetmaydi'), font=F(IB, 50), fill=RED + (int(255 * q3),), anchor='mm')
    shadow(cv, box, 44, alpha=int(70 * q)); paste(cv, L, 0, 60 * (1 - eoc(q)), q)
    return cv

def counter(t, t0, v0, v1, dur=.8): return v0 + (v1 - v0) * eoc(seg(t, t0, t0 + dur))
def scene_calc(t):
    tt = t - S6; cv = push(c02, tt, 1.0, 1.08, 12)
    cv.alpha_composite(Image.new('RGBA', (W, H), (250, 246, 236, 50)))
    L, d = layer(); box = (60, 230, 1020, 1210); card(d, box, 44)
    q = seg(t, S6, S6 + .35)
    rows = []
    d.text((110, 290), U('Oylik'), font=F(IS, 46), fill=GREY); d.text((970, 290), '8 000 000', font=F(IX, 56), fill=INK, anchor='ra')
    a = seg(t, o(27.06), o(27.36))
    if a > 0:
        d.text((110, 400), U('Daromad soligʻi 12%'), font=F(IS, 46), fill=GREY + (int(255 * a),))
        v = counter(t, o(30.03), 0, 960000)
        d.text((970, 400), '− ' + fmt(v), font=F(IX, 56), fill=RED + (int(255 * a),), anchor='ra')
    b = seg(t, o(30.2), o(30.5))
    if b > 0:
        d.line([(110, 500), (970, 500)], fill=(225, 218, 200, int(255 * b)), width=4)
        d.text((110, 530), U('Qoʻlimga'), font=F(IB, 52), fill=GREEN + (int(255 * b),))
        d.text((970, 525), fmt(counter(t, o(30.2), 8000000, 7040000, 1.0)), font=F(IX, 72), fill=GREEN + (int(255 * b),), anchor='ra')
    c = seg(t, o(31.48), o(31.78))
    if c > 0:
        d.rounded_rectangle((90, 680, 990, 1170), 34, fill=(250, 242, 222, int(255 * c)))
        d.text((130, 715), U('Ish beruvchi esa ustidan:'), font=F(IB, 44), fill=INK + (int(255 * c),))
        d.text((130, 805), U('Ijtimoiy soliq 12%'), font=F(IS, 46), fill=GREY + (int(255 * c),))
        d.text((950, 805), '+ ' + fmt(counter(t, o(33.0), 0, 960000)), font=F(IX, 56), fill=GOLD + (int(255 * c),), anchor='ra')
    e = seg(t, o(35.6), o(35.9))
    if e > 0:
        d.line([(130, 910), (950, 910)], fill=(225, 218, 200, int(255 * e)), width=4)
        d.text((130, 950), U('Jami toʻlaydi'), font=F(IB, 52), fill=INK + (int(255 * e),))
        d.text((950, 945), fmt(counter(t, o(36.25), 8000000, 8960000, 1.2)), font=F(IX, 72), fill=INK + (int(255 * e),), anchor='ra')
        g = seg(t, o(37.6), o(38.0))
        if g > 0:
            d.text((540, 1090), U('Farq: 1 920 000 soʻm'), font=F(IB, 46), fill=RED + (int(255 * g),), anchor='mm')
    shadow(cv, box, 44, alpha=int(70 * q)); paste(cv, L, 0, 50 * (1 - eoc(q)), q)
    return cv

TC = o(41.5)
def scene_cta(t):
    if t < TC:
        k = seg(t, S7 + .3, TC); z = 1 + 24 * k ** 3.2
        cv = PAGE.frame(z, blur=12 * seg(k, .82, 1))
        top_pills(cv, 'MAOSH'); return cv
    cv = BG.copy(); top_pills(cv, 'MAOSH'); k = seg(t, TC, TC + .5)
    s = .70 - .06 * eoc(k) + .1 * (1 - eoc(k)); img = MAOSH_IMG.resize((int(W * s), int(H * s)), Image.LANCZOS)
    if k < 1: img = img.filter(ImageFilter.GaussianBlur(8 * (1 - eoc(k))))
    x0, y0 = int((W - img.width) / 2), 520; img = img.crop((0, int(img.height * .06), img.width, int(img.height * .88)))
    shadow(cv, (x0, y0, x0 + img.width, y0 + img.height), 30, alpha=80)
    cv.paste(img, (x0, y0), X.rounded_mask(img.width, img.height, 30))
    d = ImageDraw.Draw(cv)
    q = backOut(seg(t, TC, TC + .35))
    L, d2 = layer(); d2.text((W / 2, 260), U('Izohga yozing:'), font=F(IB, 50), fill=INK, anchor='mm')
    pill(d2, 540, 320, 'MAOSH', GOLD, GREEN, sz=96, h=150, anchor='m'); paste(cv, L, 0, 40 * (1 - q), min(1, seg(t, TC, TC + .2)))
    q2 = seg(t, o(43.15), o(43.45))
    if q2 > 0:
        L, d2 = layer(); d2.text((W / 2, 1640), U('Jadvalni Direct\'ga yuboramiz'), font=F(IB, 50), fill=GREEN, anchor='mm'); paste(cv, L, 0, 20 * (1 - eoc(q2)), q2)
    if t >= S8:
        q3 = seg(t, S8, S8 + .35)
        L, d2 = layer(); card(d2, (60, 1560, 1020, 1800), 40, fill=GREEN)
        d2.text((540, 1640), U('Buni har oy oylik kutadigan'), font=F(IB, 50), fill=CREAM, anchor='mm')
        d2.text((540, 1720), U('doʻstingizga yuboring'), font=F(IX, 56), fill=GOLD, anchor='mm')
        paste(cv, L, 0, 80 * (1 - eoc(q3)), q3)
    return cv

def whip(cv_a, cv_b, k):  # сдвиг вверх с размытием
    k = eio(k); off = int(H * k)
    out = Image.new('RGBA', (W, H)); out.alpha_composite(cv_a.filter(ImageFilter.BoxBlur(18)), (0, -off)); out.alpha_composite(cv_b.filter(ImageFilter.BoxBlur(18 * (1 - k))), (0, H - off))
    return out
def raw(t):
    if t < S2: return scene_hook(t)
    if t < S4: return scene_quiz(t)
    if t < S5: return scene_twist(t)
    if t < S6: return scene_quiz(t, reveal=True)
    if t < S7: return scene_calc(t)
    return scene_cta(t)
CUTS = [S2, S4, S5, S6, S7]
def frame(t):
    for c in CUTS:
        if c - .12 <= t < c + .12: return whip(raw(c - .121), raw(c + .121), (t - c + .12) / .24)
    return raw(t)

def audio():
    import scipy.io.wavfile as wf
    SR = 44100
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/vo.mp3', '-ar', str(SR), '-ac', '1', f'{D}/vo.wav'])
    sr, v = wf.read(f'{D}/vo.wav'); v = v.astype(np.float32) / 32768
    i = int(SPLIT * SR); v = np.concatenate([v[:i], np.zeros(int(G * SR)), v[i:]])
    n = int(T * SR); vo = np.zeros(n); vo[:min(n, len(v))] = v[:n]
    t = np.arange(n) / SR; sfx = np.zeros(n); rng = np.random.default_rng(3)
    def add(sig, at, g):
        a = int(at * SR); b = min(n, a + len(sig)); sfx[a:b] += sig[:b - a] * g
    tt = np.arange(int(.07 * SR)) / SR; tick = np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 70)
    for s in range(5): add(tick, TM0 + s * (TM1 - TM0) / 5, .22 if s < 3 else .35)
    L = int(.35 * SR); tw = np.arange(L) / SR
    wh = rng.normal(0, 1, L) * np.sin(np.pi * tw / .35) ** 2
    wh = np.convolve(wh, np.ones(30) / 30, 'same')
    for c in CUTS: add(wh, c - .17, .5)
    tp = np.arange(int(.12 * SR)) / SR; pop = np.sin(2 * np.pi * (500 + 900 * tp) * tp) * np.exp(-tp * 35)
    for a in OPT_T + [0.0, 3.7]: add(pop, a, .25)
    tb = np.arange(int(1.0 * SR)) / SR; ding = sum(np.sin(2 * np.pi * f * tb) * np.exp(-tb * 4) for f in (880, 1320, 1760)) / 3
    add(ding, B_HI, .35); add(ding * .6, TM1, .25); add(pop, TC, .3)
    wf.write(f'{D}/sfx.wav', SR, (np.clip(sfx, -1, 1) * 32767).astype(np.int16))
    wf.write(f'{D}/vo_g.wav', SR, (np.clip(vo, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/vo_g.wav', '-stream_loop', '-1', '-i', '/home/claude/chess/light.wav', '-i', f'{D}/sfx.wav', '-filter_complex',
        f'[0:a]loudnorm=I=-15:TP=-1.5,aresample=44100[v];[1:a]aresample=44100,volume=0.13,atrim=0:{T},afade=t=out:st={T-1.2}:d=1.2[m];[2:a]aresample=44100[s];'
        f'[v][m][s]amix=inputs=3:normalize=0:duration=first,apad=whole_dur={T}[o]', '-map', '[o]', '-t', str(T), '-ac', '2', f'{D}/a.wav'], check=True)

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
