import sys
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
from PIL import Image, ImageDraw
import baraka_fx as X
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GOLD, RED, GREY
import uzlat
U = uzlat.uz
W, H = 1080, 1920; GRID = (236, 229, 214); OUT = '/home/claude/v09r'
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
rows = [4, 6, 8, 10, 15, 20]
cv = bg(); d = ImageDraw.Draw(cv)
pill(d, 70, 110, 'BARAKA EDU', GOLD, GREEN); pill(d, 370, 110, 'FARQ', GREEN, CREAM, outline=GREEN)
d.text((70, 250), U('Bir xil oylik — qoʻlga'), font=F(IX, 66), fill=INK)
d.text((70, 335), U('har xil pul'), font=F(IX, 66), fill=RED)
d.text((70, 440), U('Oddiy kompaniya 12% · IT Park rezidenti 7,5%'), font=F(IB, 38), fill=GREEN)
box = (50, 530, 1030, 1490); X.shadow(cv, box, r=40, alpha=50); d.rounded_rectangle(box, 40, fill=(255, 255, 255))
cols = [(275, U('Oylik\n(soʻm)')), (515, U('Qoʻlga\noddiy')), (757, U('Qoʻlga\nIT Park')), (1000, U('Farq\nyiliga'))]
for x, t in cols: d.multiline_text((x, 570), t, font=F(IB, 30), fill=GREY, spacing=6, anchor='ra', align='right')
d.line([(80, 670), (1000, 670)], fill=(230, 224, 210), width=3)
for i, m in enumerate(rows):
    y = 700 + i * 128; g = m * 1_000_000
    a = g - g * 12 // 100; b = g - g * 75 // 1000; diff = (b - a) * 12
    if m == 8: d.rounded_rectangle((66, y - 20, 1014, y + 76), 22, fill=(250, 242, 222))
    d.text((275, y), fmt(g), font=F(IB, 34), fill=INK, anchor='ra')
    d.text((515, y), fmt(a), font=F(IS, 34), fill=INK, anchor='ra')
    d.text((757, y), fmt(b), font=F(IS, 34), fill=GREEN, anchor='ra')
    d.text((1000, y), '+' + fmt(diff), font=F(IX, 34), fill=GREEN, anchor='ra')
d.multiline_text((70, 1545), U(
    'Daromad soligʻi oylikdan ushlanadi: oddiy kompaniyada 12%,\n'
    'IT Park rezidenti boʻlgan kompaniyada — 7,5%.\n'
    'Ish taklifini solishtirganda soʻrang: kompaniya\n'
    'qaysi soliq rejimida ishlaydi?\n'
    'Manba: Soliq kodeksi, it-park.uz, buxgalter.uz'), font=F(IM, 31), fill=GREY, spacing=12)
cv.convert('RGB').save(f'{OUT}/farq_jadval.jpg', quality=93); print('ok')
