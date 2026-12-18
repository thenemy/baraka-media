import sys; sys.path.insert(0, '/home/claude/rm')
from remake import *
A = '/home/claude/baraka-media/reels/v01_xususiy_maktab.mp4'

def d_hook(cv, t, lt):
    b = card(cv, (110, 1180, 970, 1440), seg(lt, 0.8, 1.2))
    if b:
        text_at(cv, (160, 1225), 'Xususiy maktab puli', 52, INK, IX, seg(lt, 1.0, 1.4))
        text_at(cv, (160, 1320), 'Soliq kamayadimi?', 52, GOLD, IX, seg(lt, 2.0, 2.4))

def d_ort(cv, t, lt):
    if lt > 0.6: pill(cv, 540, 1250, 'ORTIQCHA SOLIQ?!', (255, 255, 255), RED, sz=52, h=100, anchor='m')

def d_karta(cv, t, lt):
    b = card(cv, (110, 1220, 970, 1420), seg(lt, 0.3, 0.7))
    if b:
        text_at(cv, (160, 1280), 'Oylik  →  karta  →  maktab', 56, INK, IX, seg(lt, 0.5, 0.9))
        if t >= 10.0:
            strike(cv, 155, 1318, 925, t, 10.2)
            text_at(cv, (160, 1355), 'Bu — xato!', 46, RED, IX, seg(t, 10.6, 10.9))

def d_yol(cv, t, lt):
    b = card(cv, (110, 1180, 970, 1470), seg(lt, 0.2, 0.6))
    if b:
        text_at(cv, (160, 1215), 'Toʻgʻri yoʻl:', 38, GREY, IB, 1)
        text_at(cv, (160, 1265), 'Oylik  →  maktab', 74, GREEN, IX, seg(lt, 0.6, 1.0))
        text_at(cv, (160, 1375), 'ish beruvchi oʻtkazadi', 42, INK, IB, seg(lt, 2.0, 2.4))
        if lt > 3.2:
            d = ImageDraw.Draw(cv); d.ellipse((860, 1280, 930, 1350), fill=GREEN2)
            d.line([(876, 1316), (890, 1330), (915, 1298)], fill='white', width=8)

def d_ozod(cv, t, lt):
    b = card(cv, (110, 1180, 970, 1480), seg(lt, 0.4, 0.8))
    if b:
        text_at(cv, (160, 1215), 'Daromad soligʻidan ozod', 40, GREY, IB, 1)
        text_at(cv, (160, 1270), 'hozircha 3 000 000 gacha', 58, GREEN, IX, seg(t, 19.4, 20.2), count=True)
        text_at(cv, (160, 1375), '6 000 000 ga oshirish eʼlon qilingan', 38, GOLD, IB, seg(t, 21.0, 21.4))

def d_misol(cv, t, lt):
    b = card(cv, (110, 1120, 970, 1560), seg(lt, 0.2, 0.6))
    if not b: return
    text_at(cv, (160, 1160), 'Oylik:', 48, GREY, IB, seg(t, 25.6, 25.9)); text_at(cv, (920, 1160), '8 000 000', 52, INK, IX, seg(t, 25.8, 26.5), 'ra', count=True)
    text_at(cv, (160, 1245), 'Maktabga:', 48, GREY, IB, seg(t, 27.0, 27.3)); text_at(cv, (920, 1245), '2 000 000', 52, INK, IX, seg(t, 27.2, 27.9), 'ra', count=True)
    if t >= 29.0:
        text_at(cv, (160, 1345), 'Odatda soliq:', 48, GREY, IB, seg(t, 29.3, 29.6)); text_at(cv, (920, 1345), '960 000', 52, RED, IX, seg(t, 29.6, 30.3), 'ra', count=True)
        strike(cv, 155, 1378, 925, t, 30.9)
        text_at(cv, (160, 1445), 'Endi:', 52, GREEN, IX, seg(t, 31.0, 31.3)); text_at(cv, (920, 1445), '720 000', 64, GREEN, IX, seg(t, 31.2, 31.9), 'ra', count=True)

def d_teja(cv, t, lt):
    price_tag(cv, t, 32.6, 'YILIGA TEJAYSIZ', '2 880 000', '+240 000 soʻm har oy', (540, 1300), rot=-5)

def d_cta(cv, t, lt):
    if lt > 0.3: pill(cv, 540, 1560, 'BEPUL DARS', GOLD, GREEN, sz=52, h=100, anchor='m')
    if t > 38.2: pill(cv, 540, 1690, 'IZOHDA «+» QOLDIRING ↓', GREEN, GOLD, sz=40, h=84, anchor='m')

def d_end(cv, t, lt):
    d = ImageDraw.Draw(cv); a = eoc(seg(lt, 0, 0.4))
    card(cv, (120, 760, 960, 1160), a, fill=GREEN)
    text_at(cv, (540, 900), 'BARAKA EDU', 96, (255, 255, 255), IX, a, 'mm')
    text_at(cv, (540, 1000), 'KELAJAGINGIZ BARAKASI', 38, GOLD, IB, a, 'mm')
    text_at(cv, (540, 1075), 'barakaeducation.uz', 36, (220, 230, 225), IM, a, 'mm')

S = [
    dict(t0=0, t1=3.5, clip=(f'{ST}/01_karta.mp4', 0.5), head='Farzandingiz xususiy bogʻcha yoki maktabga boradimi?', hl=['xususiy'], draw=d_hook),
    dict(t0=3.5, t1=7.2, clip=(f'{ST}/salary money cash.mp4', 0.5), head='Unda siz har oy ortiqcha soliq toʻlayotgan boʻlishingiz mumkin.', hl=['ortiqcha', 'soliq'], draw=d_ort),
    dict(t0=7.2, t1=12.0, clip=(f'{ST}/01_pul.mp4', 2.0), head='Koʻpchilik oylikni olib, oʻqish pulini keyin oʻzi toʻlaydi.', draw=d_karta),
    dict(t0=12.0, t1=17.0, clip=(f'{ST}/08_shartnoma.mp4', 0.5), head='Toʻgʻri yoʻl: ish beruvchi oʻqish pulini oyligingizdan toʻgʻridan-toʻgʻri maktabga oʻtkazadi.', hsize=60, hl=['toʻgʻri', 'yoʻl:'], draw=d_yol),
    dict(t0=17.0, t1=25.2, clip=(f'{ST}/accountant working computer.mp4', 1.0), head='Shu summa daromad soligʻidan ozod.', hl=['ozod.'], draw=d_ozod),
    dict(t0=25.2, t1=32.3, clip=(f'{ST}/02_pul_stol.mp4', 4.0), head='Misol: oylik 8 million, maktabga 2 million.', draw=d_misol),
    dict(t0=32.3, t1=36.2, clip=(f'{ST}/counting money .mp4', 1.0), head='Yiliga 2 million 880 ming soʻm tejaysiz!', hl=['tejaysiz!'], draw=d_teja),
    dict(t0=36.2, t1=42.1, clip=(f'{OS}/no subs + 1C.mp4', 2.0, dict(fit=True, crop='780:680:995:225')), head='Uydan turib buxgalteriyani oʻrganmoqchimisiz?', hl=['buxgalteriyani'], draw=d_cta),
    dict(t0=42.1, t1=99, clip=None, draw=d_end),
]
if __name__ == '__main__':
    T = 44.2
    if sys.argv[1] == 'test': render(S, A, '/home/claude/rm/t_maktab.jpg', T, 'SOLIQ · MAOSH', test=[float(x) for x in sys.argv[2:]])
    else: render(S, A, sys.argv[1], T, 'SOLIQ · MAOSH')
