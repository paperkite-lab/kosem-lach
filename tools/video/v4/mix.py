import numpy as np,soundfile as sf,subprocess,sys
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d
R=48000; m,_=sf.read('music4.wav',always_2d=True); N=len(m); rms=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*R):int(b*R)]**2).mean())+1e-9)
v,_=sf.read('voice.wav'); v=np.pad(v,(0,max(0,N-len(v))))[:N]; fx,_=sf.read('fx.wav',always_2d=True); fx=np.pad(fx,((0,max(0,N-len(fx))),(0,0)))[:N]
Z=[(0,3.7,-26),(3.72,5.9,-24.5),(5.92,7.05,-22),(7.1,7.9,-23),(7.95,8.9,-15),(8.97,12.2,-26),(12.3,13.4,-24),(13.47,17.4,-26),(17.55,19.0,-19),(19.07,22.7,-26),(22.8,25,-26),(25,26.6,-22.5),(27.12,29.05,-10.5),(29.12,33.3,-24.5),(33.4,34.6,-23),(34.7,35.85,-17),(35.9,36.6,-20),(36.89,38.85,-11),(38.9,41.2,-9.5),(41.25,43.2,-21)]
q=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same'))[::480]; on=maximum_filter1d((q>.012).astype(float),20); d=np.zeros(len(on)); k=0.
for i,z in enumerate(on): k+=(z-k)*(.25 if z>k else .08); d[i]=k
d=np.interp(np.arange(N),np.arange(len(d))*480,d)
g=np.zeros(N)
for a,b,t in Z: g[int(a*R):int(b*R)]=t-rms(m,a,b)
for (a,b,t),(a2,b2,t2) in zip(Z,Z[1:]): g[int(b*R):int(a2*R)]=t2-rms(m,a2,b2)
g[int(Z[-1][1]*R):]=g[int(Z[-1][1]*R)-1]; f=2400; g=np.convolve(np.pad(g,f,mode='edge'),np.ones(f)/f,'same')[f:-f]
s=butter(1,[1300,4200],'band',fs=R,output='sos'); mid=np.stack([sosfilt(s,m[:,c]) for c in(0,1)],1)
mu=(m-mid*(.35*d)[:,None])*(10**(g/20))[:,None]; mu=np.tanh(mu*1.3)/1.3; mix=v[:,None]+mu+fx*.8; e=int(.4*R); mix[-e:]*=np.linspace(1,0,e)[:,None]
sf.write('mu.wav',mu.astype(np.float32),R); sf.write('mix0.wav',mix.astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix0.wav -af "alimiter=limit=0.8:level=0:attack=3:release=90" m1.wav',shell=True,check=True)
o=subprocess.run('ffmpeg -i m1.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr; I=float(o.split('I:')[-1].split('LUFS')[0])
subprocess.run(f'ffmpeg -v error -y -i m1.wav -af "volume={-14-I}dB,alimiter=limit=0.86:level=0:attack=2:release=70" -ar 48000 mix.wav',shell=True,check=True); print('LUFS',I)
for a,b,t in Z: print(f'{a}-{b}: קול {rms(v,a,b):.0f} מוזיקה {rms(mu,a,b):.0f} אפקטים {rms(fx*.8,a,b):.0f}')
