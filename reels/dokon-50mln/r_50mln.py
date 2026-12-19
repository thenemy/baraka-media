import sys, json; sys.path.insert(0, '/home/claude/rm')
from remake import *

# тайминги слов из ElevenLabs (words_50.json: [[text,start,end],...]) — первое вхождение после after
WD = json.load(open('/home/claude/w/words_50.json'))
def wt(word, after=0.0):
    for s, a, b in WD:
        if a >= after - 1e-6 and s.strip('.,:—?! ').lower().startswith(word.lower()): return a
    raise KeyError(word)

T1 = wt('Birinchi'); T_TOV = wt('oʻttiz', T1); T_IJ = wt('Ijara'); T_MA = wt('olti', T_IJ)
T_AY = wt('Aylanmadan'); T_AYV = wt('ikki', T_AY); T_IJS = wt('yetti', T_AY)
T_QOL = wt('Qoladi', T_IJS); T_DIV = wt('Dividend'); T_DIVV = wt('oʻn', T_DIV)
T_JAV = wt('Mana'); T_AYL = wt('aylanma', T_JAV); T_2 = wt('atigi', T_JAV)
T_KOP = wt('Koʻp', T_JAV); T_BUX = wt('bugalteriya'); T_YUB = wt('Buni', T_BUX)
END = WD[-1][2] + 1.6


def row(cv, y, l, v, t, ta, col=INK, sz=48, x0=150, x1=930):
    text_at(cv, (x0, y), l, sz - 6, GREY, IB, seg(t, ta - 0.2, ta + 0.1))
    text_at(cv, (x1, y), v, sz, col, IX, seg(t, ta, ta + 0.7), 'ra', count=True)


def d_hook(cv, t, lt):
    card(cv, (140, 1150, 940, 1500), seg(lt, 0.1, 0.4))
    row(cv, 1220, 'Savdo / oy', '50 000 000', t, 0.5, INK, 58, 190, 890)
    row(cv, 1360, 'Menga qoladi', '1 216 000', t, wt('bir'), RED, 58, 190, 890)


def d_q(cv, t, lt):
    if lt > 0.4: pill(cv, 540, 1320, '48 MLN QAYERDA ?', (255, 255, 255), RED, sz=62, h=120, anchor='m')


def d_list(cv, t, lt):
    card(cv, (90, 1000, 990, 1660), seg(t, T1, T1 + 0.4))
    row(cv, 1060, 'Tovar', '−36 000 000', t, T_TOV, RED)
    row(cv, 1150, 'Ijara', '−4 000 000', t, T_IJ + 0.3, RED)
    row(cv, 1240, 'Maosh (2 kishi)', '−6 000 000', t, T_MA, RED)
    row(cv, 1330, 'Aylanma soligʻi 4%', '−2 000 000', t, T_AYV, RED)
    row(cv, 1420, 'Ijtimoiy soliq 12%', '−720 000', t, T_IJS, RED)
    if t > T_QOL - 0.1:
        ImageDraw.Draw(cv).line([(150, 1485 + OFF[0]), (930, 1485 + OFF[0])], fill=(225, 220, 205), width=3)
        row(cv, 1530, 'Qoladi', '1 280 000', t, T_QOL + 0.4, GREEN, 54)


def d_div(cv, t, lt):
    card(cv, (140, 1150, 940, 1500), seg(lt, 0.0, 0.3))
    row(cv, 1220, 'Dividend soligʻi 5%', '−64 000', t, T_DIV + 0.4, RED, 48, 190, 890)
    row(cv, 1360, 'Qoʻlga', '1 216 000', t, T_DIVV, GREEN, 60, 190, 890)
    text_at(cv, (540, 1460), 'MChJ misolida · 2026 stavkalari', 28, GREY, IM, 1, 'mm')


def d_jav(cv, t, lt):
    if t > T_AYL: pill(cv, 540, 1250, '50 MLN = AYLANMA', (255, 255, 255), INK, sz=58, h=112, anchor='m')
    if t > T_2 + 0.3: pill(cv, 540, 1420, 'FOYDA ≈ 2,4%', GOLD, GREEN, sz=78, h=146, anchor='m')


def d_bux(cv, t, lt):
    if t > T_BUX: pill(cv, 540, 1560, 'KUNIGA 5 DAQIQA', GOLD, GREEN, sz=52, h=100, anchor='m')
    if t > T_YUB: pill(cv, 540, 1690, 'DOʻKONCHI TANISHINGIZGA YUBORING', GREEN, GOLD, sz=34, h=80, anchor='m')


def d_end(cv, t, lt):
    a = eoc(seg(lt, 0, 0.4)); card(cv, (120, 760, 960, 1160), a, fill=GREEN)
    text_at(cv, (540, 900), 'BARAKA EDU', 96, (255, 255, 255), IX, a, 'mm')
    text_at(cv, (540, 1000), 'KELAJAGINGIZ BARAKASI', 38, GOLD, IB, a, 'mm')
    text_at(cv, (540, 1075), 'barakaeducation.uz', 36, (220, 230, 225), IM, a, 'mm')


Q = wt('Qolgan')
S = [
    dict(t0=0, t1=Q - 0.05, clip=(f'{ST}/01_karta.mp4', 0.5), head='Doʻkonim oyiga 50 million savdo qiladi. Menga — 1,2 million.', hl=['50', '1,2'], hsize=64, draw=d_hook),
    dict(t0=Q - 0.05, t1=T1 - 0.05, clip=(f'{ST}/counting money .mp4', 3.0), head='Qolgan 48 million qayerga ketdi?', hl=['48'], draw=d_q),
    dict(t0=T1 - 0.05, t1=T_AY - 0.05, clip=(f'{ST}/office work documents.mp4', 2.0), head='Tovar, ijara, maosh...', draw=d_list),
    dict(t0=T_AY - 0.05, t1=T_DIV - 0.05, clip=(f'{ST}/accountant working computer.mp4', 0.5), head='...va soliqlar.', draw=d_list),
    dict(t0=T_DIV - 0.05, t1=T_JAV - 0.05, clip=(f'{ST}/counting money .mp4', 8.0), head='Qoʻlga — 1 216 000.', hl=['1', '216', '000.'], draw=d_div),
    dict(t0=T_JAV - 0.05, t1=T_KOP - 0.05, clip=(f'{ST}/business growth chart statistics.mp4', 1.0), head='50 million — bu foyda emas.', hl=['foyda', 'emas.'], draw=d_jav),
    dict(t0=T_KOP - 0.05, t1=WD[-1][2] + 0.3, clip=(f'{OS}/no subs + 1C.mp4', 2.0, dict(fit=True, crop='780:680:995:225')), head='Pul qayerga ketayotganini yozib boring.', hl=['yozib'], draw=d_bux),
    dict(t0=WD[-1][2] + 0.3, t1=99, clip=None, draw=d_end),
]
if __name__ == '__main__':
    A = os.environ.get('VO', '/home/claude/w/sil.wav')
    if sys.argv[1] == 'test': render(S, A, '/home/claude/w/t_50.jpg', END, 'DOʻKON · HISOB', test=[float(x) for x in sys.argv[2:]])
    else: render(S, A, sys.argv[1], END, 'DOʻKON · HISOB')
