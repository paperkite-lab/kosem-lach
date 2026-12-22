import numpy as np,scipy.io.wavfile as w,subprocess,sys,os
from scipy.signal import butter,sosfilt,fftconvolve
R=48000; VT=94.3667; TOT=105.6; N=int(TOT*R); rng=np.random.default_rng(3)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=R,output='sos'),x)
fx=np.zeros((N,2)); n_=lambda d:np.arange(int(d*R))/R
def add(t,x,g=1.,pan=0.):
    t+=2.0*(t>79.6); i=int(t*R); x=x[:max(0,N-i)]
    if x.ndim==1: x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    fx[i:i+len(x)]+=g*x
def rev(x,d=1.6,m=.35):
    t=n_(d); ir=np.stack([rng.normal(size=len(t)),rng.normal(size=len(t))],1)*np.exp(-t*4.2/d)[:,None]; ir=np.stack([bp(ir[:,c],300,9000) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
    y=np.zeros((len(x)+len(t)-1,2)); y[:len(x)]+=np.stack([x,x],1)*(1-m); 
    for c in(0,1): y[:,c]+=m*fftconvolve(x,ir[:,c])
    return y
def slap():
    t=n_(.3); a=rng.normal(size=len(t)); x=bp(a,700,5200)*np.exp(-t*75)*1.0+np.sin(2*np.pi*(95*t+28*(1-np.exp(-t*40))/40))*np.exp(-t*24)*.75+bp(rng.normal(size=len(t)),180,900)*np.exp(-t*38)*.9; return x/np.abs(x).max()
def swish(d=.34,a=500,b=4200):
    t=n_(d); u=t/d; x=rng.normal(size=len(t)); o=np.zeros(len(t)); k=8
    for j in range(k):
        f=a*(b/a)**(j/(k-1)); c=np.exp(-((u-(.15+.7*j/(k-1)))/.2)**2); o+=bp(x,f*.75,f*1.3)*c
    o*=np.sin(np.pi*u)**1.3; return o/np.abs(o).max()
def pen(strokes):
    o=np.zeros(int(sum(d+g for d,g in strokes)*R)+R//10); i=0
    for d,g in strokes:
        t=n_(d); u=t/d; x=bp(rng.normal(size=len(t)),2300,8200)*(.55+.45*bp(rng.normal(size=len(t)),30,140)*3)*np.sin(np.pi*np.clip(u,0,1))**.6; o[i:i+len(x)]+=x/np.abs(x).max(); i+=int((d+g)*R)
    return o
def bell(f,d=1.6):
    t=n_(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*11))*np.exp(-t*3.6)
def sparkle(up=True,n=22,span=.9,lo=2100,hi=6900):
    o=np.zeros(int((span+1.8)*R)); fs=lo*(hi/lo)**np.linspace(0,1,n); fs=fs if up else fs[::-1]
    for j,f in enumerate(fs):
        i=int((j/n)**(.9)*span*R+rng.uniform(0,.012)*R); b=bell(f*rng.uniform(.99,1.01),1.5); o[i:i+len(b)]+=b*rng.uniform(.5,1)
    return rev(o/np.abs(o).max(),2.0,.4)
def magic(d=.9): # ווש קסם: רוח עולה + נצנוץ
    a=rev(swish(d,350,6500),1.4,.4)*.8; b=sparkle(True,18,d*.75)*.55; o=np.zeros((max(len(a),len(b)+int(.25*R)),2)); o[:len(a)]+=a; o[int(.25*R):int(.25*R)+len(b)]+=b; return o
S=slap
add(1.75,magic(.55),.17)                      # חולצה מטושטשת
add(7.55,rev(swish(.35),1,.25),.15); add(7.74,S(),.13)
for a,tc in((11.5,12.45),(28.9,29.85),(49.45,50.35),(62.7,63.65),(82.4,83.35)):
    add(a-.14,rev(swish(.3),.9,.2),.12); add(a+.02,S(),.10); add(tc,pen([(.07,.015),(.17,.02)]),.16)
for i,t in enumerate([31.2,33.36,35.46,37.5,39.42,41.95]):
    add(t-.02,swish(.33,400,3000),.13,.3 if i%2 else -.3); add(t+.29,rev(S(),.5,.12),.36)
add(43.25,sparkle(True,14,.7),.07)
# קלטת
t=n_(.16); add(52.42,np.sin(2*np.pi*70*t)*np.exp(-t*30)+.5*bp(rng.normal(size=len(t)),900,3500)*np.exp(-t*60),.35); add(52.5,S(),.14)
d=4.4; t=n_(d); hs=bp(rng.normal(size=len(t)),1500,9000)*.05*(1+.4*np.sin(t*5)); hum=.02*np.sin(2*np.pi*50*t)+.012*np.sin(2*np.pi*100*t); e=np.minimum(1,np.minimum(t/.05,(d-t)/.1)); add(52.55,(hs+hum)*e,.45)
for tt in(52.55,56.7): t=n_(.33); add(tt,bp(rng.normal(size=len(t)),500,7000)*(rng.random(len(t)//400+1).repeat(400)[:len(t)]>.35)*np.exp(-t*5),.13)
add(64.55,rev(swish(.4),1,.3),.12); add(65.3,magic(1.2),.13)
add(72.5,rev(swish(.35),1,.25),.13); add(72.93,rev(S(),.6,.2),.34); add(74.38,rev(S(),.6,.2),.36); add(76.75,rev(swish(.7,250,1800),1.6,.4),.13); add(77.5,sparkle(True,26,1.1),.15)
add(94.2,rev(swish(.35),1,.25),.13); add(94.62,pen([(.12,.03)]*6),.10); add(95.62,pen([(.1,.03)]*3),.10)
add(77.75,magic(1.5),.10); add(97.45,magic(.9),.2)
w.write('fx.wav',R,(np.clip(fx,-1,1)*32767).astype(np.int16))
subprocess.run('ffmpeg -v error -y -i /home/claude/video3/take2/cut.wav -af "highpass=f=75,equalizer=f=250:t=q:w=1.1:g=-1.5,equalizer=f=2800:t=q:w=1:g=3,treble=g=3:f=6000,acompressor=threshold=-24dB:ratio=2.6:attack=6:release=130:makeup=3,deesser=i=0.2,loudnorm=I=-15:TP=-2:LRA=6" -ar 48000 -ac 1 voice.wav',shell=True,check=True)
_,v=w.read('voice.wav'); v=v/32768; k=int(2390/30*R); v=np.concatenate([v[:k],np.zeros(2*R),v[k:]]); v=np.pad(v,(0,max(0,N-len(v))))[:N]; w.write('voice2.wav',R,(np.clip(v,-1,1)*32767).astype(np.int16))
mix=fx*.9+v[:,None]
if len(sys.argv)>1:
    _,m=w.read(sys.argv[1]); m=m/32768; mix=mix+m[:N]
w.write('mix0.wav',R,(np.clip(mix,-1,1)*32767).astype(np.int16))
subprocess.run('ffmpeg -v error -y -i mix0.wav -af "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.87:level=0" -ar 48000 mix.wav',shell=True,check=True)
