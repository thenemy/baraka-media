"""Baraka accountant, animated (v2).

Same look as char.py, but every part is a continuous parameter so poses blend instead of snapping.
Motion ideas ported from ClaudeAnimationBase (MIT): emotion keys with anticipation squint + take + backOut
blend, per-emotion idle motion locked to a beat, damped springs for follow-through, per-character blink seeds,
eyes leading the body, emotes that pop in, mouth driven by the voice track.
"""
import math
from PIL import Image, ImageDraw

S = 2
OUT = (34, 48, 42); SKIN = (246, 214, 186); HAIR = (52, 38, 32)
JACK = (26, 84, 62); JACK_D = (19, 63, 47); SHIRT = (255, 255, 255); GOLD = (214, 172, 72)
PANTS = (38, 50, 46); DARK = (110, 44, 48); LW = 6
TAU = math.tau
BPM = 100; BEAT = 60 / BPM

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return clamp((t - a) / (b - a)) if b != a else float(t >= b)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def backOut(x):
    x = clamp(x); s = 1.9; return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def spring(t, t0, k=6, w=18): return 0 if t < t0 else math.exp(-k * (t - t0)) * math.sin(w * (t - t0))
def take(t, t0, amt=1.0):
    if t < t0 - .1: return 0, 0
    if t < t0: return .12 * amt * ease(seg(t, t0 - .1, t0)), 0
    a = t - t0
    return -.26 * amt * math.exp(-6 * a) * math.cos(16 * a), -1.2 * amt * math.exp(-7 * a) * max(0, math.cos(9 * a))
def _b(t):
    bp = t / BEAT; bf = bp % 1
    return dict(bp=bp, f=bf, hit=max(0, 1 - bf * 3.5), s1=math.sin(bp * math.pi), s2=math.sin(bp * TAU), ab=abs(math.sin(bp * math.pi)))

# ---------- emotions: face + idle body (arms: aL/aR, 0 = straight out sideways, -1.3 = hanging, +1.5 = up) ----------
def _neutral(t):
    b = _b(t); br = math.sin(t * TAU * .3)
    return dict(dy=-.25 * b.ab if False else -2 * b['ab'], sq=.015 * br, aL=-1.25 + .04 * br, aR=-1.25 - .04 * br)
EMO = {
    'neutral':  dict(eyes='normal', mouth='smile', brow=0, take=.3, body=lambda t: dict(dy=-3 * _b(t)['ab'], sq=.012 * math.sin(t * TAU * .3), aL=-1.25, aR=-1.25)),
    'happy':    dict(eyes='happy', mouth='grin', brow=.4, take=.6, body=lambda t: (lambda b: dict(dy=-7 * b['ab'], sq=.05 * b['hit'], aL=-1.0 + .25 * b['s1'], aR=-1.0 - .25 * b['s1']))(_b(t))),
    'thinking': dict(eyes='look', mouth='flat', brow=-.3, take=.4, emote='?', look=(.6, -.8), body=lambda t: (lambda b: dict(rot=.04, dy=-1.5 * b['ab'], aL=-1.2, aR='chin'))(_b(t))),
    'surprised':dict(eyes='wide', mouth='O', brow=1, take=1.3, emote='!', fade=True, body=lambda t: (lambda b: dict(sq=-.06, dy=-4 - 2 * b['ab'], aL=.9 + .05 * b['s2'], aR=.9 - .05 * b['s2']))(_b(t))),
    'shock':    dict(eyes='wide', mouth='O', brow=1.2, take=1.4, emote='sweat', body=lambda t: dict(dx=1.5 * math.sin(t * TAU * 11), sq=-.04, aL='cheek', aR='cheek')),
    'idea':     dict(eyes='shine', mouth='grin', brow=.8, take=1.1, emote='bulb', body=lambda t: (lambda b: dict(dy=-6 * b['ab'], sq=.05 * b['hit'], aR=1.45 + .08 * b['s2'], aL=-1.1 + .15 * b['s1'], finger=True))(_b(t))),
    'cool':     dict(eyes='shades', mouth='grin', brow=.2, take=.6, emote='spark', body=lambda t: (lambda b: dict(dy=-3 * b['ab'], rot=-.03, aL=-1.2, aR=.75 + .06 * b['s2'], thumb=True))(_b(t))),
    'smug':     dict(eyes='narrow', mouth='smirk', brow=-.2, take=.4, body=lambda t: (lambda b: dict(rot=-.03 + .02 * math.sin(b['bp'] * math.pi / 2), dy=-2 * b['ab'], aL=-1.25, aR=-1.25))(_b(t))),
    'sad':      dict(eyes='sad', mouth='frown', brow=-.8, take=.3, emote='cloud', body=lambda t: dict(sq=.04 + .01 * math.sin(t), aL=-1.4, aR=-1.4, look=(0, .5))),
    'explain':  dict(eyes='normal', mouth='smile', brow=.3, take=.4, body=lambda t: (lambda b: dict(dy=-2.5 * b['ab'], aL=-1.2, aR=.1 + .35 * math.sin(t * TAU * .8), palm=True))(_b(t))),
}

def feel(name, t, over=None):
    E = EMO[name]; o = dict(eyes=E['eyes'], mouth=E['mouth'], brow=E.get('brow', 0), emote=E.get('emote'),
                             look=E.get('look', (0, 0)), dx=0, dy=0, sq=0, rot=0, aL=-1.25, aR=-1.25)
    o.update(E['body'](t))
    if over: o.update(over)
    return o

NUM = ('dx', 'dy', 'sq', 'rot', 'brow')
def _arm_val(a):
    return {'chin': .55, 'cheek': 1.15}.get(a, a) if isinstance(a, str) else a

def emotions(t, keys, take_scale=1.0):
    """keys = [(t0, 'emotion', {overrides}), ...] -> state dict. Ported from ClaudeAnimationBase emotions()."""
    i = 0
    while i + 1 < len(keys) and t >= keys[i + 1][0]: i += 1
    tc, name = keys[i][0], keys[i][1]; over = keys[i][2] if len(keys[i]) > 2 else None
    age = t - tc; cur = feel(name, t, over)
    tn = keys[i + 1][0] if i + 1 < len(keys) else 1e9
    squint = 0.0
    if tn - t < .1: squint = max(squint, 1 - (tn - t) / .1)          # anticipation: squint into the change
    if i > 0 and age < .14: squint = max(squint, 1 - age / .14)       # ...and out of it, face swapped under the squint
    prev = feel(keys[i - 1][1], t, keys[i - 1][2] if len(keys[i - 1]) > 2 else None) if i > 0 else None
    if prev and age < .5:                                               # body blends with overshoot
        k = backOut(seg(age, 0, .4))
        for f in NUM: cur[f] = lerp(prev.get(f, 0), cur.get(f, 0), k)
        for f in ('aL', 'aR'):
            pa, ca = prev[f], cur[f]
            if isinstance(pa, str) or isinstance(ca, str):
                cur[f + '_from'] = pa; cur[f + '_k'] = k                # named poses blend in the renderer
            else: cur[f] = lerp(pa, ca, k)
        cur['look'] = tuple(lerp(a, b, ease(seg(age, 0, .15))) for a, b in zip(prev['look'], cur['look']))  # eyes lead
    E = EMO[name]
    sq1, dy1 = take(t, tc, E.get('take', .6) * take_scale) if prev else (0, 0)
    En = EMO[keys[i + 1][1]] if i + 1 < len(keys) else None
    sq2, dy2 = take(t, tn, En.get('take', .6) * take_scale) if En else (0, 0)
    cur['sq'] += sq1 + sq2; cur['dy'] += (dy1 + dy2) * 14
    cur['squint'] = squint
    same = prev is not None and prev.get('emote') == cur.get('emote')
    ek = 1 if same else seg(age, .06, .32)
    if E.get('fade'): ek *= 1 - seg(age, 1.4, 1.8)
    cur['emoteK'] = ek; cur['emoteAge'] = age
    return cur

# ---------- drawing ----------
def _c(v): return [x * S for x in v]
class Pen:
    def __init__(s, d): s.d = d
    def ell(s, cx, cy, rx, ry, fill, w=LW, outline=OUT):
        s.d.ellipse(_c([cx - rx, cy - ry, cx + rx, cy + ry]), fill=fill, outline=outline, width=int(w * S) if outline else 0)
    def poly(s, pts, fill, w=LW, outline=OUT):
        s.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline, width=int(w * S) if outline else 0)
    def line(s, pts, fill, w):
        s.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(w * S), joint='curve')
        for x, y in (pts[0], pts[-1]):
            r = w / 2; s.d.ellipse(_c([x - r, y - r, x + r, y + r]), fill=fill)
    def arc(s, box, a0, a1, fill, w): s.d.arc(_c(box), a0, a1, fill=fill, width=int(w * S))
    def rrect(s, box, r, fill, w=LW, outline=OUT):
        s.d.rounded_rectangle(_c(box), r * S, fill=fill, outline=outline, width=int(w * S) if outline else 0)

UP, LO = 118, 108   # upper / lower arm length
def _arm_pts(side, a, t, phase):
    """side -1 = left (screen), +1 = right. a = shoulder angle param or a named pose."""
    sx, sy = 320 + side * 98, 330
    if a == 'chin':   el = (sx + side * 30, sy + 120); hd = (320 + side * 40, 262)
    elif a == 'cheek': el = (sx + side * 70, sy - 10); hd = (320 + side * 104, 238)
    else:
        ang = a + .03 * math.sin(t * 2.1 + phase)                      # never perfectly still
        th = -ang                                                        # screen angle from horizontal-outward
        ex = sx + side * UP * math.cos(th); ey = sy + UP * math.sin(th)
        bend = .35 + .25 * clamp((a + 1.3) / 2.8)                        # elbow bends more as the arm rises
        th2 = th - bend
        el = (ex, ey); hd = (ex + side * LO * math.cos(th2), ey + LO * math.sin(th2))
    return (sx, sy), el, hd

def _blend_pts(p, q, k): return tuple((lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for a, b in zip(p, q))

def draw(st, t, seed=0.0, mouth_open=0.0):
    W, H = 640, 980
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = Pen(d)
    p.ell(320, 948, 150, 18, (0, 0, 0, 40), outline=None)
    for x0 in (258, 338):
        p.rrect([x0 - 30, 600, x0 + 30, 905], 14, PANTS)
        p.ell(x0 + (-14 if x0 < 320 else 14), 920, 46, 22, (28, 30, 30))
    arms = {}
    for side, key, ph in ((-1, 'aL', 0.0), (1, 'aR', 1.7 + seed)):
        a = st[key]; pts = _arm_pts(side, a, t, ph)
        if key + '_from' in st:
            pts = _blend_pts(_arm_pts(side, st[key + '_from'], t, ph), pts, clamp(st[key + '_k'], 0, 1.15))
        arms[side] = pts
    # body
    p.poly([(212, 312), (428, 312), (448, 610), (192, 610)], JACK)
    p.poly([(282, 312), (358, 312), (320, 430)], SHIRT, w=4)
    p.poly([(311, 330), (329, 330), (336, 420), (320, 446), (304, 420)], GOLD, w=4)
    p.poly([(306, 318), (334, 318), (329, 336), (311, 336)], GOLD, w=4)
    p.poly([(282, 312), (300, 312), (320, 430), (300, 405)], JACK_D, w=4)
    p.poly([(358, 312), (340, 312), (320, 430), (340, 405)], JACK_D, w=4)
    for yb in (480, 535): p.ell(320, yb, 7, 7, GOLD, w=3)
    p.poly([(372, 372), (402, 372), (398, 388), (376, 388)], GOLD, w=3)
    def draw_arm(side):
        s_, e_, h_ = arms[side]
        p.line([s_, e_, h_], OUT, 50); p.line([s_, e_, h_], JACK, 38)
    def draw_hand(side):
        _, e_, (hx, hy) = arms[side]
        if side == 1 and st.get('thumb'):
            p.rrect([hx - 28, hy - 6, hx + 24, hy + 40], 16, SKIN, w=5); p.rrect([hx - 28, hy - 48, hx - 8, hy + 6], 10, SKIN, w=5)
        elif side == 1 and st.get('finger'):
            p.ell(hx, hy + 10, 24, 24, SKIN); p.rrect([hx - 20, hy - 44, hx - 4, hy + 6], 8, SKIN, w=5)
        elif side == 1 and st.get('palm'):
            p.ell(hx, hy, 28, 24, SKIN);
            for k in range(3): p.rrect([hx - 16 + k * 12, hy - 40, hx - 6 + k * 12, hy - 10], 5, SKIN, w=4)
        else: p.ell(hx, hy, 24, 24, SKIN)
    cheek_pose = st.get('aL') == 'cheek'
    if not cheek_pose:
        draw_arm(-1); draw_arm(1); draw_hand(-1); draw_hand(1)
    # neck + head
    p.rrect([296, 262, 344, 318], 12, SKIN, w=5)
    p.ell(203, 185, 18, 26, SKIN, w=5); p.ell(437, 185, 18, 26, SKIN, w=5)
    d.ellipse(_c([202, 49, 438, 301]), fill=SKIN); p.ell(320, 175, 118, 126, None)
    p.poly([(206, 150), (214, 92), (262, 58), (330, 48), (392, 64), (430, 104), (436, 150),
            (410, 118), (360, 108), (300, 112), (250, 104), (226, 130)], HAIR, w=5)
    p.poly([(300, 112), (338, 70), (372, 108)], HAIR, outline=None)
    # eyes
    lx, ly = st.get('look', (0, 0)); lx *= 9; ly *= 8
    eyes = st['eyes']; sq = st.get('squint', 0)
    blink = ((t * .9 + seed * 1.7) % 3.3) < .12 and eyes in ('normal', 'look', 'wide')
    if eyes == 'shades':
        p.poly([(238, 158), (310, 158), (304, 204), (246, 204)], (20, 22, 22), w=5)
        p.poly([(330, 158), (402, 158), (394, 204), (336, 204)], (20, 22, 22), w=5)
        p.line([(310, 166), (330, 166)], (20, 22, 22), 6)
        p.line([(250, 168), (276, 168)], (255, 255, 255, 140), 5); p.line([(342, 168), (368, 168)], (255, 255, 255, 140), 5)
    else:
        for cx in (272, 368):
            p.ell(cx, 182, 38, 36, (255, 255, 255, 120), w=5)
            if blink or sq > .85: p.line([(cx - 14, 184), (cx + 14, 184)], OUT, 6); continue
            if eyes == 'happy': p.arc([cx - 16, 176, cx + 16, 204], 200, 340, OUT, 6); continue
            if eyes == 'narrow': p.line([(cx - 15, 186), (cx + 15, 186)], OUT, 7); p.ell(cx + lx, 189, 7, 4, OUT, outline=None); continue
            rr = {'wide': 14, 'shine': 13}.get(eyes, 10); ry = rr * 1.1 * (1 - .8 * sq)
            if eyes == 'sad': ry *= .85
            p.ell(cx + lx, 184 + ly, rr, ry, OUT, outline=None)
            p.ell(cx + lx + 3, 180 + ly, 3 if eyes != 'shine' else 5, 3 if eyes != 'shine' else 5, (255, 255, 255), outline=None)
            if sq > .05:   # eyelid comes down
                d.rectangle(_c([cx - 34, 150, cx + 34, 150 + 34 * sq + 14]), fill=SKIN)
        p.line([(310, 180), (330, 180)], OUT, 5)
    # brows (raise with brow param; sad tilts up in middle)
    br = st.get('brow', 0); yb = 132 - 10 * br
    if eyes == 'sad': p.line([(246, yb + 2), (292, yb - 8)], HAIR, 7); p.line([(348, yb - 8), (394, yb + 2)], HAIR, 7)
    elif br < -.1: p.line([(246, yb - 4), (292, yb + 4)], HAIR, 7); p.line([(348, yb + 4), (394, yb - 4)], HAIR, 7)
    else: p.line([(248, yb), (292, yb - 3)], HAIR, 7); p.line([(348, yb - 3), (392, yb)], HAIR, 7)
    # mouth: base shape blended with talking
    m = st['mouth']; mo = clamp(mouth_open)
    if mo > .08 or m == 'O':
        w_ = 22 + 10 * mo + (6 if m == 'grin' else 0); h_ = 6 + 24 * mo if m != 'O' else max(22, 6 + 26 * mo)
        p.ell(320, 248, w_, h_, DARK, w=5)
        if h_ > 14: p.ell(320, 248 + h_ * .45, w_ * .55, h_ * .35, (214, 104, 110), outline=None)
    elif m == 'grin':
        d.chord(_c([284, 224, 356, 270]), 0, 180, fill=DARK, outline=OUT, width=5 * S); d.rectangle(_c([296, 249, 344, 255]), fill=(255, 255, 255))
    elif m == 'flat': p.line([(300, 248), (340, 248)], OUT, 6)
    elif m == 'frown': p.arc([292, 242, 348, 274], 200, 340, OUT, 6)
    elif m == 'smirk': p.arc([300, 220, 356, 258], 20, 120, OUT, 6)
    else: p.arc([290, 218, 350, 256], 20, 160, OUT, 6)
    if cheek_pose:
        draw_arm(-1); draw_arm(1); draw_hand(-1); draw_hand(1)
    return im.resize((W, H), Image.LANCZOS)

def emote_draw(cv, kind, x, y, k, age, scale=1.0):
    """Painted reaction marks that pop in (backOut)."""
    if not kind or k <= 0: return
    from render import F
    s = backOut(k) * scale
    L = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if kind in ('?', '!'):
        d.text((110, 110), kind, font=F(int(120 * max(.05, s)), 700), fill=OUT, anchor='mm')
    elif kind == 'bulb':
        r = 44 * s; d.ellipse([110 - r, 96 - r, 110 + r, 96 + r], fill=(255, 226, 120), outline=OUT, width=6)
        d.rectangle([110 - 18 * s, 96 + r - 4, 110 + 18 * s, 96 + r + 24 * s], fill=(160, 160, 150), outline=OUT, width=4)
        for a in range(0, 360, 45):
            ra = math.radians(a + age * 40); d.line([(110 + math.cos(ra) * (r + 12), 96 + math.sin(ra) * (r + 12)),
                                                    (110 + math.cos(ra) * (r + 28 * s), 96 + math.sin(ra) * (r + 28 * s))], fill=(214, 172, 72), width=5)
    elif kind == 'sweat':
        yy = 80 + (age * 60) % 60
        d.polygon([(110, yy - 34 * s), (90, yy + 6 * s), (110, yy + 22 * s), (130, yy + 6 * s)], fill=(120, 190, 235), outline=OUT)
    elif kind == 'spark':
        for j, (ox, oy) in enumerate([(70, 70), (150, 90), (100, 150)]):
            r = (16 + 8 * math.sin(age * 5 + j)) * s
            d.polygon([(ox, oy - r), (ox + r * .3, oy - r * .3), (ox + r, oy), (ox + r * .3, oy + r * .3), (ox, oy + r), (ox - r * .3, oy + r * .3), (ox - r, oy), (ox - r * .3, oy - r * .3)], fill=OUT)
    elif kind == 'cloud':
        for cx_, cy_, r in ((80, 100, 30), (115, 85, 38), (150, 100, 30)): d.ellipse([cx_ - r * s, cy_ - r * s, cx_ + r * s, cy_ + r * s], fill=(150, 160, 175), outline=OUT, width=4)
    cv.alpha_composite(L, (int(x - 110), int(y - 110)))

def place(cv, st, t, cx, feet, cs, seed=0.0, mouth_open=0.0):
    """Squash/stretch around the feet, lean, bob; returns head-top screen point for emotes."""
    im = draw(st, t, seed, mouth_open)
    sq = st.get('sq', 0)
    sx, sy = cs * (1 + sq * .6), cs * (1 - sq)
    im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
    rot = st.get('rot', 0)
    if abs(rot) > 1e-3:
        im = im.rotate(math.degrees(rot), resample=Image.BICUBIC, expand=True, center=(im.width / 2, im.height * .96))
    x = cx - im.width / 2 + st.get('dx', 0) * cs; y = feet - im.height + st.get('dy', 0) * cs
    cv.alpha_composite(im, (int(x), int(y)))
    hx, hy = cx + 210 * cs, feet - 980 * sy + 60 * cs + st.get('dy', 0) * cs
    emote_draw(cv, st.get('emote'), hx, hy, st.get('emoteK', 1), st.get('emoteAge', 0), scale=cs * 1.4)
