import subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d as g1,maximum_filter1d as mx
from plan import *
R=48000; N=int(TOT*R)
a=np.frombuffer(subprocess.run('ffmpeg -v error -i radio.mp3 -ac 1 -ar 48000 -f f32le -',shell=True,capture_output=True).stdout,np.float32).astype(float)
a=sosfilt(butter(2,85,'high',fs=R,output='sos'),a); v=np.zeros(N)
for k,(s,x,y) in OUT.items():
    q=a[int(x*R):int(y*R)].copy(); f=int(.012*R); q[:f]*=np.linspace(0,1,f); q[-f:]*=np.linspace(1,0,f)
    if k not in('S1','S1b','S9'):   # קו טלפון: קצת גוף ובהירות
        q+=.35*sosfilt(butter(1,[1800,3300],'band',fs=R,output='sos'),q)+.2*sosfilt(butter(1,[140,300],'band',fs=R,output='sos'),q)
    e=np.sqrt((q[np.abs(q)>.01]**2).mean()); q*=.115/e; i=int(s*R); v[i:i+len(q)]+=q[:N-i]
i,j=int(26.96*R),int(27.335*R); v[i:j]=0; f=int(.015*R); v[j:j+f]*=np.linspace(0,1,f)  # MUTE
# קומפרסיה עדינה
env=np.sqrt(g1(v**2,.02*R))+1e-6; g=np.minimum(1,(.13/env)**.45); v*=g1(g,.01*R)*1.15
sf.write('voice.wav',v.astype(np.float32),R)
m,_=sf.read('music_raw.wav',always_2d=True); m=m[:N]; m=np.vstack([m,np.zeros((N-len(m),2))])
act=g1(mx((env>.02).astype(float),int(.35*R)),.07*R); 
duck=10**(-13.5*act/20)
def bump(t0,t1,db,r=.06): t=np.arange(N)/R; return 10**(db*np.clip((t-t0)/r+1,0,1)*np.clip((t1-t)/.25+1,0,1)/20)
duck*=bump(5.24,5.45,5)*bump(16.5,16.8,5)*bump(21.94,22.2,4)*bump(24.94,25.1,3)*bump(27.4,30.,1.5)
duck*=bump(0,3.45,11)*bump(9.3,12.8,6)*bump(18.4,20.9,11)*bump(32.6,36.0,5)
duck=np.minimum(duck,1.6); x=m*duck[:,None]*1.05+v[:,None]; sf.write('mix_raw.wav',x.astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix_raw.wav -af "acompressor=threshold=-14dB:ratio=2:attack=8:release=120,loudnorm=I=-14:TP=-1.2:LRA=11" -ar 48000 mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3',shell=True)
md=m*duck[:,None]*1.05
for k,(s,x_,y) in OUT.items():
    i,j=int(s*R),int((s+y-x_)*R); print(k,'קול מעל מוזיקה %.1f'%(20*np.log10(np.sqrt((v[i:j]**2).mean())/np.sqrt((md[i:j]**2).mean()))))
