import sys, math, subprocess, numpy as np
sys.path.insert(0,'/home/claude/demo'); import uzlat
from PIL import Image, ImageDraw
from render import F, tw, CREAM, GREEN, GREEN_D, GOLD, INK
import posts as P, char
W,H,FPS=1080,1920,30; D='/home/claude/kv'
import json
TM=json.load(open(D+'/tm.json')); P1=TM['p1']; P2=TM['p2']
T0=P1['end']+.2; TB=T0+10; V2=TB+.25; T=round(V2+P2['end']+1.0,2)
def clamp(x,a=0,b=1): return max(a,min(b,x))
def seg(t,a,b): return clamp((t-a)/(b-a))
def eoc(x): x=clamp(x); return 1-(1-x)**3
def bo(x,s=1.9): x=clamp(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2
def bgimg():
    im=Image.new('RGB',(W,H),GREEN); d=ImageDraw.Draw(im)
    for x in range(0,W,54): d.line([(x,0),(x,H)],fill=(31,86,66) if x%270 else (38,98,76),width=2)
    for y in range(0,H,54): d.line([(0,y),(W,y)],fill=(31,86,66) if y%270 else (38,98,76),width=2)
    return im.convert('RGBA')
BG=bgimg()
CH={p:char.draw(p) for p in ['think','idea','cool']}
def chp(im,p,x,y,h,dy=0):
    c=CH[p]; s=h/c.height; im.alpha_composite(c.resize((int(c.width*s),int(h)),Image.LANCZOS),(int(x),int(y+dy)))
def layer(fn):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); fn(ImageDraw.Draw(L),L); return L
def paste(cv,L,dx=0,dy=0,a=1.0):
    if a<=0: return
    if a<1: L=L.copy(); L.putalpha(L.getchannel('A').point(lambda v:int(v*a)))
    cv.alpha_composite(L,(int(dx),int(dy)))
TOP=layer(lambda d,L:(P.pill(L,60,90,'BARAKA EDU',GOLD,GREEN_D,sz=30,h=60),P.pill(L,60,170,'KVIZ · 10 SONIYA',(38,98,76),CREAM,sz=30,h=60)))
Q1=layer(lambda d,L:d.text((60,330),"Oyligingiz 10 000 000 soʻm.",font=F(70,700),fill=CREAM,anchor='la'))
Q2=layer(lambda d,L:d.text((60,430),"Qoʻlingizga qancha tegadi?",font=F(70,700),fill=GOLD,anchor='la'))
def optL(y,l,t):
    def f(d,L):
        d.rounded_rectangle([60,y,760,y+130],34,fill=(38,98,76)); d.text((110,y+65),f'{l})  {t}',font=F(64,700),fill=CREAM,anchor='lm')
    return layer(f)
OPTS=[optL(600,'A','8 800 000'),optL(760,'B','9 000 000'),optL(920,'C','8 700 000')]
def frame(t):
    cv=BG.copy(); paste(cv,TOP)
    paste(cv,Q1,-80*(1-eoc(seg(t,0,.4))),0,seg(t,0,.3)); q2=P1['q2']; paste(cv,Q2,-80*(1-eoc(seg(t,q2-.1,q2+.3))),0,seg(t,q2-.1,q2+.2))
    for i,L in enumerate(OPTS):
        a=P1['q2']+.5+.35*i; paste(cv,L,-120*(1-eoc(seg(t,a,a+.35))),0,seg(t,a,a+.25))
    # timer 2.6 .. 12.6
    d=ImageDraw.Draw(cv); t0=T0
    if t>=t0-.3:
        k=bo(seg(t,t0-.3,t0)); cx,cy,r=900,1240,120*k
        rem=max(0,10-(t-t0)); frac=rem/10
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=GREEN_D)
        if frac>0: d.arc([cx-r,cy-r,cx+r,cy+r],-90,-90+360*frac,fill=GOLD if rem>3 else (214,52,44),width=int(20*k)+1)
        n=math.ceil(rem) if rem>0 else 0
        pulse=1+.15*max(0,1-((t-t0)%1)*4)
        d.text((cx,cy),str(n),font=F(int(110*k*pulse)+1,700),fill=CREAM,anchor='mm')
    pose='think' if t<TB else 'idea'
    chp(cv,pose,40,1080,700,dy=6*math.sin(t*2))
    if t>=TB:
        q=seg(t,TB,TB+.4)
        ov=Image.new('RGBA',(W,H),(14,52,38,int(215*q))); cv.alpha_composite(ov)
        E=layer(lambda d,L:(d.text((540,560),"Vaqt tugadi!",font=F(96,700),fill=GOLD,anchor='mm'),
            d.text((540,720),"Javobingizni izohga yozing:",font=F(58,700),fill=CREAM,anchor='mm')))
        paste(cv,E,0,40*(1-eoc(q)),q)
        for i,l in enumerate('ABC'):
            qq=bo(seg(t,V2+P2['iz']+i*.15,V2+P2['iz']+.3+i*.15)); x=300+i*240
            if qq>0.02:
                s=int(180*qq); d=ImageDraw.Draw(cv); d.rounded_rectangle([x-s/2,880-s/2,x+s/2,880+s/2],36,fill=GOLD); d.text((x,880),l,font=F(int(110*qq)+1,700),fill=GREEN_D,anchor='mm')
        q2=seg(t,V2+P2['dm']-.1,V2+P2['dm']+.3)
        E2=layer(lambda d,L:(d.rounded_rectangle([90,1060,990,1260],40,fill=CREAM),
            d.text((540,1125),"Toʻgʻri javobni",font=F(50,700),fill=INK,anchor='mm'),
            d.text((540,1195),"Direct'ga yuboramiz",font=F(50,700),fill=GREEN,anchor='mm')))
        paste(cv,E2,0,30*(1-eoc(q2)),q2)
        q3=seg(t,V2+P2['yub']-.1,V2+P2['yub']+.3)
        E3=layer(lambda d,L:d.text((540,1380),"Doʻstingizga yuboring — u topa oladimi?",font=F(44,700),fill=GOLD,anchor='mm'))
        paste(cv,E3,0,0,q3)
    return cv
def audio():
    import scipy.io.wavfile as wf
    SR=44100; n=int(SR*T); out=np.zeros(n); tt=np.arange(int(.08*SR))/SR
    tick=np.sin(2*np.pi*1800*tt)*np.exp(-tt*60)
    for s in range(10):
        i=int((T0+s)*SR); g=.25 if s<7 else .4; out[i:i+len(tick)]+=tick*g
    tb=np.arange(int(.7*SR))/SR; bell=sum(np.sin(2*np.pi*f*tb)*np.exp(-tb*4) for f in (880,1320,1760))/3
    i=int(TB*SR); out[i:i+len(bell)]+=bell*.5
    rng=np.random.default_rng(1); L=int(.5*SR); tt2=np.arange(L)/SR
    sw=rng.normal(0,1,L)*np.sin(np.pi*tt2/.5)**2*.15; out[:L]+=sw
    t=np.arange(n)/SR; pad=np.zeros(n)
    for ci,ch in enumerate([(220,277.2,329.6),(196,246.9,293.7),(174.6,220,261.6),(196,246.9,293.7)]*2):
        a0=ci*2.2; env=np.clip((t-a0)/.8,0,1)*np.clip((a0+3-t)/.8,0,1)
        for f in ch: pad+=env*np.sin(2*np.pi*f*t)*.05
    pad+=.04*np.sin(2*np.pi*55*t)*(np.sin(2*np.pi*t*2)>0)
    out+=pad*.6
    out=out/np.abs(out).max()*.5
    wf.write(f'{D}/sfx.wav',SR,(out*32767).astype(np.int16))
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/v1c.wav','-i',f'{D}/v2c.wav','-i',f'{D}/sfx.wav','-filter_complex',
      f'[0:a]loudnorm=I=-15:TP=-1.5,aresample=44100[a0];[1:a]loudnorm=I=-15:TP=-1.5,aresample=44100,adelay={int(V2*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={T}[v];[2:a]aresample=44100[s];[v][s]amix=inputs=2:normalize=0:duration=longest[o]','-map','[o]','-t',str(T),'-ac','2',f'{D}/a.wav'])
if __name__=='__main__':
    if sys.argv[1]=='test':
        ims=[frame(float(x)).convert('RGB').resize((270,480)) for x in sys.argv[2:]]
        c=Image.new('RGB',(270*len(ims),480))
        for i,im in enumerate(ims): c.paste(im,(270*i,0))
        c.save(f'{D}/t.jpg'); sys.exit()
    audio()
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{D}/a.wav','-map','0:v','-map','1:a','-t',str(T),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    for k in range(int(T*FPS)): p.stdin.write(frame(k/FPS).tobytes())
    p.stdin.close(); p.wait(); print('done')
