import sys; sys.argv=['x','A']; sys.path.insert(0,'/home/claude/k8')
import render_k8 as R, math
from PIL import Image, ImageDraw
BR=(92,58,36); CR=(245,232,212); LB=(196,150,104)
W,H=1080,1350
c=Image.new('RGBA',(W,H),CR+(255,)); d=ImageDraw.Draw(c)
# coffee stains / beans
for x,y in ((960,170),(110,1240),(990,1260)):
    d.ellipse([x-46,y-30,x+46,y+30],fill=BR); d.arc([x-30,y-26,x+30,y+26],250,110,fill=CR,width=5)
R.rr(d,[60,60,300,118],29,R.GREEN); d.text((180,89),'BARAKA EDU',font=R.F(28,700),fill=R.GOLD,anchor='mm')
R.paste_c(c,R.CUP,540,250,1.05)
d.text((540,450),"Kichik xarajatlar",font=R.F(76,700),fill=BR,anchor='mm')
d.text((540,522),"bir yilda qancha boʻladi?",font=R.F(46,600),fill=LB,anchor='mm')
# menu board
R.rr(d,[70,580,1010,1200],40,BR)
d.text((120,640),"Xarajat",font=R.F(32,700),fill=LB,anchor='lm'); d.text((640,640),"haftada",font=R.F(32,700),fill=LB,anchor='mm'); d.text((960,640),"yiliga",font=R.F(32,700),fill=LB,anchor='rm')
rows=[("Kofe","25 000","5","6 500 000"),("Gazak / shirinlik","10 000","5","2 600 000"),("Ichimlik / suv","6 000","5","1 560 000"),("Ovqat yetkazib berish","45 000","1","2 340 000")]
for i,(n,p,k,y) in enumerate(rows):
    yy=715+i*92
    d.text((120,yy),n,font=R.F(40,700),fill=CR,anchor='lm'); d.text((120,yy+36),p+" soʻm",font=R.F(28,600),fill=LB,anchor='lm')
    d.text((640,yy+12),k+" marta",font=R.F(34,700),fill=CR,anchor='mm')
    d.text((960,yy+12),y,font=R.F(40,700),fill=R.GOLD,anchor='rm')
    d.line([(110,yy+62),(970,yy+62)],fill=(122,84,58),width=2)
R.rr(d,[110,1090,970,1170],24,R.GOLD)
d.text((150,1130),"JAMI",font=R.F(44,700),fill=BR,anchor='lm'); d.text((930,1130),"13 000 000 soʻm",font=R.F(48,700),fill=BR,anchor='rm')
d.text((540,1245),"≈ 2 oylik (qoʻlga 6,4 mln boʻlsa)",font=R.F(40,700),fill=R.RED,anchor='mm')
d.text((540,1300),"Oʻzingiznikini hisoblang: narx × haftada necha marta × 52",font=R.F(28,600),fill=BR,anchor='mm')
c.convert('RGB').save('/home/claude/k8/KOFE_xarajatlar.jpg',quality=93)
