# --- LIGHT MINIMAL STYLE OVERRIDES ---
LBG = (247, 246, 242); LINK = (34, 38, 46); LGREY = (130, 136, 146); LACC = (26, 84, 62); LCARD = (255, 255, 255)
_wmask = Image.new('L', (1000, 905), 0); ImageDraw.Draw(_wmask).rounded_rectangle([0, 0, 999, 904], 36, fill=255)
def background(t):
    return Image.new('RGBA', (W, H), LBG + (255,))
def win_paste(cv, path):
    im = Image.open(path).convert('RGBA').resize((1000, 905), Image.LANCZOS); im.putalpha(_wmask)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([46, 356, 1046, 1261], 36, fill=(0, 0, 0, 28))
    cv.alpha_composite(sh); cv.alpha_composite(im, (40, 345))
def news_chrome(cv, t, tag, head, tagcol=None):
    d = ImageDraw.Draw(cv)
    d.text((60, 120), 'BARAKA', font=NF(34, 'Black'), fill=LINK, anchor='lm')
    d.text((60 + tw('BARAKA', NF(34, 'Black')) + 10, 120), 'NEWS', font=NF(34, 'Medium'), fill=LGREY, anchor='lm')
    if tag: d.text((W - 60, 120), tag.capitalize() if tag.isupper() else tag, font=NF(30, 'SemiBold'), fill=LACC, anchor='rm')
    d.line([(60, 160), (W - 60, 160)], fill=(225, 223, 216), width=2)
    if head:
        hf = NF(60, 'ExtraBold'); words = head.split(); lines = ['']
        for w_ in words:
            if tw((lines[-1] + ' ' + w_).strip(), hf) > 960: lines.append(w_)
            else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        y0 = 250 - 36 * (len(lines) - 1)
        for i, l in enumerate(lines): d.text((60, y0 + i * 72), l, font=hf, fill=LINK, anchor='lm')
def captions(cv, t):
    cur = None
    for i, (txt, key, a, b) in enumerate(PH):
        if TIMES[i][0] - .05 <= t < TIMES[i][1] + .25: cur = _clean(txt)
    if not cur: return
    d = ImageDraw.Draw(cv); f = NF(48, 'SemiBold'); words = cur.split(); lines = ['']
    for w_ in words:
        if tw((lines[-1] + ' ' + w_).strip(), f) > 920: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    for i, l in enumerate(lines): d.text((W / 2, 1340 + i * 62), l, font=f, fill=LINK, anchor='mm')
def world(t):
    t_glob[0] = t
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    (key, fr), st = seg_now(t)
    frames = FR[fr]; i = min(len(frames) - 1, max(0, int((t - st) * 30)))
    win_paste(cv, frames[i])
    if key in CHESS:
        f = NF(24, 'SemiBold'); txt = 'Video: FIDE'; ww = tw(txt, f)
        rr(d, [1040 - ww - 40, 1225, 1020, 1245 + 4], 12, (255, 255, 255, 200)); d.text((1020 - 20, 1237), txt, font=f, fill=LINK, anchor='rm')
    tag, head = HEADS[0][1], HEADS[0][2]
    for k, tg, hd in HEADS:
        if t >= (0 if k == 'h0' else T(k) - .12): tag, head = tg, hd
    if t < T('s400', True):
        head = None; d.text((60, 250), '2 kun —', font=NF(84, 'ExtraBold'), fill=LINK, anchor='lm')
        d.text((60 + tw('2 kun — ', NF(84, 'ExtraBold')), 250), '400 000 $', font=NF(84, 'ExtraBold'), fill=LACC, anchor='lm')
    news_chrome(cv, t, tag, head)
    return cv
def frame(t):
    cv = background(t); cv.alpha_composite(world(t)); captions(cv, t); return cv
