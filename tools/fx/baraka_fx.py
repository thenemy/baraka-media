"""Baraka FX pack — эффекты поверх реального видео (по референсу «Effect of the Day», 02.12.2026).
Все функции рисуют на RGBA-кадре cv (1080×1920) по времени t (секунды). Светлый стиль Baraka.

  glass_graph(cv, t, t0, t1, box, v0, v1, label)        — матовое стекло + растущий график и процент
  ui_toggles(cv, t, t0, items, box, dt=0.5)              — карточка iOS, переключатели включаются по одному
  price_tag(cv, t, t0, top, big, small, xy, rot=-6)      — ценник-стикер с «попом»
  match_cut_page(t, z, lines, word, ...)  -> RGBA кадр   — страница текста, наезд в выделенное слово
  led(base_rgb, t, t0, t1, text, cell=18)  -> RGB кадр   — LED-табло из видео + текст, «продавливается» через экран
  carousel(t, cards, spin, settle_idx, ...) -> RGBA кадр — 3D-карусель карточек-видео (наша «карусель»)
  Clip(path, ss, dur, vf)                                — кадры клипа по времени: clip.at(t)
"""
import math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
CREAM, CREAM2 = (251, 246, 236), (243, 228, 208)
INK = (32, 38, 46); GREEN = (26, 84, 62); GREEN2 = (46, 160, 96); GOLD = (232, 182, 60); RED = (214, 52, 44); GREY = (120, 124, 130)
IB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; IS = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
IM = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'; IX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
_fc = {}
def F(path, sz):
    k = (path, sz)
    if k not in _fc:
        try: _fc[k] = ImageFont.truetype(path, sz)
        except OSError: _fc[k] = ImageFont.truetype(IB, sz)
    return _fc[k]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eoc(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def sine(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def backOut(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

# ---------------- клипы ----------------
class Clip:
    """Кадры клипа (30 fps) после ffmpeg-фильтра vf; at(t) держит последний кадр."""
    def __init__(self, path, ss, dur, vf, w, h, fps=30):
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', path, '-vf', f'{vf},fps={fps}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        n = len(raw) // (w * h * 3); self.a = np.frombuffer(raw, np.uint8)[:n * w * h * 3].reshape(n, h, w, 3); self.fps = fps
        self.n, self.w, self.h = n, w, h
    def at(self, t, loop=False):
        i = int(t * self.fps); i = i % self.n if loop else min(max(i, 0), self.n - 1)
        return Image.fromarray(self.a[i])

def rounded_mask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m

def shadow(cv, box, r=40, off=(0, 24), blur=40, alpha=70):
    x0, y0, x1, y1 = box; pad = blur * 2
    s = Image.new('RGBA', (x1 - x0 + pad * 2, y1 - y0 + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), r, fill=(40, 30, 20, alpha))
    cv.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)), (x0 - pad + off[0], y0 - pad + off[1]))

def glass(cv, box, r=44, tint=34, blur=22, a=1.0):
    """матовое стекло: размытый фон под карточкой + белая вуаль + светлая кромка + блик"""
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0
    reg = cv.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(blur))
    veil = Image.new('RGBA', (w, h), (255, 255, 255, tint)); reg.alpha_composite(veil)
    g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for i in range(h // 2):
        gd.line((0, i, w, i), fill=(255, 255, 255, int(40 * (1 - i / (h / 2)) ** 2)))
    reg.alpha_composite(g)
    ImageDraw.Draw(reg).rounded_rectangle((1, 1, w - 2, h - 2), r, outline=(255, 255, 255, 150), width=3)
    m = rounded_mask(w, h, r)
    if a < 1: m = m.point(lambda p: int(p * a))
    shadow(cv, (x0, y0, x1, y1), r, alpha=int(45 * a))
    cv.paste(reg, (x0, y0), m)

# ---------------- 1. стекло + график ----------------
def glass_graph(cv, t, t0, t1, box, v0, v1, label, appear=0.45):
    a = eoc(seg(t, t0 - appear, t0))
    if a <= 0: return
    x0, y0, x1, y1 = box; dy = int(50 * (1 - a)); bx = (x0, y0 + dy, x1, y1 + dy)
    glass(cv, bx, a=a)
    w, h = x1 - x0, y1 - y0; L = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    k = eio(seg(t, t0, t1)); v = v0 + (v1 - v0) * k
    d.text((70, 70), label.upper(), font=F(IB, 60), fill=(255, 255, 255, 235))
    s = f"{v:.0f}%"; f = F(IX, 150); d.text((w * 2 - 70 - f.getlength(s), 30), s, font=f, fill=(255, 255, 255, 255))
    # кривая роста
    gx0, gx1, gy0, gy1 = 70, w * 2 - 70, 230, h * 2 - 70
    n = 60; pts = []
    for i in range(int(n * k) + 1):
        u = i / n; yv = v0 + (v1 - v0) * (u ** 1.6) + 4 * math.sin(u * 9) * (1 - u)
        pts.append((gx0 + (gx1 - gx0) * u, gy1 - (gy1 - gy0) * yv / 100))
    if len(pts) > 1:
        fill = Image.new('RGBA', L.size, (0, 0, 0, 0))
        ImageDraw.Draw(fill).polygon(pts + [(pts[-1][0], gy1), (pts[0][0], gy1)], fill=GREEN2 + (70,)); L.alpha_composite(fill)
        glow = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).line(pts, fill=(120, 255, 160, 160), width=26, joint='curve')
        L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
        d.line(pts, fill=(140, 255, 170, 255), width=12, joint='curve')
        hx, hy = pts[-1]; d.ellipse((hx - 18, hy - 18, hx + 18, hy + 18), fill=(255, 255, 255, 255))
    L = L.resize((w, h), Image.LANCZOS)
    if a < 1: L.putalpha(L.split()[3].point(lambda p: int(p * a)))
    cv.alpha_composite(L, (x0, y0 + dy))

# ---------------- 2. переключатели iOS ----------------
def ui_toggles(cv, t, t0, items, box, dt=0.5, appear=0.4):
    """возвращает список моментов включения (для звука)"""
    a = backOut(seg(t, t0 - appear, t0), 1.2)
    times = [t0 + 0.25 + i * dt for i in range(len(items))]
    if a <= 0: return times
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    L = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 64, fill=(255, 255, 255, 250))
    rh = h * 2 / len(items)
    for i, s in enumerate(items):
        y = i * rh
        if i: d.line((60, y, w * 2 - 60, y), fill=(230, 230, 230, 255), width=3)
        d.text((60, y + rh / 2 - 34), s, font=F(IS, 62), fill=INK)
        q = eoc(seg(t, times[i], times[i] + 0.22))
        tw, th = 200, 116; tx = w * 2 - 60 - tw; ty = y + rh / 2 - th / 2
        col = tuple(int(c0 + (c1 - c0) * q) for c0, c1 in zip((226, 226, 228), (52, 199, 89)))
        d.rounded_rectangle((tx, ty, tx + tw, ty + th), th / 2, fill=col)
        kx = tx + 8 + (tw - th) * q
        d.ellipse((kx, ty + 8, kx + th - 16, ty + th - 8), fill=(255, 255, 255), outline=(210, 210, 210), width=2)
    L = L.resize((w, h), Image.LANCZOS)
    s = 0.85 + 0.15 * a; L = L.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    al = clamp(a * 1.5); L.putalpha(L.split()[3].point(lambda p: int(p * al)))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    shadow(cv, (int(cx - L.width / 2), int(cy - L.height / 2), int(cx + L.width / 2), int(cy + L.height / 2)), 30, alpha=int(60 * al))
    cv.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))
    return times

# ---------------- 3. ценник ----------------
def price_tag(cv, t, t0, top, big, small, xy, rot=-6):
    q = seg(t, t0, t0 + 0.35)
    if q <= 0: return
    s = backOut(q, 2.2)
    fb = F(IX, 92); fs = F(IS, 34)
    w = int(max(fb.getlength(big), fs.getlength(small), F(IB, 30).getlength(top)) + 90); h = 250
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=(255, 255, 255, 255))
    d.rounded_rectangle((44, 34, 44 + F(IB, 30).getlength(top) + 28, 80), 12, fill=GREEN)
    d.text((58, 38), top, font=F(IB, 30), fill=GOLD)
    d.text((44, 92), big, font=fb, fill=RED)
    d.text((46, 196), small, font=fs, fill=GREY)
    L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    sh = Image.new('RGBA', (L.width + 120, L.height + 120), (0, 0, 0, 0))
    sh.paste((30, 20, 10, 90), (60, 80), L.split()[3]); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)), (int(xy[0] - L.width / 2 - 60), int(xy[1] - L.height / 2 - 60)))
    cv.alpha_composite(L, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2)))

# ---------------- 4. match cut: страница текста → наезд в слово ----------------
class Page:
    def __init__(self, lines, word, size=54):
        self.S = 2; f = F(IS, size * self.S); fw = F(IB, size * self.S)
        lh = int(size * 1.55 * self.S); pw = int(W * self.S * 1.0); ph = int(lh * (len(lines) + 2))
        im = Image.new('RGB', (pw, ph), CREAM); d = ImageDraw.Draw(im)
        y = lh; self.word_c = None
        for ln in lines:
            x = 70 * self.S
            for wd in ln.split(' '):
                ww = f.getlength(wd + ' ')
                if wd.strip('.,') == word:
                    tw = fw.getlength(wd)
                    d.rounded_rectangle((x - 14 * self.S, y - 6 * self.S, x + tw + 14 * self.S, y + size * 1.25 * self.S), 10 * self.S, fill=GREEN)
                    d.text((x, y), wd, font=fw, fill=GOLD); self.word_c = (x + tw / 2, y + size * 0.6 * self.S); ww = fw.getlength(wd + ' ')
                else:
                    d.text((x, y), wd, font=f, fill=(70, 74, 80))
                x += ww
            y += lh
        self.im = im
    def frame(self, z, blur=0):
        """z — масштаб (1 = вся ширина страницы); наезд в центр слова"""
        cx, cy = self.word_c; vw = self.im.width / z; vh = vw * H / W
        # до наезда смотрим на страницу целиком, потом центр смещается к слову
        k = clamp((z - 1) / 2.0)
        px = self.im.width / 2 + (cx - self.im.width / 2) * k; py = self.im.height / 2 + (cy - self.im.height / 2) * k
        box = (px - vw / 2, py - vh / 2, px + vw / 2, py + vh / 2)
        fr = self.im.transform((W, H), Image.EXTENT, box, Image.BICUBIC, fillcolor=CREAM)
        if blur > 0.3: fr = fr.filter(ImageFilter.GaussianBlur(blur))
        return fr.convert('RGBA')

# ---------------- 5. LED-табло ----------------
def _dot(cell):
    yy, xx = np.mgrid[0:cell, 0:cell].astype(np.float32); c = (cell - 1) / 2
    return np.clip(1 - (np.hypot(xx - c, yy - c) / (cell * 0.42)) ** 4, 0, 1)
def led(base, t, t0, t1, text, cell=18, color=(255, 196, 70), font=IX):
    gw, gh = W // cell, H // cell
    lum = np.asarray(base.convert('L').resize((gw, gh), Image.BILINEAR)).astype(np.float32) / 255 * 0.55
    k = seg(t, t0, t1); s = 0.35 + 3.2 * k ** 2.2; fade = 1 - seg(k, 0.75, 1)
    tm = Image.new('L', (gw, gh), 0); f = F(font, max(4, int(gw * 0.26 * s)))
    tw = f.getlength(text); ImageDraw.Draw(tm).text(((gw - tw) / 2, gh / 2 - f.size * 0.62), text, font=f, fill=255)
    tmv = np.asarray(tm).astype(np.float32) / 255 * fade
    v = np.clip(lum * (1 - tmv * 0.6) + tmv, 0, 1)
    flick = 0.92 + 0.08 * math.sin(t * 37)
    big = np.kron(v, np.ones((cell, cell), np.float32)) * np.tile(_dot(cell), (gh, gw)) * flick
    big = np.pad(big, ((0, H - big.shape[0]), (0, W - big.shape[1])))
    rgb = np.clip(big[..., None] * np.array(color, np.float32) * 1.15 + 6, 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb); glow = im.filter(ImageFilter.GaussianBlur(10))
    return Image.blend(im, Image.fromarray(np.clip(np.asarray(im).astype(np.int16) + np.asarray(glow) // 2, 0, 255).astype(np.uint8)), 0.7)

# ---------------- 6. 3D-карусель ----------------
def coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()

def carousel(t, cards, angle, R=640, D=2050, f=1500, cw=430, ch=764, cy=980, tilt=0.10, bg=None, front_zoom=0.0):
    """cards — список функций t->PIL RGB (кадр карточки 9:16); angle — поворот карусели (рад).
    Карусель стоит в плоскости XZ, камера чуть сверху (tilt). front_zoom 0..1 — карточка спереди вырастает на весь экран."""
    cv = (bg.copy() if bg is not None else Image.new('RGBA', (W, H), CREAM + (255,)))
    n = len(cards); items = []
    for i in range(n):
        a = angle + 2 * math.pi * i / n
        X, Z = R * math.sin(a), R * math.cos(a)
        ux, uz = math.cos(a), -math.sin(a)                     # горизонталь карточки (касательная)
        corners3 = [(X - ux * cw / 2, -ch / 2, Z - uz * cw / 2), (X + ux * cw / 2, -ch / 2, Z + uz * cw / 2),
                    (X + ux * cw / 2, ch / 2, Z + uz * cw / 2), (X - ux * cw / 2, ch / 2, Z - uz * cw / 2)]
        def P(p):
            x, y, z = p; yy = y + z * math.sin(tilt)
            s = f / (D - z); return (W / 2 + x * s, cy + yy * s)
        q = [P(c) for c in corners3]
        items.append((Z, i, q, math.cos(a)))
    items.sort(key=lambda it: it[0])
    for Z, i, q, facing in items:
        depth = (Z + R) / (2 * R)                              # 0 сзади … 1 спереди
        if front_zoom > 0 and facing > 0.98:
            # фронтальная карточка растёт до полного экрана
            k = eio(front_zoom); tq = [(0, 0), (W, 0), (W, H), (0, H)]
            q = [(a0 + (b0 - a0) * k, a1 + (b1 - a1) * k) for (a0, a1), (b0, b1) in zip(q, tq)]
        img = cards[i](t).convert('RGBA')
        if facing < 0: img = img.transpose(Image.FLIP_LEFT_RIGHT)
        r = int(img.width * 0.06); img.putalpha(rounded_mask(img.width, img.height, r))
        dark = 0.45 + 0.55 * depth
        if dark < 1:
            arr = np.asarray(img).astype(np.float32); arr[..., :3] = arr[..., :3] * dark + np.array(CREAM2) * (1 - dark) * 0.5; img = Image.fromarray(arr.astype(np.uint8))
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        bx0, by0, bx1, by1 = int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 2, int(max(ys)) + 2
        if bx1 <= 0 or by1 <= 0 or bx0 >= W or by0 >= H or bx1 - bx0 < 3: continue
        loc = [(x - bx0, y - by0) for x, y in q]
        # тень под карточкой
        sh = Image.new('RGBA', (bx1 - bx0 + 160, 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((40, 30, sh.width - 40, 90), fill=(60, 40, 20, int(70 * depth)))
        cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)), (bx0 - 80, int(max(ys)) - 30))
        wimg = img.transform((bx1 - bx0, by1 - by0), Image.PERSPECTIVE, coeffs(loc, [(0, 0), (img.width, 0), (img.width, img.height), (0, img.height)]), Image.BICUBIC, fillcolor=(0, 0, 0, 0))
        cv.alpha_composite(wimg, (bx0, by0))
    return cv
