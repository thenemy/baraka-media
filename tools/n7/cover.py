import sys; sys.argv=['x','A']; sys.path.insert(0,'/home/claude/n7')
import render_n7 as R
from PIL import Image, ImageDraw
cv=R.background(3.0); d=ImageDraw.Draw(cv)
R.rr(d,[60,70,300,128],29,R.GREEN); d.text((180,99),'BARAKA EDU',font=R.F(28,700),fill=R.GOLD,anchor='mm')
d.text((540,300),"1-yanvardan",font=R.F(96,700),fill=R.INK,anchor='mm')
d.text((540,410),"nasiya o'zgaradi",font=R.F(96,700),fill=R.INK,anchor='mm')
R.chip(cv,540,560,'5 ta yangi qoida',1,col=R.RED,fg=R.PAPER,size=62)
R.calendar(cv,540,980,.9,3)
R.bignum(cv,540,1380,'max 12 oy · 0 jarima',.75,col=R.GREEN,fg=R.GOLD,size=86)
cv.convert('RGB').save('/home/claude/n7/cover_N7.jpg',quality=92)
# checklist
c=Image.new('RGBA',(1080,1350),R.BG_TOP+(255,)); g=R.background(1.0).crop((0,0,1080,1350)); c.alpha_composite(g); d=ImageDraw.Draw(c)
R.rr(d,[60,60,300,118],29,R.GREEN); d.text((180,89),'BARAKA EDU',font=R.F(28,700),fill=R.GOLD,anchor='mm')
d.text((540,210),"Nasiyaga imzolashdan oldin",font=R.F(56,700),fill=R.INK,anchor='mm')
d.text((540,285),"5 ta savol",font=R.F(80,700),fill=R.GREEN,anchor='mm')
Q=[("Umumiy narx va oylik to'lov","shartnomada yozilganmi?"),("Ustama bormi? Bo'lsa — alohida,","so'mda ko'rsatilganmi?"),("Muddat 12 oydan","oshmayaptimi?"),("Muddatidan oldin uzsam jarima bormi?","(Bo'lmasligi kerak)"),("Kechiksam jarima va penya qancha?","(Yiliga summaning 50% idan oshmaydi)")]
for i,(a,b) in enumerate(Q):
    y=400+i*170
    R.rr(d,[70,y,1010,y+145],30,R.PAPER)
    d.ellipse([100,y+32,180,y+112],fill=R.GOLD); d.text((140,y+72),str(i+1),font=R.F(50,700),fill=R.GREEN,anchor='mm')
    d.text((210,y+52),a,font=R.F(42,700),fill=R.INK,anchor='lm'); d.text((210,y+100),b,font=R.F(38,600),fill=R.GREY,anchor='lm')
d.text((540,1290),"2027-yil 1-yanvardan · PQ-294, 14.08.2026",font=R.F(30,600),fill=R.GREY,anchor='mm')
c.convert('RGB').save('/home/claude/n7/NASIYA_5_savol.jpg',quality=93)
