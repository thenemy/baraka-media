import sys; sys.path.insert(0,'/home/claude/nx')
from engine import *
N=' '
PH=[("Men ishxonadan yangi yilga sovgʻa oldim.",0,2.36),("Undan soliq toʻlashim kerakmi?",2.76,4.45),("Ishxona bergan sovgʻa — bu sizning daromadingiz.",4.9,7.87),
("Lekin qonunda imtiyoz bor:",8.1,9.84),("yil davomida ish beruvchidan buyum shaklida olingan sovgʻalar —",10.3,13.61),
("taxminan 2"+N+"680"+N+"000 soʻmgacha — soliqsiz.",13.77,17.46),("Undan oshsa —",17.78,18.72),("oshgan qismidan 12 %.",18.91,20.63),
("Agar sovgʻa oʻrniga pul berishsa-chi?",21.07,23.32),("Unda bu — mukofot.",23.75,25.06),("Ish haqi kabi soliq olinadi.",25.49,26.96),
("Demak, telefon sovgʻa qilishsa — soliqsiz boʻlishi mumkin.",27.34,30.52),("Pul berishsa — yoʻq.",30.87,32.02),("Izohga «SOVGA» deb yozing —",32.38,34.03),
("sovgʻa va mukofotdan soliq jadvalini yuboramiz.",34.35,36.97),("Buni ishxonasi sovgʻa beradigan doʻstingizga yuboring.",37.28,39.89)]
SHOTS=[(0,mk(STK+'team work.mp4',5,4.6,4.6)),(4.6,mk(STK+'office work documents.mp4',2,3.5,3.5)),(8.1,mk(STK+'accountant working computer.mp4',2,9.6,12.9)),
(21.0,mk(STK+'counting money .mp4',4,6.2,6.2)),(27.2,mk(STK+'remote work laptop.mp4',1,5.0,5.0)) if False else (27.2,mk(STK+'student learning online.mp4',2,5.0,5.0)),
(32.3,mk(LES,0,8.0,8.0,0.75,0.5))]
HEADS=[(0,'Savol',['Sovgʻadan soliq bormi?']),(8.1,'Soliq kodeksi',['Imtiyoz: 2,11 MHEKM gacha']),(21.0,'Savol',['Pul berishsa-chi?']),
(27.2,'Xulosa',['Buyum — imtiyoz, pul — soliq']),(32.3,'Baraka EDU',['Izohga yozing: SOVGA'])]
def ov(cv,t,layer):
    if layer=='dim': return .5 if 10.2<=t<21 else 0
    if t<4.6: chip(cv,540,900,'SOVGʻA = SOLIQ?',1 if t<2.76 else 1,bg=WHITE,fg=LINK,size=86)
    if 2.76<=t<4.6: chip(cv,540,1110,'12 %?',pop(t,2.8),bg=RED,fg=WHITE,size=80,rot=4)
    if 4.9<=t<8.1: chip(cv,540,950,'Sovgʻa = daromad',pop(t,5.0),size=76)
    if 13.77<=t<21: fx.price_tag(cv,t,13.85,'SOLIQSIZ','2 680 000 soʻm','yiliga, buyum shaklida (2,11 MHEKM)',(560,900),rot=-5)
    if 10.3<=t<13.77: chip(cv,540,950,'Buyum shaklida ✓',pop(t,10.4),size=76)
    if 18.91<=t<21: chip(cv,540,1200,'Oshgani — 12 %',pop(t,18.95),bg=RED,fg=WHITE,size=62)
    if 21.07<=t<27.2: chip(cv,540,900,'PUL?',pop(t,21.1),bg=WHITE,fg=LINK,size=120)
    if 23.75<=t<27.2: chip(cv,540,1120,'Mukofot → soliq',pop(t,23.8),bg=RED,fg=WHITE,size=70)
    if 27.34<=t<32.3:
        chip(cv,330,880,'Buyum: soliqsiz*',pop(t,27.4),size=62,rot=-4); chip(cv,740,1100,'Pul: soliq',pop(t,30.9),bg=RED,fg=WHITE,size=62,rot=4)
    if 32.3<=t: chip(cv,540,1250,'Izohga: SOVGA',pop(t,32.4),size=64)
R=Reel(PH,SHOTS,HEADS,ov,40.9,'/home/claude/nx/vo/sovga.mp3',THUDS=(2.8,5.0,13.85,18.95,21.1,23.8,30.9),credit={})
if __name__=='__main__': R.main('/home/claude/nx/out','sovga')
