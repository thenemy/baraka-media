import numpy as np, scipy.io.wavfile as wf, subprocess, re, json
SR, x = wf.read('vo.wav'); x = x.astype(np.float32)
r = subprocess.run(['ffmpeg','-i','vo.wav','-af','silencedetect=noise=-38dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
ev=[float(v) for v in re.findall(r'silence_(?:start|end): ([\d.]+)', r)]
sil=list(zip(ev[0::2],ev[1::2]))
cuts=[]
for s,e in sil:
    d=e-s
    keep = .35
    if d>0.5: cuts.append((s+keep/2, e-keep/2))
keep_mask=np.ones(len(x),bool)
for a,b in cuts: keep_mask[int(a*SR):int(b*SR)]=False
y=x[keep_mask]; wf.write('vo_c.wav',SR,y.astype(np.int16))
json.dump(cuts,open('cuts.json','w'))
subprocess.run(['ffmpeg','-v','error','-y','-i','vo_c.wav','-af','atempo=1.0','vo_t.wav'])
print(len(y)/SR, len(y)/SR)
