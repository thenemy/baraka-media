import sys
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
from PIL import Image, ImageDraw, ImageFilter
import baraka_fx as X
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GOLD, RED, GREY
import uzlat
W, H = 1080, 1920
GRID = (236, 229, 214)
OUT = '/home/claude/v04r'

def bg():
    im = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=GRID, width=2)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=2)
    return im

def pill(d, x, y, text, fg, bgc, sz=32, h=62, outline=None):
    f = F(IB, sz); w = f.getlength(text) + 56
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=bgc, outline=outline, width=3)
    d.text((x + w / 2, y + h / 2), text, font=f, fill=fg, anchor='mm'); return w

def fmt(n): return f'{n:,}'.replace(',', ' ')

def cover():
    cv = bg(); d = ImageDraw.Draw(cv)
    pill(d, 70, 120, 'BARAKA EDU', GOLD, GREEN)
    d.text((W / 2, 400), uzlat.uz('Oyligim'), font=F(IB, 78), fill=INK, anchor='mm')
    # белая карточка-«сумма»
    box = (110, 470, 970, 690)
    X.shadow(cv, box, r=44, alpha=60)
    d.rounded_rectangle(box, 44, fill=(255, 255, 255))
    d.text((W / 2, 582), '8 000 000', font=F(IX, 150), fill=GREEN, anchor='mm')
    d.text((W / 2, 760), uzlat.uz('soʻm'), font=F(IS, 50), fill=GREY, anchor='mm')
    d.text((W / 2, 900), uzlat.uz('Qoʻlimga'), font=F(IX, 104), fill=INK, anchor='mm')
    d.text((W / 2, 1020), uzlat.uz('qancha tegdi?'), font=F(IX, 104), fill=RED, anchor='mm')
    opts = [('A', '6 960 000'), ('B', '7 040 000'), ('C', '7 200 000')]
    for i, (l, v) in enumerate(opts):
        y = 1150 + i * 150
        d.rounded_rectangle((170, y, 910, y + 118), 32, fill=(255, 255, 255), outline=(222, 214, 196), width=3)
        d.rounded_rectangle((192, y + 20, 270, y + 98), 22, fill=GREEN)
        d.text((231, y + 59), l, font=F(IX, 50), fill=GOLD, anchor='mm')
        d.text((310, y + 59), v, font=F(IB, 62), fill=INK, anchor='lm')
    d.text((W / 2, 1650), uzlat.uz('Javob — videoning oxirida'), font=F(IS, 44), fill=GREEN, anchor='mm')
    cv.convert('RGB').save(f'{OUT}/cover_v04r.jpg', quality=93)

def table():
    rows = [3_000_000, 5_000_000, 6_000_000, 8_000_000, 10_000_000, 12_000_000, 15_000_000, 20_000_000]
    cv = bg(); d = ImageDraw.Draw(cv)
    pill(d, 70, 110, 'BARAKA EDU', GOLD, GREEN)
    pill(d, 70 + 300, 110, 'MAOSH', GREEN, CREAM, outline=GREEN)
    d.text((70, 250), uzlat.uz('Oylik: qoʻlga qancha tegadi'), font=F(IX, 66), fill=INK)
    d.text((70, 340), uzlat.uz('va ish beruvchi aslida qancha toʻlaydi'), font=F(IB, 46), fill=GREEN)
    box = (50, 450, 1030, 1600); X.shadow(cv, box, r=40, alpha=50)
    d.rounded_rectangle(box, 40, fill=(255, 255, 255))
    cols = [(300, uzlat.uz('Hisoblangan\noylik')), (530, uzlat.uz('Soliq\n12%')), (770, uzlat.uz('Qoʻlga\ntegadi')), (1000, uzlat.uz('Ish beruvchi\njami +12%'))]
    for x, t in cols:
        d.multiline_text((x, 490), t, font=F(IB, 30), fill=GREY, spacing=6, anchor='ra', align='right')
    d.line([(80, 590), (1000, 590)], fill=(230, 224, 210), width=3)
    for i, b in enumerate(rows):
        y = 620 + i * 118
        if b == 8_000_000: d.rounded_rectangle((66, y - 18, 1014, y + 84), 22, fill=(250, 242, 222))
        tax = b * 12 // 100; net = b - tax; emp = b + b * 12 // 100
        d.text((300, y), fmt(b), font=F(IB, 38), fill=INK, anchor='ra')
        d.text((530, y), '−' + fmt(tax), font=F(IS, 38), fill=RED, anchor='ra')
        d.text((770, y), fmt(net), font=F(IX, 38), fill=GREEN, anchor='ra')
        d.text((1000, y), fmt(emp), font=F(IS, 38), fill=INK, anchor='ra')
    d.multiline_text((70, 1650), uzlat.uz(
        'Daromad soligʻi (JShDS) 12% — oylikdan ushlanadi\n(INPS 0,1% shu 12% ichida).\n'
        'Ijtimoiy soliq 12% — ish beruvchi ustidan toʻlaydi.\n'
        'Manba: Soliq kodeksi, 2026-yil stavkalari (gov.uz, kun.uz)'), font=F(IM, 30), fill=GREY, spacing=12)
    cv.convert('RGB').save(f'{OUT}/maosh_jadval.jpg', quality=93)

cover(); table(); print('ok')
