import sys
sys.path.insert(0, '/home/claude/fx'); sys.path.insert(0, '/home/claude/demo')
from PIL import Image, ImageDraw
import baraka_fx as X
from baraka_fx import F, IB, IS, IM, IX, CREAM, INK, GREEN, GOLD, RED, GREY
import uzlat
U = uzlat.uz
W = H = 1080; GRID = (236, 229, 214)
cv = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(cv)
for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=GRID, width=2)
for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=2)
def pill(x, y, text, fg, bgc, sz=26, h=50, outline=None):
    f = F(IB, sz); w = f.getlength(text) + 44
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=bgc, outline=outline, width=3)
    d.text((x + w / 2, y + h / 2), text, font=f, fill=fg, anchor='mm'); return w
fmt = lambda n: f'{n:,}'.replace(',', ' ')
pill(60, 50, 'BARAKA EDU', GOLD, GREEN); pill(300, 50, 'FARQ', GREEN, CREAM, outline=GREEN)
d.text((60, 125), U('Bir xil oylik — qoʻlga '), font=F(IX, 54), fill=INK)
d.text((60 + F(IX, 54).getlength(U('Bir xil oylik — qoʻlga ')), 125), U('har xil pul'), font=F(IX, 54), fill=RED)
d.text((60, 200), U('Oddiy kompaniya 12% · IT Park rezidenti 7,5%'), font=F(IB, 32), fill=GREEN)
box = (40, 265, 1040, 945); X.shadow(cv, box, r=34, alpha=50); d.rounded_rectangle(box, 34, fill=(255, 255, 255))
cols = [(285, U('Oylik (soʻm)')), (520, U('Qoʻlga: oddiy')), (765, U('Qoʻlga: IT Park')), (1005, U('Farq yiliga'))]
for x, t in cols: d.text((x, 295), t, font=F(IB, 25), fill=GREY, anchor='ra')
d.line([(70, 345), (1010, 345)], fill=(230, 224, 210), width=3)
for i, m in enumerate([4, 6, 8, 10, 15, 20]):
    y = 372 + i * 93; g = m * 1_000_000
    a = g - g * 12 // 100; b = g - g * 75 // 1000; diff = (b - a) * 12
    if m == 8: d.rounded_rectangle((56, y - 16, 1024, y + 58), 18, fill=(250, 242, 222))
    d.text((285, y), fmt(g), font=F(IB, 33), fill=INK, anchor='ra')
    d.text((520, y), fmt(a), font=F(IS, 33), fill=INK, anchor='ra')
    d.text((765, y), fmt(b), font=F(IS, 33), fill=GREEN, anchor='ra')
    d.text((1005, y), '+' + fmt(diff), font=F(IX, 33), fill=GREEN, anchor='ra')
d.multiline_text((60, 975), U('Ish taklifini solishtirganda soʻrang: kompaniya qaysi soliq rejimida ishlaydi?\n'
    'Manba: Soliq kodeksi, it-park.uz, buxgalter.uz'), font=F(IM, 25), fill=GREY, spacing=10)
cv.convert('RGB').save('/home/claude/v09r/farq_jadval_kvadrat.jpg', quality=93); print('ok')
