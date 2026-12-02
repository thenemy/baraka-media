# --- NEWS STYLE OVERRIDES (appended) ---
from PIL import ImageFont as _IF
IP = '/usr/share/fonts/opentype/inter/'
def NF(s, w='Bold'):
    return _IF.truetype(IP + ('Inter-' if w in ('Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold', 'Black') else 'InterDisplay-') + w + '.otf', s)
NAVY = (10, 22, 48); NRED = (200, 16, 30); NWHITE = (245, 247, 250); NBLUE = (24, 64, 140)
_bg = np.zeros((H, W, 3))
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - 700) / H) ** 2)
for c, (a, b) in enumerate(zip((22, 48, 96), (4, 8, 22))): _bg[..., c] = a * (1 - r * 1.4) + b * (r * 1.4)
_bg = np.clip(_bg, 0, 255).astype(np.uint8)
NBG = Image.fromarray(_bg).convert('RGBA')
_dots = Image.new('RGBA', (W, H), (0, 0, 0, 0)); _dd = ImageDraw.Draw(_dots)
rnd2 = random.Random(3)
for gy in range(160, 1140, 26):
    for gx in range(0, W, 26):
        v = math.sin(gx / 140 + gy / 90) + math.cos(gx / 70 - gy / 160)
        if v > .6: _dd.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=(90, 140, 220, 60))
NBG.alpha_composite(_dots)
def background(t):
    cv = NBG.copy(); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k in range(3):
        x = ((t * 160 + k * 520) % (W + 900)) - 450
        d.polygon([(x, 0), (x + 120, 0), (x - 500, H), (x - 620, H)], fill=(120, 170, 255, 14))
    cv.alpha_composite(L); return cv
def news_chrome(cv, t, tag, head, tagcol=NRED):
    d = ImageDraw.Draw(cv)
    # bug
    rr(d, [48, 60, 108, 120], 8, NRED); d.text((78, 90), 'B', font=NF(44, 'Black'), fill=NWHITE, anchor='mm')
    d.text((124, 90), 'BARAKA', font=NF(40, 'Black'), fill=NWHITE, anchor='lm'); d.text((124 + tw('BARAKA', NF(40, 'Black')) + 10, 90), 'NEWS', font=NF(40, 'Medium'), fill=(170, 190, 220), anchor='lm')
    on = (t * 1.2) % 1 < .6
    rr(d, [W - 330, 66, W - 190, 114], 8, NRED); d.text((W - 260, 90), 'JONLI', font=NF(30, 'Black'), fill=NWHITE, anchor='mm')
    if on: d.ellipse([W - 322, 82, W - 306, 98], fill=NWHITE)
    d.text((W - 60, 90), '18:00', font=NF(38, 'Bold'), fill=NWHITE, anchor='rm')
    # lower third
    if tag:
        tf = NF(36, 'Black'); w1 = tw(tag, tf) + 60
        rr(d, [48, 1262, 48 + w1, 1318], 0, tagcol); d.text((78, 1290), tag, font=tf, fill=NWHITE, anchor='lm')
    if head:
        hf = NF(54, 'ExtraBold'); lines = [head] if tw(head, hf) < 930 else None
        if lines is None:
            words = head.split(); lines = ['']
            for w_ in words:
                if tw((lines[-1] + ' ' + w_).strip(), hf) > 930: lines.append(w_)
                else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        hh = 82 * len(lines) + 20
        rr(d, [48, 1318, W - 48, 1318 + hh], 0, NWHITE)
        for i, l in enumerate(lines): d.text((80, 1318 + 51 + i * 82), l, font=hf, fill=NAVY, anchor='lm')
    # ticker
    rr(d, [0, 1560, W, 1626], 0, (6, 12, 28)); rr(d, [0, 1560, 190, 1626], 0, NBLUE)
    d.text((95, 1593), 'XABARLAR', font=NF(28, 'Black'), fill=NWHITE, anchor='mm')
    msg = "   iPhone egalari uchun ogohlantirish   •   iOS'ni yangilang   •   eskirgan iOS — maʼlumotlar xavf ostida   •"
    tf2 = NF(34, 'SemiBold'); fw = tw(msg, tf2); x = 190 - (t * 200) % fw
    while x < W:
        d.text((x, 1593), msg, font=tf2, fill=NWHITE, anchor='lm'); x += fw
    rr(d, [0, 1560, 190, 1626], 0, NBLUE); d.text((95, 1593), 'XABARLAR', font=NF(28, 'Black'), fill=NWHITE, anchor='mm')
def _clean(s): return ' '.join(w.split('|')[0].replace('_', ' ') for w in s.split())
def captions(cv, t):
    cur = None
    for i, (txt, key, a, b) in enumerate(PH):
        if TIMES[i][0] - .05 <= t < TIMES[i][1] + .25: cur = _clean(txt)
    if not cur: return
    d = ImageDraw.Draw(cv); f = NF(44, 'SemiBold')
    words = cur.split(); lines = ['']
    for w_ in words:
        if tw((lines[-1] + ' ' + w_).strip(), f) > 900: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    y0 = 1200 - 58 * (len(lines) - 1)
    for i, l in enumerate(lines):
        ww = tw(l, f); y = y0 + i * 58
        rr(d, [(W - ww) / 2 - 16, y - 30, (W + ww) / 2 + 16, y + 28], 4, (0, 0, 0, 170))
        d.text((W / 2, y), l, font=f, fill=NWHITE, anchor='mm')
def big_head(cv, t, lines, s, col=NRED):
    if s <= .02: return
    d = ImageDraw.Draw(cv); f = NF(96, 'Black')
    for i, l in enumerate(lines):
        y = 300 + i * 120; ww = tw(l, f); xo = (1 - eoc(seg(s, i * .15, .7 + i * .15))) * -W
        rr(d, [60 + xo, y - 62, 60 + ww + 50 + xo, y + 58], 0, col if i == 0 else NWHITE)
        d.text((85 + xo, y), l, font=f, fill=NWHITE if i == 0 else NAVY, anchor='lm')
def nquote(cv, s):
    if s <= .02: return
    d = ImageDraw.Draw(cv); x0 = 60 - (1 - eoc(s)) * 300; a = int(255 * clamp(s * 2))
    rr(d, [x0, 560, x0 + 960, 1040], 0, (255, 255, 255, int(.10 * a)))
    rr(d, [x0, 560, x0 + 12, 1040], 0, NRED + (a,))
    d.text((x0 + 50, 620), 'PAVEL DUROV', font=NF(40, 'Black'), fill=(255, 120, 130, a), anchor='lm')
    d.text((x0 + 50, 668), 'Telegram asoschisi · X, 27.11.2026', font=NF(30, 'Medium'), fill=(170, 190, 220, a), anchor='lm')
    for i, l in enumerate(["«iOS biroz eskirgan boʻlsa", "ham — barcha", "maʼlumotlaringiz xavf ostida»"]):
        d.text((x0 + 50, 770 + i * 78), l, font=NF(60, 'Bold'), fill=(245, 247, 250, a), anchor='lm')
SCENES = [(0.0, 'hook'), (T('d4') - .15, 'steps'), (T('tw') - .1, 'twist'), (T('kom') - .15, 'cta')]
LAND = .25
def world(t):
    t_glob[0] = t
    i, name, t0, t1 = scene_at(t)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if name == 'hook':
        if t < T('d2') - .1:
            big_head(cv, t, ['SHOSHILINCH', 'iPhone xavf ostida'], seg(t, 0, .5) if t > .0 else 1)
            phone(cv, 780, 820, 's1', s=.42, rot=6, shake=.8)
            warn(cv, 560, 760, (1 + .06 * math.sin(t * 9)) * .9)
        else:
            nquote(cv, seg(t, T('d2') - .1, T('d2') + .35))
            if t > T('d3') - .1:
                q = backOut(seg(t, T('d3') - .1, T('d3') + .25)); f = NF(46, 'Black')
                txt = 'BITTA SAYTNI OCHISH — YETARLI'; ww = tw(txt, f)
                if q > .02: rr(d, [540 - ww / 2 - 30, 440 - 40 * q, 540 + ww / 2 + 30, 440 + 40 * q], 0, NRED); d.text((540, 440), txt, font=f, fill=NWHITE, anchor='mm')
        news_chrome(cv, t, 'SHOSHILINCH XABAR', "iPhone egalari: iOS'ni zudlik bilan yangilang")
    elif name == 'steps':
        seq = [('s1', T('d5')), ('s2', T('d6') + .35), ('s3', T('d7', True) - .1), ('s4', T('tay') - .05)]
        cur = 's1'; nxt = None; k = 0
        for j in range(len(seq) - 1):
            if t >= seq[j + 1][1]: cur = seq[j + 1][0]
        for j in range(len(seq) - 1):
            st = seq[j + 1][1]
            if st <= t < st + .35: cur, nxt, k = seq[j][0], seq[j + 1][0], (t - st) / .35
        tap = None; tq = 0
        for scr, ta in (('s1', T('d6') - .05), ('s2', T('d7') + .3), ('s3', WT('d8', 3))):
            if ta <= t < ta + .4 and cur == scr and nxt is None: tap = TAPS[scr]; tq = (t - ta) / .4
        phone(cv, 540, 640, cur, nxt, k, s=.88 * lerp(.9, 1, eoc(seg(t, t0, t0 + .3))), tap=tap, tapq=tq)
        head = 'Hozir tekshiring'
        for key, txt in (('d5', '1-qadam: Sozlamalar'), ('d6', '2-qadam: Asosiy'), ('d7', '3-qadam: Dasturiy taʼminot yangilanishi'), ('d8', '4-qadam: Yangilash'), ('tay', 'Telefoningiz himoyalandi')):
            if t >= T(key) - .1: head = txt
        tag, col = ('YANGILANDI', (20, 150, 70)) if t >= T('tay') - .1 else ('QOʻLLANMA', NBLUE)
        d.text((540, 1105), 'RU: Настройки → Основные → Обновление ПО', font=NF(30, 'SemiBold'), fill=(170, 190, 220), anchor='mm')
        news_chrome(cv, t, tag, head, col)
    elif name == 'twist':
        q = seg(t, WT('tw', 3) - .1, WT('tw', 3) + .3)
        phone(cv, 540, 640, 's4', 's5', q, s=.88)
        if t < WT('tw', 3): news_chrome(cv, t, 'YANGILANDI', 'Telefoningiz himoyalandi', (20, 150, 70))
        else: news_chrome(cv, t, 'SOʻNGGI XABAR', 'Bepul buxgalteriya darsi ochiq', NRED)
    elif name == 'cta':
        phone(cv, 540, 600, 's5', s=.7, rot=0)
        news_chrome(cv, t, 'BARAKA EDU', 'Izohga yozing: DARS', NRED)
    return cv
def camera(t): return 1.0
def frame(t):
    cv = background(t); cv.alpha_composite(world(t))
    i, name, t0, t1 = scene_at(t)
    if i > 0 and t - t0 < .22:
        k = (t - t0) / .22; L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        x = -300 + k * (W + 600); d.polygon([(x - 300, 0), (x + 300, 0), (x, H), (x - 600, H)], fill=NRED + (235,))
        cv.alpha_composite(L)
    if t < .12: cv.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - t / .12)))))
    captions(cv, t)
    return cv.convert('RGB')
