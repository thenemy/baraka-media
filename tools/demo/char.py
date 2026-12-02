from PIL import Image, ImageDraw, ImageFont
import math
S = 3  # supersample
OUT = (34, 48, 42)       # outline
SKIN = (246, 214, 186)
HAIR = (52, 38, 32)
JACK = (26, 84, 62)      # Baraka dark green
JACK_D = (19, 63, 47)
SHIRT = (255, 255, 255)
GOLD = (214, 172, 72)
PANTS = (38, 50, 46)
LW = 6

def _c(v): return [x * S for x in v]

class Pen:
    def __init__(self, d): self.d = d
    def ell(self, cx, cy, rx, ry, fill, w=LW, outline=OUT):
        self.d.ellipse(_c([cx - rx, cy - ry, cx + rx, cy + ry]), fill=fill, outline=outline, width=w * S if outline else 0)
    def poly(self, pts, fill, w=LW, outline=OUT):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline, width=w * S if outline else 0)
    def line(self, pts, fill, w):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=w * S, joint='curve')
        for x, y in (pts[0], pts[-1]):
            r = w / 2; self.d.ellipse(_c([x - r, y - r, x + r, y + r]), fill=fill)
    def arc(self, box, a0, a1, fill, w):
        self.d.arc(_c(box), a0, a1, fill=fill, width=w * S)
    def rrect(self, box, r, fill, w=LW, outline=OUT):
        self.d.rounded_rectangle(_c(box), r * S, fill=fill, outline=outline, width=w * S if outline else 0)

def arm(p, pts, sleeve_end=None):
    # outlined thick arm: outline pass then fill pass
    p.line(pts, OUT, 50); p.line(pts, JACK, 38)

def hand(p, x, y, r=24):
    p.ell(x, y, r, r, SKIN)

def draw(pose='neutral', blink=False, look=(0, 0)):
    W, H = 640, 980
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = Pen(d)
    # shadow
    p.ell(320, 948, 150, 18, (0, 0, 0, 40), outline=None)
    # legs
    for x0 in (258, 338):
        p.rrect([x0 - 30, 600, x0 + 30, 905], 14, PANTS)
        p.ell(x0 + (-14 if x0 < 320 else 14), 920, 46, 22, (28, 30, 30))
    # back arms (drawn before body for neutral-side arms)
    left = {'neutral': [(222, 330), (196, 470), (204, 575)],
            'think':   [(222, 330), (190, 460), (268, 300)],
            'idea':    [(222, 330), (196, 450), (250, 500)],
            'cool':    [(222, 330), (196, 470), (204, 575)]}[pose]
    right = {'neutral': [(418, 330), (444, 470), (436, 575)],
             'think':   [(418, 330), (446, 470), (436, 575)],
             'idea':    [(418, 330), (500, 250), (500, 140)],
             'cool':    [(418, 330), (500, 330), (520, 250)]}[pose]
    # body / jacket
    p.poly([(212, 312), (428, 312), (448, 610), (192, 610)], JACK)
    # shirt V + tie
    p.poly([(282, 312), (358, 312), (320, 430)], SHIRT, w=4)
    p.poly([(311, 330), (329, 330), (336, 420), (320, 446), (304, 420)], GOLD, w=4)
    p.poly([(306, 318), (334, 318), (329, 336), (311, 336)], GOLD, w=4)
    # lapels
    p.poly([(282, 312), (300, 312), (320, 430), (300, 405)], JACK_D, w=4)
    p.poly([(358, 312), (340, 312), (320, 430), (340, 405)], JACK_D, w=4)
    # buttons
    for yb in (480, 535): p.ell(320, yb, 7, 7, GOLD, w=3)
    # pocket square
    p.poly([(372, 372), (402, 372), (398, 388), (376, 388)], GOLD, w=3)
    # arms
    if pose == 'idea':
        # clipboard held by left hand
        p.rrect([150, 455, 262, 590], 10, (250, 246, 236))
        p.rrect([180, 445, 232, 470], 6, (160, 160, 150), w=4)
        for yy in (500, 525, 550): p.line([(170, yy), (240, yy)], (180, 190, 185), 5)
    arm(p, left); arm(p, right)
    lx, ly = left[-1]; rx, ry = right[-1]
    if pose == 'idea':
        hand(p, lx, ly); hand(p, rx, ry + 10)
        p.rrect([rx - 9, ry - 52, rx + 9, ry + 4], 9, SKIN, w=5)  # index finger up
    elif pose == 'cool':
        hand(p, lx, ly)
        p.ell(rx, ry + 10, 28, 26, SKIN)
        p.rrect([rx - 10, ry - 44, rx + 10, ry + 2], 10, SKIN, w=5)  # thumb up
    else:
        hand(p, lx, ly); hand(p, rx, ry)
    # neck + head
    p.rrect([296, 262, 344, 318], 12, SKIN, w=5)
    p.ell(320, 175, 118, 126, SKIN)
    # ears
    p.ell(203, 185, 18, 26, SKIN, w=5); p.ell(437, 185, 18, 26, SKIN, w=5)
    p.ell(320, 175, 118, 126, None)  # re-outline head over ears
    d.ellipse(_c([202, 49, 438, 301]), fill=SKIN)
    p.ell(320, 175, 118, 126, None)
    # hair
    p.poly([(206, 150), (214, 92), (262, 58), (330, 48), (392, 64), (430, 104), (436, 150),
            (410, 118), (360, 108), (300, 112), (250, 104), (226, 130)], HAIR, w=5)
    p.poly([(300, 112), (338, 70), (372, 108)], HAIR, outline=None)
    # glasses / eyes
    ex, ey = look
    if pose == 'cool':
        p.poly([(238, 158), (310, 158), (304, 204), (246, 204)], (20, 22, 22), w=5)
        p.poly([(330, 158), (402, 158), (394, 204), (336, 204)], (20, 22, 22), w=5)
        p.line([(310, 166), (330, 166)], (20, 22, 22), 6)
        p.line([(250, 168), (276, 168)], (255, 255, 255, 140), 5)
        p.line([(342, 168), (368, 168)], (255, 255, 255, 140), 5)
    else:
        for cx in (272, 368):
            p.ell(cx, 182, 38, 36, (255, 255, 255, 120), w=5)
            if blink:
                p.line([(cx - 14, 184), (cx + 14, 184)], OUT, 6)
            else:
                p.ell(cx + ex, 184 + ey, 10, 11, OUT, outline=None)
                p.ell(cx + ex + 3, 180 + ey, 3, 3, (255, 255, 255), outline=None)
        p.line([(310, 180), (330, 180)], OUT, 5)
    # brows
    if pose == 'think':
        p.line([(246, 128), (292, 136)], HAIR, 7); p.line([(346, 130), (392, 120)], HAIR, 7)
    elif pose in ('idea', 'cool'):
        p.line([(246, 132), (292, 126)], HAIR, 7); p.line([(348, 126), (394, 132)], HAIR, 7)
    else:
        p.line([(248, 134), (292, 132)], HAIR, 7); p.line([(348, 132), (392, 134)], HAIR, 7)
    # mouth
    if pose == 'think':
        p.ell(330, 248, 13, 15, (120, 50, 50), w=5)
    elif pose == 'idea':
        p.d.chord(_c([282, 222, 358, 272]), 0, 180, fill=(120, 50, 50), outline=OUT, width=5 * S)
        p.d.rectangle(_c([290, 224, 350, 234]), fill=(255, 255, 255))
    elif pose == 'cool':
        p.d.chord(_c([278, 220, 368, 270]), 0, 180, fill=(255, 255, 255), outline=OUT, width=5 * S)
    else:
        p.arc([290, 218, 350, 256], 20, 160, OUT, 6)
    im = im.resize((W, H), Image.LANCZOS)
    return im

if __name__ == '__main__':
    poses = ['neutral', 'think', 'idea', 'cool']
    imgs = [draw(ps) for ps in poses] + [draw('neutral', blink=True)]
    sheet = Image.new('RGBA', (640 * 5, 980), (246, 241, 228, 255))
    for i, im in enumerate(imgs): sheet.alpha_composite(im, (i * 640, 0))
    sheet.convert('RGB').resize((1600, 490)).save('poses.jpg')
