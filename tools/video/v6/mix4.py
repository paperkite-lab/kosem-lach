import subprocess,numpy as np,soundfile as sf,re
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d as g1,maximum_filter1d as mx
from plan import *
R=48000; NP=int(round(149/30*R)); PR=int(round(17/30*R)); OF=NP+PR; NM=int(TOT*R); N=OF+NM
a=np.frombuffer(subprocess.run('ffmpeg -v error -i radio.mp3 -ac 1 -ar 48000 -f f32le -',shell=True,capture_output=True).stdout,np.float32).astype(float); a=sosfilt(butter(2,85,'high',fs=R,output='sos'),a); v=np.zeros(N)
def put(t0,x,y,g,phone,fi=1,fo=1):
    q=a[int(round(x*R)):int(round(y*R))].copy()
    if phone: q+=.35*sosfilt(butter(1,[1800,3300],'band',fs=R,output='sos'),q)+.2*sosfilt(butter(1,[140,300],'band',fs=R,output='sos'),q)
    f=int(.012*R); 
    if fi: q[:f]*=np.linspace(0,1,f)
    if fo: q[-f:]*=np.linspace(1,0,f)
    i=int(round(t0*R)); q=q[:N-i]; v[i:i+len(q)]+=q*g
def gain(x,y): q=a[int(x*R):int(y*R)]; return .115/np.sqrt((q[np.abs(q)>.01]**2).mean())
g=gain(54.7,60.96); c=0
for x,y in[(54.70,56.50),(57.34,59.46),(59.90,60.96)]: put(c,x,y,g,0,fi=c>0); c+=y-x
of=OF/R
for k,(s,x,y) in OUT.items():
    ph=k not in('S1','S9')
    if k=='S1': put(NP/R,x-17/30,y,gain(x-17/30,y),0); continue
    G=gain(x,y)*(.92 if ph else 1); ed=[e for e in ED if e[0]==k]
    if k=='S8': x0=226.2
    else: x0=x
    if ed:
        _,c0,c1,m=ed[0]; d=c1-c0
        put(of+s+(x0-x)+(d if m=='push' else 0),x0,c0,G,ph); put(of+s+c1-x-(d if m=='pull' else 0),c1,y,G,ph)
    else: put(of+s,x0,y,G,ph)
env=np.sqrt(g1(v**2,.02*R))+1e-6; v*=g1(np.minimum(1,(.13/env)**.45),.01*R)*1.15; sf.write('voice.wav',v[OF:].astype(np.float32),R)
m,_=sf.read('music_raw.wav',always_2d=True); m=m[:NM]; m=np.vstack([m,np.zeros((NM-len(m),2))]); p,_=sf.read('p_raw.wav',always_2d=True); p=p[:OF].copy(); p*=np.sqrt((m[:int(3.3*R)]**2).mean())/np.sqrt((p[:int(3.3*R)]**2).mean()); f=int(.3*R); p[-f:]*=np.linspace(1,0,f)[:,None]; m=np.vstack([p,m])
act=g1(mx((env>.02).astype(float),int(.35*R)),.07*R); duck=10**(-13.5*act/20); T=np.arange(N)/R-of
bump=lambda t0,t1,db,r=.06:10**(db*np.clip((T-t0)/r+1,0,1)*np.clip((t1-T)/.25+1,0,1)/20)
duck*=bump(-9,-.05,11)*bump(5.24,5.45,5)*bump(16.5,16.8,5)*bump(21.94,22.2,4)*bump(24.94,25.1,3)*bump(27.4,30.,1.5)*bump(0,3.45,11)*bump(9.3,12.8,6)*bump(18.4,20.9,11)*bump(32.6,36.0,5)
md=m*np.minimum(duck,1.6)[:,None]*1.05; sf.write('mix_raw.wav',(md+v[:,None]).astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix_raw.wav -af "acompressor=threshold=-14dB:ratio=2:attack=8:release=120,loudnorm=I=-14:TP=-1.2:LRA=11" -ar 48000 body.wav',shell=True)
s=open('intro_snd3.py').read(); s=s[:s.index("x,_=sf.read('mix.wav'")]; ns={}; exec(s,ns); o_=ns['o']; b,_=sf.read('body.wav',always_2d=True)
sf.write('mix4_raw.wav',np.vstack([o_,b[:N]]).astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix4_raw.wav -af alimiter=limit=0.87:level=0 -ar 48000 mix4.wav; ffmpeg -hide_banner -i mix4.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True)
