from PIL import Image, ImageDraw, ImageFont
P='/usr/share/fonts/opentype/inter/Inter-'
def F(s,w='Regular'): return ImageFont.truetype(P+w+'.otf',s)
W,H=1080,2340; BG=(242,242,247); CARD=(255,255,255); SEP=(226,226,230); GREY=(142,142,147); BLUE=(0,122,255); INK=(0,0,0)
def status(d):
    d.text((90,70),'9:41',font=F(46,'SemiBold'),fill=INK,anchor='lm')
    for i in range(4): d.rounded_rectangle([830+i*18,80-i*8,842+i*18,92],3,fill=INK)
    d.rounded_rectangle([920,58,1000,96],12,outline=INK,width=4); d.rounded_rectangle([928,66,980,88],6,fill=INK)
def icon(d,x,y,col,glyph):
    d.rounded_rectangle([x,y,x+84,y+84],20,fill=col)
    g=glyph
    if g=='gear':
        d.ellipse([x+18,y+18,x+66,y+66],outline='white',width=9); d.ellipse([x+34,y+34,x+50,y+50],fill='white')
    elif g=='plane': d.polygon([(x+20,y+48),(x+66,y+22),(x+52,y+64),(x+44,y+50)],fill='white')
    elif g=='wifi':
        for r in (36,24,12): d.arc([x+42-r,y+56-r,x+42+r,y+56+r],220,320,fill='white',width=7)
    elif g=='bt': d.line([(x+30,y+28),(x+54,y+52),(x+42,y+64),(x+42,y+20),(x+54,y+32),(x+30,y+56)],fill='white',width=7)
    elif g=='bell': d.pieslice([x+22,y+18,x+62,y+64],180,360,fill='white'); d.rectangle([x+22,y+40,x+62,y+60],fill='white'); d.ellipse([x+36,y+60,x+48,y+72],fill='white')
    elif g=='moon': d.ellipse([x+18,y+18,x+66,y+66],fill='white'); d.ellipse([x+32,y+12,x+76,y+56],fill=col)
    elif g=='hour': d.polygon([(x+24,y+18),(x+60,y+18),(x+42,y+42)],fill='white'); d.polygon([(x+24,y+66),(x+60,y+66),(x+42,y+42)],fill='white')
    elif g=='lock': d.rounded_rectangle([x+22,y+40,x+62,y+68],6,fill='white'); d.arc([x+28,y+16,x+56,y+52],180,360,fill='white',width=7)
def chevron(d,x,y): d.line([(x,y-14),(x+14,y),(x,y+14)],fill=(196,196,199),width=5)
def card(d,y,rows,hl=None):
    h=len(rows)*120; d.rounded_rectangle([40,y,1040,y+h],30,fill=CARD)
    for i,r in enumerate(rows):
        yy=y+i*120
        if hl==i: d.rounded_rectangle([40,yy,1040,yy+120],30 if len(rows)==1 else 0,fill=(214,230,255))
        x0=80
        if r[1]: icon(d,70,yy+18,r[1],r[2]); x0=190
        d.text((x0,yy+60),r[0],font=F(44),fill=INK,anchor='lm')
        if len(r)>3 and r[3]: d.text((960,yy+60),r[3],font=F(42),fill=GREY,anchor='rm')
        chevron(d,990,yy+60)
        if i<len(rows)-1: d.line([(x0,yy+120),(1040,yy+120)],fill=SEP,width=2)
    return y+h
def s1():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); status(d)
    d.text((60,230),'Sozlamalar',font=F(92,'Bold'),fill=INK,anchor='lm')
    d.rounded_rectangle([40,300,1040,390],24,fill=(227,227,232)); d.text((100,345),'Qidirish',font=F(44),fill=GREY,anchor='lm')
    y=card(d,440,[('Profil',(140,140,146),'lock','')])
    y=card(d,y+50,[('Parvoz rejimi',(255,149,0),'plane',''),('Wi‑Fi',BLUE,'wifi','Uy'),('Bluetooth',BLUE,'bt','Yoq.')])
    y=card(d,y+50,[('Asosiy',(142,142,147),'gear',''),('Bildirishnomalar',(255,59,48),'bell',''),('Diqqat rejimi',(88,86,214),'moon',''),('Ekran vaqti',(88,86,214),'hour','')],hl=0)
    im.save('s1.png')
def s2():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); status(d)
    d.text((60,180),'‹ Sozlamalar',font=F(46),fill=BLUE,anchor='lm'); d.text((540,180),'Asosiy',font=F(48,'SemiBold'),fill=INK,anchor='mm')
    y=card(d,300,[('Ushbu qurilma haqida',None,None,''),('Dasturiy taʼminot yangilanishi',None,None,'')],hl=1)
    d.ellipse([890,y-90,950,y-30],fill=(255,59,48)); d.text((920,y-60),'1',font=F(38,'SemiBold'),fill='white',anchor='mm')
    y=card(d,y+50,[('AirDrop',None,None,''),('Fon rejimida yangilash',None,None,'')])
    y=card(d,y+50,[('Sana va vaqt',None,None,''),('Klaviatura',None,None,''),('Til va mintaqa',None,None,'')])
    im.save('s2.png')
def s3():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); status(d)
    d.text((60,180),'‹ Asosiy',font=F(46),fill=BLUE,anchor='lm'); d.text((540,180),'Yangilanish',font=F(48,'SemiBold'),fill=INK,anchor='mm')
    y=card(d,300,[('Avtomatik yangilash',None,None,'Yoq.')])
    d.rounded_rectangle([40,y+50,1040,y+760],30,fill=CARD)
    d.rounded_rectangle([80,y+100,220,y+240],32,fill=(28,28,30)); d.ellipse([112,y+132,188,y+208],outline='white',width=8)
    d.text((250,y+140),'Yangi iOS versiyasi',font=F(48,'SemiBold'),fill=INK,anchor='lm'); d.text((250,y+200),'Xavfsizlik yangilanishi',font=F(40),fill=GREY,anchor='lm')
    for i,t in enumerate(['Bu yangilanish muhim xavfsizlik','tuzatishlarini oʻz ichiga oladi.','Barcha foydalanuvchilarga tavsiya etiladi.']):
        d.text((80,y+320+i*60),t,font=F(42),fill=INK,anchor='lm')
    d.rounded_rectangle([80,y+560,1000,y+690],36,fill=BLUE); d.text((540,y+625),'Yangilash',font=F(50,'SemiBold'),fill='white',anchor='mm')
    im.save('s3.png')
s1();s2();s3()
a=[Image.open(f).resize((360,780)) for f in ('s1.png','s2.png','s3.png')]
c=Image.new('RGB',(1100,780),'white'); [c.paste(x,(i*370,0)) for i,x in enumerate(a)]; c.save('prev.jpg')
def s4():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); status(d)
    d.text((60,180),'‹ Asosiy',font=F(46),fill=BLUE,anchor='lm'); d.text((540,180),'Yangilanish',font=F(48,'SemiBold'),fill=INK,anchor='mm')
    d.rounded_rectangle([40,300,1040,1100],30,fill=CARD)
    d.ellipse([390,400,690,700],fill=(52,199,89)); d.line([(460,555),(520,615),(625,490)],fill='white',width=34)
    d.text((540,820),'iOS yangilandi',font=F(64,'Bold'),fill=INK,anchor='mm')
    d.text((540,910),'Telefoningiz himoyalangan',font=F(46),fill=GREY,anchor='mm')
    im.save('s4.png')
def s5():
    im=Image.new('RGB',(W,H),(251,246,236)); d=ImageDraw.Draw(im); status(d)
    G=(26,84,62); Y=(232,182,60)
    d.rounded_rectangle([40,170,1040,280],30,fill=G); d.text((540,225),'BARAKA EDU',font=F(56,'Bold'),fill=Y,anchor='mm')
    d.rounded_rectangle([40,330,1040,900],30,fill=(30,36,44))
    d.ellipse([440,515,640,715],fill=Y); d.polygon([(510,560),(510,670),(600,615)],fill=G)
    d.rounded_rectangle([40,840,1040,900],0,fill=(30,36,44)); d.rectangle([40,880,400,900],fill=Y)
    d.text((80,980),'BEPUL DARS',font=F(48,'Bold'),fill=(214,52,44),anchor='lm')
    d.text((80,1060),'Buxgalteriya — noldan',font=F(64,'Bold'),fill=(32,38,46),anchor='lm')
    d.text((80,1140),'1-dars · onlayn',font=F(44),fill=GREY,anchor='lm')
    d.rounded_rectangle([80,1260,1000,1400],40,fill=G); d.text((540,1330),'Darsni boshlash',font=F(52,'SemiBold'),fill='white',anchor='mm')
    im.save('s5.png')
s4();s5()
