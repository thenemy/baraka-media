def cup(sc=1.0):
    C = Image.new('RGBA', (260, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    for k in range(3):
        x = 95 + k * 35; d.arc([x - 14, 10, x + 14, 70], 90, 270, fill=(190, 170, 150), width=7)
    d.polygon([(40, 90), (220, 90), (195, 300), (65, 300)], fill=PAPER, outline=(200, 186, 160))
    rr(d, [30, 80, 230, 110], 12, CHAR); rr(d, [50, 160, 210, 230], 8, (150, 100, 60))
    d.text((130, 195), 'KOFE', font=F(40, 700), fill=PAPER, anchor='mm')
    return C
def taxi():
    C = Image.new('RGBA', (300, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    rr(d, [70, 40, 230, 110], 30, GOLD); rr(d, [20, 90, 280, 170], 30, GOLD)
    rr(d, [95, 55, 145, 100], 8, (200, 226, 240)); rr(d, [155, 55, 205, 100], 8, (200, 226, 240))
    for x in (75, 225): d.ellipse([x - 32, 140, x + 32, 204], fill=CHAR); d.ellipse([x - 13, 159, x + 13, 185], fill=GREY)
    rr(d, [120, 10, 180, 40], 8, CHAR); d.text((150, 25), 'TAXI', font=F(22, 700), fill=GOLD, anchor='mm')
    return C
def snack():
    C = Image.new('RGBA', (240, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.ellipse([20, 60, 220, 250], fill=(206, 140, 70)); d.ellipse([40, 70, 200, 230], fill=(230, 170, 96))
    for x, y in ((80, 120), (140, 110), (110, 170), (160, 170)): d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(110, 66, 40))
    return C
CUP, TAXI, SNACK = cup(), taxi(), snack()
def counter(t, a, b, v0, v1): return lerp(v0, v1, eoc(seg(t, a, b)))

SCENES = [(0.0, 'hook'), (T('his') - .15, 'calc'), (T('nat') - .15, 'res'), (T('oyl') - .15, 'cmp'), (T('ich') - .15, 'soft'), (T('kts') - .15, 'cta')]
def scene_at(t):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t); t0 = SCENES[i][0]
    t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL
    return i, SCENES[i][1], t0, t1
LAND = .45

def world(t):
    i, name, t0, t1 = scene_at(t)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if name == 'hook':
        bignum(cv, 540, 360, '25 000 × 260 = ?', backOut(seg(t, 0, .3)) * .85, col=GREEN, fg=GOLD, size=100)
        ring(cv, 540, 900, t, LAND, GOLD, 460)
        paste_c(cv, CUP, 540, 900, 1.6 * backOut(seg(t, 0, .45)), rot=4 * math.sin(t * 2))
        if t > T('yil') - .1: chip(cv, 540, 1290, '1 yilda qancha?', backOut(seg(t, T('yil') - .1, T('yil') + .25)), col=RED, fg=PAPER, size=72)
    elif name == 'calc':
        chip(cv, 540, 280, 'HISOBLAYMIZ', backOut(seg(t, t0, t0 + .3)), col=GREEN, fg=GOLD, size=66)
        if t > T('bk') - .1:
            paste_c(cv, CUP, 260, 560, .8 * backOut(seg(t, T('bk') - .1, T('bk') + .3)))
            bignum(cv, 680, 560, "25 000 so'm", backOut(seg(t, T('nar') - .1, T('nar') + .25)) * .75, col=PAPER, fg=INK, size=90)
        if t > T('h5') - .1:
            for k in range(5):
                q = backOut(seg(t, T('h5') - .1 + k * .08, T('h5') + .15 + k * .08))
                paste_c(cv, CUP, 180 + k * 180, 920, .5 * q)
            chip(cv, 540, 1080, 'haftada 5 kun', backOut(seg(t, WT('h5', 1), WT('h5', 1) + .25)), col=PAPER, fg=GREEN, size=56)
        if t > T('d260') - .1:
            v = counter(t, T('d260'), T('d260', True), 0, 260)
            bignum(cv, 540, 1300, f'{int(v)} kun / yil', backOut(seg(t, T('d260') - .1, T('d260') + .2)) * .85, col=GREEN, fg=GOLD, size=96)
    elif name == 'res':
        chip(cv, 540, 300, 'NATIJA', backOut(seg(t, t0, t0 + .3)), col=GREEN, fg=GOLD, size=70)
        v = counter(t, T('nat'), WT('nat', 2) + .3, 25000, 6500000)
        bignum(cv, 540, 760, fmt(v), backOut(seg(t, t0, t0 + .4)), col=RED, fg=PAPER, size=150)
        d.text((540, 960), "so'm / yil", font=F(64, 700), fill=GREY, anchor='mm')
        for k in range(9):
            q = seg(t, T('nat') + k * .12, T('nat') + .4 + k * .12)
            if q > 0: paste_c(cv, CUP, 140 + (k % 9) * 100, 1220 - 30 * math.sin(k), .35 * backOut(q), rot=(k - 4) * 6)
    elif name == 'cmp':
        card(cv, 540, 520, backOut(seg(t, T('oyl') - .1, T('oyl') + .3)), '7 274 000', GREEN, GOLD, rot=-2, sub="o'rtacha oylik")
        eq_sign(cv, 540, 800, seg(t, WT('oyl', 4), WT('oyl', 5) + .2), col=GREY)
        d.text((540, 800), '', font=F(10), fill=INK)
        card(cv, 540, 1080, backOut(seg(t, WT('oyl', 4), WT('oyl', 4) + .3)), '6 500 000', RED, PAPER, rot=2, sub='kofe / yil')
        if t > T('yan') - .1: stamp(cv, 540, 1330, '1 OYLIK → KOFE', seg(t, WT('yan', 4) - .1, WT('yan', 4) + .25), rot=-6, size=72, col=RED)
    elif name == 'soft':
        paste_c(cv, CUP, 540, 760, 1.3 * backOut(seg(t, t0, t0 + .4)), rot=3 * math.sin(t * 2))
        chip(cv, 540, 360, "Kofe ichmang — demayman", backOut(seg(t, t0 + .05, t0 + .35)), col=PAPER, fg=INK, size=56)
        if t > T('bil') - .1:
            bignum(cv, 540, 1180, 'Bilib iching', backOut(seg(t, WT('bil', 1) - .1, WT('bil', 1) + .25)) * .9, col=GREEN, fg=GOLD, size=100)
            check_badge(cv, 790, 620, seg(t, WT('bil', 2), WT('bil', 2) + .35), 64)
    elif name == 'cta':
        for k, (im, sc) in enumerate(((CUP, .55), (TAXI, .7), (SNACK, .7))):
            q = backOut(seg(t, WT('kts', k) - .1, WT('kts', k) + .25)) if t < T('jad') else 1
            paste_c(cv, im, 220 + k * 320, 360, sc * q)
        if t > T('jad') - .1:
            s = backOut(seg(t, T('jad') - .1, T('jad') + .35)) * .95
            if s > .02:
                w, h = 820, 400; C = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
                rr(cd, [18, 22, w + 18, h + 22], 16, (120, 90, 50, 60)); rr(cd, [6, 6, w + 6, h + 6], 16, PAPER)
                rr(cd, [6, 6, w + 6, 86], 16, GREEN); cd.rectangle([6, 60, w + 6, 86], fill=GREEN)
                cd.text((w / 2 + 6, 46), 'KICHIK XARAJATLAR', font=F(40, 700), fill=GOLD, anchor='mm')
                for r_, (a, b) in enumerate((('Kofe', '6 500 000'), ('Taksi', '2 340 000'), ('Gazak', '2 600 000'), ('Jami / yil', '?'))):
                    y = 130 + r_ * 66; last = r_ == 3
                    cd.text((40, y), a, font=F(38, 700 if last else 600), fill=RED if last else INK, anchor='lm')
                    cd.text((w - 30, y), b, font=F(40, 700), fill=RED if last else INK, anchor='rm')
                    cd.line([(30, y + 33), (w - 20, y + 33)], fill=(214, 200, 176), width=2)
                paste_c(cv, C, 540, 820, s, -1.5)
        if t > T('kom') - .1: bignum(cv, 540, 1150, 'Izohga: KOFE', backOut(seg(t, WT('kom', 1) - .1, WT('kom', 1) + .25)) * .85, col=GREEN, fg=GOLD, size=90)
        if t > T('yub') - .1: chip(cv, 540, 1340, "Do'stingizga yuboring", backOut(seg(t, T('yub') - .1, T('yub') + .3)), col=PAPER, fg=GREEN, size=54)
        if t > T('yub', True) - .2: chip(cv, 540, 200, 'Kelajagingiz barakasi', backOut(seg(t, T('yub', True) - .2, T('yub', True) + .2)), col=GREEN, fg=GOLD, size=56)
    return cv
