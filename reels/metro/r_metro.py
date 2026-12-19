import sys; sys.path.insert(0, '/home/claude/rm')
from remake import *

# временные кадры: улица/город вместо метро — заменить на Syomka/2026-12-19_metro/*
SY = '/mnt/user-data/uploads/Baraka Marketing/Syomka/2026-12-19_metro'
def M(name, fallback):
    p = f'{SY}/{name}'
    return p if os.path.exists(p) else fallback
STREET = f'{OS}/streets.mp4'
TURN = M('01_turniket.mp4', STREET)
POEZD = M('02_poyezd.mp4', STREET)
ESK = M('03_eskalator.mp4', f'{ST}/Tashkent city skyline.mp4')
VAGON = M('04_vagon.mp4', STREET)
WATCH = '/home/claude/w/watch.mp4'


def row(cv, y, l, v, t, ta, col=INK, sz=52, lcol=GREY):
    text_at(cv, (150, y), l, sz - 8, lcol, IB, seg(t, ta - 0.2, ta + 0.1))
    text_at(cv, (930, y), v, sz, col, IX, seg(t, ta, ta + 0.8), 'ra', count=True)


def d_hook(cv, t, lt):
    b = card(cv, (240, 1160, 840, 1480), seg(lt, 0.1, 0.4))
    if b:
        text_at(cv, (540, 1215), 'METRO · 1 YOʻL', 34, GREY, IB, 1, 'mm')
        text_at(cv, (540, 1305), '1 200', 104, INK, IX, 1, 'mm')
        strike(cv, 380, 1310, 700, t, 2.6)
        text_at(cv, (540, 1420), '2 500 soʻm', 66, RED, IX, seg(t, 2.9, 3.3), 'mm')
    if t > 3.6: pill(cv, 850, 1090, '×2', (255, 255, 255), RED, sz=60, h=110, anchor='m')


def d_arzon(cv, t, lt):
    if t > 7.2: pill(cv, 540, 1320, 'ARZONLASHDI ?!', (255, 255, 255), GREEN, sz=70, h=130, anchor='m')


def d_2018(cv, t, lt):
    card(cv, (100, 1080, 980, 1560), seg(t, 10.6, 11.0))
    text_at(cv, (150, 1120), '2018', 46, GREEN, IX, seg(t, 10.7, 11.0))
    row(cv, 1220, 'Yoʻl haqi', '1 200', t, 13.0)
    row(cv, 1320, 'Oʻrtacha oylik', '1 548 300', t, 15.6)
    row(cv, 1420, 'Ish vaqti', '168 soat', t, 18.7)


def big_min(cv, t, t0, val, year, col):
    a = eoc(seg(t, t0, t0 + 0.35)); card(cv, (180, 1120, 900, 1520), a)
    text_at(cv, (540, 1180), f'{year} · 1 yoʻl =', 40, GREY, IB, a, 'mm')
    text_at(cv, (540, 1320), val, 150, col, IX, a, 'mm')
    text_at(cv, (540, 1450), 'daqiqalik ish', 46, INK, IB, a, 'mm')


def d_7(cv, t, lt): big_min(cv, t, 21.0, '≈ 7,8', '2018', RED)


def d_2026(cv, t, lt):
    card(cv, (100, 1120, 980, 1480), seg(t, 24.2, 24.6))
    text_at(cv, (150, 1160), '2026', 46, GREEN, IX, seg(t, 24.3, 24.6))
    row(cv, 1260, 'Yoʻl haqi', '2 500', t, 26.2)
    row(cv, 1360, 'Oʻrtacha oylik', '7 274 000', t, 28.5)


def d_3(cv, t, lt): big_min(cv, t, 30.8, '≈ 3,5', '2026', GREEN2)


def d_bars(cv, t, lt):
    card(cv, (100, 900, 980, 1620), seg(t, 33.3, 33.7))
    base = 1520; d = ImageDraw.Draw(cv)
    for i, (lab, k, t0, col) in enumerate([('Yoʻl haqi', 2.1, 33.8, RED), ('Oylik', 4.7, 35.9, GREEN2)]):
        p = eoc(seg(t, t0, t0 + 1.2)); x0 = 230 + i * 360; h = int(120 * (1 + (k - 1) * p))
        if seg(t, t0 - 0.1, t0) <= 0: continue
        d.rounded_rectangle((x0, base - h + OFF[0], x0 + 260, base + OFF[0]), 24, fill=col)
        text_at(cv, (x0 + 130, base - h - 60), f'×{1 + (k - 1) * p:.1f}'.replace('.', ','), 64, col, IX, 1, 'mm')
        text_at(cv, (x0 + 130, base + 50), lab, 38, INK, IB, 1, 'mm')
    if t > 39.8: pill(cv, 540, 1680, 'METRO 2,3× ARZON', GOLD, GREEN, sz=54, h=104, anchor='m')


def d_daq(cv, t, lt):
    if t > 42.5: pill(cv, 540, 1380, 'DAQIQA', GOLD, GREEN, sz=96, h=170, anchor='m')


def d_siz(cv, t, lt):
    if t > 45.6: pill(cv, 540, 1450, 'bu — oʻrtacha oylik', INK, (255, 255, 255), sz=44, h=90, anchor='m')
    if t > 49.4: pill(cv, 540, 1580, 'SIZDA NECHA DAQIQA? ↓', GREEN, GOLD, sz=48, h=96, anchor='m')


def d_cta(cv, t, lt):
    if t > 54.2: pill(cv, 540, 1560, 'DOʻSTINGIZGA YUBORING', GOLD, GREEN, sz=50, h=100, anchor='m')


def d_end(cv, t, lt):
    a = eoc(seg(lt, 0, 0.4)); card(cv, (120, 760, 960, 1160), a, fill=GREEN)
    text_at(cv, (540, 900), 'BARAKA EDU', 96, (255, 255, 255), IX, a, 'mm')
    text_at(cv, (540, 1000), 'KELAJAGINGIZ BARAKASI', 38, GOLD, IB, a, 'mm')
    text_at(cv, (540, 1075), 'barakaeducation.uz', 36, (220, 230, 225), IM, a, 'mm')


S = [
    dict(t0=0, t1=4.8, clip=(TURN, 0.5), head='Metroda yoʻl haqi 1_200 dan 2_500 ga chiqdi.', hl=['2_500', '2 500'], draw=d_hook),
    dict(t0=4.8, t1=8.1, clip=(POEZD, 3.0), head='Lekin men uchun metro 2 barobar arzonlashdi.', hl=['arzonlashdi.'], draw=d_arzon),
    dict(t0=8.1, t1=10.5, clip=(f'{ST}/02_pul_stol.mp4', 1.0), head='Qanday qilib? Hisoblaymiz.'),
    dict(t0=10.5, t1=20.7, clip=(f'{ST}/counting money .mp4', 1.0), head='2018-yil', hsize=80, draw=d_2018),
    dict(t0=20.7, t1=24.1, clip=(ESK, 0.3), head='Bitta yoʻl — qariyb 8 daqiqalik ish.', hl=['8'], draw=d_7),
    dict(t0=24.1, t1=30.6, clip=(f'{ST}/counting money .mp4', 8.0), head='Endi bugun', hsize=80, draw=d_2026),
    dict(t0=30.6, t1=33.2, clip=(VAGON, 1.0), head='Bitta yoʻl — 3,5 daqiqalik ish.', hl=['3,5'], draw=d_3),
    dict(t0=33.2, t1=40.7, clip=(f'{ST}/business growth chart statistics.mp4', 1.0), head='Narx 2 barobar, oylik 4,7 barobar oshdi.', hsize=62, hl=['4,7'], draw=d_bars),
    dict(t0=40.7, t1=43.5, clip=(WATCH, 0.0), head='Narxni soʻmda emas, ish vaqtida oʻlchang.', hl=['ish', 'vaqtida'], draw=d_daq),
    dict(t0=43.5, t1=51.8, clip=(f'{ST}/Tashkent city skyline.mp4', 0.0), head='Oyligingizni boʻlib koʻring: bitta yoʻl necha daqiqangiz?', hsize=62, draw=d_siz),
    dict(t0=51.8, t1=57.0, clip=(STREET, 6.0), head='Keyingi safar qaysi narxni hisoblaylik?', hsize=64, draw=d_cta),
    dict(t0=57.0, t1=99, clip=None, draw=d_end),
]
if __name__ == '__main__':
    T = 58.6; A = os.environ.get('VO', '/home/claude/w/sil.wav')
    if sys.argv[1] == 'test': render(S, A, '/home/claude/w/t_metro.jpg', T, 'NARX · DAQIQADA', test=[float(x) for x in sys.argv[2:]])
    else: render(S, A, sys.argv[1], T, 'NARX · DAQIQADA')
