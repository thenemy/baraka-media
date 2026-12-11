"""Sindarov — jahon chempioni: soliq 0. Light minimal + FIDE footage. usage: sind.py out.mp4 | sind.py test t1 t2 ..."""
import math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
import baraka_fx as fx
from baraka_fx import F, IB, IS, IM, IX, clamp, seg, eoc, backOut, Clip
import uzlat
D = '/home/claude/sind'; VO = f'{D}/vo2.wav'
SRC = '/mnt/user-data/uploads/94abe136-Moments___Game_13___Salesforce_FIDE_World_Championship_2026.mp4'
LES = '/mnt/user-data/uploads/Baraka Marketing/Our stock/no subs + 1C.mp4'
W, H, FPS = 1080, 1920, 30
LBG = (247, 246, 242); LINK = (34, 38, 46); LGREY = (130, 136, 146); LACC = (26, 84, 62); GOLD = (232, 182, 60); RED = (214, 52, 44)
U = uzlat.uz
def tw(s, f): return f.getlength(s)

# phrases: (screen text, start, end)  — from silencedetect
PH = [("Men oyligimdan 12 % soliq toʻlayman.", 0.0, 2.49),
      ("Jahon chempioni Sindarov esa 1 450 000 $ yutdi…", 2.90, 6.85), ("va soliq toʻlamaydi.", 7.21, 8.53), ("Nega?", 8.85, 9.45),
      ("4,5 yoshida bobosi unga shaxmat oʻrgatgan.", 9.77, 12.23),
      ("Oradan 16 yil oʻtib —", 12.58, 13.87), ("Jeneva, 13-partiya, durang…", 14.11, 16.65), ("va toj.", 16.96, 17.58),
      ("Oʻzbekiston tarixida birinchi marta.", 17.86, 19.75),
      ("Prezident tunda unga qoʻngʻiroq qilib,", 20.10, 21.89), ("«Buyuk xizmatlari uchun» ordeni bilan taqdirladi.", 22.13, 24.53),
      ("Endi soliq.", 24.90, 25.70), ("Javob —", 26.05, 26.48), ("nol.", 26.81, 27.15),
      ("Qonunga koʻra, xalqaro musobaqada sovrinli oʻrin uchun sportchiga bir yoʻla beriladigan pul mukofotidan daromad soligʻi olinmaydi.", 27.46, 34.31),
      ("Oddiy oylikdan esa 12 % ushlanadi.", 34.55, 36.78),
      ("Qaysi daromad soliqdan ozod — buni buxgalter biladi.", 37.04, 39.76),
      ("Izohga «CHEMPION» deb yozing —", 40.09, 41.80), ("soliqdan ozod daromadlar roʻyxatini yuboramiz.", 42.05, 44.56),
      ("Buni shaxmat ishqibozi doʻstingizga yuboring.", 44.77, 46.97)]
TOTAL = 48.3
def P(i, end=False): return PH[i][2 if end else 1]

# ---------- footage ----------
WW, WH = 1000, 905
def mk(ss, avail, need, x0, src=SRC, cw=796, ch=720, y0=0):
    sp = max(1.0, need / avail)
    vf = f"crop={cw}:{ch}:{x0}:{y0},scale={WW}:{WH},setpts={sp:.3f}*PTS"
    return Clip(src, ss, avail, vf, WW, WH)
# (start time in reel, clip)
SHOTS = [(0.0, mk(36.6, 2.0, 2.9, 100)),          # Sindarov face
         (2.9, mk(45.8, 2.4, 4.0, 242)),           # handshake
         (6.9, mk(15.5, 2.5, 2.8, 100)),           # hand on head
         (9.7, mk(27.5, 2.5, 2.9, 150)),           # move + flag
         (12.5, mk(0.0, 2.0, 1.6, 150)),           # Geneva banner
         (14.05, mk(12.0, 3.5, 2.85, 242)),        # hall
         (16.9, mk(45.8, 2.4, 1.0, 242)),          # handshake again (durang… toj)
         (17.8, mk(53.4, 2.8, 2.3, 242)),          # fans flag
         (20.05, mk(56.2, 3.5, 2.0, 0)),           # phones / celebration
         (22.05, mk(48.0, 5.3, 2.8, 242)),         # hug
         (24.85, mk(36.5, 2.0, 2.6, 100)),         # Sindarov face (soliq?)
         (27.4, mk(39.5, 2.5, 3.5, 242)),          # pieces
         (30.9, mk(12.0, 3.5, 3.6, 242)),          # hall
         (34.5, mk(2.0, 2.5, 2.5, 200)),           # arrival
         (37.0, mk(2.0, 9.0, 7.6, 910, LES, 818, 740, 225)),  # Dildora lesson
         (44.7, mk(56.2, 3.5, 3.6, 0))]            # celebration
FIDE = set(range(len(SHOTS))) - {14}
def shot(t):
    i = max(k for k, (s, _) in enumerate(SHOTS) if s <= t); return i, SHOTS[i][0], SHOTS[i][1]

_wm = fx.rounded_mask(WW, WH, 36)
def window(cv, t):
    i, s0, cl = shot(t); im = cl.at(t - s0).convert('RGBA')
    z = 1 + .04 * clamp((t - s0) / 4);
    if z > 1:
        cw, ch = WW / z, WH / z; im = im.transform((WW, WH), Image.EXTENT, ((WW - cw) / 2, (WH - ch) / 2, (WW + cw) / 2, (WH + ch) / 2), Image.BICUBIC)
    im.putalpha(_wm)
    fx.shadow(cv, (40, 445, 1040, 1350), 36, alpha=40)
    cv.alpha_composite(im, (40, 445))
    if i in FIDE:
        d = ImageDraw.Draw(cv); f = F(IS, 24); txt = 'Video: FIDE'; w = tw(txt, f)
        d.rounded_rectangle([1000 - w - 30, 1300, 1020, 1334], 12, fill=(255, 255, 255, 200)); d.text((1005, 1317), txt, font=f, fill=LINK, anchor='rm')
    return i, s0

HEADS = [(0.0, 'Savol', ['Siz 12 % — chempion 0 %?']),
         (2.9, 'Jeneva 2026', ['Mukofot: 1 450 000 $']),
         (7.2, 'Savol', ['Nega soliq yoʻq?']),
         (9.7, 'Tarix', ['4,5 yoshda — bobosi bilan']),
         (12.5, 'Tarix', ['16 yildan soʻng — Jeneva']),
         (17.8, 'Tarix', ['Oʻzbekistonda birinchi marta']),
         (20.05, 'Prezident', ['Tunda — tabrik qoʻngʻirogʻi']),
         (22.05, 'Davlat mukofoti', ['«Buyuk xizmatlari uchun»']),
         (24.85, 'Javob', ['Endi — soliq']),
         (26.81, 'Javob', ['Soliq: 0 soʻm']),
         (34.5, 'Taqqoslang', ['Oddiy oylikdan — 12 %']),
         (37.0, 'Baraka EDU', ['Buni buxgalter biladi']),
         (40.0, 'Baraka EDU', ['Izohga yozing: CHEMPION']),
         (44.7, 'Baraka EDU', ['Kelajagingiz barakasi'])]
def header(cv, t):
    d = ImageDraw.Draw(cv)
    d.text((60, 220), 'BARAKA', font=F(IX, 34), fill=LINK, anchor='lm')
    d.text((60 + tw('BARAKA ', F(IX, 34)), 220), 'NEWS', font=F(IM, 34), fill=LGREY, anchor='lm')
    k = max(j for j, h in enumerate(HEADS) if h[0] <= t); s0, tag, lines = HEADS[k]
    d.text((W - 60, 220), tag, font=F(IS, 30), fill=LACC, anchor='rm')
    d.line([(60, 260), (W - 60, 260)], fill=(225, 223, 216), width=2)
    q = eoc(seg(t, s0, s0 + .3)) if k else 1
    hf = F(IX, 64)
    for li, l in enumerate(lines):
        y = 355 + li * 76 + 20 * (1 - q)
        L = Image.new('RGBA', (W, 100), (0, 0, 0, 0)); ImageDraw.Draw(L).text((60, 50), l, font=hf, fill=LINK + (int(255 * q),), anchor='lm')
        cv.alpha_composite(L, (0, int(y - 50)))

def captions(cv, t):
    cur = None
    for txt, a, b in PH:
        if a - .05 <= t < b + .25: cur = txt
    if not cur: return
    d = ImageDraw.Draw(cv); f = F(IS, 48); words = cur.split(' '); lines = ['']
    for w_ in words:
        if tw((lines[-1] + ' ' + w_).strip(), f) > 920: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    col = LINK
    for i, l in enumerate(lines): d.text((W / 2, 1450 + i * 62), l, font=f, fill=col, anchor='mm')

def chip(cv, cx, cy, text, s, bg=LACC, fg=GOLD, size=64, rot=0):
    if s <= .02: return
    f = F(IX, size); w = int(tw(text, f) + 80); h = size + 46
    C = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(C).rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg)
    ImageDraw.Draw(C).text((w / 2, h / 2), text, font=f, fill=fg, anchor='mm')
    C = C.rotate(rot, expand=True, resample=Image.BICUBIC); C = C.resize((max(1, int(C.width * s)), max(1, int(C.height * s))), Image.LANCZOS)
    fx.shadow(cv, (int(cx - C.width / 2), int(cy - C.height / 2), int(cx + C.width / 2), int(cy + C.height / 2)), h // 2, alpha=50)
    cv.alpha_composite(C, (int(cx - C.width / 2), int(cy - C.height / 2)))

def tax_tag(cv, t, t0, flip, xy=(560, 980)):
    """ценник SOLIQ: 12 % → зачёркивается → 0 soʻm"""
    q = seg(t, t0, t0 + .35)
    if q <= 0: return
    s = backOut(q, 2.2); after = t >= flip; st = eoc(seg(t, flip - .55, flip - .15))
    fb = F(IX, 120); w, h = 560, 320
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=(255, 255, 255, 255))
    d.rounded_rectangle((44, 34, 44 + tw('SOLIQ', F(IB, 34)) + 30, 86), 12, fill=LACC); d.text((59, 40), 'SOLIQ', font=F(IB, 34), fill=GOLD)
    if not after:
        d.text((44, 110), '12 %', font=fb, fill=RED)
        if st > 0: d.line([(40, 250), (40 + 420 * st, 250 - 120 * st)], fill=RED, width=16)
        d.text((46, 270), 'oddiy oylik kabi?', font=F(IS, 32), fill=LGREY)
    else:
        k = backOut(seg(t, flip, flip + .3), 2.4)
        f2 = F(IX, int(120 * max(.2, k))); d.text((44, 110), '0 soʻm', font=f2, fill=LACC)
        d.text((46, 270), 'sport mukofoti — ozod', font=F(IS, 32), fill=LGREY)
    L = L.rotate(-5, expand=True, resample=Image.BICUBIC); L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    fx.shadow(cv, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2), int(xy[0] + L.width / 2), int(xy[1] + L.height / 2)), 40, alpha=70)
    cv.alpha_composite(L, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2)))

def law_card(cv, t, t0, t1):
    a = eoc(seg(t, t0, t0 + .45)) * (1 - seg(t, t1 - .2, t1))
    if a <= 0: return
    box = (90, 560 + int(40 * (1 - a)), 990, 1240 + int(40 * (1 - a)))
    fx.glass(cv, box, tint=150, a=a)
    L = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((50, 60), 'SOLIQ KODEKSI', font=F(IX, 40), fill=LACC); d.text((50, 108), 'daromad soligʻidan ozod:', font=F(IS, 34), fill=LGREY)
    lines = ['xalqaro sport musobaqalarida', 'sovrinli oʻrin uchun sportchiga', 'bir yoʻla beriladigan', 'pul mukofoti']
    for i, l in enumerate(lines):
        qi = eoc(seg(t, t0 + .5 + i * .45, t0 + .9 + i * .45))
        d.text((50 - 30 * (1 - qi), 200 + i * 78), l, font=F(IX, 50), fill=LINK + (int(255 * qi),))
    qc = backOut(seg(t, t0 + 2.8, t0 + 3.1))
    if qc > 0:
        r = 46 * qc; cx, cy = L.width - 110, 110
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(52, 170, 96))
        if qc > .6: d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .38)], fill='white', width=int(r * .22))
    if a < 1: L.putalpha(L.split()[3].point(lambda p: int(p * a)))
    cv.alpha_composite(L, (box[0], box[1]))

def world(t):
    cv = Image.new('RGBA', (W, H), LBG + (255,))
    i, s0 = window(cv, t)
    header(cv, t)
    # hook overlays
    if t < 2.9:
        chip(cv, 330, 900, 'Siz: 12 %', 1 if t < .05 else 1, bg=RED, fg=(255, 255, 255), size=80, rot=-5)
        chip(cv, 740, 1120, 'Chempion: 0 %?', backOut(seg(t, 1.2, 1.5)), size=64, rot=4)
    if 2.9 <= t < 7.0: fx.price_tag(cv, t, 3.3, 'MUKOFOT', '1 450 000 $', 'FIDE, Jeneva 2026', (560, 1120), rot=-6)
    if 7.21 <= t < 8.85: chip(cv, 540, 950, 'Soliq: 0 soʻm?', backOut(seg(t, 7.25, 7.55)), size=80)
    if 8.85 <= t < 9.75: chip(cv, 540, 900, 'NEGA?', backOut(seg(t, 8.85, 9.1)), bg=(255, 255, 255), fg=LINK, size=140)
    if 9.77 <= t < 12.5: chip(cv, 540, 1250, '4,5 yosh', backOut(seg(t, 9.9, 10.2)), size=60)
    if 12.58 <= t < 14.05: chip(cv, 540, 1250, '+16 yil', backOut(seg(t, 12.6, 12.9)), size=60)
    if 16.96 <= t < 17.8: chip(cv, 540, 900, 'TOJ', backOut(seg(t, 16.96, 17.2)), bg=GOLD, fg=LINK, size=110)
    if 17.86 <= t < 20.05: chip(cv, 540, 1250, '19-jahon chempioni', backOut(seg(t, 17.9, 18.2)), size=56)
    if 24.9 <= t < 27.4: tax_tag(cv, t, 24.95, 26.81)
    law_card(cv, t, 27.45, 34.45)
    if 34.55 <= t < 37.0:
        chip(cv, 300, 900, 'Sindarov: 0 %', backOut(seg(t, 34.6, 34.9)), size=58, rot=-4)
        chip(cv, 770, 1080, 'Oylik: 12 %', backOut(seg(t, 35.5, 35.8)), bg=RED, fg=(255, 255, 255), size=58, rot=4)
    if 40.0 <= t < 44.7:
        fx.ui_toggles(cv, t, 40.5, ['Sport mukofoti', 'Meros va hadya', 'OTM kontrakti', 'Omonat foizi'], (140, 560, 940, 1180), dt=.55)
    if 44.7 <= t: chip(cv, 540, 1250, 'Izohga: CHEMPION', backOut(seg(t, 44.8, 45.1)), size=64)
    return cv

def frame(t):
    if False:  # LED hook over the handshake
        _, s0, cl = shot(t); base = cl.at(t).resize((W, H))
        im = fx.led(base, t, -5.2, 11.5, 'CHEMPION', cell=16).convert('RGBA')
        k = seg(t, 1.2, 1.5)
        if k > 0: im = Image.blend(im, world(t), k)
    else: im = world(t)
    if False: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(170 * (1 - (t - 1.5) / .12)))))
    captions(im, t)
    return im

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
        lo = 600 * 2 ** (k * .45); sw += sosfilt(butter(2, [lo, lo * 1.6], 'band', fs=SR, output='sos'), noise) * np.exp(-((tt - .07 * k - .1) / .09) ** 2)
    sw = sw / np.abs(sw).max() * env; add(sw, 2.85, .2)
    L = int(.3 * SR); t6 = np.arange(L) / SR
    thud = (np.sin(2 * np.pi * 70 * t6) + .25 * rng.normal(0, 1, L) * np.exp(-t6 * 50)) * np.exp(-t6 * 13)
    for ts in (0.02, 3.3, 16.96, 24.95, 26.81): add(thud, ts, .3)
    L = int(.06 * SR); t7 = np.arange(L) / SR; click = np.sin(2 * np.pi * 1800 * t7) * np.exp(-t7 * 90)
    for k in range(4): add(click, 40.75 + k * .55, .18)
    wf.write(f'{D}/sfx.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
    _, jg = wf.read('/home/claude/chess/calm.wav'); jg = jg.astype(float) / 32768
    if jg.ndim > 1: jg = jg.mean(1)
    jg = jg / np.abs(jg).max(); jg = np.tile(jg, int(np.ceil(n / len(jg))))[:n]; tl = np.arange(n) / SR
    pad = jg * .13 * np.clip(tl / .3, 0, 1) * np.clip((TOTAL - tl) / 1.2, 0, 1)
    wf.write(f'{D}/pad.wav', SR, (np.clip(pad, -1, 1) * 32767).astype(np.int16))

def render(path):
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', VO, '-i', f'{D}/sfx.wav', '-i', f'{D}/pad.wav', '-filter_complex',
                          f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad=whole_dur={TOTAL}[v];[2:a]aformat=channel_layouts=stereo,aresample=44100[s];[3:a]aformat=channel_layouts=stereo,aresample=44100[m];[v][s][m]amix=inputs=3:normalize=0:duration=first[a]',
                          '-map', '0:v', '-map', '[a]', '-t', str(TOTAL), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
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
