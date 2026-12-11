"""Общий движок светлого минимализма Baraka (на базе sind.py). Конфиг рилса: PH, SHOTS, HEADS, overlay(cv,t), THUDS, TOTAL, VO."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
import baraka_fx as fx
from baraka_fx import F, IB, IS, IM, IX, clamp, seg, eoc, eio, backOut, Clip
from chart_grow import chart_grow
W, H, FPS = 1080, 1920, 30
LBG = (247, 246, 242); LINK = (34, 38, 46); LGREY = (130, 136, 146); LACC = (26, 84, 62); GOLD = (232, 182, 60); RED = (214, 52, 44); WHITE = (255, 255, 255)
STK = '/mnt/user-data/uploads/Baraka Marketing/stock/'
LES = '/mnt/user-data/uploads/Baraka Marketing/Our stock/no subs + 1C.mp4'
WW, WH = 1000, 905
def tw(s, f): return f.getlength(s)

def mk(src, ss, avail, need, fx_=0.5, fy=0.5, zoom=1.0):
    """кроп под окно 1000x905 из любого исходника, замедление если не хватает длины"""
    sp = max(1.0, need / avail); a = WW / WH
    cw = f"min(iw\\,ih*{a:.4f})/{zoom}"; ch = f"min(ih\\,iw/{a:.4f})/{zoom}"
    vf = f"crop={cw}:{ch}:(iw-ow)*{fx_}:(ih-oh)*{fy},scale={WW}:{WH},setpts={sp:.3f}*PTS"
    return lambda: Clip(src, ss, avail, vf, WW, WH)

class Reel:
    def __init__(self, PH, SHOTS, HEADS, overlay, TOTAL, VO, THUDS=(), CLICKS=(), credit=None):
        self.PH, self.SHOTS, self.HEADS, self.overlay, self.TOTAL, self.VO = PH, SHOTS, HEADS, overlay, TOTAL, VO
        self.THUDS, self.CLICKS, self.credit = THUDS, CLICKS, credit or {}
        self._wm = fx.rounded_mask(WW, WH, 36)

    def shot(self, t):
        i = max(k for k, s in enumerate(self.SHOTS) if s[0] <= t)
        if getattr(self, '_ci', None) != i:
            self._cc = None; self._cc = self.SHOTS[i][1](); self._ci = i
        return i, self.SHOTS[i][0], self._cc

    def window(self, cv, t, dim=0):
        i, s0, cl = self.shot(t); im = cl.at(t - s0).convert('RGBA')
        z = 1 + .04 * clamp((t - s0) / 4)
        cw, ch = WW / z, WH / z
        im = im.transform((WW, WH), Image.EXTENT, ((WW - cw) / 2, (WH - ch) / 2, (WW + cw) / 2, (WH + ch) / 2), Image.BICUBIC)
        if dim: im.alpha_composite(Image.new('RGBA', (WW, WH), (247, 246, 242, int(255 * dim))))
        im.putalpha(self._wm)
        fx.shadow(cv, (40, 445, 1040, 1350), 36, alpha=40)
        cv.alpha_composite(im, (40, 445))
        if i in self.credit:
            d = ImageDraw.Draw(cv); f = F(IS, 24); txt = self.credit[i]; w = tw(txt, f)
            d.rounded_rectangle([1000 - w - 30, 1300, 1020, 1334], 12, fill=(255, 255, 255, 200)); d.text((1005, 1317), txt, font=f, fill=LINK, anchor='rm')

    def header(self, cv, t):
        d = ImageDraw.Draw(cv)
        d.text((60, 220), 'BARAKA', font=F(IX, 34), fill=LINK, anchor='lm')
        d.text((60 + tw('BARAKA ', F(IX, 34)), 220), 'NEWS', font=F(IM, 34), fill=LGREY, anchor='lm')
        k = max(j for j, h in enumerate(self.HEADS) if h[0] <= t); s0, tag, lines = self.HEADS[k]
        d.text((W - 60, 220), tag, font=F(IS, 30), fill=LACC, anchor='rm')
        d.line([(60, 260), (W - 60, 260)], fill=(225, 223, 216), width=2)
        q = eoc(seg(t, s0, s0 + .3)) if k else 1
        for li, l in enumerate(lines):
            y = 355 + li * 76 + 20 * (1 - q)
            L = Image.new('RGBA', (W, 100), (0, 0, 0, 0)); ImageDraw.Draw(L).text((60, 50), l, font=F(IX, 64), fill=LINK + (int(255 * q),), anchor='lm')
            cv.alpha_composite(L, (0, int(y - 50)))

    def captions(self, cv, t):
        cur = None
        for txt, a, b in self.PH:
            if a - .05 <= t < b + .25: cur = txt
        if not cur: return
        d = ImageDraw.Draw(cv); f = F(IS, 48); lines = ['']
        for w_ in cur.split(' '):
            if tw((lines[-1] + ' ' + w_).strip(), f) > 920: lines.append(w_)
            else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        for i, l in enumerate(lines): d.text((W / 2, 1450 + i * 62), l, font=f, fill=LINK, anchor='mm')

    def frame(self, t):
        cv = Image.new('RGBA', (W, H), LBG + (255,))
        dim = self.overlay(cv, t, 'dim') or 0
        self.window(cv, t, dim)
        self.header(cv, t)
        self.overlay(cv, t, 'fg')
        self.captions(cv, t)
        return cv

    def audio(self, D):
        import scipy.io.wavfile as wf
        SR = 44100; n = int(SR * self.TOTAL); out = np.zeros(n); rng = np.random.default_rng(7)
        def add(sig, ts, g):
            i = int(ts * SR); m = min(len(sig), n - i)
            if m > 0: out[i:i + m] += sig[:m] * g
        L = int(.3 * SR); t6 = np.arange(L) / SR
        thud = (np.sin(2 * np.pi * 70 * t6) + .25 * rng.normal(0, 1, L) * np.exp(-t6 * 50)) * np.exp(-t6 * 13)
        for ts in self.THUDS: add(thud, ts, .3)
        L = int(.06 * SR); t7 = np.arange(L) / SR; click = np.sin(2 * np.pi * 1800 * t7) * np.exp(-t7 * 90)
        for ts in self.CLICKS: add(click, ts, .18)
        wf.write(f'{D}/sfx.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
        _, jg = wf.read('/home/claude/chess/calm.wav'); jg = jg.astype(float) / 32768
        if jg.ndim > 1: jg = jg.mean(1)
        jg = jg / np.abs(jg).max(); jg = np.tile(jg, int(np.ceil(n / len(jg))))[:n]; tl = np.arange(n) / SR
        pad = jg * .13 * np.clip(tl / .3, 0, 1) * np.clip((self.TOTAL - tl) / 1.2, 0, 1)
        wf.write(f'{D}/pad.wav', SR, (np.clip(pad, -1, 1) * 32767).astype(np.int16))

    def render(self, path, D):
        self.audio(D)
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', self.VO, '-i', f'{D}/sfx.wav', '-i', f'{D}/pad.wav', '-filter_complex',
                              f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad=whole_dur={self.TOTAL}[v];[2:a]aformat=channel_layouts=stereo,aresample=44100[s];[3:a]aformat=channel_layouts=stereo,aresample=44100[m];[v][s][m]amix=inputs=3:normalize=0:duration=first[a]',
                              '-map', '0:v', '-map', '[a]', '-t', str(self.TOTAL), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                              '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
        for k in range(int(self.TOTAL * FPS)): p.stdin.write(self.frame(k / FPS).tobytes())
        p.stdin.close(); p.wait(); print('done', path)

    def main(self, D, name):
        if sys.argv[1] == 'test':
            ims = [self.frame(float(x)).convert('RGB').resize((270, 480)) for x in sys.argv[2:]]
            sh = Image.new('RGB', (270 * len(ims), 480))
            for k, im in enumerate(ims): sh.paste(im, (270 * k, 0))
            sh.save(f'{D}/test_{name}.jpg'); return
        self.render(sys.argv[1], D)

# ---- общие элементы ----
def chip(cv, cx, cy, text, s, bg=LACC, fg=GOLD, size=64, rot=0):
    if s <= .02: return
    f = F(IX, size); w = int(tw(text, f) + 80); h = size + 46
    C = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(C).rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg)
    ImageDraw.Draw(C).text((w / 2, h / 2), text, font=f, fill=fg, anchor='mm')
    C = C.rotate(rot, expand=True, resample=Image.BICUBIC); C = C.resize((max(1, int(C.width * s)), max(1, int(C.height * s))), Image.LANCZOS)
    fx.shadow(cv, (int(cx - C.width / 2), int(cy - C.height / 2), int(cx + C.width / 2), int(cy + C.height / 2)), h // 2, alpha=50)
    cv.alpha_composite(C, (int(cx - C.width / 2), int(cy - C.height / 2)))

def pop(t, a, b=None, d=.3): return backOut(seg(t, a, a + d)) if (b is None or t < b) else 0

def bars(cv, t, t0, box, vals, labels=None, avg_at=None, avg_label='', hi=None, fmt=None, dt=.08):
    """карточка-столбики: появляются по одному; линия среднего; hi — индекс выделенного"""
    a = eoc(seg(t, t0 - .4, t0))
    if a <= 0: return
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 36, fill=(255, 252, 244, 245), outline=(226, 214, 192), width=3)
    n = len(vals); vmax = max(vals) * 1.15; gx0, gx1, gy0, gy1 = 50, w - 50, 70, h - 90
    bw = (gx1 - gx0) / n
    for i, v in enumerate(vals):
        k = eoc(seg(t, t0 + i * dt, t0 + i * dt + .35))
        bh = (gy1 - gy0) * v / vmax * k
        col = RED if i == hi else LACC
        d.rounded_rectangle((gx0 + i * bw + 8, gy1 - bh, gx0 + (i + 1) * bw - 8, gy1), 10, fill=col)
        if labels and k > .5:
            d.text((gx0 + (i + .5) * bw, gy1 + 36), labels[i], font=F(IS, 26), fill=LGREY, anchor='mm')
        if fmt and k > .9:
            d.text((gx0 + (i + .5) * bw, gy1 - bh - 26), fmt(v), font=F(IX, 30 if n > 6 else 40), fill=LINK, anchor='mm')
    if avg_at is not None and t >= avg_at:
        k = eoc(seg(t, avg_at, avg_at + .5)); avg = sum(vals) / n; yy = gy1 - (gy1 - gy0) * avg / vmax
        xe = gx0 + (gx1 - gx0) * k
        for xx in range(int(gx0), int(xe), 28): d.line((xx, yy, min(xx + 16, xe), yy), fill=GOLD, width=7)
        if k > .8:
            f = F(IX, 34); tw_ = tw(avg_label, f)
            d.rounded_rectangle((gx1 - tw_ - 30, yy - 62, gx1, yy - 14), 14, fill=GOLD); d.text((gx1 - 15, yy - 38), avg_label, font=f, fill=LINK, anchor='rm')
    if a < 1: L.putalpha(L.split()[3].point(lambda p: int(p * a)))
    fx.shadow(cv, (x0, y0, x1, y1), 36, alpha=50)
    cv.alpha_composite(L, (x0, int(y0 + 40 * (1 - a))))
