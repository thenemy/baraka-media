"""Движок перезалива: старый голос + новые визуалы (реальный сток вместо персонажа).
Сцена: dict(t0, t1, clip=(path, ss) | None, head='текст', draw=fn(cv, t, lt) )"""
import os, sys, subprocess, math
sys.path.insert(0, '/home/claude/fx')
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GREEN2, GOLD, RED, GREY, seg, eoc, eio, backOut, shadow, price_tag

W, H, FPS = 1080, 1920, 30
import re
NOW = [0.0]
def countup(txt, p):
    """'−2 060 000' -> число отсчитывается при p 0..1"""
    m = re.search(r'\d[\d ]*\d|\d', txt)
    if not m or p >= 1: return txt
    v = int(m.group().replace(' ', '')); cur = int(v * eoc(p))
    return txt[:m.start()] + f'{cur:,}'.replace(',', ' ') + txt[m.end():]

ST = '/mnt/user-data/uploads/Baraka Marketing/stock'
OS = '/mnt/user-data/uploads/Baraka Marketing/Our stock'
CACHE = '/home/claude/rm/cache'


class Clip:
    """кадры 1140×2026 (запас под медленный дрейф), кэш jpg"""
    def __init__(self, path, ss, dur, fit=False, crop=None):
        key = os.path.basename(path).replace(' ', '_').split('.')[0] + f'_{ss}_{dur}' + ('_fit' if fit else '')
        self.dir = f'{CACHE}/{key}'
        if not os.path.isdir(self.dir) or not os.listdir(self.dir):
            os.makedirs(self.dir, exist_ok=True)
            cw, ch = 1140, 2026
            pre = f'crop={crop},' if crop else ''
            if fit:
                vf = (f"{pre}split[a][b];[a]scale={cw}:{ch}:force_original_aspect_ratio=increase,crop={cw}:{ch},boxblur=30:3,eq=brightness=-0.08[bg];"
                      f"[b]scale={cw-120}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+120")
            else:
                vf = f'{pre}scale={cw}:{ch}:force_original_aspect_ratio=increase,crop={cw}:{ch}'
            subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', path,
                            '-filter_complex' if fit else '-vf', vf + f',fps={FPS}', '-q:v', '3', f'{self.dir}/%04d.jpg'], check=True)
        self.n = len(os.listdir(self.dir))

    def at(self, t, drift=(0.0, 1.0)):
        i = min(max(int(t * FPS), 0), self.n - 1)
        im = Image.open(f'{self.dir}/{i+1:04d}.jpg').convert('RGB')
        z = 1.0 + 0.07 * min(1, t / 7) + 0.14 * (1 - eoc(t / 0.4))   # медленный наезд + «удар» на входе
        w, h = 1140 / z, 2026 / z; k = min(1, t / 7)
        cx, cy = 570 + 20 * k, 1013 - 15 * k
        return im.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.BILINEAR)


def wrap(text, font, maxw):
    out, cur = [], ''
    for w in text.split(' '):
        tst = (cur + ' ' + w).strip()
        if font.getlength(tst.replace('_', ' ')) > maxw and cur:
            out.append(cur); cur = w
        else: cur = tst
    out.append(cur); return [l.replace('_', ' ') for l in out]


_grad = None
def top_grad():
    global _grad
    if _grad is None:
        a = np.zeros((H, W), np.uint8)
        for y in range(900): a[y, :] = int(200 * (1 - y / 900) ** 1.4)
        for y in range(H - 500, H): a[y, :] = int(150 * ((y - (H - 500)) / 500) ** 1.5)
        _grad = Image.new('RGBA', (W, H), (12, 16, 14, 0)); _grad.putalpha(Image.fromarray(a))
    return _grad


def headline(cv, text, lt, size=70, y0=250, color=(255, 255, 255), hl=None):
    """фраза сверху, слова проявляются за 0.35 с; hl — слово в золоте"""
    d = ImageDraw.Draw(cv); f = F(IX, size)
    lines = wrap(text, f, 940); y = y0; k = 0; nwords = sum(len(l.split(' ')) for l in lines)
    for ln in lines:
        x = 70
        for wd in ln.split(' '):
            a = seg(lt, k * 0.07, k * 0.07 + 0.25); k += 1
            if a <= 0: x += f.getlength(wd + ' '); continue
            col = GOLD if hl and wd.strip('.,!?—').lower() in hl else color
            dy = int(34 * (1 - backOut(a, 2.2)))
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
            ds.text((x, y + dy), wd, font=f, fill=col + (int(255 * a),))
            cv.alpha_composite(sh)
            x += f.getlength(wd + ' ')
        y += int(size * 1.18)
    return y


_seen = {}
def pill(cv, x, y, text, fg, bg, sz=30, h=58, anchor='l', outline=None, static=False):
    f = F(IB, sz); w = f.getlength(text) + 52
    if anchor == 'm': x -= w / 2
    if static:
        d = ImageDraw.Draw(cv); d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=bg, outline=outline, width=3)
        d.text((x + w / 2, y + h / 2), text, font=f, fill=fg, anchor='mm'); return w
    k = (text, x, y); t0 = _seen.setdefault(k, NOW[0]); q = NOW[0] - t0
    if q < 0: _seen[k] = NOW[0]; q = 0
    sc = backOut(q / 0.35, 2.6); rot = 6 * math.sin(q * 9) * math.exp(-q * 4)
    L = Image.new('RGBA', (int(w) + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((4, 4, 4 + w, 4 + h), h // 2, fill=bg, outline=outline, width=3)
    d.text((4 + w / 2, 4 + h / 2), text, font=f, fill=fg, anchor='mm')
    if sc < 0.02: return w
    L = L.rotate(rot, expand=True, resample=Image.BICUBIC).resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))), Image.BICUBIC)
    cv.alpha_composite(L, (int(x + w / 2 - L.width / 2), int(y + h / 2 - L.height / 2))); return w


def card(cv, box, a=1.0, fill=(255, 255, 255)):
    if a <= 0: return
    x0, y0, x1, y1 = box; b = backOut(a, 2.0); s = 0.85 + 0.15 * b; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fl = 5 * math.sin(NOW[0] * 2.2); off = 120 * (1 - b) + fl
    bx = (int(cx - (x1 - x0) * s / 2), int(cy - (y1 - y0) * s / 2 + off), int(cx + (x1 - x0) * s / 2), int(cy + (y1 - y0) * s / 2 + off))
    shadow(cv, bx, 40, alpha=int(80 * a))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).rounded_rectangle(bx, 40, fill=fill + (int(250 * a),))
    cv.alpha_composite(L); OFF[0] = int(off); return (0, int(off))


OFF = [0]
def text_at(cv, xy, s, size, col, font=IB, a=1.0, anchor='la', count=False):
    if a <= 0: return
    if count: s = countup(s, a)
    xy = (xy[0], xy[1] + OFF[0] + int(14 * (1 - eoc(a))))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).text(xy, s, font=F(font, size), fill=col + (int(255 * min(1, a * 1.6)),), anchor=anchor)
    cv.alpha_composite(L)


def strike(cv, x0, y, x1, t, t0, col=RED, w=8):
    p = eoc(seg(t, t0, t0 + 0.3))
    if p > 0: ImageDraw.Draw(cv).line([(x0, y), (x0 + (x1 - x0) * p, y)], fill=col, width=w)


def render(scenes, audio, out, T, tag, test=None):
    clips = {}
    for s in scenes:
        if s.get('clip'):
            p, ss = s['clip'][0], s['clip'][1]; kw = s['clip'][2] if len(s['clip']) > 2 else {}
            clips[id(s)] = Clip(p, ss, s['t1'] - s['t0'] + 0.5, **kw)
    end = Image.new('RGBA', (W, H), CREAM + (255,))

    def frame(t):
        NOW[0] = t; OFF[0] = 0
        sc = next((s for s in scenes if s['t0'] <= t < s['t1']), scenes[-1]); lt = t - sc['t0']
        if sc.get('clip'):
            cv = clips[id(sc)].at(lt, sc.get('drift', (0, 1))).convert('RGBA')
            if not sc.get('nograd'): cv.alpha_composite(top_grad())
        else: cv = end.copy()
        # белая вспышка-переход в начале сцены
        if sc['t0'] > 0 and lt < 0.12:
            fl = Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - lt / 0.12)))); cv.alpha_composite(fl)
        if sc.get('head'): headline(cv, sc['head'], lt, size=sc.get('hsize', 70), hl=sc.get('hl'), y0=sc.get('hy', 250))
        if sc.get('draw'): sc['draw'](cv, t, lt)
        pill(cv, 70, 110, 'BARAKA EDU', GOLD, GREEN, static=True)
        d = ImageDraw.Draw(cv); f = F(IB, 30); tw = f.getlength(tag) + 52
        d.rounded_rectangle((1010 - tw, 110, 1010, 168), 29, fill=(255, 255, 255)); d.text((1010 - tw / 2, 139), tag, font=f, fill=GREEN, anchor='mm')
        return cv.convert('RGB')

    if test:
        ims = [frame(x).resize((360, 640)) for x in test]
        S = Image.new('RGB', (360 * min(len(ims), 6), 640 * ((len(ims) + 5) // 6)), 'white')
        for i, im in enumerate(ims): S.paste(im, ((i % 6) * 360, (i // 6) * 640))
        S.save(out); return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
