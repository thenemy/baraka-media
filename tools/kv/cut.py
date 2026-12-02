import numpy as np, scipy.io.wavfile as wf, json
def comp(src,sil,dst,maxp=.45):
    SR,x=wf.read(src); keep=np.ones(len(x),bool); cut=[]
    for s,e in sil:
        if e-s>maxp: a=s+maxp/2; b=e-maxp/2; keep[int(a*SR):int(b*SR)]=False; cut.append((a,b))
    wf.write(dst,SR,x[keep]); return cut, len(x[keep])/SR
def M(t,cut): return t-sum(min(b,max(a,t))-a for a,b in cut)
c1,L1=comp('v1.wav',[(1.079,1.414),(2.419,3.548),(4.964,5.664),(6.88,7.16)],'v1c.wav')
c2,L2=comp('v2.wav',[(0.989,2.118),(3.643,4.130),(6.059,6.650),(7.612,8.148),(9.195,9.404)],'v2c.wav')
p1={'q1':M(0,c1),'q2':M(3.548,c1),'sek':M(5.664,c1),'end':L1}
p2={'vt':0,'iz':M(2.118,c2),'dm':M(4.130,c2),'yub':M(6.650,c2),'topa':M(8.148,c2),'end':L2}
json.dump({'p1':p1,'p2':p2},open('tm.json','w')); print(p1,p2)
