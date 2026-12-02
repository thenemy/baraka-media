import numpy as np, wave
sr=44100
def tone(f,t,typ='saw'):
    ph=2*np.pi*f*t
    if typ=='saw': return 2*((f*t)%1)-1
    if typ=='sq': return np.sign(np.sin(ph))
    return np.sin(ph)
def env(n,a=0.005,r=0.2):
    e=np.ones(n); ai=int(a*sr); ri=int(r*sr)
    e[:ai]=np.linspace(0,1,ai); e[-ri:]*=np.linspace(1,0,ri); return e
def lp(x,k=0.08):
    y=np.zeros_like(x); s=0
    for i in range(len(x)): s+=k*(x[i]-s); y[i]=s
    return y
def news(dur=18.0,bpm=120):
    n=int(dur*sr); t=np.arange(n)/sr; out=np.zeros(n)
    # drone D minor
    dr=(tone(73.42,t,'saw')+tone(73.9,t,'saw')+0.6*tone(110,t,'saw'))/3
    out+=0.22*lp(dr,0.02)
    beat=60/bpm
    # urgent pulse 16ths on D, with minor riff every bar
    riff=[293.66,293.66,349.23,293.66,261.63,293.66,349.23,392.0]
    k=0
    for s in np.arange(0,dur,beat/2):
        f=riff[k%8]; k+=1; i=int(s*sr); m=int(0.18*sr)
        if i+m>n: break
        tt=np.arange(m)/sr
        out[i:i+m]+=0.13*lp(tone(f,tt,'sq'),0.15)*env(m,0.003,0.15)
    # tick
    for s in np.arange(0,dur,beat/4):
        i=int(s*sr); m=int(0.02*sr)
        if i+m>n: break
        out[i:i+m]+=0.08*np.random.randn(m)*np.linspace(1,0,m)
    # boom each 2 bars
    for s in np.arange(0,dur,beat*8):
        i=int(s*sr); m=int(0.9*sr)
        if i+m>n: break
        tt=np.arange(m)/sr; f=55*np.exp(-tt*3)+40
        out[i:i+m]+=0.6*np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-tt*4)
    # rising stab
    return out
def light(dur=10.0):
    n=int(dur*sr); t=np.arange(n)/sr; out=np.zeros(n)
    ch=[(261.63,329.63,392.0),(220,261.63,329.63),(174.61,220,261.63),(196,246.94,293.66)]
    bl=dur/4
    for j,c in enumerate(ch):
        i=int(j*bl*sr); m=int(bl*sr); tt=np.arange(m)/sr
        out[i:i+m]+=sum(0.08*np.sin(2*np.pi*f*tt)*(0.6+0.4*np.sin(2*np.pi*3*tt)) for f in c)*env(m,0.05,0.3)
    for s in np.arange(0,dur,0.25):
        i=int(s*sr); m=int(0.12*sr)
        if i+m>n: break
        tt=np.arange(m)/sr; out[i:i+m]+=0.06*np.sin(2*np.pi*1046.5*tt)*np.exp(-tt*30)
    return out
def save(x,fn):
    x=x/np.max(np.abs(x))*0.9
    st=np.stack([x,x],1)
    with wave.open(fn,'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((st*32767).astype(np.int16).tobytes())
save(news(),'news.wav'); save(light(),'light.wav')
# demo: 8s news -> scratch silence 0.6 -> 4s light
a=news(8.0); sc=np.zeros(int(0.6*sr)); m=int(0.25*sr); tt=np.arange(m)/sr
sc[:m]=0.5*np.sin(2*np.pi*np.cumsum(900*np.exp(-tt*12)+80)/sr)*np.exp(-tt*6)
b=light(4.0); demo=np.concatenate([a/np.max(abs(a))*.9,sc,b/np.max(abs(b))*.6]); save(demo,'demo.wav')
