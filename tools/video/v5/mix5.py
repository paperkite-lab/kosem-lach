import numpy as np,soundfile as sf,subprocess,json
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d
R=48000
subprocess.run('ffmpeg -v error -y -i cut.wav -af "highpass=f=80,equalizer=f=250:t=q:w=1.1:g=-1.5,equalizer=f=2800:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=2.4:attack=6:release=130:makeup=2,deesser=i=0.2,loudnorm=I=-15:TP=-2:LRA=7" -ar 48000 -ac 1 voice.wav',shell=True,check=True)
m,_=sf.read('music5.wav',always_2d=True);N=int(86.4*R);m=m[:N];v,_=sf.read('voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N]
K=json.load(open('marks.json'));T=K['T'];rng=np.random.default_rng(1)
rms=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*R):int(b*R)]**2).mean())+1e-9)
Z=[(0,4.7,-24.5),(4.75,5.05,-20),(5.1,14.4,-26),(14.4,28.9,-25.5),(28.9,31.2,-28),(31.2,48,-25.5),(48.1,50.25,-24),(50.4,52.6,-12.5),(52.75,57.4,-25),(57.6,58.65,-13.5),(58.85,74.6,-25.5),(75.1,78.9,-26),(79,80.2,-27),(80.4,82.7,-11.5),(82.8,84.9,-12.5)]
g=np.zeros(N)
for a,b,t in Z: g[int(a*R):int(b*R)]=t-rms(m,a,b)
for (a,b,t),(a2,b2,t2) in zip(Z,Z[1:]): g[int(b*R):int(a2*R)]=t2-rms(m,a2,b2)
g[int(84.9*R):]=g[int(84.9*R)-1];f=2400;g=np.convolve(np.pad(g,f,mode='edge'),np.ones(f)/f,'same')[f:-f]
q=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same'))[::480];on=maximum_filter1d((q>.012).astype(float),20);d=np.zeros(len(on));k=0.
for i,z in enumerate(on): k+=(z-k)*(.25 if z>k else .08);d[i]=k
d=np.interp(np.arange(N),np.arange(len(d))*480,d)
s=butter(1,[1300,4200],'band',fs=R,output='sos');mid=np.stack([sosfilt(s,m[:,c]) for c in(0,1)],1)
mu=np.tanh((m-mid*(.35*d)[:,None])*(10**(g/20))[:,None]*1.2)/1.2
# כפתור ההשהיה: המוזיקה נקטעת כשהשם נכתב, וחוזרת על פעמה
gt=np.ones(N);CUT=[]
for n_,t in K['NM']:
    b=np.ceil((t+.75)/.6)*.6;CUT.append((t,b));i,j=int((t-.03)*R),int(b*R);gt[i:j]=0;gt[i-240:i]=np.linspace(1,0,240);gt[j:j+120]=np.linspace(0,1,120)
mu*=gt[:,None];print('CUT',[(round(a,2),round(b,2)) for a,b in CUT])
fx=np.zeros((N,2));bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def add(t,x,gn,pan=0): i=int(t*R);x=x[:N-i];fx[i:i+len(x)]+=gn*np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
def swish(d_,a,b):
    n=int(d_*R);u=np.arange(n)/n;o=np.zeros(n)
    for j in range(8): fq=a*(b/a)**(j/7);o+=bp(rng.normal(size=n),fq*.75,fq*1.3)*np.exp(-((u-(.15+.1*j))/.2)**2)
    o*=np.sin(np.pi*u)**1.3;return o/abs(o).max()
def bell(fq): t=np.arange(int(1.2*R))/R;return (np.sin(2*np.pi*fq*t)+.4*np.sin(2*np.pi*fq*2.76*t)*np.exp(-t*5))*np.exp(-t*5)
for t in(4.8,48.42): add(t,swish(.4,300,4200),.16)
add(58.5,swish(.5,500,7000),.12)
for j,(n_,t) in enumerate(K['NM']): add(t,bell([1174.7,1396.9,1760,1174.7,1396.9,1760,2093,2349.3][j]),.05,.3-.08*j)
for a,b in CUT: # קליק עצירה, ועט על נייר
    u=np.arange(int(.05*R))/R;add(a-.03,bp(rng.normal(size=len(u)),900,6000)*np.exp(-u*110),.5)
    n=int(.34*R);u=np.arange(n)/n;pen=bp(rng.normal(size=n),2300,8200)*(.4+.6*np.abs(np.sin(u*np.pi*5)))*np.sin(np.pi*u)**.5;add(a,pen/abs(pen).max(),.13)
for j in range(5): add(T['five']+.09*j,bell(1174.7*2**([0,3,7,12,15][j]/12)),.028)
for j in range(3): add(T['three']+.09*j,bell(1174.7*2**([12,15,19][j]/12)),.028)
mix=v[:,None]+mu+fx;e=int(.6*R);mix[-e:]*=np.linspace(1,0,e)[:,None];sf.write('mix0.wav',mix.astype(np.float32),R)
subprocess.run('ffmpeg -v error -y -i mix0.wav -af "alimiter=limit=0.8:level=0:attack=3:release=90" m1.wav',shell=True,check=True)
o=subprocess.run('ffmpeg -i m1.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr;I=float(o.split('I:')[-1].split('LUFS')[0])
subprocess.run(f'ffmpeg -v error -y -i m1.wav -af "volume={-14-I}dB,alimiter=limit=0.84:level=0:attack=2:release=70" -ar 48000 mix.wav',shell=True,check=True);print('LUFS',I)
for a,b,t in Z: print(a,b,'voice %.0f music %.0f'%(rms(v,a,b),rms(mu,a,b)))
