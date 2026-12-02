import os
from PIL import Image, ImageDraw, ImageFilter
from render import F, tw, CREAM, GREEN, GREEN_D, GOLD, INK
import char

W, H = 1080, 1350
GRID = (228, 221, 203); GRID2 = (214, 205, 184)
GRAY = (110, 120, 114); RED = (200, 70, 58); WHITE = (255, 255, 255)
OUTDIR = '/home/claude/baraka-media/posts'

def grid_bg(dark=False):
    base = GREEN if dark else CREAM
    g1 = (31, 86, 66) if dark else GRID
    g2 = (38, 98, 76) if dark else GRID2
    im = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=g1 if x % 270 else g2, width=2)
    for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=g1 if y % 270 else g2, width=2)
    return im.convert('RGBA')

def wrap(text, f, maxw):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split():
            t = (line + ' ' + w).strip()
            if tw(t, f) > maxw and line: out.append(line); line = w
            else: line = t
        out.append(line)
    return out

def text_block(d, x, y, text, sz, fill, wg=700, maxw=900, lh=1.18, anchor='la'):
    f = F(sz, wg)
    for ln in wrap(text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill, anchor=anchor); y += int(sz * lh)
    return y

def pill(im, x, y, text, fill, fg, sz=30, h=62, pad=30):
    d = ImageDraw.Draw(im); f = F(sz, 700); w = tw(text, f) + pad * 2
    d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=fill)
    d.text((x + w / 2, y + h / 2 + 1), text, font=f, fill=fg, anchor='mm')
    return w

def card(im, box, fill=WHITE, r=36, outline=(225, 218, 200)):
    x0, y0, x1, y1 = box
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 14, x1, y1 + 14], r, fill=(30, 40, 30, 55))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).rounded_rectangle(box, r, fill=fill, outline=outline, width=3 if outline else 0)

def header(im, n, total, dark=False):
    d = ImageDraw.Draw(im)
    pill(im, 60, 56, 'BARAKA EDU', GOLD if dark else GREEN, GREEN_D if dark else CREAM, sz=26, h=54)
    d.text((W - 60, 83), f'{n}/{total}', font=F(30, 600), fill=(200, 215, 205) if dark else GRAY, anchor='rm')

def put_char(im, pose, x, y, h):
    c = char.draw(pose); s = h / c.height
    c = c.resize((int(c.width * s), int(h)), Image.LANCZOS)
    im.alpha_composite(c, (int(x), int(y)))

def swipe(im, text='Varaqlang', dark=True):
    d = ImageDraw.Draw(im)
    col = GOLD if dark else GREEN
    d.text((60, H - 80), text + '  →', font=F(34, 700), fill=col, anchor='lm')

def cover(hook, sub, tag, pose, lines_sz=96):
    im = grid_bg(dark=True); d = ImageDraw.Draw(im)
    pill(im, 60, 56, 'BARAKA EDU', GOLD, GREEN_D, sz=26, h=54)
    pill(im, 60, 150, tag, (255, 255, 255, 0) if False else (38, 98, 76), CREAM, sz=28, h=56)
    put_char(im, pose, W - 470, H - 760, 760)
    y = text_block(d, 60, 260, hook, lines_sz, CREAM, maxw=700, lh=1.08)
    y = text_block(d, 60, y + 30, sub, 44, GOLD, wg=600, maxw=600)
    swipe(im)
    return im

def cta(main, sub, n, total, pose='cool'):
    im = grid_bg(dark=True); d = ImageDraw.Draw(im)
    header(im, n, total, dark=True)
    put_char(im, pose, W - 450, H - 720, 720)
    y = text_block(d, 60, 260, main, 80, CREAM, maxw=640, lh=1.1)
    y = text_block(d, 60, y + 30, sub, 40, GOLD, wg=600, maxw=600)
    d.text((60, H - 80), 'barakaeducation.uz', font=F(34, 600), fill=(200, 215, 205), anchor='lm')
    return im

def save(post, slides):
    os.makedirs(f'{OUTDIR}/{post}', exist_ok=True); paths = []
    for i, s in enumerate(slides, 1):
        p = f'{OUTDIR}/{post}/{i}.jpg'; s.convert('RGB').save(p, quality=92); paths.append(p)
    return paths

def fmt(n): return f'{n:,}'.replace(',', ' ')

# ---------------- POST A: 50/30/20 ----------------
def post_a():
    T = 5; S = []
    S.append(cover('Oylik keldi. 3 kundan keyin — yana pul yo\'q?', '50/30/20 qoidasi buni tuzatadi', 'MOLIYAVIY SAVODXONLIK', 'shock'))
    # 2: bar
    im = grid_bg(); d = ImageDraw.Draw(im); header(im, 2, T)
    text_block(d, 60, 170, 'Qo\'lingizga 5 000 000 so\'m tegdi. Uni 3 qismga bo\'ling:', 58, INK, maxw=960)
    parts = [(0.5, GREEN, '50%', 2500000, 'Zarur'), (0.3, GOLD, '30%', 1500000, 'Istaklar'), (0.2, (60, 120, 160), '20%', 1000000, 'Jamg\'arma')]
    x = 60; bw = 960
    for frac, col, pc, amt, name in parts:
        w = int(bw * frac); d.rounded_rectangle([x, 470, x + w - 8, 640], 24, fill=col)
        d.text((x + (w - 8) / 2, 555), pc, font=F(54, 800), fill=WHITE, anchor='mm'); x += w
    y = 720
    for frac, col, pc, amt, name in parts:
        card(im, (60, y, 1020, y + 150))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([96, y + 45, 156, y + 105], 14, fill=col)
        d.text((190, y + 75), name, font=F(48, 700), fill=INK, anchor='lm')
        d.text((985, y + 75), fmt(amt), font=F(50, 800), fill=col if col != GOLD else (170, 125, 30), anchor='rm')
        y += 180
    S.append(im)
    # 3: details
    im = grid_bg(); d = ImageDraw.Draw(im); header(im, 3, T)
    text_block(d, 60, 170, 'Nimaga qancha?', 64, INK)
    rows = [(GREEN, '50% — zarur', 'ijara, oziq-ovqat, kommunal, yo\'l'),
            ((170, 125, 30), '30% — istaklar', 'kafe, kiyim, dam olish, sovg\'alar'),
            ((60, 120, 160), '20% — jamg\'arma', 'zaxira, maqsad, investitsiya')]
    y = 320
    for col, t, s in rows:
        card(im, (60, y, 1020, y + 250)); d = ImageDraw.Draw(im)
        d.rectangle([60, y + 30, 72, y + 220], fill=col)
        d.text((110, y + 70), t, font=F(56, 800), fill=col, anchor='lm')
        text_block(d, 110, y + 120, s, 44, GRAY, wg=500, maxw=860)
        y += 290
    S.append(im)
    # 4: key rule
    im = grid_bg(); d = ImageDraw.Draw(im); header(im, 4, T)
    text_block(d, 60, 170, 'Eng muhim qoida', 46, GRAY, wg=600)
    y = text_block(d, 60, 240, '20% ni oylik kelgan KUNIYOQ alohida kartaga o\'tkazing.', 72, INK, maxw=960, lh=1.12)
    text_block(d, 60, y + 20, 'Oy oxirida «nima qolsa» — hech narsa qolmaydi.', 44, GRAY, wg=500, maxw=960)
    card(im, (60, 780, 1020, 1160), fill=GREEN, outline=None); d = ImageDraw.Draw(im)
    d.text((540, 870), '1 000 000 × 12 oy', font=F(52, 600), fill=(200, 215, 205), anchor='mm')
    d.text((540, 990), '12 000 000', font=F(120, 800), fill=GOLD, anchor='mm')
    d.text((540, 1090), 'so\'m bir yilda', font=F(44, 600), fill=CREAM, anchor='mm')
    S.append(im)
    S.append(cta('Saqlab qo\'ying va keyingi oylikda sinab ko\'ring', 'Oila a\'zolaringizga ham yuboring', 5, T))
    return save('2026-11-02_50-30-20', S)

# ---------------- POST B: 13-oylik quiz ----------------
def post_b():
    T = 4; S = []
    im = cover('13-oylik — 5 000 000 so\'m.', 'Qo\'lingizga qancha tegadi?', 'KVIZ · 10 SONIYA', 'think')
    d = ImageDraw.Draw(im); y = 720
    for k, v in [('A', '5 000 000'), ('B', '4 400 000'), ('C', '4 500 000')]:
        d.rounded_rectangle([60, y, 560, y + 100], 50, fill=(38, 98, 76))
        d.ellipse([72, y + 12, 148, y + 88], fill=GOLD); d.text((110, y + 51), k, font=F(40, 800), fill=GREEN_D, anchor='mm')
        d.text((180, y + 51), v, font=F(46, 700), fill=CREAM, anchor='lm'); y += 125
    S.append(im)
    im = grid_bg(); d = ImageDraw.Draw(im); header(im, 2, T)
    text_block(d, 60, 170, 'To\'g\'ri javob', 46, GRAY, wg=600)
    d.text((60, 300), 'B — 4 400 000', font=F(104, 800), fill=GREEN, anchor='lm')
    card(im, (60, 450, 1020, 900)); d = ImageDraw.Draw(im)
    rows = [('13-oylik', '5 000 000', INK), ('Daromad solig\'i 12%', '− 600 000', RED), ('Qo\'lga', '4 400 000', GREEN)]
    y = 530
    for a, b, c in rows:
        d.text((110, y), a, font=F(48, 600), fill=GRAY if c != GREEN else INK, anchor='lm')
        d.text((970, y), b, font=F(54, 800), fill=c, anchor='rm'); y += 140
    d.line([(110, 735), (970, 735)], fill=(225, 218, 200), width=3)
    text_block(d, 60, 960, '5 000 000 × 12% = 600 000', 50, INK, wg=600)
    S.append(im)
    im = grid_bg(); d = ImageDraw.Draw(im); header(im, 3, T)
    y = text_block(d, 60, 170, 'Nega?', 64, INK)
    y = text_block(d, 60, y + 30, '13-oylik, mukofot, bonus — barchasi daromad.', 60, INK, maxw=960, lh=1.15)
    y = text_block(d, 60, y + 20, 'Ulardan ham oddiy oylik kabi 12% daromad solig\'i ushlab qolinadi.', 46, GRAY, wg=500, maxw=960)
    card(im, (60, 830, 1020, 1160), fill=(252, 246, 228), outline=GOLD); d = ImageDraw.Draw(im)
    d.text((110, 900), 'Maslahat', font=F(40, 700), fill=(170, 125, 30), anchor='lm')
    text_block(d, 110, 960, 'Rejangizni doim qo\'lga tegadigan summa bo\'yicha tuzing.', 48, INK, wg=600, maxw=860)
    S.append(im)
    S.append(cta('Topdingizmi? Izohda A, B yoki C deb yozing', 'Do\'stingizni ham sinab ko\'ring', 4, T, pose='idea'))
    return save('2026-11-03_13-oylik', S)

# ---------------- POST C: buxgalter savollari ----------------
def post_c():
    T = 4; S = []
    S.append(cover('Buxgalterlar bir oyda 1 700 dan ortiq savol berishdi.', 'Eng ko\'p nimani so\'rashdi?', 'KASB · BUXGALTER', 'idea', lines_sz=84))
    im = grid_bg(); d = ImageDraw.Draw(im); header(im, 2, T)
    text_block(d, 60, 170, 'TOP-5 mavzu', 64, INK)
    text_block(d, 60, 260, 'Buxgalterlar guruhidagi bir oylik savollar', 40, GRAY, wg=500, maxw=960)
    data = [('QQS', 155), ('Hisobvaraq-faktura', 109), ('Hisobotlar', 106), ('Imtiyozlar', 95), ('Bank va kartalar', 92)]
    y = 400; mx = 155
    for name, v in data:
        d.text((60, y), name, font=F(42, 700), fill=INK, anchor='lm')
        w = int(700 * v / mx); d.rounded_rectangle([60, y + 40, 60 + w, y + 100], 18, fill=GREEN if name == 'QQS' else (90, 140, 115))
        d.text((80 + w, y + 70), str(v), font=F(42, 800), fill=INK, anchor='lm'); y += 170
    S.append(im)
    im = grid_bg(); d = ImageDraw.Draw(im); header(im, 3, T)
    text_block(d, 60, 170, 'Bu nimani anglatadi?', 64, INK)
    y = 330
    for t in ['Qoidalar tez-tez o\'zgaradi — har kuni yangi savol', 'Har bir korxonaga, kichik do\'konga ham buxgalter kerak', 'Bilimli buxgalter hech qachon ishsiz qolmaydi']:
        card(im, (60, y, 1020, y + 220)); d = ImageDraw.Draw(im)
        d.ellipse([100, y + 80, 160, y + 140], fill=GOLD); d.text((130, y + 111), '✓', font=F(40, 800), fill=GREEN_D, anchor='mm')
        text_block(d, 200, y + 55, t, 46, INK, wg=600, maxw=780)
        y += 260
    S.append(im)
    S.append(cta('Buxgalteriyani noldan o\'rganing', 'Baraka EDU kursi — batafsil profildagi havolada', 4, T))
    return save('2026-11-04_buxgalter-savollari', S)

if __name__ == '__main__':
    for f in (post_a, post_b, post_c): print(f())
