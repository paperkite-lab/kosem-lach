import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt
R=48000; D=2.1; N=int(D*R); t=np.arange(N)/R; rng=np.random.default_rng(3)
bp=lambda x,l,h,o=2:sosfilt(butter(o,[l,h],'band',fs=R,output='sos'),x)
L_=1.45; o=np.zeros((N,2))
FL=[(.10,.30),(.42,.62),(.74,.92),(1.04,1.20),(1.30,1.45)]
tune=np.zeros(N)
for a,b in FL: tune=np.maximum(tune,np.clip(np.minimum((t-a)/.03+1,(b-t)/.03+1),0,1))
st=bp(rng.normal(size=N),700,7000); st/=st.std(); am=1+.5*np.sin(2*np.pi*(9*t+5*t**2)); on=(t<L_)*np.clip((L_-t)/.015,0,1)*np.clip(t/.01,0,1)
o+=(st*am*.05*(1-.72*tune)*on)[:,None]
wh=np.sin(2*np.pi*np.cumsum(1500+1100*np.sin(2*np.pi*1.7*t)+500*np.sin(2*np.pi*.9*t+1))/R); o+=(wh*.022*(1-tune)*on)[:,None]   # שריקת כיוון
m,_=sf.read('music_raw.wav',always_2d=True); mm=m.mean(1); src=[5.3,24.95,21.95,31.45,36.65]
for (a,b),s in zip(FL,src):   # תחנות: קטעים מהמוזיקה של הריל דרך רמקול קטן
    n=int((b-a)*R); x=bp(mm[int(s*R):int(s*R)+n],350,3400); f=int(.012*R); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); x*=.13/np.sqrt((x**2).mean()); o[int(a*R):int(a*R)+n]+=np.tanh(x*3)[:,None]/3
i=int(L_*R); k=N-i; tt=np.arange(k)/R   # נחיתה: קליק ומכה
hit=np.sin(2*np.pi*(48*tt+18*(1-np.exp(-tt*18))/18*3))*np.exp(-tt*6)*.42+bp(rng.normal(size=k),900,7000)*np.exp(-tt*160)*.6; o[i:]+=hit[:,None]
bell=m[int(41.0*R):int(41.0*R)+k]; o[i:]+=bell/ (np.abs(bell).max()+1e-6)*.10
a=np.frombuffer(subprocess.run('ffmpeg -v error -ss 77.99 -t 0.27 -i radio.mp3 -ac 1 -ar 48000 -f f32le -',shell=True,capture_output=True).stdout,np.float32); q=a*np.linspace(0,1,len(a)); o[N-len(q):]+=q[:,None]*1.2
o*=1.; o=np.tanh(o*1.1)/1.1
x,_=sf.read('mix.wav',always_2d=True); y=np.vstack([o,x]); sf.write('mix2_raw.wav',y.astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix2_raw.wav -af alimiter=limit=0.87:level=0 -ar 48000 mix2.wav; ffmpeg -hide_banner -i mix2.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True)
print('פתיח RMS',[round(20*np.log10(np.sqrt((o[int(s*R):int((s+.3)*R)]**2).mean()))) for s in np.arange(0,1.9,.3)],'ריל',round(20*np.log10(np.sqrt((x[:3*R]**2).mean()))))
