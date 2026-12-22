import json,subprocess,numpy as np,scipy.io.wavfile as w
sil=[tuple(map(float,x.split('-'))) for x in "0.16-0.97  5.24-5.71  6.99-7.71  8.79-9.34  12.13-12.56  13.50-13.96  17.16-17.52  19.75-20.13  20.82-21.27  22.27-22.74  23.65-24.34  28.46-29.00  30.44-31.87  39.67-40.05  44.20-75.10  82.50-82.92  83.97-84.81  86.01-86.42  90.49-91.07  96.04-96.83  98.68-99.20  105.02-106.42  107.29-108.05  110.86-111.53  114.69-115.10  117.07-117.47  118.41-118.78  119.76-120.17  121.80-122.18  123.07-123.63  126.03-126.79  127.71-128.33  128.85-129.84".split()]
cap={12.13:.42,30.44:.62,82.50:.42,96.04:.62,105.02:.62,117.07:.40,126.03:.55,128.85:.62,44.20:.42,107.29:.55,6.99:.5,83.97:.45,13.50:.4}
END=130.60; seg=[]; s=sil[0][1]-.09
for a,b in sil[1:]:
    g=min(b-a,cap.get(a,.40)); seg.append([s,a+g*.6]); s=b-g*.4
seg.append([s,END])
F=30
# יישור לפריימים
t=0; out=[]
for s,e in seg:
    s=round(s*F)/F; n=round((e-s)*F); out.append((round(s*F),n,t)); t+=n
json.dump(out,open('seg.json','w')); print(len(out),'משך',t/F)
r,a=w.read('a.wav'); a=a.astype(float)/32768; o=[]
for s,n,_ in out:
    x=a[s*1600:s*1600+n*1600].copy(); k=480; x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); o.append(x)
w.write('cut.wav',r,(np.concatenate(o)*32767).astype(np.int16))
W=json.load(open('w.json')); M=[]
def m(x):
    for s,n,t0 in out:
        if s/F-.12<=x<=(s+n)/F+.12: return round((t0+x*F-s)/F,2)
for a_,b_,wd,p in W:
    if (m(a_) is not None) and not(44.3<a_<74.9): M.append((m(a_),m(b_) or m(a_)+.3,wd))
json.dump(M,open('m.json','w'),ensure_ascii=False)
print(' '.join(f'{x[2]}@{x[0]}' for x in M))
