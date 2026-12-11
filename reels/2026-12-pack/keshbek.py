import sys; sys.path.insert(0,'/home/claude/nx')
from engine import *
N=' '
PH=[("Men har oy keshbek olaman.",0,1.76),("Oyiga 5 million xarajat —",2.02,3.73),("yiliga 600"+N+"000 soʻm qaytadi.",3.88,5.55),
("2027-yildan bu pul yoʻqolishi mumkin.",5.94,8.62),("Nega?",8.86,9.25),("Davlat bu yil keshbekka 1,8 trillion soʻm sarflaydi.",9.56,13.41),
("Bu — bogʻchalar qurilishiga ajratilgan puldan 2 barobar koʻp.",13.65,17.38),("Hukumat taklifi:",17.8,18.71),("1-apreldan keshbek oʻrniga — lotereya.",19.03,21.55),
("Hisob palatasi esa boshqacha taklif qildi:",21.9,24.03),("kartaga keshbekni bekor qilish,",24.33,26.07),("naqd pulga — qoldirish.",26.24,27.61),
("Nega?",27.89,28.37),("Keshbek bir vazifa uchun kiritilgan edi —",28.71,30.67),("odamlarni chek soʻrashga oʻrgatish.",30.9,32.67),("Oʻrgandik.",32.94,33.58),
("Endi bu davlat uchun qimmat.",33.77,35.44),("Hali qaror yoʻq — bu faqat taklif.",35.68,37.75),("Izohga «KESHBEK» deb yozing —",38.02,39.58),
("xarajatingizga qarab yiliga qancha keshbek olishingizni hisoblab beramiz.",39.83,43.44),("Buni karta bilan toʻlaydigan doʻstingizga yuboring.",43.64,45.89)]
SHOTS=[(0,mk(STK+'01_karta.mp4',0,7.5,5.9)),(5.9,mk(STK+'02_chek.mp4.mp4',0,2.7,3.6)),(9.5,mk(STK+'Tashkent city skyline.mp4',0,4.3,4.1)),
(13.6,mk(STK+'05_kosh.mp4',40,4.2,4.2)),(17.8,mk(STK+'05_kosh.mp4',62,4.1,4.1)),(21.9,mk(STK+'01_karta.mp4',2.5,4.3,4.3)),
(26.2,mk(STK+'04_naqd.mp4',52,1.7,1.7)),(27.9,mk(STK+'02_chek.mp4.mp4',0,2.7,5.0)),(32.9,mk(STK+'05_kosh.mp4',125,2.8,2.8)),
(35.7,mk(STK+'counting money .mp4',2,2.3,2.3)),(38.0,mk(STK+'spreadsheet excel screen.mp4',3,9.2,9.2))]
HEADS=[(0,'Savol',['Keshbek yoʻqoladimi?']),(5.9,'2027',['Keshbek — xavf ostida']),(9.5,'Raqamlar',['Keshbekka — 1,8 trln soʻm']),
(17.8,'Takliflar',['Lotereyami yoki naqd?']),(27.9,'Javob',['Vazifa bajarildi']),(35.7,'Holat',['Hali — faqat taklif']),(38.0,'Baraka EDU',['Izohga yozing: KESHBEK'])]
def ov(cv,t,layer):
    if layer=='dim': return .55 if 9.4<=t<17.6 else 0
    if t<2.0: chip(cv,540,900,'KESHBEK 1 %',1,size=90)
    if 3.88<=t<5.9: fx.price_tag(cv,t,3.95,'BIR YILDA','600 000 soʻm','5 mln/oy × 1 % × 12',(560,1100),rot=-5)
    if 5.94<=t<8.86: chip(cv,540,950,'2027 — yoʻq?',pop(t,6.0),bg=RED,fg=WHITE,size=90)
    if 8.86<=t<9.5: chip(cv,540,900,'NEGA?',pop(t,8.86),bg=WHITE,fg=LINK,size=140)
    if 9.4<=t<17.6: chart_grow(cv,t,9.6,12.8,(80,520,1000,1280),[0.82,1.24,1.05,1.51,1.81],['2022','2023','2024','2025','2026'],fmt=lambda v:f"{v:.1f}".replace('.',','),show_last_value=False,tag='1,8 trln soʻm',tag_at=12.9)
    if 13.65<=t<17.6: chip(cv,540,1220,'Bogʻchalarga — 0,9 trln',pop(t,13.7),bg=WHITE,fg=LINK,size=50)
    if 19.0<=t<21.9: chip(cv,540,950,'LOTEREYA?',pop(t,19.6),bg=GOLD,fg=LINK,size=100)
    if 24.33<=t<27.9: chip(cv,330,900,'Karta: 0 %',pop(t,24.4),bg=RED,fg=WHITE,size=70,rot=-4)
    if 26.24<=t<27.9: chip(cv,740,1120,'Naqd: 1 %',pop(t,26.3),size=70,rot=4)
    if 30.9<=t<35.7: chip(cv,540,950,'CHEK ✓',pop(t,31.2),size=100)
    if 35.68<=t<38: chip(cv,540,950,'Hali — taklif',pop(t,35.8),bg=WHITE,fg=LINK,size=80)
    if 38<=t: chip(cv,540,1250,'Izohga: KESHBEK',pop(t,38.1),size=64)
R=Reel(PH,SHOTS,HEADS,ov,47.0,'/home/claude/nx/vo/keshbek.mp3',THUDS=(3.95,6.0,12.9,19.6,24.4,26.3),credit={})
if __name__=='__main__': R.main('/home/claude/nx/out','keshbek')
