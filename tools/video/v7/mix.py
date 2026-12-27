import numpy as np,soundfile as sf,subprocess
R=48000; m,_=sf.read('music_raw.wav',always_2d=True); N=len(m); t=np.arange(N)/R
TG=[(0,-25),(2.8,-23),(3.2,-23),(7.8,-22.5),(8.3,-20.5),(12.5,-19.5),(13,-22),(16.6,-21),(17.55,-17),(17.62,-14.5),(22,-14.5),(27,-14),(31,-13),(33.1,-11.5),(33.25,-15),(34.15,-15),(34.22,-11),(41,-10.5),(43.4,-16)]
P=(m**2).mean(1); w=int(1.6*R); c=np.cumsum(np.r_[0,P]); i=np.arange(N)
def seg(a,b):  # ממוצע מקומי בתוך כל קטע, בלי לזלוג מעבר לגבולות
    A=np.maximum(int(a*R),i-w//2); B=np.minimum(int(b*R),i+w//2); return A,B
lv=np.zeros(N); BD=[0,3.2,8,12.8,17.6,33.2,34.2,43.4]
for a,b in zip(BD,BD[1:]):
    s=slice(int(a*R),min(N,int(b*R))); A,B=seg(a,min(b,N/R)); lv[s]=10*np.log10((c[B[s]]-c[A[s]])/np.maximum(1,B[s]-A[s])+1e-9)
g=np.interp(t,*zip(*TG))-lv; g=np.clip(g,-12,22); g=np.where(t>39,np.minimum(g,g[int(39*R)]),g); k=int(.05*R); g=np.convolve(np.pad(g,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]
# שנייה של שקט לפני 10:00: רק תקתוק
z=np.interp(t,[33.2,33.45,34.12,34.18],[1,.45,.3,1]); m=m*(10**(g/20)*z)[:,None]; m[:240]*=np.linspace(0,1,240)[:,None]; f=int(.4*R); m[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('m0.wav',np.tanh(m*1.1)/1.1,R)
f1=lambda i,g,o:subprocess.run(f'ffmpeg -v error -y -i {i} -af "volume={g}dB,alimiter=limit=0.84:level=0:attack=3:release=90" -ar 48000 {o}',shell=True,check=True)
f1('m0.wav',0,'m1.wav'); I=lambda f:float(subprocess.run(f'ffmpeg -i {f} -af ebur128=peak=true -f null -',shell=True,capture_output=True,text=True).stderr.split('I:')[-1].split('LUFS')[0])
f1('m1.wav',-14-I('m1.wav'),'mix.wav'); print(I('mix.wav')); x,_=sf.read('mix.wav'); print([round(20*np.log10(np.sqrt((x[j*R:(j+1)*R]**2).mean())+1e-9)) for j in range(43)],abs(x).max())
