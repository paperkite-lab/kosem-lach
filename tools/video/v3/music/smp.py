import numpy as np,os,re,glob,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
R=48000; B='/home/claude/smp/VSCO-2-CE/'; PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}; rng=np.random.default_rng(5)
_c={}
def load(p):
    if p not in _c:
        x,r=sf.read(p,always_2d=True); x=x[:,:2] if x.shape[1]>1 else np.repeat(x,2,1)
        if r!=R: from math import gcd; g=gcd(r,R); x=resample_poly(x,R//g,r//g)
        e=np.abs(x).max(1); th=e.max()*.02; i=int(np.argmax(e>th)); x=x[max(0,i-150):]; _c[p]=x.astype(np.float32)
    return _c[p]
def pitch(x):
    y=x[int(.12*R):int(.7*R)].mean(1) if len(x)>R*.5 else x.mean(1); y=y*np.hanning(len(y)); n=1<<17; S=np.abs(np.fft.rfft(y,n)); f=np.fft.rfftfreq(n,1/R)
    h=np.zeros_like(S); L=len(S)
    P=S[:L//5].copy()
    for k in(2,3,4): P*=(S[::k][:L//5]+1e-9)**.8
    P[f[:L//5]<28]=0; return f[np.argmax(P)]
class Inst:
    def __init__(s,d,pat='*.wav',gain=1.,off=None,rel=.18,att=0.,sus=True):
        s.g,s.rel,s.att,s.sus=gain,rel,att,sus; s.m={}
        for p in sorted(glob.glob(glob.escape(B+d)+'/'+pat)):
            q=re.search(r'_([A-G]#?)(\d)(?:_|\.)',os.path.basename(p))
            if not q: continue
            n=12*(int(q[2])+2)+PC[q[1][0]]+('#' in q[1]); v=re.search(r'_v(\d)',p); s.m.setdefault(n,{}).setdefault(int(v[1]) if v else 1,[]).append(p)
        s.d=d; s.o=0; s.check() if off is None else setattr(s,'o',off); s.rr=0
        s.ref={}
    def check(s):
        ds=[]
        for n in sorted(s.m)[::max(1,len(s.m)//5)]:
            p=list(s.m[n].values())[-1][0]; f=pitch(load(p)); ds.append(69+12*np.log2(f/440)-n)
        s.o=int(round(np.median(ds)/12))*12; print(f'{s.d:34s} סטייה',np.round(ds,1),'->',s.o)
    def note(s,midi,dur,vel=.7,cres=0.,det=0.):
        ks=np.array(sorted(s.m)); n=int(ks[np.argmin(np.abs(ks+s.o-midi)+(ks+s.o>midi)*.1)]); L=s.m[n]; vs=sorted(L); p=L[vs[min(len(vs)-1,int(vel*len(vs)))]]; s.rr+=1; x=load(p[s.rr%len(p)])
        key=p[0]
        if key not in s.ref:
            e=np.sqrt(np.convolve((x**2).mean(1),np.ones(2400)/2400,'same').max()); s.ref[key]=e+1e-6
        rt=2**((midi-n-s.o+det)/12); need=int((dur+s.rel)*R); src=np.arange(need)*rt; 
        if src[-1]>len(x)-2:
            if s.sus and len(x)>R*1.2: # הארכה בלולאה עם מעבר
                a,b=int(len(x)*.35),int(len(x)*.8); k=b-a; f=int(.12*R); y=x[:b].copy(); 
                while len(y)<src[-1]+2:
                    s2=x[a:b].copy(); w=np.linspace(0,1,f)[:,None]; y[-f:]=y[-f:]*(1-w)+x[a:a+f]*w; y=np.vstack([y,x[a+f:b]])
                x=y
            else: src=src[src<len(x)-2]; need=len(src)
        i=src.astype(int); fr=(src-i)[:,None]; y=x[i]*(1-fr)+x[i+1]*fr; y=y/s.ref[key]*.1
        t=np.arange(need)/R; env=np.ones(need)
        if s.att: env*=np.minimum(1,t/s.att)
        r=t>dur; env[r]*=np.clip(1-(t[r]-dur)/s.rel,0,1)**1.6
        if cres: env*=np.clip(1+cres*(t/max(dur,.1)-.5),.05,3)
        return y*env[:,None]*(vel**1.25)*s.g*1.4
