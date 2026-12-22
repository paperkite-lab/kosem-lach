import numpy as np,soundfile as sf,subprocess,sys,scipy.io.wavfile as w
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
R=48000; V='/home/claude/video3/b/'
m,_=sf.read('music_raw.wav',always_2d=True); N=len(m)
# קטע הקלטת: רמקול טלוויזיה ישן, מונו, עם רעד
a,b=int(52.55*R),int(56.98*R); x=m[a-R//2:b+R//2].mean(1); t=np.arange(len(x)); pos=t+R*.0011*np.sin(2*np.pi*.9*t/R)+R*.00022*np.sin(2*np.pi*7.3*t/R)
y=np.interp(pos,t,x); y=sosfiltfilt(butter(2,[380,3300],'band',fs=R,output='sos'),y); y=np.tanh(y*7)/7*2.1; y=np.repeat(y[:,None],2,1)
g=np.zeros(N); g[a:b]=1; f=int(.03*R); g=np.convolve(g,np.ones(f)/f,'same'); yy=np.zeros_like(m); yy[a-R//2:b+R//2]=y; m=m*(1-g[:,None])+yy*g[:,None]
v,_=sf.read(V+'voice.wav'); v=np.pad(v,(0,max(0,N-len(v))))[:N]
e=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same'))[::480]; on=(e>.012).astype(float); on=maximum_filter1d(on,28); 
d=np.zeros(len(on)); c=0.
for i,q in enumerate(on): c+= (q-c)*(.16 if q>c else .035); d[i]=c
d=np.interp(np.arange(N),np.arange(len(d))*480,d)
def G(t): return np.interp(t,[0,2,11,28.9,44.5,49.4,52.5,57,62.7,72.5,77.4,77.6,80,82.5,94.0,94.3,TOT],[LV+1]*1+[LV+4,LV,LV,LV+.5,LV+1,LV+2,LV+2,LV+1,LV+1,LV-.5,LV-2.5,LV,LV,LV-1,LV-1.5,LV-1.5])
TOT=N/R; LV=float(sys.argv[1]) if len(sys.argv)>1 else 5; DUCK=float(sys.argv[2]) if len(sys.argv)>2 else 9
tt=np.arange(N)/R; gain=G(tt)-DUCK*d
sos=butter(1,[1100,4200],'band',fs=R,output='sos'); mid=np.stack([sosfilt(sos,m[:,c]) for c in(0,1)],1)
mu=(m-mid*(.42*d)[:,None])*(10**(gain/20))[:,None]   # פינוי מקום לקול
fx_=w.read(V+'fx.wav')[1]/32768; mix=v[:,None]+mu+fx_[:N]*.75
sf.write('mu_only.wav',mu.astype(np.float32),R); sf.write('mix0.wav',mix.astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix0.wav -af "acompressor=threshold=-12dB:ratio=1.8:attack=15:release=200,volume=0dB,alimiter=limit=0.84:level=0:attack=3:release=80" m1.wav',shell=True,check=True)
o=subprocess.run('ffmpeg -i m1.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr; I=float(o.split('I:')[-1].split('LUFS')[0]); 
subprocess.run(f'ffmpeg -v error -y -i m1.wav -af "volume={-14-I}dB,alimiter=limit=0.86:level=0:attack=2:release=60" -ar 48000 mix.wav',shell=True,check=True)
rm=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*R):int(b*R)]**2).mean())+1e-9)
print('LUFS לפני',I); 
for a,b in((2,3),(5,11),(12,28),(31,44),(53,56.5),(58,62),(65,72),(73,77),(77.6,79),(83,93),(94.3,97),(97.2,99.5)): print(f'{a}-{b}: קול {rm(v,a,b):.0f} מוזיקה {rm(mu.mean(1),a,b):.0f}')
