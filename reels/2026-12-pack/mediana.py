import sys; sys.path.insert(0,'/home/claude/nx')
from engine import *
N=' '
PH=[("Men 5 million olaman.",0,1.62),("Oʻrtacha oylik — 7 million.",1.92,3.53),("Demak, men oʻrtachadan pastmanmi?",3.89,6.32),("Yoʻq.",6.6,7.26),
("Oʻrtacha oylik aldaydi.",7.45,8.73),("10 kishi 3 milliondan oladi,",9.19,10.63),("bitta direktor —",10.91,11.75),("50 million.",11.94,12.61),
("Oʻrtachasi — 7 million.",13.02,14.42),("Lekin 11 kishidan 10 tasi undan kam oladi.",14.7,17.64),("Shuning uchun statistikada mediana bor —",18.09,20.21),
("roppa-rosa oʻrtadagi odam.",20.6,22.0),("Oʻzbekistonda u — 4"+N+"170"+N+"000 soʻm.",22.28,25.14),("Yaʼni odamlarning yarmi bundan kam oladi.",25.37,27.94),
("5 million bilan siz yarmidan yuqoridasiz.",28.28,30.72),("Izohga «MEDIANA» deb yozing —",30.98,32.55),("viloyatlar boʻyicha oylik jadvalini yuboramiz.",32.78,34.99),
("Buni «oyligim kam» deydigan doʻstingizga yuboring.",35.32,37.8)]
SHOTS=[(0,mk(STK+'05_kosh.mp4',150,4.0,3.9)),(3.9,mk(STK+'counting money .mp4',1,2.8,2.8)),(6.7,mk(STK+'team work.mp4',1,11.3,11.3)),
(18.0,mk(STK+'05_kosh.mp4',185,5.0,5.0)),(23.0,mk(STK+'05_kosh.mp4',205,5.2,5.2)),(28.2,mk(STK+'02_pul_stol.mp4',6,2.8,2.8)),(31.0,mk(STK+'Tashkent city skyline.mp4',0,4.3,7.6))]
HEADS=[(0,'Savol',['Oʻrtachadan pastmanmi?']),(6.6,'Hisob',['Oʻrtacha oylik aldaydi']),(18.0,'Statistika',['Mediana — 4,17 mln soʻm']),
(28.2,'Javob',['5 mln — yarmidan yuqori']),(31.0,'Baraka EDU',['Izohga yozing: MEDIANA'])]
V=[3]*10+[50]
def ov(cv,t,layer):
    if layer=='dim': return .6 if 7.3<=t<18.0 else 0
    if t<3.9:
        chip(cv,330,880,'Men: 5 mln',1,size=80,rot=-4)
        chip(cv,740,1110,'Oʻrtacha: 7 mln',pop(t,1.95),bg=WHITE,fg=LINK,size=64,rot=4)
    if 3.9<=t<6.6: chip(cv,540,950,'PASTMANMI?',pop(t,4.0),bg=RED,fg=WHITE,size=100)
    if 6.6<=t<7.4: chip(cv,540,950,'YOʻQ',pop(t,6.6),size=130)
    if 7.4<=t<18.0:
        bars(cv,t,9.2,(80,520,1000,1280),V,labels=['']*10+['direktor'],avg_at=13.0,avg_label='oʻrtacha 7,3 mln',hi=10,fmt=lambda v:f"{v}",dt=.12)
    if 14.7<=t<18.0: chip(cv,540,1250,'11 tadan 10 tasi — kam',pop(t,14.8),bg=RED,fg=WHITE,size=54)
    if 22.2<=t<28.2: fx.price_tag(cv,t,22.4,'MEDIANA','4 170 000 soʻm','Oʻzbekiston, yanvar–avgust 2026',(560,1050),rot=-5)
    if 25.37<=t<28.2: chip(cv,540,1260,'Yarmi — bundan kam',pop(t,25.4),bg=WHITE,fg=LINK,size=54)
    if 28.28<=t<31: chip(cv,540,950,'5 mln — yuqori ✓',pop(t,28.4),size=80)
    if 31<=t: chip(cv,540,1250,'Izohga: MEDIANA',pop(t,31.1),size=64)
R=Reel(PH,SHOTS,HEADS,ov,38.8,'/home/claude/nx/vo/mediana.mp3',THUDS=(1.95,4.0,11.94,13.0,22.4,28.4),credit={})
if __name__=='__main__': R.main('/home/claude/nx/out','mediana')
