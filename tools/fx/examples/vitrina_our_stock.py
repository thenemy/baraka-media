"""Витрина Baraka FX на наших клипах из Our stock (по референсу «Effect of the Day»).
usage: python3 show.py test t1 t2 ... | python3 show.py out.mp4"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
import uzlat  # noqa
from baraka_fx import *

S = '/mnt/user-data/uploads/Baraka Marketing/Our stock/'
FPS = 30
def V(name, ss, dur, crop, w, h): return Clip(S + name, ss, dur, f'crop={crop},scale={w}:{h}:flags=lanczos', w, h)

# ---- клипы ----
nodir2 = V('webinar nodir-1 (2).mp4', 3.0, 4.1, '607:1080:1250:0', W, H)
dil_card = V('no subs + 1C.mp4', 0.3, 4.1, '793:717:1010:240', 1000, 904)
nodir3 = V('webinar nodir-1 (3).mp4', 5.4, 4.1, '607:1080:930:0', W, H)
onec = V('no subs + 1C.mp4', 13.6, 2.0, '1650:855:135:90', 1000, 518)
plat = V('platform overview(content).MP4', 0.0, 4.1, '576:1024:0:80', 540, 960)
C9 = (360, 640)
cards_src = [
    V('account overview(instagram).MP4', 0.3, 3, '886:1575:0:120', *C9),
    V('platform overview(content).MP4', 1.5, 3, '576:1024:0:80', *C9),
    V('platform video example 1.MP4', 1.8, 3, '576:1024:0:80', *C9),
    V('webinar nodir-1 (2).mp4', 4.0, 3, '607:1080:1250:0', *C9),
    V('platform video example.MP4', 0.0, 3, '576:1024:0:80', *C9),
    V('no subs + 1C.mp4', 0.5, 3, '416:740:1142:225', *C9),          # Дильдора — встанет спереди
    V('course list of modules.mp4', 0.5, 3, '576:1024:672:56', *C9),
    V('platform with video playing.mp4', 0.5, 3, '608:1080:360:0', *C9),
]
dil_full = V('no subs + 1C.mp4', 0.5, 4.5, '416:740:1142:225', W, H)
FRONT = 5

def cream_bg():
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H; d.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(CREAM, CREAM2)) + (255,))
    return im
BG = cream_bg()

def cover_blur(img):
    """фон из того же кадра: растянуть на весь экран и размыть"""
    s = max(W / img.width, H / img.height); b = img.resize((int(img.width * s) + 1, int(img.height * s) + 1))
    b = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H))
    b = b.filter(ImageFilter.GaussianBlur(40)).convert('RGBA'); b.alpha_composite(Image.new('RGBA', (W, H), CREAM + (110,))); return b

def chip(cv, t, s):
    q = eoc(seg(t, 0.05, 0.4))
    if q <= 0: return
    f = F(IB, 40); w = int(f.getlength(s)) + 64; L = Image.new('RGBA', (w, 76), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, 75), 38, fill=(255, 255, 255, 235)); d.text((32, 14), s, font=f, fill=GREEN)
    L.putalpha(L.split()[3].point(lambda p: int(p * q))); cv.alpha_composite(L, ((W - w) // 2, int(110 - 20 * (1 - q))))

def card(cv, img, box, r=48):
    x0, y0, x1, y1 = box; img = img.resize((x1 - x0, y1 - y0), Image.LANCZOS).convert('RGBA')
    shadow(cv, box, r, alpha=80); cv.paste(img, (x0, y0), rounded_mask(x1 - x0, y1 - y0, r))

# ---- сегменты (длительности) ----
SEGS = [('glass', 4.0), ('toggles', 4.0), ('price', 4.0), ('match', 4.0), ('led', 4.0), ('carousel', 7.5)]
STARTS = np.cumsum([0] + [d for _, d in SEGS]).tolist(); TOTAL = STARTS[-1]
PAGE = Page(["Bizning kursda buxgalteriyani noldan", "oʻrganasiz: nazariya, soliq hisobotlari", "va amaliyot. Eng muhimi — 1C dasturida",
             "real hujjatlar bilan ishlaysiz. Har bir", "darsdan keyin — imtihon."], "1C", size=50)
SPIN = 2 * math.pi * 1.25; A_END = -2 * math.pi * FRONT / len(cards_src) - 2 * math.pi

def seg_frame(name, t):
    if name == 'glass':
        cv = nodir2.at(t).convert('RGBA')
        glass_graph(cv, t, 0.9, 3.2, (80, 1060, 1000, 1560), 22, 75, "Kurs progressi")
        chip(cv, t, "/shisha-grafik")
    elif name == 'toggles':
        f = dil_card.at(t); cv = cover_blur(f); card(cv, f, (40, 300, 1040, 1204))
        ui_toggles(cv, t, 0.8, ["Video dars", "Amaliyot", "Imtihon"], (110, 1300, 970, 1700), dt=0.55)
        chip(cv, t, "/ios-tugmalar")
    elif name == 'price':
        z = 1 + 0.32 * eio(seg(t, 0.2, 3.6)); f = nodir3.at(t)
        cw, ch = W / z, H / z; cx, cy = W * 0.52, H * 0.40
        cv = f.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC).convert('RGBA')
        price_tag(cv, t, 1.3, "ECONOM", "165 000 soʻm", "oyiga · Uzum Nasiya, foizsiz", (650, 1330), rot=-6)
        chip(cv, t, "/narx-zoom")
    elif name == 'match':
        tc = 2.15
        if t < tc:
            k = seg(t, 0.3, tc); z = 1 + 26 * k ** 3.2
            cv = PAGE.frame(z, blur=12 * seg(k, 0.82, 1))
        else:
            k = seg(t, tc, tc + 0.5); s = 1.6 - 0.6 * eoc(k)
            cv = BG.copy(); img = onec.at(t - tc).resize((int(1000 * s), int(518 * s)), Image.LANCZOS)
            if k < 1: img = img.filter(ImageFilter.GaussianBlur(10 * (1 - eoc(k))))
            box = (int(W / 2 - img.width / 2), int(H / 2 - img.height / 2)); cv2 = img.convert('RGBA')
            shadow(cv, (box[0], box[1], box[0] + img.width, box[1] + img.height), 30, alpha=80)
            cv.paste(cv2, box, rounded_mask(img.width, img.height, 30))
            q = eoc(seg(t, tc + 0.4, tc + 0.8)); f = F(IX, 96); s2 = "1C amaliyot"
            ImageDraw.Draw(cv).text(((W - f.getlength(s2)) / 2, 1320 + 30 * (1 - q)), s2, font=f, fill=GREEN + (int(255 * q),))
            fl = 1 - seg(t, tc, tc + 0.18)
            if fl > 0: cv.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * fl))))
        chip(cv, t, "/match-cut")
    elif name == 'led':
        base = plat.at(t).resize((W, H), Image.BILINEAR)
        cv = led(base, t, 0.3, 3.7, "AMALIYOT", cell=18).convert('RGBA')
        chip(cv, t, "/led-ekran")
    elif name == 'carousel':
        k = seg(t, 0, 4.2); ang = A_END + SPIN * (1 - eoc(k)) ** 1.0
        fz = seg(t, 4.6, 5.5)
        cards = [(lambda tt, c=c: c.at(tt, loop=True)) for c in cards_src]
        if fz < 1:
            cv = carousel(t, cards, ang, bg=BG, front_zoom=fz)
        else:
            cv = dil_full.at(t - 4.6).convert('RGBA')
            q = eoc(seg(t, 5.7, 6.1)); f = F(IX, 64); f2 = F(IS, 40)
            if q > 0:
                L = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
                d.rounded_rectangle((60, 20, W - 60, 240), 40, fill=(255, 255, 255, 235))
                d.text((110, 52), "Dildora Alixanova", font=f, fill=INK); d.text((112, 150), "18 yil buxgalteriyada · 5 yil ustoz", font=f2, fill=GREEN)
                L.putalpha(L.split()[3].point(lambda p: int(p * q))); cv.alpha_composite(L, (0, int(1460 + 40 * (1 - q))))
        if t < 4.6: chip(cv, t, "/karusel")
    return cv

def frame(T):
    i = max(j for j in range(len(SEGS)) if STARTS[j] <= T); name, _ = SEGS[i]
    return seg_frame(name, T - STARTS[i]).convert('RGB')

# ---- звук ----
SR = 48000
def snd(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
def mix(path):
    K = '/home/claude/ref6/sfx/Synth '; N = int(TOTAL * SR); m = np.zeros((N + 2 * SR, 2))
    def put(name, t, db, pitch=1.0, peak=True):
        s = snd(K + name + '.wav'); s = s / (np.abs(s).max() + 1e-9)
        if pitch != 1: idx = (np.arange(int(len(s) / pitch)) * pitch).astype(int); s = s[np.minimum(idx, len(s) - 1)]
        ref = int(np.argmax(np.abs(s).max(1))) if peak else 0; st = max(0, int(t * SR) - ref)
        s = s[:len(m) - st] * 10 ** (db / 20); m[st:st + len(s)] += s
    st = dict(zip([n for n, _ in SEGS], STARTS))
    for n, t0 in st.items():
        if t0 > 0: put('Whoosh 1', t0, -18)
    put('Riser', st['glass'] + 0.9, -26, peak=False); put('Soft Hit', st['glass'] + 3.2, -18)
    for i in range(3): put('Tick', st['toggles'] + 0.8 + 0.25 + i * 0.55, -14, 1.0 + 0.12 * i)
    put('Pop', st['price'] + 1.35, -12)
    put('Riser', st['match'] + 0.6, -22, peak=False); put('Soft Hit', st['match'] + 2.15, -12)
    put('Air Bed', st['led'], -26, peak=False)
    for i in range(10): put('Tick', st['carousel'] + 0.15 + 4.0 * (1 - (1 - (i + 1) / 11) ** 0.5) * 0.95, -24, 0.9 + 0.04 * i)
    put('Whoosh 3', st['carousel'] + 4.6, -16); put('Soft Hit', st['carousel'] + 5.5, -16)
    pad = snd('/home/claude/chess/calm.wav'); pad = np.concatenate([pad] * (int(N / len(pad)) + 2))[:N] * 0.22
    pad[:SR // 2] *= (np.linspace(0, 1, SR // 2) ** 2)[:, None]; pad[-SR:] *= np.linspace(1, 0, SR)[:, None]
    m[:N] += pad; m = m[:N]; m *= 0.89 / (np.abs(m).max() + 1e-9)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=m.astype(np.float32).tobytes(), check=True)

if __name__ == '__main__':
    if sys.argv[1] == 'test':
        for x in sys.argv[2:]: frame(float(x)).save(f'test_{x}.jpg', quality=88)
    else:
        os.makedirs('fr', exist_ok=True)
        for n in range(int(TOTAL * FPS)): frame(n / FPS).save(f'fr/{n:04d}.jpg', quality=92)
        mix('a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'fr/%04d.jpg', '-i', 'a.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-16:TP=-1.5', '-shortest', sys.argv[1]], check=True)
        print('ok', TOTAL)
