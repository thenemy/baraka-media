import sys
sys.path.insert(0,'/home/claude/fx')
from baraka_fx import F, IB, IX
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
W,H=1080,1920; GOLD=(255,200,60); WHITE=(255,255,255); RED=(235,60,50); D='/home/claude/nx/cov/'
def fit(d,s,size,maxw):
    f=F(IX,size)
    while f.getlength(s)>maxw: size-=4; f=F(IX,size)
    return f
def txt(im,y,s,size,fill,maxw=1000,stroke=8):
    d=ImageDraw.Draw(im); f=fit(d,s,size,maxw)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((W/2,y+10),s,font=f,fill=(0,0,0,200),anchor='mm'); sh=sh.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(sh)
    d.text((W/2,y),s,font=f,fill=fill,anchor='mm',stroke_width=stroke,stroke_fill=(10,14,18))
def cover(name,bgimg,top,num,bottom,numcol=GOLD,sub=None):
    p=ImageOps.fit(Image.open(D+bgimg).convert('RGB'),(W,H)); p=ImageEnhance.Brightness(p).enhance(.8)
    im=p.convert('RGBA')
    g=Image.new('L',(1,H)); [g.putpixel((0,y),int(125*max(0,1-abs(y-H/2)/(H/2))**.6)) for y in range(H)]
    im.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[g.resize((W,H))]))
    txt(im,640,top,120,WHITE)
    txt(im,960,num,300,numcol,maxw=1020,stroke=12)
    txt(im,1280,bottom,120,WHITE)
    if sub: txt(im,1420,sub,64,GOLD,stroke=5)
    d=ImageDraw.Draw(im); d.rounded_rectangle((W/2-150,1640,W/2+150,1700),30,fill=(26,84,62)); d.text((W/2,1670),'BARAKA EDU',font=F(IB,30),fill=GOLD,anchor='mm')
    im.convert('RGB').save(D+name+'.jpg',quality=92)
cover('c_kviz','f_cash.jpg','BONUS','3 000 000','QOʻLGA QANCHA?',sub='A · B · C')
cover('c_keshbek','f_card.jpg','KESHBEK','1 % → 0 %?','2027-YILDAN',sub='YOʻQOLADIMI?')
cover('c_mediana','f_bozor.jpg','YARMI','4,17 MLN','DAN KAM OLADI',sub='SIZ-CHI?')
cover('c_staj','f_acc.jpg','3 OY ISH','0 SOʻM','QONUNIY BOʻLADIMI?')
cover('c_sovga','f_team.jpg','YANGI YIL SOVGʻASI','12 %?','SOLIQ BORMI?')
cover('c_konvert','f_cash.jpg','KONVERTDA OYLIK','×3 KAM','TAʼTIL PULI',sub='NIMA YOʻQOTASIZ?')
ims=[Image.open(D+n+'.jpg').resize((360,640)) for n in ['c_kviz','c_keshbek','c_mediana','c_staj','c_sovga','c_konvert']]
s=Image.new('RGB',(2160,640)); [s.paste(x,(i*360,0)) for i,x in enumerate(ims)]; s.save(D+'all2.jpg')
