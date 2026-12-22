import numpy as np,soundfile as sf,subprocess,scipy.io.wavfile as w
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d
R=48000; V='/home/claude/video3/b/'; m,_=sf.read('music_raw.wav',always_2d=True); N=len(m); rms=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*R):int(b*R)]**2).mean())+1e-9)
a,b=int(52.55*R),int(56.98*R); x=m[a-R//2:b+R//2].mean(1); t=np.arange(len(x)); y=np.interp(t+R*.0011*np.sin(2*np.pi*.9*t/R)+R*.00022*np.sin(2*np.pi*7.3*t/R),t,x)
y=sosfiltfilt(butter(2,[380,3300],'band',fs=R,output='sos'),y); y=y/np.sqrt((y**2).mean())*.05; y=np.tanh(y*8)/8; y=np.repeat(y[:,None],2,1); g=np.zeros(N); g[a:b]=1; f=int(.03*R); g=np.convolve(g,np.ones(f)/f,'same')[:,None]; yy=np.zeros_like(m); yy[a-R//2:b+R//2]=y; m=m*(1-g)+yy*g
# דחיסה איטית: מצמצמת פערים בין קטעים, שומרת על התקפים
e=np.sqrt(np.convolve((m**2).mean(1),np.ones(R)/R,'same'))[::4800]; L=20*np.log10(e+1e-6); c=np.interp(np.arange(N),np.arange(len(L))*4800,np.clip((-22-L)*.55,-6,11)); m=m*(10**(c/20))[:,None]
# יעדים לכל קטע (עוצמת המוזיקה בפועל)
TG=[(2,-24.5),(5,-28),(11.3,-27.5),(20,-26.5),(28.9,-26),(44.5,-28),(49.4,-27.5),(52.6,-25),(56.9,-25),(57.1,-27),(62.7,-27.5),(72.6,-26),(75.5,-23.5),(78,-20),(79.42,-17),(79.52,-10.5),(81.2,-11.5),(81.9,-23.5),(84.4,-28),(90,-26),(93.5,-23.5),(96.1,-18),(96.22,-10.5),(100.8,-10),(102.6,-10.5),(105.6,-10.5)]
v,_=sf.read(V+'voice2.wav'); v=np.pad(v,(0,max(0,N-len(v))))[:N]; q=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same'))[::480]; on=maximum_filter1d((q>.012).astype(float),26); d=np.zeros(len(on)); k=0.
for i,z in enumerate(on): k+=(z-k)*(.18 if z>k else .05); d[i]=k
d=np.interp(np.arange(N),np.arange(len(d))*480,d)
tt=np.arange(N)/R; tar=np.interp(tt,*zip(*TG)); lv=np.sqrt(np.convolve((m**2).mean(1),np.ones(3*R)/(3*R),'same')); h=int(.0*R)
base=np.interp(tt,[2,8,20,36,48,54.7,60,67,75,78.5,80.4,83,87,92,95,98.5,101.8,105.6],[rms(m,*z) for z in((2,5),(5,11.3),(12,28),(29,44),(45,52),(53,56.5),(57.2,62.5),(63,72),(73,77),(77.5,79.4),(79.6,81.5),(82,84.3),(84.6,90),(90,94),(94,96.1),(96.3,100.8),(100.9,103),(100.9,103))])
gain=tar-base-1.8*d
gain=np.convolve(gain,np.ones(960)/960,'same'); gain[:960]=gain[960]; gain[-960:]=gain[-960]
sos=butter(1,[1300,4200],'band',fs=R,output='sos'); mid=np.stack([sosfilt(sos,m[:,c_]) for c_ in(0,1)],1)
mu=(m-mid*(.3*d)[:,None])*(10**(gain/20))[:,None]; mu=np.tanh(mu*1.3)/1.3; fx_=w.read(V+'fx.wav')[1]/32768; mix=v[:,None]+mu+fx_[:N]*.8
fo=int(.35*R); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
sf.write('mu_only.wav',mu.astype(np.float32),R); sf.write('mix0.wav',mix.astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix0.wav -af "alimiter=limit=0.8:level=0:attack=3:release=90" m1.wav',shell=True,check=True)
o=subprocess.run('ffmpeg -i m1.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr; I=float(o.split('I:')[-1].split('LUFS')[0])
subprocess.run(f'ffmpeg -v error -y -i m1.wav -af "volume={-14-I}dB,alimiter=limit=0.86:level=0:attack=2:release=70" -ar 48000 mix.wav',shell=True,check=True); print('LUFS',I)
for a,b in((2,3),(5,11),(12,28),(31,44),(53,56.5),(58,62),(65,72),(73,77),(77.5,79.3),(79.55,81.5),(85,90),(90,96),(96.3,100.8),(100.9,103)): print(f'{a}-{b}: קול {rms(v,a,b):.0f} מוזיקה {rms(mu,a,b):.0f}')
