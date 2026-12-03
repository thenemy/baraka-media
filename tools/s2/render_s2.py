"""Sindarov: 1 partiya = 147 yillik oylik. Light minimal style. usage: render_s2.py out.mp4 | render_s2.py test t1 t2 ..."""
import math, subprocess, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/demo')
import uzlat  # patches PIL text for oʻ gʻ ʼ

D = '/home/claude/s2'; VO = f'{D}/vo_t.wav'
W, H, FPS = 1080, 1920, 30
IP = '/usr/share/fonts/opentype/inter/'
_fc = {}
def NF(s, w='Bold'):
    k = (s, w)
    if k not in _fc: _fc[k] = ImageFont.truetype(f'{IP}Inter-{w}.otf', s)
    return _fc[k]
def tw(t, f): b = f.getbbox(t); return b[2] - b[0]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eoc(x): x = clamp(x); return 1 - (1 - x) ** 3
def backOut(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def rr(d, box, r, fill=None, outline=None, w=0): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)

LBG = (247, 246, 242); INK = (34, 38, 46); GREY = (130, 136, 146); ACC = (26, 84, 62); GOLD = (232, 182, 60)
RED = (214, 52, 44); WHITE = (255, 255, 255); LINE = (225, 223, 216)

# phrase: (caption text, key, start, end)  -- times from silencedetect on vo_t.wav
PH = [
 ("Sindarov bitta partiyani yutsa, eng kam oylikda 147 yil ishlaganchalik pul oladi", 'h0', 0.00, 5.58),
 ("Hozir Jenevada jahon chempionligi uchun o'yin ketyapti", 'jen', 6.02, 8.98),
 ("Mukofot jamg'armasi — 2,5 million dollar", 'muk', 9.33, 11.95),
 ("Qoidasi oddiy", 'qoi', 12.43, 13.16),
 ("Har bir yutilgan partiya — 200 000 dollar", 'har', 13.51, 15.92),
 ("Qolgan pul ikkalasiga teng bo'linadi", 'qol', 16.34, 18.23),
 ("200 000 dollar — bu taxminan 2 milliard 400 million so'm", 'mon', 18.62, 22.52),
 ("Eng kam oylik — 1 360 000 so'm", 'eng', 22.94, 25.55),
 ("Bo'lamiz", 'bol', 26.02, 26.52),
 ("1 760 oy, ya'ni 147 yil", 'oy', 26.91, 30.39),
 ("Sindarov allaqachon ikki partiyani yutdi", 'sin', 30.81, 33.14),
 ("Hisob — 4 : 2", 'his', 33.42, 34.69),
 ("Demak, faqat g'alabalar uchun — 400 000 dollar", 'dem', 34.90, 37.68),
 ("Pul — bu hisob-kitob", 'pul', 38.10, 39.62),
 ("Hisob-kitobni o'rganish esa uzoq emas", 'hio', 39.91, 41.87),
 ("Biz ikki oyda noldan buxgalteriya va 1C ni o'rgatamiz", 'kur', 42.10, 45.65),
 ("Bu hisobni shaxmat yaxshi ko'radigan do'stingizga yuboring", 'yub', 45.92, 48.61),
 ("Izohga «SOAT» deb yozing", 'izo', 48.97, 50.47),
 ("Bir soatingiz qancha turishini hisoblaydigan jadvalni yuboramiz", 'tab', 50.76, 53.79),
]
K = {p[1]: i for i, p in enumerate(PH)}
def T(k, end=False): return PH[K[k]][3 if end else 2]
VO_END = PH[-1][3]; TOTAL = round(VO_END + 1.2, 2)
YIL147 = 28.65  # "ya'ni 147 yil" starts

# shots: (start, kind, arg)  kind: 'fr' (frames dir) | 'calc' | 'dem' | 'cta'
SHOTS = [(0.0, 'fr', 'h0'), (2.8, 'fr', 'h1'), (T('jen') - .12, 'fr', 'jen'), (T('muk') - .12, 'fr', 'muk'),
         (T('qoi') - .12, 'fr', 'qoi'), (T('har') - .12, 'fr', 'har'), (T('qol') - .12, 'fr', 'qol'),
         (T('mon') - .12, 'fr', 'mon'), (T('eng') - .12, 'calc', None), (T('sin') - .12, 'fr', 'sin'),
         (T('his') - .12, 'fr', 'his'), (T('dem') - .12, 'dem', None), (T('pul') - .12, 'fr', 'pul'),
         (T('hio') - .12, 'fr', 'les'), (T('yub') - .12, 'fr', 'yub'), (T('izo') - .12, 'cta', None)]
FIDE = {'h0', 'h1', 'jen', 'muk', 'qoi', 'har', 'qol', 'sin', 'his', 'pul', 'yub'}
FR = {k: sorted(glob.glob(f'{D}/fr_{k}/*.jpg')) for k in ('h0', 'h1', 'jen', 'muk', 'qoi', 'har', 'qol', 'mon', 'sin', 'his', 'pul', 'les', 'yub')}
def shot_at(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t); return i, SHOTS[i]

HEADS = [('jen', 'Jeneva', 'Jahon chempionati: Sindarov — Gukesh'), ('muk', 'FIDE', 'Mukofot jamgʻarmasi: 2 500 000 $'),
         ('har', 'FIDE qoidasi', '1 gʻalaba = 200 000 $'), ('qol', 'FIDE qoidasi', 'Qolgan pul — teng ikkiga'),
         ('mon', 'Hisob', '200 000 $ ≈ 2,4 mlrd soʻm'), ('eng', 'Hisob', 'Eng kam oylikda — necha yil?'),
         ('sin', 'Hisob', 'Sindarov 4 : 2 Gukesh'), ('dem', 'Hisob', 'Faqat gʻalabalar uchun'),
         ('pul', 'Xulosa', 'Pul — bu hisob-kitob'), ('hio', 'Baraka EDU', '2 oyda buxgalteriya va 1C'),
         ('yub', 'Baraka EDU', 'Shaxmat ishqibozi doʻstingizga yuboring'), ('izo', 'Baraka EDU', 'Izohga yozing: SOAT')]

WX, WY, WW, WH = 40, 445, 1000, 905
_wmask = Image.new('L', (WW, WH), 0); ImageDraw.Draw(_wmask).rounded_rectangle([0, 0, WW - 1, WH - 1], 36, fill=255)
_shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(_shadow).rounded_rectangle([WX + 6, WY + 11, WX + WW + 6, WY + WH + 11], 36, fill=(0, 0, 0, 28))
def win(cv, im, zoom=1.0):
    if zoom > 1.001:
        a = 1 / zoom; cx, cy = WW / 2, WH / 2
        im = im.transform((WW, WH), Image.AFFINE, (a, 0, cx - a * cx, 0, a, cy - a * cy), resample=Image.BICUBIC)
    im = im.copy(); im.putalpha(_wmask); cv.alpha_composite(_shadow); cv.alpha_composite(im, (WX, WY))
def card_bg():
    C = Image.new('RGBA', (WW, WH), WHITE + (255,)); return C, ImageDraw.Draw(C)

def pill(d, cx, cy, text, f, bg, fg, s=1.0, padx=44, pady=26):
    if s <= .02: return
    w = tw(text, f) + 2 * padx; h = f.size + 2 * pady
    w2, h2 = w * s, h * s
    rr(d, [cx - w2 / 2, cy - h2 / 2, cx + w2 / 2, cy + h2 / 2], h2 / 2, fill=bg)
    if s > .6: d.text((cx, cy), text, font=f, fill=fg, anchor='mm')

def num_counter(v): return f"{int(v):,}".replace(',', ' ')

def calc_card(t):
    C, d = card_bg()
    d.text((70, 90), 'Hisob-kitob', font=NF(44, 'SemiBold'), fill=GREY, anchor='lm')
    # line 1: 2 400 000 000 so'm
    a1 = eoc(seg(t, T('eng') - .1, T('eng') + .3))
    d.text((WW - 80, 230 + 30 * (1 - a1)), '2 400 000 000 soʻm', font=NF(76, 'ExtraBold'), fill=INK + (int(255 * a1),), anchor='rm')
    a2 = eoc(seg(t, T('eng') + .9, T('eng') + 1.3))
    d.text((90, 360), '÷', font=NF(90, 'ExtraBold'), fill=ACC + (int(255 * a2),), anchor='lm')
    d.text((WW - 80, 360 + 30 * (1 - a2)), '1 360 000 soʻm', font=NF(76, 'ExtraBold'), fill=INK + (int(255 * a2),), anchor='rm')
    d.text((WW - 80, 425), 'eng kam oylik', font=NF(34, 'Medium'), fill=GREY + (int(255 * a2),), anchor='rm')
    lk = eoc(seg(t, T('bol'), T('bol') + .45))
    if lk > 0: d.line([(80, 485), (80 + (WW - 160) * lk, 485)], fill=INK, width=6)
    a3 = eoc(seg(t, T('oy') - .05, T('oy') + .3))
    d.text((WW - 80, 580 + 30 * (1 - a3)), '= 1 760 oy', font=NF(84, 'ExtraBold'), fill=INK + (int(255 * a3),), anchor='rm')
    q = seg(t, YIL147 - .05, YIL147 + .4)
    if q > 0:
        s = backOut(q)
        pill(d, WW / 2, 760, '= 147 yil', NF(120, 'Black'), ACC, GOLD, s, padx=60, pady=30)
        rk = seg(t, YIL147, YIL147 + .7)
        if 0 < rk < 1:
            r = 220 + 260 * eoc(rk); d.ellipse([WW / 2 - r, 760 - r * .45, WW / 2 + r, 760 + r * .45], outline=ACC + (int(180 * (1 - rk)),), width=6)
    return C

def dem_card(t):
    C, d = card_bg()
    d.text((70, 90), 'Sindarovning gʻalabalari', font=NF(44, 'SemiBold'), fill=GREY, anchor='lm')
    t0 = T('dem')
    for j in range(2):
        q = backOut(seg(t, t0 + .1 + j * .35, t0 + .5 + j * .35))
        if q > 0:
            cx = 300 + j * 400; cy = 330
            pill(d, cx, cy, f'{j + 5}-partiya', NF(56, 'Bold'), (236, 243, 238), ACC, q)
            if q > .6: d.text((cx, cy + 110), '+200 000 $', font=NF(64, 'ExtraBold'), fill=INK, anchor='mm')
    lk = eoc(seg(t, t0 + 1.1, t0 + 1.5))
    if lk > 0: d.line([(80, 560), (80 + (WW - 160) * lk, 560)], fill=INK, width=6)
    q = seg(t, 36.25, 36.7)
    if q > 0:
        pill(d, WW / 2, 720, '= 400 000 $', NF(120, 'Black'), ACC, GOLD, backOut(q), padx=60, pady=30)
    return C

def cta_card(t):
    C, d = card_bg()
    q = backOut(seg(t, T('izo') - .1, T('izo') + .3))
    d.text((WW / 2, 120), 'Izohga yozing', font=NF(54, 'SemiBold'), fill=GREY, anchor='mm')
    pill(d, WW / 2, 260, 'SOAT', NF(130, 'Black'), ACC, GOLD, q, padx=80, pady=34)
    k = eoc(seg(t, T('tab') - .1, T('tab') + .4))
    if k > 0:
        y0 = 430 + 40 * (1 - k); al = int(255 * k)
        rr(d, [80, y0, WW - 80, y0 + 400], 24, fill=(246, 245, 240, al), outline=LINE + (al,), w=3)
        rows = [('Oyligingiz', '… soʻm'), ('Oyiga ish soati', '… soat'), ('1 soatingiz', '? soʻm')]
        for i, (a, b) in enumerate(rows):
            y = y0 + 75 + i * 125
            if i: d.line([(110, y - 62), (WW - 110, y - 62)], fill=LINE + (al,), width=2)
            last = i == 2
            d.text((120, y), a, font=NF(50, 'Bold' if last else 'Medium'), fill=(ACC if last else INK) + (al,), anchor='lm')
            d.text((WW - 120, y), b, font=NF(50, 'ExtraBold'), fill=(ACC if last else GREY) + (al,), anchor='rm')
    return C

def header(cv, t):
    d = ImageDraw.Draw(cv)
    d.text((60, 220), 'BARAKA', font=NF(34, 'Black'), fill=INK, anchor='lm')
    d.text((60 + tw('BARAKA', NF(34, 'Black')) + 10, 220), 'EDU', font=NF(34, 'Medium'), fill=GREY, anchor='lm')
    d.line([(60, 260), (W - 60, 260)], fill=LINE, width=2)
    if t < T('jen') - .12:  # hook
        f = NF(80, 'ExtraBold'); q = eoc(seg(t, 0, .25))
        d.text((60, 305 + 14 * (1 - q)), '1 partiya =', font=f, fill=INK, anchor='lm')
        d.text((60, 388 + 14 * (1 - q)), '147 yillik oylik', font=f, fill=ACC, anchor='lm')
        d.text((W - 60, 220), 'Jahon chempionati', font=NF(30, 'SemiBold'), fill=ACC, anchor='rm')
        return
    tag, head = None, None
    for k, tg, hd in HEADS:
        if t >= T(k) - .12: tag, head = tg, hd
    if tag: d.text((W - 60, 220), tag, font=NF(30, 'SemiBold'), fill=ACC, anchor='rm')
    if head:
        import re as _re
        head = _re.sub(r'(?<=\d) (?=\d)', '\u00a0', head).replace(' $', '\u00a0$')
        hf = NF(60, 'ExtraBold'); lines = ['']
        for w_ in head.split(' '):
            if tw((lines[-1] + ' ' + w_).strip(), hf) > 960: lines.append(w_)
            else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        y0 = 350 - 36 * (len(lines) - 1)
        for i, l in enumerate(lines): d.text((60, y0 + i * 72), l, font=hf, fill=INK, anchor='lm')

def captions(cv, t):
    cur = None
    for txt, k, a, b in PH:
        if a - .05 <= t < b + .25: cur = txt
    if not cur: return
    import re as _re
    cur = _re.sub(r'(?<=\d) (?=\d)', '\u00a0', cur)
    d = ImageDraw.Draw(cv); f = NF(48, 'SemiBold'); lines = ['']
    for w_ in cur.split(' '):
        if tw((lines[-1] + ' ' + w_).strip(), f) > 920: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    for i, l in enumerate(lines): d.text((W / 2, 1440 + i * 62), l, font=f, fill=INK, anchor='mm')

def frame(t):
    cv = Image.new('RGBA', (W, H), LBG + (255,))
    i, (st, kind, arg) = shot_at(t)
    nxt = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    if kind == 'fr':
        fr = FR[arg]; im = Image.open(fr[min(len(fr) - 1, int((t - st) * 30))]).convert('RGBA')
        z = 1 + .06 * seg(t, st, nxt)
        if arg == 'h0': z = 1 + .08 * seg(t, 0, 2.8)
        win(cv, im, z)
        d = ImageDraw.Draw(cv)
        if arg in FIDE:
            f = NF(24, 'SemiBold'); txt = 'Video: FIDE'; ww = tw(txt, f)
            rr(d, [WX + WW - ww - 60, WY + WH - 56, WX + WW - 20, WY + WH - 20], 18, fill=(255, 255, 255, 210)); d.text((WX + WW - 40, WY + WH - 38), txt, font=f, fill=INK, anchor='rm')
        if arg == 'har':
            pill(d, W / 2, WY + 120, '1 gʻalaba = 200 000 $', NF(64, 'ExtraBold'), ACC, GOLD, backOut(seg(t, 14.2, 14.6)))
        if arg == 'mon':
            k = eoc(seg(t, 20.0, 22.3)); v = round(2.4e9 * k / 1e6) * 1e6
            pill(d, W / 2, WY + WH - 130, f'{num_counter(v)} soʻm', NF(70, 'ExtraBold'), WHITE, INK, backOut(seg(t, 19.6, 20.0)))
        if arg == 'muk':
            k = eoc(seg(t, 10.0, 11.4))
            pill(d, W / 2, WY + 120, f'{num_counter(round(2.5e6 * k / 1e4) * 1e4)} $', NF(72, 'ExtraBold'), ACC, GOLD, backOut(seg(t, 9.6, 10.0)))
    else:
        C = {'calc': calc_card, 'dem': dem_card, 'cta': cta_card}[kind](t)
        win(cv, C, 1 + .02 * seg(t, st, nxt))
    if i > 0 and t - st < .1:
        cv.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(150 * (1 - (t - st) / .1)))))
    header(cv, t); captions(cv, t)
    return cv

def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter, sosfilt
    SR = 44100; n = int(SR * TOTAL); out = np.zeros(n); rng = np.random.default_rng(7)
    def add(sig, ts, g):
        i = int(ts * SR); m = min(len(sig), n - i)
        if m > 0: out[i:i + m] += sig[:m] * g
    L = int(.7 * SR); tt = np.arange(L) / SR; noise = rng.normal(0, 1, L); sw = np.zeros(L)
    env = np.sin(np.pi * np.clip(tt / .7, 0, 1)) ** 2 * np.exp(-tt * 1.5)
    for k in range(8):
        lo = 600 * 2 ** (k * .45); sos = butter(2, [lo, lo * 1.6], 'band', fs=SR, output='sos')
        sw += sosfilt(sos, noise) * np.exp(-((tt - .07 * k - .1) / .09) ** 2)
    sig = sw / np.abs(sw).max() * env; add(sig / np.abs(sig).max(), .0, .28)
    L = int(.3 * SR); t6 = np.arange(L) / SR
    thud = (np.sin(2 * np.pi * 70 * t6) + .25 * rng.normal(0, 1, L) * np.exp(-t6 * 50)) * np.exp(-t6 * 13)
    for ts, g in ((YIL147, .32), (T('his'), .22), (36.25, .26), (T('izo'), .2)): add(thud, ts, g)
    wf.write(f'{D}/sfx.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
    _, jg = wf.read('/home/claude/chess/calm.wav'); jg = jg.astype(float) / 32768
    if jg.ndim > 1: jg = jg.mean(1)
    jg = jg / np.abs(jg).max()
    while len(jg) < n: jg = np.concatenate([jg, jg])
    tl = np.arange(n) / SR
    pad = jg[:n] * .14 * np.clip(tl / .3, 0, 1) * np.clip((TOTAL - tl) / 1.2, 0, 1)
    wf.write(f'{D}/pad.wav', SR, (np.clip(pad, -1, 1) * 32767).astype(np.int16))

def render(path):
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', VO, '-i', f'{D}/sfx.wav', '-i', f'{D}/pad.wav', '-filter_complex',
                          f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad=whole_dur={TOTAL}[v];[2:a]aformat=channel_layouts=stereo,aresample=44100[s];[3:a]aformat=channel_layouts=stereo,aresample=44100[m];[v][s][m]amix=inputs=3:normalize=0:duration=first[a]',
                          '-map', '0:v', '-map', '[a]', '-t', str(TOTAL), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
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
