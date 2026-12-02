import glob as _g
FR = {k: sorted(_g.glob(f'/home/claude/chess/fr_{k}/*.jpg')) for k in ('h0','s400','p5','komp','lek','p6','y13','rux','y25','his','bir','ikk','hbu','kur')}
FR['ctaA'] = sorted(_g.glob('/home/claude/stock/fA/*.jpg')); FR['ctaB'] = sorted(_g.glob('/home/claude/stock/fB/*.jpg'))
ORDER = [('h0','h0'),('s400','s400'),('p5','p5'),('komp','komp'),('lek','lek'),('p6','p6'),('y13','y13'),('rux','rux'),('y25','y25'),('his','his'),('bir','bir'),('ikk','ikk'),('hbu','hbu'),('kur','kur'),('kom','ctaA'),('bep','ctaB')]
CHESS = {'h0','s400','p5','komp','lek','p6','y13','rux','y25','his','bir','ikk','hbu'}
def seg_now(t):
    cur = ORDER[0]; st = 0.0
    for key, fr in ORDER:
        s = 0.0 if key == 'h0' else T(key) - .12
        if t >= s: cur, st = (key, fr), s
    return cur, st
HEADS = [('h0', 'SHOSHILINCH XABAR', 'Sindarov 2 kunda 400 000 $ yutdi'), ('p5', '5-PARTIYA', 'Gukesh 31-yurishda xato qildi'), ('p6', '6-PARTIYA', 'Sindarov ruxini qurbon qildi'), ('his', 'HISOB', 'Sindarov 4 : 2 Gukesh'), ('bir', 'TAHLIL', 'Hisobni bilgan yutadi'), ('kur', 'BARAKA EDU', '2 oyda buxgalteriya va 1C'), ('kom', 'BARAKA EDU', 'Izohga yozing: HISOB')]
SCENES = [(0.0, 'main')]
LAND = .25
def world(t):
    t_glob[0] = t
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    (key, fr), st = seg_now(t)
    frames = FR[fr]; i = min(len(frames) - 1, max(0, int((t - st) * 30)))
    cv.alpha_composite(Image.open(frames[i]).convert('RGBA'), (0, 150))
    if key in CHESS:
        f = NF(26, 'Black'); txt = 'Video: FIDE'
        rr(d, [W - 48 - tw(txt, f) - 30, 172, W - 48, 212], 0, (0, 0, 0, 170)); d.text((W - 63, 192), txt, font=f, fill=NWHITE, anchor='rm')
    if t < T('s400', True):
        big_head(cv, t, ['2 KUN', '400 000 $'], 1)
    tag, head = HEADS[0][1], HEADS[0][2]
    for k, tg, hd in HEADS:
        if t >= (0 if k == 'h0' else T(k) - .12): tag, head = tg, hd
    news_chrome(cv, t, tag, head, (20, 110, 60) if tag == 'BARAKA EDU' else NRED)
    return cv
def frame(t):
    cv = background(t); cv.alpha_composite(world(t))
    (key, fr), st = seg_now(t)
    if key != 'h0' and t - st < .1:
        a = int(160 * (1 - (t - st) / .1)); cv.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, a)))
    captions(cv, t)
    return cv
