import sys; sys.path.insert(0,'/home/claude/nx')
from engine import *
PH=[("Men oyligimni toʻliq olaman.",0,1.55),("Lekin hujjatda — minimal ish haqi.",1.98,3.99),("Qolgani — konvertda.",4.36,5.61),("Bundan nima yoʻqotaman?",5.94,7.07),
("Taʼtil puli — rasmiy oylikdan hisoblanadi.",7.46,9.73),("Kasallik varaqasi — rasmiy oylikdan.",10.05,12.07),("Ishdan boʻshasangiz, nafaqa — rasmiy oylikdan.",12.35,15.19),
("Pensiya ham.",15.54,16.1),("Hujjatda 1,5 million, qoʻlda 5 million boʻlsa — taʼtil puli 3 barobardan koʻproq kam chiqadi.",16.44,22.17),
("Bankka kredit uchun borsangiz —",22.58,24.11),("daromadingiz yana 1,5 million.",24.31,26.06),("Konvert bugun qulay tuyuladi.",26.47,28.14),
("Lekin ertangi kafolatingizni yeydi.",28.33,30.66),("Izohga «KONVERT» deb yozing —",31.04,32.54),("rasmiy va konvert oylikda nimani yoʻqotishingiz jadvalini yuboramiz.",32.77,36.35),
("Buni «oyligim konvertda» deydigan doʻstingizga yuboring.",36.57,39.65)]
SHOTS=[(0,mk(STK+'counting money .mp4',0,2.0,2.0)),(2.0,mk(STK+'08_shartnoma.mp4',3,2.3,2.3)),(4.3,mk(STK+'counting money .mp4',3,3.1,3.1)),
(7.4,mk(STK+'office work documents.mp4',8,9.0,9.0)),(16.4,mk(STK+'02_pul_stol.mp4',2,6.1,6.1)),(22.5,mk(STK+'04_naqd.mp4',44,3.9,3.9)),
(26.4,mk(STK+'counting money .mp4',7,4.5,4.5)),(30.9,mk(LES,0,4.5,9.0,0.75,0.5))]
HEADS=[(0,'Savol',['Konvert — nima yoʻqotaman?']),(7.4,'Rasmiy oylikdan',['Hammasi hujjatdan hisoblanadi']),(16.4,'Hisob',['Taʼtil puli — 3 barobar kam']),
(22.5,'Bank',['Kredit — hujjatdagi summaga']),(26.4,'Xulosa',['Bugun qulay — ertaga qimmat']),(30.9,'Baraka EDU',['Izohga yozing: KONVERT'])]
def ov(cv,t,layer):
    if layer=='dim': return .55 if (7.4<=t<16.3 or 16.4<=t<22.4) else 0
    if t<4.3: chip(cv,540,920,'Hujjatda: minimal',1 if t<1.98 else 1,bg=WHITE,fg=LINK,size=70)
    if 4.36<=t<7.4: chip(cv,540,920,'Qolgani — KONVERT',pop(t,4.4),bg=RED,fg=WHITE,size=72)
    if 5.94<=t<7.4: chip(cv,540,1180,'Nima yoʻqotaman?',pop(t,6.0),size=56)
    if 7.4<=t<16.3: fx.ui_toggles(cv,t,7.6,['Taʼtil puli','Kasallik varaqasi','Ishsizlik nafaqasi','Pensiya'],(140,580,940,1180),dt=2.3)
    if 16.3<=t<22.4: bars(cv,t,17.0,(110,540,970,1270),[1.5,5.0],labels=['hujjatda','qoʻlda'],fmt=lambda v:f"{v:g} mln".replace('.',','),dt=.6)
    if 19.5<=t<22.4: chip(cv,540,1240,'Taʼtil puli — ×3,3 kam',pop(t,19.6),bg=RED,fg=WHITE,size=54)
    if 24.3<=t<26.4: fx.price_tag(cv,t,24.35,'BANK KOʻRADI','1 500 000 soʻm','hujjatdagi daromad',(560,1080),rot=-5)
    if 28.33<=t<30.9: chip(cv,540,950,'Kafolat — yoʻq',pop(t,28.4),bg=RED,fg=WHITE,size=86)
    if 30.9<=t: chip(cv,540,1250,'Izohga: KONVERT',pop(t,31.0),size=64)
R=Reel(PH,SHOTS,HEADS,ov,40.6,'/home/claude/nx/vo/konvert.mp3',THUDS=(4.4,19.6,24.35,28.4),CLICKS=[7.85,10.15,12.45,14.75],credit={})
if __name__=='__main__': R.main('/home/claude/nx/out','konvert')
