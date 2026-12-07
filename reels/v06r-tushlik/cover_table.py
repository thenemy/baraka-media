import sys
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
from PIL import Image, ImageDraw
import baraka_fx as X
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GOLD, RED, GREY
import uzlat
U = uzlat.uz
W, H = 1080, 1920; GRID = (236, 229, 214); OUT = '/home/claude/v06r'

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

def table():
    rows = [25_000, 35_000, 45_000, 60_000, 80_000]
    cv = bg(); d = ImageDraw.Draw(cv)
    pill(d, 70, 110, 'BARAKA EDU', GOLD, GREEN); pill(d, 370, 110, 'TUSHLIK', GREEN, CREAM, outline=GREEN)
    d.text((70, 250), U('Tekin tushlik: oylikdan'), font=F(IX, 66), fill=INK)
    d.text((70, 335), U('qancha soliq ushlanadi'), font=F(IX, 66), fill=RED)
    d.text((70, 440), U('22 ish kuni · daromad soligʻi 12%'), font=F(IB, 42), fill=GREEN)
    box = (50, 540, 1030, 1460); X.shadow(cv, box, r=40, alpha=50); d.rounded_rectangle(box, 40, fill=(255, 255, 255))
    cols = [(290, U('Tushlik\n1 kunda')), (530, U('Oyiga\n(×22)')), (760, U('Ushlanadi\noyiga')), (1000, U('Ushlanadi\nyiliga'))]
    for x, t in cols: d.multiline_text((x, 580), t, font=F(IB, 30), fill=GREY, spacing=6, anchor='ra', align='right')
    d.line([(80, 680), (1000, 680)], fill=(230, 224, 210), width=3)
    for i, b in enumerate(rows):
        y = 715 + i * 145; m = b * 22; tax = m * 12 // 100
        if b == 45_000: d.rounded_rectangle((66, y - 22, 1014, y + 86), 22, fill=(250, 242, 222))
        d.text((290, y), fmt(b), font=F(IB, 40), fill=INK, anchor='ra')
        d.text((530, y), fmt(m), font=F(IS, 38), fill=INK, anchor='ra')
        d.text((760, y), '−' + fmt(tax), font=F(IX, 40), fill=RED, anchor='ra')
        d.text((1000, y), '−' + fmt(tax * 12), font=F(IX, 40), fill=RED, anchor='ra')
    d.multiline_text((70, 1520), U(
        'Ish beruvchi bergan ovqat — xodimning daromadi:\n'
        'undan 12% daromad soligʻi ushlanadi, ish beruvchi\n'
        'ustidan yana 12% ijtimoiy soliq toʻlaydi.\n'
        'Agar soliqni ish beruvchi oʻz hisobidan toʻlasa,\n'
        'oylikdan ushlanmaydi — buxgalteringizdan soʻrang.\n'
        'Manba: Soliq kodeksi, buxgalter.uz'), font=F(IM, 31), fill=GREY, spacing=12)
    cv.convert('RGB').save(f'{OUT}/tushlik_jadval.jpg', quality=93)

def cover():
    cv = bg(); d = ImageDraw.Draw(cv)
    fr = Image.open(f'{OUT}/cov_src.jpg').convert('RGBA')
    ph = fr.resize((860, 1529)).crop((0, 520, 860, 1320))
    m = X.rounded_mask(860, 800, 44); X.shadow(cv, (110, 640, 970, 1440), 44, alpha=70); cv.paste(ph, (110, 640), m)
    pill(d, 70, 120, 'BARAKA EDU', GOLD, GREEN)
    d.text((W / 2, 340), U('Ishxonada'), font=F(IX, 100), fill=INK, anchor='mm')
    d.text((W / 2, 470), U('tushligim tekin'), font=F(IX, 100), fill=GREEN, anchor='mm')
    X.price_tag(cv, 5, 0, U('MENGA YILIGA'), '1 440 000', U('soʻmga tushadi'), (560, 1420), rot=-5)
    d.text((W / 2, 1720), U('Qanday qilib? →'), font=F(IB, 56), fill=RED, anchor='mm')
    cv.convert('RGB').save(f'{OUT}/cover_v06r.jpg', quality=93)

if __name__ == '__main__':
    table()
    if len(sys.argv) > 1: cover()
    print('ok')
