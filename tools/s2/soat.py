import sys; sys.path.insert(0,'/home/claude/demo'); import uzlat
from PIL import Image, ImageDraw, ImageFont
IP='/usr/share/fonts/opentype/inter/'
def F(s,w): return ImageFont.truetype(f'{IP}Inter-{w}.otf', s)
W,H=1080,1350; INK=(34,38,46); GREY=(130,136,146); ACC=(26,84,62); GOLD=(232,182,60); LINE=(225,223,216)
im=Image.new('RGB',(W,H),(247,246,242)); d=ImageDraw.Draw(im)
d.text((70,110),'BARAKA',font=F(34,'Black'),fill=INK,anchor='lm'); d.text((250,110),'EDU',font=F(34,'Medium'),fill=GREY,anchor='lm')
d.line([(70,150),(W-70,150)],fill=LINE,width=2)
d.text((70,240),'Bir soatingiz',font=F(76,'ExtraBold'),fill=INK,anchor='lm')
d.text((70,330),'qancha turadi?',font=F(76,'ExtraBold'),fill=ACC,anchor='lm')
d.rounded_rectangle([70,420,W-70,1060],30,fill=(255,255,255),outline=LINE,width=3)
rows=[('1','Oyligingiz (qoʻlga)','____ soʻm'),('2','Oyiga ish kuni','____ kun'),('3','Kuniga ish soati','____ soat'),('4','Oyiga ish soati  = 2 × 3','____ soat'),('5','1 soatingiz  = 1 ÷ 4','____ soʻm')]
for i,(n,a,b) in enumerate(rows):
    y=500+i*125; last=i==4
    if i: d.line([(110,y-62),(W-110,y-62)],fill=LINE,width=2)
    d.ellipse([105,y-26,157,y+26],fill=ACC if last else (236,243,238)); d.text((131,y),n,font=F(30,'Bold'),fill=GOLD if last else ACC,anchor='mm')
    d.text((185,y),a,font=F(40,'Bold' if last else 'Medium'),fill=ACC if last else INK,anchor='lm')
    d.text((W-110,y),b,font=F(40,'SemiBold'),fill=ACC if last else GREY,anchor='rm')
d.text((70,1130),'Misol: 6 000 000 ÷ (22 × 8 = 176) ≈ 34 000 soʻm/soat',font=F(36,'SemiBold'),fill=INK,anchor='lm')
d.text((70,1190),'Sindarov: 1 partiya = 200 000 $ (FIDE)',font=F(36,'SemiBold'),fill=GREY,anchor='lm')
d.rounded_rectangle([70,1240,W-70,1300],30,fill=ACC); d.text((W/2,1270),'Hisobni oʻrganing — Baraka EDU',font=F(32,'Bold'),fill=GOLD,anchor='mm')
im.save('soat_jadval.jpg',quality=93)
