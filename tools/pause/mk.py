import random, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1080,1920,30,10.0
IP='/usr/share/fonts/opentype/inter/Inter-'
def F(s,w='Black'): return ImageFont.truetype(IP+w+'.otf',s)
rnd=random.Random(5)
WORDS=['12%','7 040 000','QQS','1C','JARIMA','DEBET','KREDIT','BALANS','PENYA','440 000','SOLIQ','2010','9420','AKTIV','PASSIV','OYLIK','INPS','25 000','6 500 000','HISOB','DIDOX','0,1%','4610','8330','BHM']
COLS=[((20,84,62),(232,182,60)),((214,52,44),(255,252,244)),((24,40,90),(255,214,80)),((250,246,236),(26,84,62)),((40,40,46),(255,255,255)),((232,182,60),(32,38,46))]
HIDDEN=(190,191)  # frames
def money(d,cx,cy,s,rot):
    pass
frames=[]
seq=[]
for k in range(int(DUR*FPS)):
    if k%4==0: seq.append((rnd.choice(WORDS),rnd.choice(COLS),rnd.uniform(-8,8),rnd.choice([150,190,230])))
    else: seq.append(seq[-1])
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','bed.wav','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','PAUSE.mp4'],stdin=subprocess.PIPE)
for k in range(int(DUR*FPS)):
    t=k/FPS; w,(bg,fg),rot,sz=seq[k]
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    # background stripes
    for i in range(-2,12):
        x=(i*220+k*18)%(W+440)-220
        d.polygon([(x,380),(x+90,380),(x-210,1500),(x-300,1500)],fill=tuple(min(255,c+14) for c in bg))
    if HIDDEN[0]<=k<=HIDDEN[1]:
        im=Image.new('RGB',(W,H),(255,252,244)); d=ImageDraw.Draw(im)
        d.rectangle([0,620,W,1260],fill=(26,84,62))
        d.text((540,720),'SIRLI SOʻZ:',font=F(80),fill=(232,182,60),anchor='mm')
        d.text((540,900),'MILLION',font=F(190),fill=(255,252,244),anchor='mm')
        d.text((540,1110),"Direct'ga yozing — sovgʻa sizniki",font=F(52,'Bold'),fill=(255,252,244),anchor='mm')
    else:
        L=Image.new('RGBA',(W,700),(0,0,0,0)); ld=ImageDraw.Draw(L)
        ld.text((W/2,350),w,font=F(sz),fill=fg,anchor='mm')
        L=L.rotate(rot,resample=Image.BICUBIC)
        jx=int(8*math.sin(k*1.7)); im.paste(L,(jx,590),L)
        # coins/notes
        for j in range(3):
            cx=80+rnd.random()*(W-160); cy=rnd.choice([440+rnd.random()*200, 1230+rnd.random()*220])
            d.rounded_rectangle([cx-80,cy-38,cx+80,cy+38],10,fill=(120,190,120),outline=(60,120,70),width=4)
            d.text((cx,cy),'100 000',font=F(30),fill=(40,90,50),anchor='mm')
    # persistent top/bottom bars
    d.rectangle([0,0,W,380],fill=(16,16,20)); d.rectangle([0,1500,W,H],fill=(16,16,20))
    d.text((540,175),'Faqat 1% toʻgʻri',font=F(84),fill=(255,255,255),anchor='mm')
    d.text((540,285),'paytda toʻxtata oladi',font=F(84),fill=(232,182,60),anchor='mm')
    # progress/timer bar
    d.rectangle([0,1500,int(W*(t/DUR)),1512],fill=(214,52,44))
    d.text((540,1600),'Kadrni toʻxtating ⏸' if False else 'Kadrni toʻxtating',font=F(56,'Bold'),fill=(255,255,255),anchor='mm')
    d.text((540,1690),"Sirli soʻzni topdingizmi? Direct'ga yozing",font=F(40,'SemiBold'),fill=(190,190,200),anchor='mm')
    d.rounded_rectangle([60,60,300,118],29,fill=(26,84,62)); d.text((180,89),'BARAKA EDU',font=F(28,'Black'),fill=(232,182,60),anchor='mm')
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
