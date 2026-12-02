import math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import char

W, H, FPS = 1080, 1920, 30
TOTAL = 18.6
CREAM = (246, 241, 228); GRID = (228, 221, 203); GRID2 = (214, 205, 184)
GREEN = (23, 74, 56); GREEN_D = (16, 52, 40); GOLD = (206, 160, 58); INK = (30, 44, 38)
_fc = {}
def F(sz, wg=700):
    k = (sz, wg)
    if k not in _fc:
        f = ImageFont.truetype('sg.ttf', sz); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def eoc(x): x = clamp(x); return 1 - (1 - x) ** 3
def eob(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def tw(t, f): b = f.getbbox(t); return b[2] - b[0]

# ---------- background ----------
bg = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(bg)
for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=GRID if x % 270 else GRID2, width=2)
for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=GRID if y % 270 else GRID2, width=2)
BG = bg.convert('RGBA')

def pill(text, fill, fg, sz=30, outline=None, pad=34, h=60):
    f = F(sz, 700); w = tw(text, f) + pad * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fill, outline=outline, width=3 if outline else 0)
    dd.text((w // 2, h // 2 - 2), text, font=f, fill=fg, anchor='mm')
    return im
TOP_L = pill('BARAKA EDU', GREEN + (255,), GOLD)
TOP_R = pill('SAVOL 1/1', CREAM + (255,), GREEN, outline=GREEN)

# ---------- character cache ----------
CH = {}
for pose in ['neutral', 'think', 'idea', 'cool']:
    for bl in (False, True):
        for look in [(0, 0), (-5, -5)]:
            CH[(pose, bl, look)] = char.draw(pose, blink=bl, look=look)
CS = 0.8; CX, FEET = 540, 1600

# ---------- timeline ----------
SC = [  # start, pose, lines, look
    (0.0, 'neutral', ["Siz buxgalter", "bo'la olasizmi?"], (0, 0)),
    (3.4, 'neutral', ["Kompaniya tovar sotdi,", "lekin xaridor pulni", "hali to'lamadi."], (-5, -5)),
    (7.6, 'think', ["Bu qarz qaysi", "schyotda turadi?"], (-5, -5)),
    (11.6, 'idea', None, (0, 0)),
    (15.2, 'cool', ["Siz topdingizmi?", "Izohda yozing!"], (0, 0)),
]
BLINKS = [2.1, 5.3, 9.0, 13.9]
def scene(t):
    i = max(k for k, s in enumerate(SC) if s[0] <= t); return i, SC[i]

def typed_lines(dr, lines, t0, t, x=80, y=250, sz=78, lh=94, col=INK):
    f = F(sz, 700); n = int((t - t0) * 32); used = 0
    for i, ln in enumerate(lines):
        k = clamp(n - used, 0, len(ln)); used += len(ln)
        if k <= 0: break
        dr.text((x, y + i * lh), ln[:k], font=f, fill=col, anchor='ls')
        if k < len(ln) and int(t * 5) % 2 == 0:
            cx = x + tw(ln[:k], f) + 8; dr.rectangle([cx, y + i * lh - 62, cx + 6, y + i * lh + 6], fill=GOLD)

def bulb(cv, cx, cy, t, t0):
    k = eob((t - t0) / 0.4, 2.2)
    if k <= 0.01: return
    L = Image.new('RGBA', (260, 260), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    pulse = 1 + 0.08 * math.sin((t - t0) * 7)
    for a in range(0, 360, 36):
        r0, r1 = 74 * pulse, 104 * pulse; ra = math.radians(a - 90)
        dd.line([(130 + r0 * math.cos(ra), 120 + r0 * math.sin(ra)), (130 + r1 * math.cos(ra), 120 + r1 * math.sin(ra))], fill=GOLD, width=8)
    dd.ellipse([86, 70, 174, 158], fill=(255, 214, 90), outline=INK, width=6)
    dd.rounded_rectangle([108, 150, 152, 186], 8, fill=(170, 175, 170), outline=INK, width=5)
    L = L.resize((int(260 * k), int(260 * k)), Image.BICUBIC)
    cv.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def qmark(cv, cx, cy, t, t0):
    k = eob((t - t0) / 0.4, 2.2)
    if k <= 0.01: return
    L = Image.new('RGBA', (160, 180), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((80, 90), '?', font=F(140, 700), fill=GREEN, anchor='mm', stroke_width=4, stroke_fill=CREAM)
    rot = 10 * math.sin((t - t0) * 3)
    L = L.rotate(rot, Image.BICUBIC, expand=True).resize((int(L.width * k), int(L.height * k)), Image.BICUBIC)
    cv.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2 + 6 * math.sin(t * 4))))

def ring(cv, t, t0=8.1, cx=540, cy=660):
    if not (t0 - 0.2 <= t <= t0 + 3.25): return
    rem = t0 + 3 - t; n = max(1, math.ceil(rem)) if rem > 0 else 1
    a = clamp((t - t0 + 0.2) / 0.25) * (1 - clamp((t - t0 - 3.0) / 0.25))
    L = Image.new('RGBA', (260, 260), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    dd.ellipse([10, 10, 250, 250], fill=(255, 255, 255, 235), outline=(225, 218, 200), width=4)
    frac = clamp(rem - (n - 1)) if rem > 0 else 0
    dd.arc([22, 22, 238, 238], -90, -90 + 360 * frac, fill=GOLD, width=14)
    sub = (rem % 1) if rem > 0 else 0
    sc = 1 + 0.25 * eoc(clamp((sub - 0.8) / 0.2))
    N = Image.new('RGBA', (200, 200), (0, 0, 0, 0)); ImageDraw.Draw(N).text((100, 100), str(n), font=F(120, 700), fill=GREEN, anchor='mm')
    N = N.resize((int(200 * sc), int(200 * sc)), Image.BICUBIC); L.alpha_composite(N, (130 - N.width // 2, 130 - N.height // 2))
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    cv.alpha_composite(L, (cx - 130, cy - 130))

rnd = random.Random(7)
CONF = [(rnd.uniform(60, 1020), rnd.uniform(-300, -20), rnd.uniform(-60, 60), rnd.uniform(380, 620), rnd.uniform(0, 360),
         rnd.uniform(-400, 400), rnd.choice([GOLD, GREEN, (255, 214, 90), (90, 160, 120), (232, 120, 90)]), rnd.uniform(10, 22)) for _ in range(90)]
def confetti(cv, t, t0=11.75):
    if not (t0 <= t <= t0 + 3.2): return
    dd = ImageDraw.Draw(cv); dt = t - t0
    for x, y, vx, vy, a0, va, col, sz in CONF:
        px = x + vx * dt + 18 * math.sin(dt * 5 + a0); py = y + vy * dt + 60 * dt * dt
        if py > 1250: continue
        ang = math.radians(a0 + va * dt); c, s_ = math.cos(ang), math.sin(ang); w2, h2 = sz, sz * 0.45
        pts = [(px + c * dx - s_ * dy, py + s_ * dx + c * dy) for dx, dy in [(-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2)]]
        dd.polygon(pts, fill=col + (int(255 * (1 - clamp((dt - 2.6) / 0.6))),))

def answer(cv, t, t0=11.6):
    dr = ImageDraw.Draw(cv)
    a = clamp((t - t0) / 0.2)
    dr.text((540, 250), 'Javob:', font=F(64, 700), fill=INK + (int(255 * a),), anchor='ms')
    k = eob((t - t0 - 0.15) / 0.5, 2.0)
    if k > 0.01:
        L = Image.new('RGBA', (700, 260), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        dd.text((350, 130), '4010', font=F(230, 700), fill=GREEN, anchor='mm')
        dd.line([(150, 222), (550, 222)], fill=GOLD, width=12)
        L = L.resize((int(700 * k), int(260 * k)), Image.BICUBIC)
        cv.alpha_composite(L, (540 - L.width // 2, 400 - L.height // 2))
    sub = ["Xaridor va buyurtmachilardan", "olinadigan schyotlar"]
    n = int((t - t0 - 0.9) * 40); used = 0
    for i, ln in enumerate(sub):
        k2 = clamp(n - used, 0, len(ln)); used += len(ln)
        if k2 > 0: dr.text((540, 590 + i * 56), ln[:k2], font=F(44, 500), fill=INK, anchor='ms')

def endcard(cv, t, t0=16.7):
    if t < t0: return
    k = eob((t - t0) / 0.5, 1.6); a = clamp((t - t0) / 0.25)
    w, h = 900, 330
    L = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([30, 44, w + 30, h + 44], 44, fill=(0, 0, 0, 90))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    dd.rounded_rectangle([30, 30, w + 30, h + 30], 44, fill=GREEN + (255,))
    dd.rounded_rectangle([44, 44, w + 16, h + 16], 36, outline=GOLD, width=3)
    dd.text((w // 2 + 30, 150), 'BARAKA EDU', font=F(110, 700), fill=CREAM, anchor='mm')
    dd.text((w // 2 + 30, 238), 'BUXGALTERIYA KURSLARI', font=F(40, 700), fill=GOLD, anchor='mm')
    dd.text((w // 2 + 30, 300), 'barakaeducation.uz', font=F(34, 500), fill=(200, 215, 205), anchor='mm')
    L = L.resize((int(L.width * k), int(L.height * k)), Image.BICUBIC)
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    cv.alpha_composite(L, (540 - L.width // 2, 470 - L.height // 2))

def sparkles(cv, t, t0=15.3):
    if t < t0: return
    dd = ImageDraw.Draw(cv)
    for i, (x, y) in enumerate([(330, 860), (770, 900), (300, 1060), (800, 1100)]):
        ph = (t - t0) * 3 + i * 1.3; s = 18 + 10 * math.sin(ph)
        if s < 4: continue
        dd.polygon([(x, y - s), (x + s * 0.3, y - s * 0.3), (x + s, y), (x + s * 0.3, y + s * 0.3), (x, y + s), (x - s * 0.3, y + s * 0.3), (x - s, y), (x - s * 0.3, y - s * 0.3)], fill=INK)

def frame(t):
    cv = BG.copy(); dr = ImageDraw.Draw(cv)
    cv.alpha_composite(TOP_L, (60, 70)); cv.alpha_composite(TOP_R, (W - 60 - TOP_R.width, 70))
    i, (t0, pose, lines, look) = scene(t)
    # text with fade-out before next scene
    nxt = SC[i + 1][0] if i + 1 < len(SC) else 99
    if lines and t < 16.7:
        tmp = Image.new('RGBA', (W, 700), (0, 0, 0, 0)); typed_lines(ImageDraw.Draw(tmp), lines, t0 + 0.15, t)
        fo = 1 - clamp((t - (nxt - 0.2)) / 0.2)
        if fo < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * fo)))
        cv.alpha_composite(tmp, (0, 0))
    if pose == 'idea': answer(cv, t)
    ring(cv, t)
    # character
    bl = any(b <= t < b + 0.13 for b in BLINKS) and pose != 'cool'
    im = CH[(pose, bl, look)]
    pop = 1 - 0.06 * math.sin(math.pi * clamp((t - t0) / 0.22)) if t0 > 0 else 1
    sc = CS * pop; bob = 5 * math.sin(2 * math.pi * t / 2.2)
    cimg = im.resize((int(im.width * sc), int(im.height * CS * (2 - pop))), Image.BICUBIC)
    cv.alpha_composite(cimg, (int(CX - cimg.width / 2), int(FEET - cimg.height + bob)))
    if pose == 'think': qmark(cv, 410, 880, t, 7.75)
    if pose == 'idea': bulb(cv, 760, 860, t, 11.75)
    sparkles(cv, t)
    confetti(cv, t)
    endcard(cv, t)
    return cv

# ---------- sfx ----------
def sfx():
    SR = 44100; out = np.zeros(int(SR * TOTAL) + SR)
    def add(sig, t, g): i = int(t * SR); out[i:i + len(sig)] += sig * g
    tt = np.arange(int(0.09 * SR)) / SR
    tick = np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 60) + 0.4 * np.sin(2 * np.pi * 4700 * tt) * np.exp(-tt * 120)
    for k in range(3): add(tick, 8.1 + k, 0.25)
    L = int(0.4 * SR); t2 = np.arange(L) / SR; rng = np.random.default_rng(3)
    nz = rng.normal(0, 1, L); F_ = np.fft.rfft(nz); fr = np.fft.rfftfreq(L, 1 / SR); F_[(fr < 400) | (fr > 5000)] = 0
    nz = np.fft.irfft(F_, L); nz = nz / np.abs(nz).max() * np.sin(np.pi * t2 / 0.4) ** 2
    for ts in (3.3, 7.5, 15.1): add(nz, ts, 0.18)
    L = int(1.5 * SR); t3 = np.arange(L) / SR
    ding = sum(a * np.sin(2 * np.pi * f * t3) for f, a in [(1046.5, 1), (1568, 0.5), (2093, 0.3)]) * np.exp(-t3 * 3)
    add(ding / np.abs(ding).max(), 11.62, 0.35)
    L = int(0.12 * SR); t4 = np.arange(L) / SR
    pop = np.sin(2 * np.pi * (300 + 900 * t4 / 0.12) * t4) * np.exp(-t4 * 30)
    for ts in (0.05, 11.75, 16.7): add(pop, ts, 0.3)
    out = out[:int(SR * TOTAL)]
    w = wave.open('sfx.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [frame(float(x)).convert('RGB').resize((270, 480)) for x in sys.argv[2:]]
        sh = Image.new('RGB', (270 * len(ims), 480))
        for k, im in enumerate(ims): sh.paste(im, (270 * k, 0))
        sh.save('test.jpg'); sys.exit()
    sfx()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', 'sfx.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'demo.mp4'], stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done')
