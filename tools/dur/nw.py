SCR = {k: Image.open(f'/home/claude/ios/{k}.png').convert('RGBA') for k in ('s1', 's2', 's3', 's4', 's5')}
PS = .48; PW, PH_ = int(1080 * PS), int(2340 * PS)
_mask = Image.new('L', (PW, PH_), 0); ImageDraw.Draw(_mask).rounded_rectangle([0, 0, PW - 1, PH_ - 1], 56, fill=255)
SCRS = {}
for k, im in SCR.items():
    s = im.resize((PW, PH_), Image.LANCZOS); s.putalpha(_mask); SCRS[k] = s
def phone(cv, cx, cy, scr_a, scr_b=None, k=0.0, s=1.0, rot=0.0, tap=None, tapq=0.0, shake=0.0):
    if s <= .02: return
    B = 22; C = Image.new('RGBA', (PW + 2 * B + 40, PH_ + 2 * B + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [26, 30, PW + 2 * B + 26, PH_ + 2 * B + 30], 80, (0, 0, 0, 70))
    rr(d, [12, 12, PW + 2 * B + 12, PH_ + 2 * B + 12], 78, (24, 24, 28))
    inner = Image.new('RGBA', (PW, PH_), (0, 0, 0, 0))
    if scr_b is None or k <= 0: inner.alpha_composite(SCRS[scr_a])
    else:
        e = ease(k); off = int(PW * e)
        a = SCRS[scr_a].copy(); b = SCRS[scr_b]
        inner.alpha_composite(a, (-off, 0)) if off < PW else None
        inner.alpha_composite(b, (PW - off, 0)) if PW - off < PW else None
        inner.putalpha(_mask)
    C.alpha_composite(inner, (12 + B, 12 + B))
    d.rounded_rectangle([12 + B + PW / 2 - 80, 12 + B + 18, 12 + B + PW / 2 + 80, 12 + B + 56], 19, fill=(10, 10, 12))
    if tap and tapq > 0:
        tx, ty = 12 + B + tap[0] * PS, 12 + B + tap[1] * PS; r = 30 + 40 * tapq
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(120, 120, 130, int(150 * (1 - tapq))))
        d.ellipse([tx - 26, ty - 26, tx + 26, ty + 26], fill=(80, 80, 90, int(170 * (1 - tapq * .7))))
    if shake: cx += 14 * math.sin(t_glob[0] * 60) * shake; rot += 2.5 * math.sin(t_glob[0] * 47) * shake
    paste_c(cv, C, cx, cy, s, rot)
t_glob = [0.0]
def warn(cv, cx, cy, s):
    if s <= .02: return
    C = Image.new('RGBA', (300, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.polygon([(150, 10), (290, 255), (10, 255)], fill=RED); d.polygon([(150, 50), (255, 235), (45, 235)], fill=(255, 214, 80))
    rr(d, [138, 100, 162, 185], 10, INK); d.ellipse([136, 198, 164, 226], fill=INK)
    paste_c(cv, C, cx, cy, s)
def news_bar(cv, t, a):
    if a <= 0: return
    d = ImageDraw.Draw(cv)
    rr(d, [0, 1690, W, 1790], 0, (180, 20, 24, int(255 * a)))
    rr(d, [0, 1690, 260, 1790], 0, (255, 255, 255, int(255 * a)))
    d.text((130, 1740), 'DIQQAT', font=F(48, 700), fill=(180, 20, 24, int(255 * a)), anchor='mm')
    msg = "  iPhone egalari uchun ogohlantirish  •  iOS'ni yangilang  •  eskirgan iOS — xavf  •"
    fw = tw(msg, F(44, 700)); x = 260 - (t * 220) % fw
    while x < W:
        d.text((x, 1740), msg, font=F(44, 700), fill=(255, 255, 255, int(255 * a)), anchor='lm'); x += fw
    rr(d, [0, 1690, 260, 1790], 0, (255, 255, 255, int(255 * a)))
    d.text((130, 1740), 'DIQQAT', font=F(48, 700), fill=(180, 20, 24, int(255 * a)), anchor='mm')
def quote(cv, cx, cy, s):
    if s <= .02: return
    w, h = 900, 430; C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [16, 20, w + 16, h + 20], 30, (0, 0, 0, 60)); rr(d, [6, 6, w + 6, h + 6], 30, PAPER)
    d.text((50, 90), '“', font=F(150, 700), fill=RED, anchor='lm')
    for i, l in enumerate(["iOS biroz eskirgan boʻlsa ham —", "barcha maʼlumotlaringiz", "xavf ostida."]):
        d.text((60, 160 + i * 66), l, font=F(52, 700), fill=INK, anchor='lm')
    d.text((60, 375), 'Pavel Durov, X · 27.11.2026', font=F(38, 600), fill=GREY, anchor='lm')
    paste_c(cv, C, cx, cy, s, -1.5)

SCENES = [(0.0, 'hook'), (T('d4') - .15, 'steps'), (T('tw') - .1, 'twist'), (T('kom') - .15, 'cta')]
def scene_at(t):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t); t0 = SCENES[i][0]
    t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL
    return i, SCENES[i][1], t0, t1
LAND = .3
TAPS = {'s1': (540, 1080), 's2': (540, 480), 's3': (540, 1045)}
def world(t):
    t_glob[0] = t
    i, name, t0, t1 = scene_at(t)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if name != 'cta': news_bar(cv, t, 1.0 if t < T('tw') else 0)
    if name == 'hook':
        bignum(cv, 540, 300, "iPhone? iOS'ni yangilang!", .78 * (1 + .05 * math.exp(-5 * t) * math.sin(14 * t)), col=RED, fg=PAPER, size=84)
        phone(cv, 540, 900, 's1', s=.62, rot=-6, shake=1 if t < T('d2') else .3)
        warn(cv, 760, 640, backOut(seg(t, .05, .35)) * (1 + .08 * math.sin(t * 9)))
        if t > T('d2') - .1: quote(cv, 540, 1150, backOut(seg(t, T('d2') - .1, T('d2') + .3)))
        if t > T('d3') - .1: chip(cv, 540, 1400, 'faqat saytni ochish — yetarli', backOut(seg(t, T('d3') - .1, T('d3') + .25)), col=INK, fg=(255, 214, 80), size=52)
    elif name == 'steps':
        # timeline: d5 s1 tap, d6 slide to s2? -> tap Asosiy at d6, slide s2, tap at d7, slide s3, tap button at d8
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
        sc = .78; phone(cv, 540, 860, cur, nxt, k, s=sc * lerp(.85, 1, backOut(seg(t, t0, t0 + .35))), tap=tap, tapq=tq)
        lab = None
        for key, txt in (('d4', 'Hozir tekshiring'), ('d5', '1. Sozlamalar'), ('d6', '2. Asosiy'), ('d7', '3. Yangilanish'), ('d8', "4. Yangilash"), ('tay', 'Tayyor ✓')):
            if t >= T(key) - .1: lab = (key, txt)
        if lab: chip(cv, 540, 210, lab[1], backOut(seg(t, T(lab[0]) - .1, T(lab[0]) + .2)), col=GREEN if lab[0] == 'tay' else INK, fg=GOLD if lab[0] == 'tay' else PAPER, size=60)
        d.text((540, 1440), 'Rus tilida: Настройки → Основные → Обновление ПО', font=F(32, 600), fill=GREY, anchor='mm')
        if t > T('xav') - .1: check_badge(cv, 800, 470, seg(t, T('xav'), T('xav') + .35), 70)
    elif name == 'twist':
        q = seg(t, WT('tw', 3) - .1, WT('tw', 3) + .3)
        phone(cv, 540, 860, 's4', 's5', q, s=.78)
        if t < WT('tw', 3): chip(cv, 540, 210, 'Va endi...', backOut(seg(t, t0, t0 + .25)), col=INK, fg=PAPER, size=60)
        else: chip(cv, 540, 210, 'Bepul dars ochiq', backOut(seg(t, WT('tw', 3), WT('tw', 3) + .25)), col=GREEN, fg=GOLD, size=60)
    elif name == 'cta':
        phone(cv, 540, 720, 's5', s=.6, rot=-4)
        bignum(cv, 540, 1270, 'Izohga: DARS', backOut(seg(t, WT('kom', 1) - .1, WT('kom', 1) + .25)) * .85, col=GREEN, fg=GOLD, size=96)
        if t > T('yub') - .1: chip(cv, 540, 1440, "Hali yangilamagan do'stingizga", backOut(seg(t, T('yub') - .1, T('yub') + .3)), col=PAPER, fg=GREEN, size=50)
        if t > T('yub', True) - .2: chip(cv, 540, 210, 'Kelajagingiz barakasi', backOut(seg(t, T('yub', True) - .2, T('yub', True) + .2)), col=GREEN, fg=GOLD, size=56)
    return cv
