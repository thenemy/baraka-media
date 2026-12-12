import sys; sys.path.insert(0,'/home/claude/nx')
from engine import *
N=' '
PH=[("Men yangi yil oldidan 3 million bonus oldim.",0,2.68),("Qoʻlimga qancha tushdi?",3.11,4.37),("A — 3 million.",4.83,6.03),
("B — 2"+N+"640"+N+"000.",6.52,8.83),("C — 2"+N+"280"+N+"000.",9.31,11.77),("Bonus — bu sovgʻami yoki ish haqimi?",12.19,15.32),
("Shu savolga javob bersangiz — toʻgʻri variantni topasiz.",15.82,18.81),("Javobingizni izohga yozing — A, B yoki C.",19.12,22.52),
("Toʻgʻri javobni Direktga yuboramiz.",22.98,24.91),("Buni bonus kutayotgan doʻstingizga yuboring.",25.22,27.54)]
SHOTS=[(0,mk(STK+'counting money .mp4',2,3.0,3.0)),(3.0,mk(STK+'counting money .mp4',5,1.8,1.8)),(4.8,mk(STK+'spreadsheet excel screen.mp4',5,7.4,7.4)),(12.2,mk(STK+'office work documents.mp4',12,6.8,6.8)),(19.0,mk(STK+'team work.mp4',3,9.4,9.4))]
HEADS=[(0,'Kviz',['Bonus 3 mln — qoʻlga qancha?']),(12.2,'Ishora',['Sovgʻami yoki ish haqimi?']),(19.0,'Kviz',['Javob — izohda: A, B yoki C'])]
OPT=[('A','3 000 000',4.83),('B','2 640 000',6.52),('C','2 280 000',9.31)]
def options(cv,t,a=1):
    for k,(l,v,t0) in enumerate(OPT):
        s=pop(t,t0)
        if s<=.02: continue
        y=650+k*190
        L=Image.new('RGBA',(840,150),(0,0,0,0)); d=ImageDraw.Draw(L)
        d.rounded_rectangle((0,0,839,149),40,fill=(255,255,255,240)); d.ellipse((24,25,124,125),fill=LACC)
        d.text((74,75),l,font=F(IX,60),fill=GOLD,anchor='mm'); d.text((160,75),v+' soʻm',font=F(IX,62),fill=LINK,anchor='lm')
        L=L.resize((max(1,int(840*s)),max(1,int(150*s))))
        fx.shadow(cv,(int(540-L.width/2),int(y-L.height/2),int(540+L.width/2),int(y+L.height/2)),40,alpha=45)
        cv.alpha_composite(L,(int(540-L.width/2),int(y-L.height/2)))
def ov(cv,t,layer):
    if layer=='dim': return .5 if 4.7<=t<12.2 or 19<=t else 0
    if t<3.11:
        chip(cv,540,840,'Bonus: 3 000 000',1,bg=WHITE,fg=LINK,size=76,rot=-3)
        k=1+0.06*abs(((t*2)%2)-1)
        chip(cv,540,1080,'Qoʻlga: ???',k,bg=RED,fg=WHITE,size=92,rot=3)
    if 3.11<=t<4.8: chip(cv,540,950,'Siz qancha deysiz?',pop(t,3.15),bg=RED,fg=WHITE,size=80)
    if 4.8<=t<12.2 or 19<=t: options(cv,t if t<12.2 else t-19+12.2)
    if 19<=t: chip(cv,540,1250,'Izohga: A, B yoki C',pop(t,19.2),size=60)
    if 12.19<=t<19: 
        chip(cv,330,880,'Sovgʻa?',pop(t,12.3),bg=WHITE,fg=LINK,size=80,rot=-4); chip(cv,740,1100,'Ish haqi?',pop(t,13.6),size=80,rot=4)
R=Reel(PH,SHOTS,HEADS,ov,28.4,'/home/claude/nx/vo/kviz.mp3',THUDS=(3.15,4.83,6.52,9.31,12.3,13.6),credit={})
if __name__=='__main__': R.main('/home/claude/nx/out','kviz')
