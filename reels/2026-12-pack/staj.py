import sys; sys.path.insert(0,'/home/claude/nx')
from engine import *
PH=[("Men 3 oy tekin ishlashga rozimanmi?",0,2.45),("Endi bu qonuniy boʻlishi mumkin.",2.85,4.76),("Bandlik vazirligi loyihasi:",5.14,6.69),
("ish beruvchi stajyorga 3 oygacha haq toʻlamasligi mumkin.",7.08,10.14),("Shartnoma,",10.51,11.1),("ustoz, oxirida — sertifikat.",11.26,13.23),
("Ishga olsa — sinov muddati yoʻq.",13.53,15.29),("Lekin ishga olish — kafolatlanmagan.",15.51,17.61),("Kim 3 oy tekin ishlaydi?",17.92,19.22),
("Hech narsa bilmaydigan odam.",19.54,20.93),("Ish beruvchi unga vaqt sarflaydi —",21.21,22.8),("shuning uchun pul toʻlamaydi.",23.0,24.31),
("Agar siz birinchi kundanoq 1C, Didox va soliq.uz da ishlay olsangiz — sizni oʻrgatish shart emas.",24.61,30.95),
("Izohga «STAJ» deb yozing —",31.21,32.7),("birinchi ishdan oldin bilish kerak boʻlgan 5 ta dastur roʻyxatini yuboramiz.",32.92,36.62),
("Buni ish qidirayotgan doʻstingizga yuboring.",36.84,38.81)]
SHOTS=[(0,mk(STK+'office work documents.mp4',2,2.9,2.9)),(2.85,mk(STK+'08_shartnoma.mp4',1,2.3,2.3)),(5.1,mk(STK+'accountant working computer.mp4',1,5.4,5.4)),
(10.5,mk(STK+'team work.mp4',2,7.4,7.4)),(17.9,mk(STK+'student learning online.mp4',1,6.7,6.7)),(24.6,mk(LES,13.5,2.0,3.2,0.5,0.5)),
(27.8,mk(LES,0,3.2,3.2,0.75,0.5)),(31.0,mk(LES,3.2,4.8,8.0,0.75,0.5))]
HEADS=[(0,'Savol',['3 oy — tekin ishlaysizmi?']),(5.1,'Loyiha',['Stajirovka — 3 oygacha']),(17.9,'Savol',['Kim tekin ishlaydi?']),
(24.6,'Javob',['Koʻnikma — birinchi kundan']),(31.0,'Baraka EDU',['Izohga yozing: STAJ'])]
def ov(cv,t,layer):
    if layer=='dim': return .55 if 10.4<=t<15.4 else 0
    if t<2.85: chip(cv,540,920,'3 oy × 0 soʻm?',1,bg=RED,fg=WHITE,size=86)
    if 2.85<=t<5.1: chip(cv,540,1200,'Yangi loyiha',pop(t,2.9),bg=WHITE,fg=LINK,size=60)
    if 7.08<=t<10.5: fx.price_tag(cv,t,7.2,'STAJIROVKA','0 soʻm × 3 oy','toʻlash — ish beruvchi ixtiyorida',(560,1080),rot=-5)
    if 10.4<=t<15.4: fx.ui_toggles(cv,t,10.6,['Shartnoma','Ustoz','Sertifikat','Sinov muddati yoʻq'],(140,580,940,1180),dt=.7)
    if 15.51<=t<17.9: chip(cv,540,950,'Ishga olish — kafolat yoʻq',pop(t,15.6),bg=RED,fg=WHITE,size=58)
    if 17.92<=t<21.2: chip(cv,540,950,'KIM?',pop(t,17.95),bg=WHITE,fg=LINK,size=130)
    if 25.4<=t<31:
        chip(cv,300,800,'1C ✓',pop(t,25.6),size=70,rot=-4); chip(cv,760,960,'Didox ✓',pop(t,26.3),size=70,rot=4); chip(cv,420,1130,'soliq.uz ✓',pop(t,27.0),size=70,rot=-3)
    if 31<=t: chip(cv,540,1250,'Izohga: STAJ',pop(t,31.1),size=64)
CL=[10.85,11.55,12.25,12.95]
R=Reel(PH,SHOTS,HEADS,ov,39.8,'/home/claude/nx/vo/staj.mp3',THUDS=(2.9,7.2,15.6,17.95),CLICKS=CL+[25.6,26.3,27.0],credit={})
if __name__=='__main__': R.main('/home/claude/nx/out','staj')
