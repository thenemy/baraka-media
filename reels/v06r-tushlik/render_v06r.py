"""Перезалив Trial A3: «Ishxonada tushligim tekin — lekin menga yiliga 1 440 000ga tushadi» (06.12.2026)
Голос Donik (vo.mp3, 48.9 с, паузы не резали) + light.wav + SFX.
Запуск: python3 render_v06r.py test 0 2 5 9 13 18 21 23.5 27   |   python3 render_v06r.py out.mp4"""
import sys, os, math, subprocess, numpy as np
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
from PIL import Image, ImageDraw, ImageFilter
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GREEN2, GOLD, RED, GREY, seg, eoc, eio, backOut, Page, shadow, price_tag, glass
from chart_grow import chart_grow
import uzlat
U = uzlat.uz
W, H, FPS = 1080, 1920, 30
D = '/home/claude/v06r'; M = '/mnt/user-data/uploads/Baraka Marketing'; ST = f'{M}/stock'; SFX = f'{M}/sfx'
GRID = (236, 229, 214)
CUTS = [5.75, 13.45, 17.8, 22.3, 29.0, 34.8, 38.4]
T = 49.5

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
cEat = JClip('eatv', f'{M}/eating at the desk.mp4', 4.6, 6.0)
cCalc = JClip('calcv', f'{ST}/02_pul_stol.mp4', 6.5, 8.0)
cDoc = JClip('doc', f'{ST}/office work documents.mp4', 9.0, 4.3)
cCash = JClip('cashv', f'{ST}/salary money cash.mp4', 2.0, 4.8)
cAcc = JClip('acc', f'{ST}/accountant working computer.mp4', 1.0, 6.0)
cEat2 = JClip('eat2v', f'{M}/eating at the desk.mp4', 6.0, 11.5)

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

# ---------------- сцены (тайминги по голосу vo.mp3) ----------------
def s_hook(t):  # 0–5.75
    cv = vid(cEat, t, 0, 1.0, 1.1, 5.75); cv.alpha_composite(SHADE)
    head(cv, t, -1, [('Ishxonada', None), ('tushligim tekin.', GOLD)], y=290, sz=88)
    price_tag(cv, t, -0.22, U('MENGA YILIGA'), '1 440 000', U('soʻmga tushadi'), (540, 760), rot=-5)
    q = seg(t, 3.0, 3.3)
    if q > 0:
        L, d = layer(); pill(d, 540, 1520, U('Qanday qilib?'), INK, GOLD, sz=54, h=100, anchor='m')
        paste(cv, L, 0, 40 * (1 - backOut(q)), min(1, q * 2))
    return cv

def s_calc(t):  # 5.75–13.45
    t0 = 5.75; cv = vid(cCalc, t, t0, 1.0, 1.08, 7.7); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Hisoblaymiz', None)], y=300, sz=92)
    a = eoc(seg(t, 5.85, 6.15))
    if a > 0:
        box = (80, 1080, 1000, 1680); rowcard(cv, (box[0], box[1] + int(40 * (1 - a)), box[2], box[3] + int(40 * (1 - a))), a, fill=CREAM)
        line_in(cv, t, 6.0, 140, 1150, 'Bir kunlik tushlik', F(IS, 50), GREY)
        line_in(cv, t, 7.0, 940, 1140, '≈ 45 000', F(IX, 66), INK, 'ra')
        line_in(cv, t, 8.9, 140, 1290, 'Oyiga ish kuni', F(IS, 50), GREY)
        line_in(cv, t, 9.3, 940, 1280, '× 22', F(IX, 66), INK, 'ra')
        if t >= 11.0:
            L, d = layer(); d.line([(140, 1400), (940, 1400)], fill=(214, 204, 184), width=4); paste(cv, L, 0, 0, eoc(seg(t, 11.0, 11.2)))
        line_in(cv, t, 11.1, 140, 1450, 'Oyiga', F(IS, 50), GREY)
        line_in(cv, t, 11.8, 940, 1430, '≈ 1 000 000', F(IX, 80), GREEN, 'ra')
        line_in(cv, t, 12.0, 940, 1545, 'soʻm', F(IS, 44), GREEN, 'ra')
    return cv

def s_law(t):  # 13.45–17.8
    t0 = 13.45; cv = vid(cDoc, t, t0, 1.0, 1.06, 4.4); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Soliq kodeksi boʻyicha:', None)], y=300, sz=72)
    a = eoc(seg(t, 13.6, 13.9))
    if a > 0:
        rowcard(cv, (80, 1060 + int(40 * (1 - a)), 1000, 1660 + int(40 * (1 - a))), a, fill=CREAM)
        line_in(cv, t, 14.6, 540, 1150, 'Ish beruvchi bergan', F(IX, 64), INK, 'ma')
        line_in(cv, t, 15.3, 540, 1240, 'ovqat (tushlik)', F(IX, 64), INK, 'ma')
        stamp(cv, t, 16.5, '= DAROMAD', (540, 1430))
        line_in(cv, t, 16.9, 540, 1560, 'xodimning daromadi', F(IB, 48), GREEN, 'ma')
    q = seg(t, 14.0, 14.3)
    if q > 0:
        L, d = layer(); d.text((W / 2, 1760), U('Manba: Soliq kodeksi · buxgalter.uz'), font=F(IM, 32), fill=(255, 255, 255, 220), anchor='mm'); paste(cv, L, 0, 0, q)
    return cv

def s_tax(t):  # 17.8–22.3
    t0 = 17.8; cv = vid(cCash, t, t0, 1.0, 1.06, 4.5); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Undan 12%', None), ('daromad soligʻi', GOLD)], y=280, sz=80)
    a = eoc(seg(t, 18.0, 18.35))
    if a > 0:
        glass(cv, (80, 1040, 1000, 1660), a=a)
        line_in(cv, t, 18.5, 540, 1110, '1 000 000 × 12%', F(IX, 70), (255, 255, 255), 'ma')
        q = seg(t, 20.75, 21.1)
        if q > 0:
            s = backOut(q, 2.0); f = F(IX, int(150 * s)); L, d = layer()
            d.text((W / 2, 1330), '−120 000', font=f, fill=(255, 92, 80), anchor='mm', stroke_width=3, stroke_fill=(120, 20, 16))
            paste(cv, L, 0, 0, min(1, q * 2))
        line_in(cv, t, 19.3, 540, 1550, 'oyligimdan ushlanadi', F(IX, 56), GOLD, 'ma')
        line_in(cv, t, 21.2, 540, 1460, 'soʻm · har oy', F(IB, 52), (255, 255, 255), 'ma')
    return cv

MONTHS = ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyn', 'Iyl', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek']
def s_chart(t):  # 22.3–29.0
    cv = BG.copy(); top_pills(cv)
    head(cv, t, 22.3, [('Oyiga 120 ming…', INK), ('yiliga-chi?', GREEN)], y=300, sz=82)
    chart_grow(cv, t, t0=22.45, t1=24.5, box=(70, 560, 1010, 1260), values=[0.12 * (i + 1) for i in range(12)], labels=MONTHS,
               fmt=lambda v: fmt(v * 1_000_000), tag=U('1 440 000 soʻm'), tag_at=24.55)
    a = eoc(seg(t, 25.0, 25.35))
    if a > 0:
        rowcard(cv, (80, 1380 + int(40 * (1 - a)), 1000, 1660 + int(40 * (1 - a))), a)
        line_in(cv, t, 25.1, 540, 1430, '+ ish beruvchi ustidan yana', F(IS, 46), GREY, 'ma')
        line_in(cv, t, 26.4, 540, 1510, '12% ijtimoiy soliq toʻlaydi', F(IX, 56), INK, 'ma')
    return cv

def s_note(t):  # 29.0–34.8: оговорка
    t0 = 29.0; cv = vid(cAcc, t, t0, 1.0, 1.06, 5.8); cv.alpha_composite(SHADE); cv.alpha_composite(SHADE)
    head(cv, t, t0, [('Lekin bitta', None), ('istisno bor', GOLD)], y=290, sz=80)
    a = eoc(seg(t, 29.1, 29.4))
    if a > 0:
        rowcard(cv, (80, 1060 + int(40 * (1 - a)), 1000, 1560 + int(40 * (1 - a))), a, fill=CREAM)
        line_in(cv, t, 29.2, 540, 1120, 'Agar soliqni ish beruvchi', F(IB, 54), INK, 'ma')
        line_in(cv, t, 30.0, 540, 1200, 'oʻz hisobidan toʻlasa —', F(IB, 54), INK, 'ma')
        line_in(cv, t, 31.3, 540, 1340, 'oylikdan', F(IX, 70), GREEN, 'ma')
        line_in(cv, t, 31.7, 540, 1430, 'ushlanmaydi', F(IX, 70), GREEN, 'ma')
    q = seg(t, 33.3, 33.6)
    if q > 0:
        L, d = layer(); pill(d, 540, 1620, U('Buxgalteringizdan soʻrang'), INK, GOLD, sz=50, h=96, anchor='m')
        paste(cv, L, 0, 40 * (1 - backOut(q)), min(1, q * 2))
    return cv

PAGE = Page([U('Tushligingiz narxiga'), U('qarab qancha ushlanishini'), U('bilmoqchimisiz? Izohga'), U('TUSHLIK deb yozing.')], 'TUSHLIK', size=74)
def s_match(t):  # 34.8–38.4: наезд в «TUSHLIK»
    lt = t - 34.8; z = 1 + 4.5 * (seg(lt, 1.6, 3.5) ** 2.2)
    return PAGE.frame(z, blur=6 * seg(lt, 3.1, 3.6))

JAD = Image.open(f'{D}/tushlik_jadval.jpg').convert('RGBA')
JS = JAD.resize((int(1080 * 0.44), int(1920 * 0.44)), Image.LANCZOS).rotate(-3, expand=True, resample=Image.BICUBIC)
def s_end(t):  # 38.4–49.5
    t0 = 38.4; lt = t - t0
    cv = vid(cEat2, t, t0, 1.04, 1.0, 11.1).filter(ImageFilter.GaussianBlur(14))
    veil = Image.new('RGBA', (W, H), CREAM + (205,)); cv.alpha_composite(veil); top_pills(cv)
    head(cv, t, t0, [('Tushligingizdan', INK), ('qancha ushlanadi?', RED)], y=290, sz=78)
    q = seg(lt, 0.1, 0.45)
    if q > 0:
        s = backOut(q, 1.4); L = JS.resize((max(1, int(JS.width * s)), max(1, int(JS.height * s))), Image.LANCZOS)
        cx, cy = 540, 860
        shadow(cv, (int(cx - L.width / 2), int(cy - L.height / 2), int(cx + L.width / 2), int(cy + L.height / 2)), 30, alpha=int(80 * min(1, q * 2)))
        paste(cv, L, cx - L.width / 2, cy - L.height / 2, min(1, q * 2))
    q = seg(t, 38.3, 38.6)
    if q > 0:
        L, d = layer()
        f1 = F(IX, 62); a1 = U('Izohga '); a2 = 'TUSHLIK'; a3 = U(' deb yozing')
        w1, w2, w3 = f1.getlength(a1), f1.getlength(a2) + 56, f1.getlength(a3); x = (W - w1 - w2 - w3) / 2; y = 1330
        d.text((x, y), a1, font=f1, fill=INK, anchor='lm')
        d.rounded_rectangle((x + w1, y - 52, x + w1 + w2, y + 52), 26, fill=GREEN); d.text((x + w1 + 28, y), a2, font=f1, fill=GOLD, anchor='lm')
        d.text((x + w1 + w2, y), a3, font=f1, fill=INK, anchor='lm')
        paste(cv, L, 0, 30 * (1 - backOut(q)), min(1, q * 2))
    line_in(cv, t, 40.05, 540, 1410, 'jadvalni Direct\'ga yuboramiz', F(IB, 50), GREEN, 'ma')
    q = seg(t, 42.1, 42.4)
    if q > 0:
        L, d = layer(); d.text((W / 2, 1500), U('Manba: Soliq kodeksi · buxgalter.uz'), font=F(IM, 34), fill=GREY, anchor='mm'); paste(cv, L, 0, 0, q)
    q = seg(t, 45.4, 45.75)
    if q > 0:
        L, d = layer(); box = (70, 1580, 1010, 1780); d.rounded_rectangle(box, 40, fill=INK)
        d.text((W / 2, 1645), U('Har kuni ishxonada tushlik qiladigan'), font=F(IS, 42), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, 1715), U('hamkasbingizga yuboring'), font=F(IX, 50), fill=GOLD, anchor='mm')
        paste(cv, L, 0, 40 * (1 - eoc(q)), q)
    return cv

def frame(t):
    if t < 5.75: return s_hook(t)
    if t < 13.45: return s_calc(t)
    if t < 17.8: return s_law(t)
    if t < 22.3: return s_tax(t)
    if t < 29.0: return s_chart(t)
    if t < 34.8: return s_note(t)
    if t < 38.4: return s_match(t)
    return s_end(t)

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
    for a in [0.0, 3.0, 33.3, 38.3, 38.5, 45.4]: add(pop, a, 0.4)
    for a in [7.0, 9.3, 14.6, 18.5, 25.1, 29.2, 31.3]: add(click, a, 0.45)
    add(coin, 11.8, 0.35); add(coin, 20.75, 0.4); add(pop, 16.5, 0.55); add(ok, 24.55, 0.4)
    tt = np.arange(int(.07 * SR)) / SR; tick = np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 70)
    for i in range(12): add(tick, 22.45 + i * 2.05 / 11, 0.1)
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
