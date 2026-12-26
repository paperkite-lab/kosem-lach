import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d
R=48000;N=int(74.2*R)
subprocess.run('ffmpeg -v error -y -i cut.wav -af "highpass=f=80,equalizer=f=240:t=q:w=1.1:g=-1.5,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=2.4:attack=6:release=130:makeup=2,deesser=i=0.2,loudnorm=I=-15:TP=-2:LRA=7" -ar 48000 -ac 1 voice.wav',shell=True,check=True)
m,_=sf.read('music_raw.wav',always_2d=True);m=m[:N];v,_=sf.read('voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N]
rng=np.random.default_rng(1);rms=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*R):int(b*R)]**2).mean())+1e-9)
Z=[(0,3.05,-26),(3.1,4.75,-24),(4.8,5.5,-26),(5.55,6.4,-25),(6.45,7.4,-29),(7.45,7.75,-22),(8.23,8.95,-22),(9.05,11.6,-25),(11.7,15.3,-24.5),(15.4,16.05,-23),(16.2,20.3,-25.5),(20.5,23.2,-25),(23.4,26.4,-29),(26.6,29.2,-24.5),(29.3,33.1,-23.5),(33.25,33.5,-22),(34.3,36.5,-26),(36.6,41.8,-25.5),(41.9,44.1,-23),(44.3,46.4,-27),(46.5,47.3,-40),(47.4,50.3,-24),(50.7,52.8,-31),(52.95,57.7,-24),(57.85,61.7,-26),(61.8,66.9,-25),(67.0,68.9,-26),(69.34,74.1,-12.5)]
g=np.zeros(N);prev=None
for a,b,t in Z: g[int(a*R):int(b*R)]=min(14,t-rms(m,a,b))
for (a,b,t),(a2,b2,t2) in zip(Z,Z[1:]): x,y=g[int(b*R)-1],g[int(a2*R)];i,j=int(b*R),int(a2*R);g[i:j]=np.linspace(x,y,j-i) if j>i else 0
g[int(74.1*R):]=g[int(74.1*R)-1];f=2400;g=np.convolve(np.pad(g,f,mode='edge'),np.ones(f)/f,'same')[f:-f]
q=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same'))[::480];on=maximum_filter1d((q>.012).astype(float),20);d=np.zeros(len(on));k=0.
for i,z in enumerate(on): k+=(z-k)*(.25 if z>k else .08);d[i]=k
d=np.interp(np.arange(N),np.arange(len(d))*480,d);s=butter(1,[1300,4200],'band',fs=R,output='sos');mid=np.stack([sosfilt(s,m[:,c]) for c in(0,1)],1)
mu=np.tanh((m-mid*(.35*d)[:,None])*(10**(g/20))[:,None]*1.2)/1.2
fx=np.zeros((N,2));bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def add(t,x,gn,pan=0): i=int(t*R);x=x[:N-i];fx[i:i+len(x)]+=gn*np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
def swish(d_,a,b):
    n=int(d_*R);u=np.arange(n)/n;o=np.zeros(n)
    for j in range(8): fq=a*(b/a)**(j/7);o+=bp(rng.normal(size=n),fq*.75,fq*1.3)*np.exp(-((u-(.15+.1*j))/.2)**2)
    o*=np.sin(np.pi*u)**1.3;return o/abs(o).max()
def blip(f,d_=.05): u=np.arange(int(d_*R))/R;return np.sign(np.sin(2*np.pi*f*u))*np.exp(-u*45)*.5
for t in(7.48,16.08,26.46,36.48,52.92,61.78): add(t-.02,swish(.32,300,2600),.10)
for t in(4.84,15.38,23.23,33.23,57.78,67.03): add(t,swish(.26,2400,300),.07)
add(2.5,swish(.6,200,3500),.13)
from comp import KV
for (a,x),(b,y) in zip(KV,KV[1:]):
    n=int(abs(y-x))
    for j in range(n): add(a+(b-a)*(j+.5)/n,blip(520*2**((x+(j+1)*np.sign(y-x))/12)),.07)
for j in range(5): add(45.05+j*.29*1.0,blip(1200,.03),.04)
for j,t in enumerate([41.9,42.72,43.2,43.5]): u=np.arange(int(.12*R))/R;add(t-.03,np.sin(2*np.pi*(300+900*u/.12+j*60)*u)*np.exp(-u*22),.10,(-.3,.3,-.3,.3)[j])
u=np.arange(int(.45*R))/R;add(69.0,np.sin(2*np.pi*np.cumsum(9000*np.exp(-u*9)+60)/R)*np.exp(-u*8),.10);add(69.0,bp(rng.normal(size=len(u)),200,5000)*np.exp(-u*60),.5)
mix=v[:,None]*1.0+mu+fx;sf.write('mix0.wav',mix.astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix0.wav -af "alimiter=limit=0.8:level=0:attack=3:release=90" m1.wav',shell=True,check=True)
o=subprocess.run('ffmpeg -i m1.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr;I=float(o.split('I:')[-1].split('LUFS')[0])
subprocess.run(f'ffmpeg -v error -y -i m1.wav -af "volume={-14-I}dB,alimiter=limit=0.84:level=0:attack=2:release=70" -ar 48000 mix.wav',shell=True,check=True);print('LUFS',I)
for a,b,t in Z: print(a,'v%.0f m%.0f f%.0f'%(rms(v,a,b),rms(mu,a,b),rms(fx,a,b)),end=' | ')
