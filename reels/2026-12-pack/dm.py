import sys; sys.path.insert(0,'/home/claude/fx')
from baraka_fx import F, IB, IS, IX
from PIL import Image, ImageDraw
G=(26,84,62); GOLD=(232,182,60); INK=(34,38,46); GR=(130,136,146); RED=(214,52,44); BG=(247,246,242)
def card(name, title1, title2, rows, foot, cols=None, rh=None, fs=34):
    W=H=1080; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.rounded_rectangle([50,40,300,92],26,fill=G); d.text((175,66),'BARAKA EDU',font=F(IB,26),fill=GOLD,anchor='mm')
    d.text((50,120),title1,font=F(IX,58),fill=INK); d.text((50,188),title2,font=F(IX,58),fill=G)
    y=290; rh=rh or int((H-290-110)/len(rows))
    for i,r in enumerate(rows):
        hl = r[-1].endswith('!'); r=tuple(list(r[:-1])+[r[-1].rstrip('!')])
        d.rounded_rectangle([50,y,1030,y+rh-10],20,fill=(255,255,255) if not hl else (255,243,214))
        if cols is None: cols=[70,620]
        for j,c in enumerate(r):
            f=F(IX if j==len(r)-1 else IS,fs)
            if j==len(r)-1: d.text((1005,y+(rh-10)/2),c,font=f,fill=G,anchor='rm')
            else: d.text((cols[j],y+(rh-10)/2),c,font=f,fill=INK,anchor='lm')
        y+=rh
    d.text((50,H-50),foot,font=F(IS,24),fill=GR,anchor='lm')
    im.save(f'/home/claude/nx/dm/{name}.jpg',quality=92)
card('keshbek','Yiliga qancha','keshbek olasiz?',[('Oyiga 2 mln xarajat','240 000 soʻm'),('Oyiga 3 mln','360 000 soʻm'),('Oyiga 5 mln','600 000 soʻm!'),('Oyiga 8 mln','960 000 soʻm'),('Oyiga 10 mln','1 200 000 soʻm')],
 'Taxminiy: fiskal chekli xaridlar × 1 % × 12 oy. 2027 uchun takliflar muhokamada.',fs=40)
R=[('1','Toshkent shahri','12 300 800'),('2','Navoiy','8 820 500'),('3','Toshkent viloyati','6 889 900'),('4','Buxoro','5 840 900'),('5','Andijon','5 765 400'),('6','Sirdaryo','5 736 000'),
('7','Qoraqalpogʻiston','5 676 800'),('8','Xorazm','5 623 200'),('9','Jizzax','5 506 400'),('10','Namangan','5 395 900'),('11','Fargʻona','5 383 300'),('12','Samarqand','5 373 400'),('13','Surxondaryo','4 988 900'),('14','Qashqadaryo','4 969 700')]
card('mediana','Oʻrtacha oylik','viloyatlar boʻyicha',R,'Yanvar–sentabr 2026, soʻm. Mediana (yanv–avg): 4 166 300. Manba: Statistika qoʻmitasi',cols=[70,140],fs=30)
card('staj','Birinchi ishdan oldin','5 ta dastur',[('1C: Buxgalteriya','hisob yuritish'),('Didox','e-faktura, shartnoma'),('my.soliq.uz','soliq hisobotlari'),('my.mehnat.uz','xodimlar, shartnoma'),('E-ijara','ijara roʻyxati')],
 'Barchasi Baraka EDU kursida amaliyot bilan oʻrgatiladi.',fs=40)
card('sovga','Sovgʻa va bonusdan','soliq',[('Buyum sovgʻa — yiliga 2,68 mln gacha','0 %'),('Buyum sovgʻa — oshgan qismi','12 %'),('Pul sovgʻa / bonus','12 %!'),('Sovgʻaga ijtimoiy soliq','yoʻq')],
 'JShDS. 2,11 × eng kam ish haqi (SK 378-m.). Manba: buxgalter.uz',cols=[70],fs=36)
card('konvert','Konvertda oylik:','nimani yoʻqotasiz',[('Taʼtil puli','hujjatdan'),('Kasallik varaqasi','hujjatdan'),('Ishsizlik nafaqasi','hujjatdan'),('Pensiya','hujjatdan'),('Bank krediti','hujjatdan!'),('1,5 vs 5 mln: taʼtil puli','×3,3 kam')],
 'Hammasi rasmiy (hujjatdagi) oylikdan hisoblanadi. Manba: Mehnat kodeksi, kun.uz',fs=38)
