import numpy as np,scipy.io.wavfile as w,subprocess,sys,os
from scipy.signal import butter,sosfilt,fftconvolve
R=48000; VT=36.8667; TOT=43.2; N=int(TOT*R); rng=np.random.default_rng(3)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=R,output='sos'),x)
fx=np.zeros((N,2)); n_=lambda d:np.arange(int(d*R))/R
def add(t,x,g=1.,pan=0.):
    i=int(t*R); x=x[:max(0,N-i)]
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
def snip():
    a=bp(rng.normal(size=int(.09*R)),2500,11000)*np.exp(-n_(.09)*38); t=n_(.16); b=(bp(rng.normal(size=len(t)),3500,14000)*.8+np.sin(2*np.pi*4100*t)*.25+np.sin(2*np.pi*6350*t)*.15)*np.exp(-t*48); o=np.zeros(int(.3*R)); o[:len(a)]+=a*.5*np.linspace(.3,1,len(a)); o[int(.075*R):int(.075*R)+len(b)]+=b; return o/np.abs(o).max()
def tape():
    t=n_(.17); x=bp(rng.normal(size=len(t)),1200,9500)*(rng.random(len(t)//60+1).repeat(60)[:len(t)]>.25)*(t/.17)**.6; o=np.concatenate([x/np.abs(x).max()*.6,slap()[:int(.12*R)]]); return o
def proj(d):  # מקרן: 24 נקישות בשנייה
    o=np.zeros(int(d*R)); k=n_(.018); 
    for j in range(int(d*24)):
        i=int(j/24*R); c=bp(rng.normal(size=len(k)),900,5200)*np.exp(-k*260)*(1. if j%2 else .7); o[i:i+len(c)]+=c[:max(0,len(o)-i)]
    o=o/np.abs(o).max()+.05*bp(rng.normal(size=len(o)),120,700); e=np.minimum(1,np.minimum(n_(d)[:len(o)]/.12,(d-n_(d)[:len(o)])/.15)); return o*e
for a,b,g in((3.9,8.95,.055),(10.27,13.45,.045),(14.98,19.05,.045),(20.1,22.7,.03),(26.8,29.05,.055),(30.92,35.85,.05)): add(a,proj(b-a),g)
add(3.66,rev(swish(.5,250,2600),1,.3),.2)
for i,t in enumerate((4.5,4.8,5.08,5.42)): add(t-.1,snip(),.34,.25 if i%2 else -.25); add(t+.05,swish(.3,900,3800),.10,.4 if i%2 else -.4)
add(5.5,rev(swish(.42,300,5200),1,.3),.2)
for t in(5.9,10.28,14.98,20.12): add(t-.06,swish(.26,500,4200),.17); add(t+.15,S(),.34); add(t+.15,tape(),.17,-.15); add(t+.30,tape(),.19,.15)
add(7.02,magic(.6),.13)
t=n_(2.3); add(20.3,(np.sin(2*np.pi*100*t)*.5+bp(rng.normal(size=len(t)),1500,5000)*.08)*(.6+.4*np.sign(np.sin(t*13)))*np.minimum(1,t/.4)*np.minimum(1,(2.3-t)/.2),.03)
add(21.62,pen([(.2,.04),(.05,.02)]),.2)
add(26.6,rev(swish(.5,250,2600),1,.3),.16); add(27.75,rev(swish(.4,300,6000),1.2,.35),.24); add(28.08,pen([(.07,.02)]*4),.22); add(28.1,sparkle(True,24,.9),.1)
for t in(31.98,32.36,32.74): add(t,pen([(.07,.01),(.13,.02)]),.26)
add(33.2,rev(swish(.42,300,5200),1,.3),.2); add(33.75,pen([(.12,.03)]*5),.24); add(35.4,rev(swish(.45,350,6500),1.2,.35),.24); add(38.75,magic(.9),.14)
for t in(8.56,13.06,18.64,22.36,28.76): add(t-.02,rev(swish(.46,300,5200),1,.3),.19); add(t+.2,S(),.12)
w.write('fx.wav',R,(np.clip(fx,-1,1)*32767).astype(np.int16))
subprocess.run('ffmpeg -v error -y -i cut.wav -af "highpass=f=75,equalizer=f=250:t=q:w=1.1:g=-1.5,equalizer=f=2800:t=q:w=1:g=2.5,treble=g=2:f=6000,acompressor=threshold=-24dB:ratio=2.4:attack=6:release=130:makeup=3,deesser=i=0.2,loudnorm=I=-15:TP=-2:LRA=6" -ar 48000 -ac 1 voice.wav',shell=True,check=True)
