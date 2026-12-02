"""Chart grow — линия графика прорисовывается по времени фразы (эффект №10 из claude/effekty_montazha_17.md).

Использование в шаблоне (cv — RGBA-кадр 1080x1920, t — время в секундах):
    import sys; sys.path.insert(0, '/home/claude/fx')
    from chart_grow import chart_grow
    chart_grow(cv, t, t0=2.0, t1=5.0, box=(90, 560, 990, 1280),
               values=[0.75, 1.5, ...], labels=['Yan', 'Fev', ...],
               fmt=lambda v: f"{v:g} mln", tag="9 mln soʻm", tag_at=5.2)

t0..t1 — когда линия растёт (обычно = фраза с цифрой); до t0 появляется сетка, после t1 — плашка-итог.
Стиль: светлый минимализм Baraka (зелёная линия, золотая точка, кремовая карточка).
Демо: python3 chart_grow.py demo out.mp4
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

INK = (32, 38, 46); GREEN = (26, 84, 62); GOLD = (232, 182, 60); RED = (214, 52, 44)
PAPER = (255, 252, 244); GREY = (130, 134, 140); GRID = (226, 214, 192)
SG = os.path.join(os.path.dirname(__file__), '..', 'demo', 'sg.ttf')
_fc = {}
def F(sz, wg=700):
    k = (sz, wg)
    if k not in _fc:
        try:
            f = ImageFont.truetype(SG, sz); f.set_variation_by_axes([wg])
        except Exception:
            f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', sz)
        _fc[k] = f
    return _fc[k]

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eoc(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def backOut(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

SS = 2  # supersampling для гладких линий

def chart_grow(cv, t, t0, t1, box, values, labels=None, fmt=str, tag=None, tag_at=None,
               col=GREEN, dot=GOLD, vmax=None, card=True, show_last_value=True, appear=0.45):
    x0, y0, x1, y1 = box
    a_in = eoc(seg(t, t0 - appear, t0))
    if a_in <= 0: return
    w, h = x1 - x0, y1 - y0
    L = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    S = lambda v: int(v * SS)
    pad_l, pad_r, pad_t, pad_b = 40, 60, 60, 90
    if card:
        d.rounded_rectangle((0, 0, S(w) - 1, S(h) - 1), radius=S(36), fill=PAPER + (255,), outline=GRID + (255,), width=S(3))
    gx0, gy0, gx1, gy1 = pad_l, pad_t, w - pad_r, h - pad_b
    n = len(values); vmax = vmax or max(values) * 1.12
    def P(i, v): return (gx0 + (gx1 - gx0) * i / max(1, n - 1), gy1 - (gy1 - gy0) * v / vmax)
    # сетка + подписи оси
    for k in range(1, 4):
        yy = gy1 - (gy1 - gy0) * k / 4
        d.line((S(gx0), S(yy), S(gx1), S(yy)), fill=GRID + (255,), width=S(2))
    d.line((S(gx0), S(gy1), S(gx1), S(gy1)), fill=(200, 186, 160, 255), width=S(3))
    if labels:
        f = F(30 * SS, 600)
        for i, lb in enumerate(labels):
            if n > 8 and i % 2 and i != n - 1: continue
            px, _ = P(i, 0); tw = f.getlength(lb)
            d.text((S(px) - tw / 2, S(gy1 + 22)), lb, font=f, fill=GREY + (255,))
    # рост линии
    k = eio(seg(t, t0, t1)); pos = k * (n - 1)
    pts = [P(i, values[i]) for i in range(int(pos) + 1)]
    if pos < n - 1 and k > 0:
        i = int(pos); fr = pos - i
        (ax, ay), (bx, by) = P(i, values[i]), P(i + 1, values[i + 1])
        pts.append((ax + (bx - ax) * fr, ay + (by - ay) * fr))
    if len(pts) >= 2:
        # заливка под линией
        poly = [(S(x), S(y)) for x, y in pts] + [(S(pts[-1][0]), S(gy1)), (S(pts[0][0]), S(gy1))]
        fill = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(fill).polygon(poly, fill=col + (38,))
        L.alpha_composite(fill)
        d.line([(S(x), S(y)) for x, y in pts], fill=col + (255,), width=S(10), joint='curve')
        for x, y in pts[:-1]:
            if any(abs(x - P(i, 0)[0]) < 1 for i in range(n)):
                d.ellipse((S(x - 6), S(y - 6), S(x + 6), S(y + 6)), fill=col + (255,))
    if pts:
        hx, hy = pts[-1]
        # свечение головы линии
        glow = Image.new('RGBA', L.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((S(hx - 34), S(hy - 34), S(hx + 34), S(hy + 34)), fill=dot + (150,))
        L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S(14))))
        d.ellipse((S(hx - 15), S(hy - 15), S(hx + 15), S(hy + 15)), fill=dot + (255,), outline=(255, 255, 255, 255), width=S(4))
        hide = tag is not None and t >= (tag_at if tag_at is not None else t1)
        if show_last_value and k > 0 and not hide:
            vi = min(n - 1, pos); i = int(vi); fr = vi - i
            v = values[i] if i >= n - 1 else values[i] + (values[i + 1] - values[i]) * fr
            f = F(40 * SS, 700); txt = fmt(v); tw = f.getlength(txt)
            bx = clamp(S(hx) - tw / 2, S(gx0), S(gx1 + pad_r - 10) - tw)
            d.text((bx, S(hy - 72)), txt, font=f, fill=INK + (255,))
    L = L.resize((w, h), Image.LANCZOS)
    # появление: подъём + прозрачность
    if a_in < 1:
        al = L.split()[3].point(lambda p: int(p * a_in)); L.putalpha(al)
    cv.alpha_composite(L, (x0, int(y0 + 40 * (1 - a_in))))
    # плашка-итог
    if tag:
        ta = tag_at if tag_at is not None else t1
        q = seg(t, ta, ta + 0.35)
        if q > 0:
            s = backOut(q); f = F(72, 700); tw = f.getlength(tag)
            pw, ph = int(tw + 80), 120
            P2 = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d2 = ImageDraw.Draw(P2)
            d2.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=30, fill=GREEN + (255,))
            d2.text((40, 14), tag, font=f, fill=GOLD + (255,))
            P2 = P2.rotate(-3, expand=True, resample=Image.BICUBIC)
            if s != 1: P2 = P2.resize((max(1, int(P2.width * s)), max(1, int(P2.height * s))), Image.LANCZOS)
            cx, cy = x1 - pw // 2 - 20, y0 - 10
            cv.alpha_composite(P2, (int(cx - P2.width / 2), int(cy - P2.height / 2)))


# ---------------- демо ----------------
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'demo':
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'demo'))
    try:
        import uzlat  # noqa: F401  (новый алфавит oʻ gʻ ʼ)
    except Exception:
        pass
    out = sys.argv[2] if len(sys.argv) > 2 else 'chart_grow_demo.mp4'
    W, H, FPS, DUR = 1080, 1920, 30, 7.0
    BG_TOP, BG_BOT = (251, 246, 236), (243, 228, 208)
    bg = Image.new('RGBA', (W, H))
    bd = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H; bd.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(BG_TOP, BG_BOT)) + (255,))
    months = ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyn', 'Iyl', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek']
    vals = [0.75 * (i + 1) for i in range(12)]  # 25 000 soʻm × 30 kun = 750 000 soʻm/oy
    tmp = '/tmp/cg_frames'; os.makedirs(tmp, exist_ok=True)
    for fi in range(int(DUR * FPS)):
        t = fi / FPS; cv = bg.copy(); d = ImageDraw.Draw(cv)
        # заголовок-хук
        qa = eoc(seg(t, 0.0, 0.4))
        f1 = F(92, 700); f2 = F(54, 600)
        h1 = "Har kuni 1 kofe"; h2 = "= 25 000 soʻm"
        d.text(((W - f1.getlength(h1)) / 2, 250 - 30 * (1 - qa)), h1, font=f1, fill=INK + (int(255 * qa),))
        d.text(((W - f2.getlength(h2)) / 2, 370 - 30 * (1 - qa)), h2, font=f2, fill=GREEN + (int(255 * qa),))
        chart_grow(cv, t, t0=1.0, t1=4.6, box=(70, 600, 1010, 1320), values=vals, labels=months,
                   fmt=lambda v: f"{v:.1f} mln".replace('.0 ', ' ').replace('.', ','), tag="Yiliga 9 mln soʻm", tag_at=4.8)
        # подпись снизу
        qb = eoc(seg(t, 5.4, 5.8))
        if qb > 0:
            f3 = F(58, 700); s3 = "Hisoblab koʻrganmisiz?"
            d.text(((W - f3.getlength(s3)) / 2, 1440 + 20 * (1 - qb)), s3, font=f3, fill=RED + (int(255 * qb),))
        cv.convert('RGB').save(f'{tmp}/{fi:04d}.jpg', quality=92)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.jpg',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
    print('ok', out)
