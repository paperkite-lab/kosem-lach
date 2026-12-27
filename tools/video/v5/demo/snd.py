import mido,numpy as np,subprocess,scipy.io.wavfile as w
from scipy.signal import butter,sosfilt
R=48000; q=.8/3; rng=np.random.default_rng(4)
m=mido.MidiFile(ticks_per_beat=1000); ev=[]
def n(ch,t,p,d,v): ev.extend([(t*q,1,ch,p,v),((t+d)*q,0,ch,p,0)])
mel=[69,74,77, 76,73,69, 70,74,79, 77,76,73, 74]
for i,p in enumerate(mel): n(0,i,p,1.4 if i<12 else 6,int(rng.integers(84,100))); n(0,i,p+12,1.2,52)
for b,(r,c) in enumerate([(38,(57,62,65)),(33,(57,61,64)),(43,(58,62,67)),(45,(57,61,67))]):
    n(1,b*3,r+12,.9,98); n(2,b*3,c,0,0) if 0 else None
    for k in(1,2):
        for x in c: n(1,b*3+k,x,.5,64)
    for x in c: n(3,b*3,x,2.9,50+b*8)
for x in(38,50,57,62,65): n(3,12,x,5,78)
n(1,12,38,2,110)
tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000))
for ch,pg in((0,8),(1,45),(3,48)): tr.append(mido.Message('program_change',channel=ch,program=pg)); tr.append(mido.Message('control_change',channel=ch,control=91,value=70))
last=0
for t,on,ch,p,v in sorted(ev): k=int(t*1000); tr.append(mido.Message('note_on',channel=ch,note=p,velocity=v,time=k-last)); last=k
m.save('o/m.mid'); subprocess.run('fluidsynth -ni -g 0.7 -r 48000 -F o/m.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 o/m.mid',shell=True,capture_output=True)
x=w.read('o/m.wav')[1].astype(float)/32768; x/=np.abs(x).max()
TOT=7.6; N=int(TOT*R); o=np.zeros((N,2)); a=int(47/30*R); b=int(153/30*R)
o[:a]=x[:a]; f=int(.012*R); o[a-f:a]*=np.linspace(1,0,f)[:,None]
r=x[a:a+N-b]; o[b:b+len(r)]=r; o[b:b+f]*=np.linspace(0,1,f)[:,None]; o[-int(.35*R):]*=np.linspace(1,0,int(.35*R))[:,None]; o*=.62
bp=lambda x,l,h:sosfilt(butter(2,[l,h],'band',fs=R,output='sos'),x)
def add(t,s,g): i=int(t*R); s=s[:N-i]; o[i:i+len(s)]+=(g*s/np.abs(s).max())[:,None]
def click(f0):   # מקש נגן מכני: לחיצה ושחרור
    t=np.arange(int(.12*R))/R; c=lambda d,g:np.where(t>=d,1,0)*(bp(rng.normal(size=len(t)),900,6000)*np.exp(-np.clip(t-d,0,1)*230)+.6*np.sin(2*np.pi*f0*(t-d))*np.exp(-np.clip(t-d,0,1)*70))*g; return c(0,1)+c(.055,.45)
add(47/30-.01,click(150),.55); add(147/30,click(190),.5)
for t0,d in np.load('o/spans.npy'):   # עט על נייר, לפי הקווים האמיתיים
    t=np.arange(int(d*R))/R; s=bp(rng.normal(size=len(t)),1800,7500)*(.6+.4*np.sin(2*np.pi*(11+4*rng.random())*t))*np.sin(np.pi*t/d)**.5; add(60/30+t0,s,.13)
t=np.arange(b-a)/R; s=bp(rng.normal(size=b-a),90,500)*np.minimum(1,np.minimum(t/.1,(t[-1]-t)/.1)); add(47/30,s,.012)
w.write('o/raw.wav',R,(np.clip(o,-1,1)*32767).astype(np.int16))
subprocess.run('ffmpeg -v error -y -i o/raw.wav -af "volume=2dB,alimiter=limit=0.89" -ar 48000 mix.wav && ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True)
