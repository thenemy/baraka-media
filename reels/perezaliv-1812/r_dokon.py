import sys; sys.path.insert(0, '/home/claude/rm')
from remake import *
A = '/home/claude/baraka-media/reels/v07_dokon_3qism.mp4'

def row(cv, y, l, v, t, ta, col=INK, sz=50, lcol=GREY):
    text_at(cv, (160, y), l, sz - 4, lcol, IB, seg(t, ta, ta + 0.3)); text_at(cv, (920, y), v, sz, col, IX, seg(t, ta + 0.15, ta + 0.9), 'ra', count=True)

def d_hook(cv, t, lt):
    b = card(cv, (230, 1150, 850, 1450), seg(lt, 0.2, 0.5))
    if b:
        text_at(cv, (540, 1200), 'NARX', 36, GREY, IB, 1, 'mm')
        text_at(cv, (540, 1290), '10 000', 96, INK, IX, 1, 'mm')
        strike(cv, 370, 1295, 710, t, 1.1)
        text_at(cv, (540, 1395), '10 300 soʻm', 60, GREEN, IX, seg(t, 1.6, 2.0), 'mm')
    if lt > 1.0: pill(cv, 860, 1080, '+3%', GOLD, GREEN, sz=60, h=110, anchor='m')

def d_x2(cv, t, lt):
    if lt > 0.5: pill(cv, 540, 1300, 'FOYDA ×2 ?!', (255, 255, 255), RED, sz=64, h=120, anchor='m')

def d_old(cv, t, lt):
    b = card(cv, (110, 1180, 970, 1460), seg(t, 7.2, 7.6))
    if b:
        text_at(cv, (160, 1210), 'Oldingi qism:', 38, GREY, IB, 1)
        row(cv, 1270, 'Savdo:', '50 000 000', t, 9.3)
        row(cv, 1360, 'Qoʻlga:', '1 216 000', t, 14.0, RED, 60, RED)

def d_new(cv, t, lt):
    b = card(cv, (110, 1150, 970, 1500), seg(t, 16.8, 17.2))
    if not b: return
    text_at(cv, (160, 1180), 'Narx +3% dan keyin:', 38, GREY, IB, 1)
    row(cv, 1250, 'Savdo:', '51 500 000', t, 21.2)
    if t > 21.3: pill(cv, 930, 1120, '+1 500 000', GOLD, GREEN, sz=38, h=70, anchor='m')
    row(cv, 1340, 'Xarajat:', '46 000 000', t, 27.4)
    text_at(cv, (160, 1430), 'tovar · ijara · maosh — oʻzgarmadi', 34, GREY, IM, seg(t, 24.2, 24.6))

def d_tax(cv, t, lt):
    b = card(cv, (110, 1080, 970, 1580), seg(t, 29.1, 29.5))
    if not b: return
    row(cv, 1120, 'Aylanma soligʻi 4%', '−2 060 000', t, 30.5, RED, 46)
    row(cv, 1200, 'Ijtimoiy soliq', '−720 000', t, 34.6, RED, 46)
    row(cv, 1290, 'Sof foyda:', '2 720 000', t, 37.0, GREEN, 56, GREEN)
    row(cv, 1380, 'Dividend 5%', '−136 000', t, 42.0, RED, 42)
    if t > 44.0:
        ImageDraw.Draw(cv).line([(160, 1450), (920, 1450)], fill=(225, 220, 205), width=3)
        row(cv, 1475, 'Qoʻlga:', '2 584 000', t, 44.0, GREEN, 70, GREEN)

def bars(cv, t, t0):
    b = card(cv, (110, 1000, 970, 1600), seg(t, t0, t0 + 0.3))
    if not b: return
    text_at(cv, (160, 1035), 'Egasining qoʻliga:', 38, GREY, IB, 1)
    d = ImageDraw.Draw(cv); base = 1540; mx = 400
    for i, (lab, v, col) in enumerate([('Oldin', 1216000, GREY), ('Endi', 2584000, GREEN)]):
        g = eoc(seg(t, t0 + 0.3 + i * 0.5, t0 + 1.1 + i * 0.5)); h = int(mx * v / 2584000 * g); x = 170 + i * 240
        if h > 2: d.rounded_rectangle((x, base - h, x + 180, base), 18, fill=col)
        if g > 0.05: text_at(cv, (x + 90, base - h - 40), f'{int(v*g):,}'.replace(',', ' '), 40, INK, IX, 1, 'mm')
        text_at(cv, (x + 90, base + 30), lab, 34, GREY, IB, 1, 'mm')
    price_tag(cv, t, t0 + 1.6, 'FOYDA', '×2,1', 'ikki barobardan koʻp', (820, 1330), rot=-6)

def d_x21(cv, t, lt): bars(cv, t, 46.0)
def d_nega(cv, t, lt):
    bars(cv, t, 44.0)
    if t > 49.6: pill(cv, 540, 1700, 'XARAJAT OʻZGARMADI', GREEN, GOLD, sz=42, h=86, anchor='m')

def d_cta(cv, t, lt):
    if lt > 0.3: pill(cv, 540, 1560, 'BEPUL DARS', GOLD, GREEN, sz=52, h=100, anchor='m')
    if t > 56.9: pill(cv, 540, 1690, 'IZOHDA «+» QOLDIRING ↓', GREEN, GOLD, sz=40, h=84, anchor='m')

def d_end(cv, t, lt):
    a = eoc(seg(lt, 0, 0.4)); card(cv, (120, 760, 960, 1160), a, fill=GREEN)
    text_at(cv, (540, 900), 'BARAKA EDU', 96, (255, 255, 255), IX, a, 'mm')
    text_at(cv, (540, 1000), 'KELAJAGINGIZ BARAKASI', 38, GOLD, IB, a, 'mm')
    text_at(cv, (540, 1075), 'barakaeducation.uz', 36, (220, 230, 225), IM, a, 'mm')

S = [
    dict(t0=0, t1=4.1, clip=(f'{ST}/01_karta.mp4', 0.5), head='Narxni bor-yoʻgʻi 3% oshirsam...', hl=['3%'], draw=d_hook),
    dict(t0=4.1, t1=6.9, clip=(f'{ST}/counting money .mp4', 3.0), head='foydam ikki barobardan ham koʻp oʻsadimi?', hl=['ikki', 'barobardan'], draw=d_x2),
    dict(t0=6.9, t1=12.1, clip=(f'{ST}/office work documents.mp4', 2.0), head='Eslaysizmi, oldingi qismda doʻkon oyiga 50 million soʻmlik savdo qilgandi.', hsize=62, draw=d_old),
    dict(t0=12.1, t1=16.6, clip=(f'{ST}/office work documents.mp4', 7.5), head='Egasining qoʻliga esa bor-yoʻgʻi 1 216 000 soʻm qolgandi.', hl=['1', '216', '000'], draw=d_old),
    dict(t0=16.6, t1=19.0, clip=(f'{ST}/01_karta.mp4', 4.0), head='Endi narxni 3% ga oshiramiz.', hl=['3%'], draw=d_new),
    dict(t0=19.0, t1=24.0, clip=(f'{ST}/counting money .mp4', 6.0), head='Xaridorlar oʻsha-oʻsha boʻlsa, savdo 51 500 000 ga chiqadi.', hl=['51', '500', '000'], draw=d_new),
    dict(t0=24.0, t1=29.0, clip=(f'{ST}/02_pul_stol.mp4', 1.0), head='Tovar, ijara, maosh — hech narsa oʻzgarmadi. Hammasi boʻlib 46 million.', hsize=62, draw=d_new),
    dict(t0=29.0, t1=36.2, clip=(f'{ST}/accountant working computer.mp4', 0.5), head='Aylanma soligʻi 4% — 2 060 000. Ijtimoiy soliq oʻsha-oʻsha: 720 000.', hsize=60, draw=d_tax),
    dict(t0=36.2, t1=46.0, clip=(f'{ST}/02_pul_stol.mp4', 6.0), head='Sof foyda — 2 720 000. Dividenddan keyin qoʻlga 2 584 000 qoladi.', hsize=60, hl=['2', '584', '000'], draw=d_tax),
    dict(t0=46.0, t1=48.1, clip=(f'{ST}/business growth chart statistics.mp4', 1.0), head='Ikki barobardan ham koʻp!', hl=['ikki', 'barobardan'], draw=d_x21),
    dict(t0=48.1, t1=54.6, clip=(f'{ST}/salary money cash.mp4', 4.0), head='Nega? Chunki xarajat oʻzgarmadi. Har bir qoʻshimcha soʻm deyarli toʻliq foydaga qoʻshildi.', hsize=58, hl=['xarajat'], draw=d_nega),
    dict(t0=54.6, t1=61.2, clip=(f'{OS}/no subs + 1C.mp4', 2.0, dict(fit=True, crop='780:680:995:225')), head='Uydan turib buxgalteriyani oʻrganmoqchimisiz?', hl=['buxgalteriyani'], draw=d_cta),
    dict(t0=61.2, t1=99, clip=None, draw=d_end),
]
if __name__ == '__main__':
    T = 63.4
    if sys.argv[1] == 'test': render(S, A, '/home/claude/rm/t_dokon.jpg', T, 'DOʻKON · FOYDA', test=[float(x) for x in sys.argv[2:]])
    else: render(S, A, sys.argv[1], T, 'DOʻKON · FOYDA')
