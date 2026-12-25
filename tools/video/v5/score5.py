from smp import *; import mido,subprocess,scipy.io.wavfile as w,sys
VT=80.4; TOT=87.0; N=int(TOT*R); BUS={k:np.zeros((N,2),np.float32) for k in('st','ww','br','pc','hp')}
P=dict(horn=('Brass/F Horn/sus',1.,.25,.05),v1=('Strings/Violin Section/susVib',.8,.3,.07),vsp=('Strings/Violin Section/Spic',.8,.15,0),vtr=('Strings/Violin Section/Trem',.6,.4,.12),vpz=('Strings/Violin Section/Pizz',.7,.3,0),va=('Strings/Viola Section/susvib',.75,.3,.08),vasp=('Strings/Viola Section/spic',.7,.15,0),vatr=('Strings/Viola Section/trem',.6,.4,.12),vpza=('Strings/Viola Section/pizz',.7,.3,0),vc=('Strings/Cello Section/susvib',.85,.3,.07),cpz=('Strings/Cello Section/pizzT',.8,.4,0),cb=('Strings/Solo Contrabass/SusVib',.8,.3,.06),bpz=('Strings/Solo Contrabass/Pizz',.9,.5,0),harp=('Strings/Harp',.8,1.6,0),gl=('Percussion/Glock',.35,1.5,0),fl=('Woodwinds/Flute/susvib',.6,.15,.03),fst=('Woodwinds/Flute/stac',.6,.1,0),pic=('Woodwinds/Piccolo/Sus',.32,.1,.02),cl=('Woodwinds/Clarinet/susLong',.6,.15,.03),ob=('Woodwinds/Oboe/Vib',.5,.15,.03),bn=('Woodwinds/Bassoon/vib',.7,.12,.02),tb=('Brass/Tenor Trombone/sus',.8,.3,.05),tu=('Brass/Tuba/sus',.8,.3,.05),tp=('Brass/Trumpet/sus',.6,.2,.03))
OFF={'harp':-12}; I={k:Inst(a[0],'*.wav',a[1],OFF.get(k,0),a[2],a[3],sus=k not in('vsp','vasp','vpz','vpza','cpz','bpz','harp','gl','fst')) for k,a in P.items()}
PAN=dict(horn=-.25,v1=-.45,vsp=-.45,vtr=-.4,vpz=-.4,va=.2,vasp=.2,vatr=.2,vpza=.2,vc=.45,cpz=.45,cb=.5,bpz=.45,harp=-.55,gl=.15,fl=-.1,fst=-.1,pic=-.05,cl=.1,ob=.08,bn=.15,tb=.35,tu=.4,tp=.2)
FAM=dict(horn='br',tb='br',tu='br',tp='br',fl='ww',fst='ww',pic='ww',cl='ww',ob='ww',bn='ww',harp='hp',gl='hp')
def put(bus,t,x,pan=0,g=1):
    i=int(t*R); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; 
    if len(x)==0: return
    m=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.35; BUS[bus][i:i+len(x)]+=(x*.75+x.mean(1,keepdims=True)*.25)*m*g
def n(ins,t,p,d,v=.6,cres=0,hum=.012,**k):
    if isinstance(p,(list,tuple)): 
        for q in p: n(ins,t,q,d,v,cres,hum,**k)
        return
    put(FAM.get(ins,'st'),t+rng.uniform(-hum,hum),I[ins].note(p,d,v,cres,**k),PAN[ins])
def fx(p,t_peak,g,pk=None,pan=0,dur=None,fade=.4,semi=0):
    x=load(B+p); e=np.abs(x).max(1)
    if semi: s=np.arange(0,len(x)-2,2**(semi/12)); i=s.astype(int); x=x[i]*(1-(s-i)[:,None])+x[i+1]*(s-i)[:,None]; e=np.abs(x).max(1)
    pk=np.argmax(np.convolve(e,np.ones(4800)/4800,'same'))/R if pk is None else pk
    x=x/ (np.sqrt(np.convolve((x**2).mean(1),np.ones(4800)/4800,'same').max())+1e-6)*.1
    if dur: L=int(dur*R); x=x[:L].copy(); f=int(fade*R); x[-f:]*=np.linspace(1,0,min(f,len(x)))[:,None]
    put('pc',t_peak-pk,x,pan,g)
CEL=[];CHO=[]
I['hst']=Inst('Brass/F Horn/stac','*.wav',1.,0,.12,0,sus=False); BUS['hn']=np.zeros((N,2),np.float32)
def horns(t,p,d,v=.7,k=4,cres=.15,oct_=False):
    for q in (p if isinstance(p,(list,tuple)) else [p]):
        for z in range(k):
            x=I['horn'].note(q,d,.999,cres,det=[-.05,.04,-.02,.07,.02,-.07][z]); put('hn',t+rng.uniform(-.012,.02),x,[-.55,-.3,-.1,.1,-.7,.25][z],v**1.3*.62)
        put('hn',t,I['hst'].note(q,.3,.999),-.25,v**1.6*.8)
        if oct_ and q+12<=79: 
            for z in range(2): put('hn',t+rng.uniform(-.01,.02),I['horn'].note(q+12,d,.999,cres,det=[.04,-.04][z]),[-.4,0][z],v**1.3*.55)
GD='VSCO 1 Percussion/drums/other/ethnic/giant/mallet/'
def boom(t,g=1.):
    fx(sorted(os.listdir(B+GD))[-1] and GD+sorted(f for f in os.listdir(B+GD) if f.endswith('.wav'))[-1],t,g,.03,0,dur=2.5,fade=1.8)
    fx('Percussion/BDrumNewhit_v5_rr1_Sum.wav',t,g*.8,.03,0,dur=2.2,fade=1.5)
def ost(s,b0,H,v=.5,ins=('vasp','vasp'),hi=False):   # דופק כינורות רודף
    for i,(bs,ch) in enumerate(H):
        pat=[ch[0],ch[1],ch[2],ch[1],ch[2],ch[0]+12]
        for j,p in enumerate(pat):
            t=T(s,b0+i,j*.5); a=1.25 if j in(0,3) else .85; n('vasp',t,p,.16,v*a,hum=.005); n('vsp',t,p+12 if hi else p,.16,v*a*.9,hum=.005)
            if j%2==0: n('cpz',t,bs,.2,v*.8)
def cel(t,p,d=.9,v=.6):
    for q in (p if isinstance(p,(list,tuple)) else [p]): CEL.append((t+rng.uniform(-.006,.006),q,d,v))
# ---- לוח זמנים: (שם, התחלה, סוף, תיבות)
SEC=dict(M=(0,90.0,75))
def T(s,bar,b=0): a,e,k=SEC[s]; return a+(e-a)/k*(bar+b/3)
def U(s): a,e,k=SEC[s]; return (e-a)/k/3
D4,F4,A4=62,65,69
# ---- הנושא (מקורי). (פעמה, גובה, אורך)
TH1=[[(0,74,1.5),(1.5,73,.5),(2,77,1)],[(0,76,2),(2,70,1)],[(0,69,1.5),(1.5,70,.5),(2,68,1)],[(0,69,3)],
     [(0,74,1.5),(1.5,73,.5),(2,77,1)],[(0,81,2),(2,80,1)],[(0,79,1.5),(1.5,75,.5),(2,73,1)],[(0,74,3)]]
TH2=[[(0,81,1.5),(1.5,80,.5),(2,84,1)],[(0,83,2),(2,77,1)],[(0,76,1.5),(1.5,77,.5),(2,75,1)],[(0,76,3)],
     [(0,74,1),(1,77,1),(2,81,1)],[(0,82,1.5),(1.5,81,.5),(2,77,1)],[(0,79,1),(1,76,1),(2,73,1)],[(0,74,3)]]
H1=[(50,[62,65,69]),(55,[62,64,70]),(57,[62,65,69]),(57,[61,64,69]),(50,[62,65,69]),(53,[60,65,72]),(51,[63,67,70]),(50,[62,65,69])]
H2=[(57,[60,64,69]),(55,[59,62,65]),(57,[60,64,69]),(52,[59,64,68]),(50,[62,65,69]),(55,[62,67,70]),(57,[61,64,67]),(50,[62,65,69])]
def mel(ins,s,b0,th,tr=0,v=.6,leg=1.0,bars=None,cres=.25):
    u=U(s)
    for i,b in enumerate(th if bars is None else th[:bars]):
        for (q,p,d) in b: n(ins,T(s,b0+i,q),p+tr,d*u*leg,v,cres if d>=1.5 else 0)
def cmel(s,b0,th,tr=0,v=.7,bars=None):
    for i,b in enumerate(th if bars is None else th[:bars]):
        for (q,p,d) in b: cel(T(s,b0+i,q),p+tr,d*U(s)+.5,v); n('gl',T(s,b0+i,q),p+tr if p+tr>=79 else p+tr+12,1.2,v*.42)
def swirl(s,b0,H,v=.33,tr=12,ins='cel'):   # שישיות מסתחררות מתחת למנגינה
    for i,(bs,ch) in enumerate(H):
        c=[ch[0]+tr,ch[1]+tr,ch[2]+tr,ch[0]+tr+12,ch[2]+tr,ch[1]+tr]
        for j,p in enumerate(c):
            t=T(s,b0+i,j*.5)
            cel(t,p,.5,v*(1 if j else 1.2)) if ins=='cel' else n(ins,t,p,.5,v)
def waltz(s,b0,H,v=.5,bass='bpz',arco=False):
    u=U(s)
    for i,(bs,ch) in enumerate(H):
        n(bass,T(s,b0+i),bs-12,u*1.6,v*1.1); n('cpz',T(s,b0+i),bs,u,v)
        for q in(1,2): n('vpza',T(s,b0+i,q),ch[:2],u*.6,v*.62); n('vpz',T(s,b0+i,q),ch[2],u*.6,v*.55)
def pad(s,b0,H,v=.4,ins=('va','vc'),cres=0,tr=0):
    u=U(s)
    for i,(bs,ch) in enumerate(H):
        n(ins[1],T(s,b0+i),bs+tr,3*u,v,cres); n(ins[0],T(s,b0+i),[x+tr for x in ch[:2]],3*u,v*.8,cres)
        if len(ins)>2: n(ins[2],T(s,b0+i),ch[2]+tr,3*u,v*.8,cres)
HM=[0,2,3,5,7,8,11]   # מינור הרמוני
def run(t0,t1,p0,p1,v=.55,ins=('vsp','fst'),root=62,scale=HM):  # ריצת כינורות וחלילים
    ps=[p for p in range(24,110) if (p-root)%12 in scale and min(p0,p1)<=p<=max(p0,p1)]; ps=ps if p1>p0 else ps[::-1]; k=len(ps)
    for j,p in enumerate(ps):
        t=t0+(t1-t0)*j/k
        for q in ins: n(q,t,p if q!='pic' else min(p+12,103),(t1-t0)/k*1.05+.03,v*(.6+.5*j/k),hum=.004)
def gliss(t0,t1,p0,p1,v=.4,sc=(0,3,6,9)):  # נבל
    ps=[p for p in range(28,104) if (p-62)%12 in sc and min(p0,p1)<=p<=max(p0,p1)]; ps=ps if p1>p0 else ps[::-1]
    for j,p in enumerate(ps): n('harp',t0+(t1-t0)*j/len(ps),p,1.2,v*(.7+.4*j/len(ps)),hum=.004)
TIM={38:('1',-4),45:('2',-2),50:('3',.4),43:('1',1),41:('1',-1)}
def timp(t,p=38,g=1.,hard=3): k,s=TIM[p]; fx(f'Percussion/Timpani/Timpani{k}_Hit_v{hard}_rr1_Sum.wav',t,g,.03,.1,dur=2.2,fade=1.2,semi=s)
def roll(t0,t1,p=38,g=1.):
    k,s=TIM[p]; x=load(f'{B}Percussion/Timpani/Rolls/Timpani{k}_Roll_v3_rr1_Sum.wav'); q=np.arange(0,int((t1-t0)*R))*2**(s/12)+R*.5; i=q.astype(int); y=x[i]; y=y/np.sqrt((y**2).mean())*.07*g; y=y*(np.linspace(.12,1,len(y))**1.7)[:,None]; put('pc',t0,y,.1)
WC='VSCO 1 Percussion/varMetal/various/windchimes_'; SC='VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_roll'; CR='VSCO 1 Percussion/varMetal/Cymbals/clash/crash_hit_'; BT='Percussion/BellTree_Stroke'
def swell(t,g=.5,k='2_cresc',pre=2.2): fx(SC+k+'.wav',t,g,dur=None)
def whoosh(t,g=.5,down=False): fx(WC+('desc1' if down else 'asc1')+'.wav',t,g,dur=5.5,fade=2.5)



BUS['dr']=np.zeros((N,2),np.float32); BUS['sub']=np.zeros((N,2),np.float32); ACC=[]
def tt(d): return np.arange(int(d*R))/R
def bpf(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
_t=tt(.42); KICK=np.tanh((np.sin(2*np.pi*(46*_t+ (150/38)*(1-np.exp(-_t*38))))*np.exp(-_t*8.5)+.25*bpf(rng.normal(size=len(_t)),1500,6000)*np.exp(-_t*220))*1.7)
_t=tt(.30); SN=np.tanh((bpf(rng.normal(size=len(_t)),900,7500)*np.exp(-_t*19)*1.5+np.sin(2*np.pi*190*_t)*np.exp(-_t*28)*.55)*1.4)
CLAP=np.zeros(int(.34*R))
for q in(0,.011,.023,.034): k=int(q*R); u_=tt(.28); CLAP[k:k+len(u_)]+=bpf(rng.normal(size=len(u_)),1000,5200)*np.exp(-u_*(70 if q<.03 else 17))*.8
HH=[bpf(rng.normal(size=int(.07*R)),7000,15000)*np.exp(-tt(.07)*75) for _ in range(5)]; OH=bpf(rng.normal(size=int(.24*R)),6500,14500)*np.exp(-tt(.24)*15)
_t=tt(.07); RIM=(np.sin(2*np.pi*1700*_t)+.5*np.sin(2*np.pi*820*_t))*np.exp(-_t*90)
def dr(t,x,g,pan=0): put('dr',t,np.stack([x,x],1)*.1,pan,g)
E8=.2
def beat(b,v=1.,kick=1,sn=1,hat=1,rim=0,fill=0):
    t=b*1.2
    if kick:
        dr(t,KICK,2.6*v); 
        if b%2: dr(t+4*E8,KICK,2.0*v); dr(t+5*E8,KICK,1.5*v)
        else: dr(t+2.5*E8,KICK,1.5*v)
    if sn: dr(t+3*E8,SN,1.15*v); dr(t+3*E8,CLAP,1.0*v,.1)
    if rim: dr(t+3*E8,RIM,.8*v,-.2); dr(t+5*E8,RIM,.4*v,.3)
    if hat:
        for j in range(6): dr(t+j*E8,HH[j%5],[.62,.3,.44,.55,.3,.46][j]*v,.3)
        if hat>1:
            for j in(1,4,5): dr(t+(j+.5)*E8,HH[(j+2)%5],.26*v,.3)
        if b%4==3: dr(t+5*E8,OH,.42*v,.3)
    if fill:
        for j,g in enumerate((.5,.6,.75,.85,.95,1.1)): dr(t+3*E8+j*E8/2,SN,g*v)
def sub(b,p,v=1.,pat=((0,2.3),(2.5,.45),(4,1.8))):
    while p>40: p-=12
    f=440*2**((p-69)/12)
    for o,d in pat:
        q=tt(d*E8+.05); x=np.tanh(np.sin(2*np.pi*f*q)*1.8+.25*np.sin(4*np.pi*f*q))*np.minimum(1,q/.006)*np.minimum(1,(q[-1]-q)/.05); put('sub',b*1.2+o*E8,np.stack([x,x],1)*.1,0,1.5*v)
def Hh(H,k): return H[k%len(H)]
def acc(b,ch,v=.5):
    for o in(1,2,4,5): ACC.extend([(b*1.2+o*E8,p,.13,v*(1.1 if o in(2,5) else .8)) for p in ch])
M='M'
def lead(insts,b0,th,bars,tr=0,v=.6,leg=.95):
    for ins,dt in insts: mel(ins,M,b0,th[:bars],tr+dt,v,leg)
# A 0-3 פתיחה על המים: הנושא מהשנייה הראשונה, עם ביט
timp(.03,38,.7); cmel(M,0,TH1[:4],12,.85); lead((('vpz',0),('fst',0)),0,TH1,4,0,.6,.7)
for b in range(4): sub(b,H1[b][0],.9); beat(b,.9,sn=b>0,hat=1); acc(b,H1[b][1],.42)
run(4.3,4.78,62,86,.45)
# B 4-11
for b in range(4,12):
    bs,ch=H1[(b-4)%8]; sub(b,bs,.95); beat(b,.9,hat=2 if b>7 else 1,fill=b==11); acc(b,ch,.42); ost(M,b,[(bs,ch)],.26)
for b in(8,9,10,11): cmel(M,b,[TH1[b-4]],12,.6)
# C 12-23 הדמויות נכנסות
for b in range(12,24):
    bs,ch=H1[(b-12)%8]; sub(b,bs); beat(b,.92,hat=1+(b%8>3)); acc(b,ch,.46); 
    if b>15: ost(M,b,[(bs,ch)],.28)
lead((('cl',-12),('bn',-24)),12,TH1,8,0,.55); cmel(M,16,TH1[4:8],12,.5); lead((('vpz',0),),20,TH2,4,0,.6,.6)
timp(14.4,38,.6); run(28.3,28.78,62,93,.4)
# עצירת ביט על מאלפוי 24-25
for b in(24,25): bs,ch=H2[b-20]; n('cpz',b*1.2,bs,.25,.8); n('vpza',b*1.2+.6,ch,.25,.6); n('bn',b*1.2+.2,bs-12,.3,.6); beat(b,.6,kick=0,sn=0,hat=1,rim=1)
# D 26-39
for b in range(26,40):
    bs,ch=H2[(b-26)%8]; sub(b,bs); beat(b,.95,hat=2 if b%8>3 else 1,fill=b==33); acc(b,ch,.46); ost(M,b,[(bs,ch)],.26)
lead((('fst',0),('vpz',0),),26,TH2,8,0,.62,.6); lead((('cl',-12),('vpza',-12)),34,TH1,6,0,.55,.8); timp(31.2,38,.7)
# E 40-41 עולים על הסירות: בלי ביט, מתח
n('vtr',48,[81,86],2.3,.3,.9); n('vatr',48,[69,64],2.3,.3,.9); n('cb',48,33,2.3,.5,.6); roll(48.6,50.4,45,1.); swell(50.4,1.,'4_fff_long')
for j in range(12): dr(48+j*.2,SN,.12+.08*j)
run(49.8,50.36,62,98,.8,('vsp','fst','pic')); whoosh(50.1,.4)
# DROP 42-43
def big(b,mm,hh,v=1.):
    bs,ch=hh; beat(b,1.2*v,hat=2); sub(b,bs,1.15*v); acc(b,ch,.6)
    for q,p,d in mm: horns(b*1.2+q*.4,p-12,d*.4*.97,.95*v,5,.1,True); n('v1',b*1.2+q*.4,[p,min(p+12,98)],d*.4,.8*v); n('tp',b*1.2+q*.4,p if p<84 else p-12,d*.4,.6*v); cel(b*1.2+q*.4,p+12,.7,.7)
    n('tb',b*1.2,[bs if bs<54 else bs-12,ch[0]-12],1.15,.7*v); ost(M,b,[hh],.6,hi=True); CHO.extend([(b*1.2,p,1.15,.6*v) for p in ch]); timp(b*1.2,38,.9*v)
timp(50.4,38,1.4); boom(50.4,1.1); fx(CR+'fff_loose.wav',50.4,.8,.05,dur=2.6,fade=2)
big(42,TH1[0],H1[0]); big(43,TH1[5],H1[5]); dr(52.4,OH,.7)
# F 44-47 לילה על האגם
HF=[(50,[62,65,69]),(46,[58,62,65]),(51,[63,67,70]),(57,[61,64,69])]
for i in range(4):
    b=44+i; bs,ch=HF[i]; sub(b,bs,.8,((0,5.4),)); beat(b,.55,kick=i%2==0,sn=0,hat=0,rim=1); n('va',b*1.2,ch,1.2,.4); n('vc',b*1.2,bs,1.2,.45); cmel(M,b,[TH1[i]],12,.6); swirl(M,b,[HF[i]],.2,12); CHO+=[(b*1.2,p,1.2,.3) for p in ch]
roll(56.3,57.6,45,.9); swell(57.6,.9,'4_fff_long'); gliss(56.9,57.58,50,98,.4)
# 48 הטירה
timp(57.6,38,1.4); boom(57.6,1.2); fx(CR+'fff_loose_2.wav',57.6,.8,.05,dur=2.4,fade=1.8); big(48,TH1[4],H1[4],1.05)
# G 49-61
for b in range(49,62):
    bs,ch=H1[(b-49)%8]; sub(b,bs); beat(b,.95,hat=2 if b%4>1 else 1,fill=b==56); acc(b,ch,.46); ost(M,b,[(bs,ch)],.3)
[horns(T(M,49+i,q),p-24 if p>76 else p-12,d*.4*.95,.5,3) for i,b in enumerate(TH1[:8]) for q,p,d in b]; cmel(M,57,TH2[4:8],12,.55); lead((('bn',-24),('cpz',-24)),57,TH2[4:8],4,0,.6,.7)
# H 62-66 נרגע, ועצירה לפני קוסם לך
for b in(62,63,64): bs,ch=H1[b-57 if b-57<8 else 0]; sub(b,bs,.8); beat(b,.7,hat=1); acc(b,ch,.4); cmel(M,b,[TH1[b-62]],12,.6)
n('vpz',78,[69,73,76],.4,.6); n('cpz',78,45,.4,.8); n('vtr',78.2,[81,85],2.1,.16,1.); roll(79.2,80.4,45,.9); swell(80.4,1.,'4_fff_long'); run(79.95,80.36,62,98,.7,('vsp','fst','pic'))
# Z 67-69
timp(80.4,38,1.5); boom(80.4,1.3); fx(CR+'fff_loose.wav',80.4,1.,.05,dur=3,fade=2)
big(67,TH1[4],H1[4],1.05); big(68,[(0,85,1.5),(1.5,82,.5),(2,79,1)],(57,[61,64,69]),1.05); run(82.3,82.77,62,98,.8,('vsp','fst','pic'))
E0=82.8; timp(E0,38,1.6); boom(E0,1.5); dr(E0,KICK,3); fx(CR+'fff_loose.wav',E0,1.1,.05,dur=3.6,fade=2.6)
horns(E0,[50,57,62,69],1.6,.95,5,-.3); n('v1',E0,[74,77,86],1.6,.8,-.3); n('tb',E0,[50,57],1.6,.9,-.3); n('cb',E0,38,1.6,.9,-.3); n('vc',E0,[50,57],1.6,.9,-.3); CHO+=[(E0,p,1.6,.8) for p in(62,65,69,74)]
for p,d in((86,1.),(85,1.2),(89,1.4),(98,1.8)): cel(E0+d,p,1.6,.6)
# ===== צ'לסטה ומקהלה
def midi(ev,prog,fn,gain):
    m=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000)); tr.append(mido.Message('program_change',program=prog)); q=[]
    for t,p,d,v in ev: q+=[(t,1,p,int(min(127,max(12,v*118)))),(t+d,0,p,0)]
    q.sort(key=lambda z:(z[0],z[1])); c=0
    for t,o,p,v in q: k=int(round(t*1000)); tr.append(mido.Message('note_on',note=p,velocity=v,time=k-c)); c=k
    m.save(fn+'.mid'); subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g',str(gain),'-r','48000','-F',fn+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',fn+'.mid'],check=True,capture_output=True)
    x,_=sf.read(fn+'.wav',always_2d=True); y=np.zeros((N,2),np.float32); y[:min(N,len(x))]=x[:N]; return y
BUS['hp']+=midi(ACC,21,'acc',.42)*.8; BUS['hp']+=midi(CEL,8,'cel',.55); BUS['br']+=midi(CHO,52,'cho',.5)*1.15; q=BUS['hn'].astype(float); so=butter(1,[900,3200],'band',fs=R,output='sos'); q=q+.55*np.stack([sosfilt(so,q[:,c]) for c in(0,1)],1); BUS['hn']=np.tanh(q*2.2)/2.2*1.5
# ===== אולם
def ir(rt,pre,seed):
    q=np.random.default_rng(seed); L=int(rt*1.25*R); t=np.arange(L)/R; o=np.zeros((L+int(pre*R),2))
    for lo,hi,k in((120,500,1.1),(500,2000,1.),(2000,5000,.72),(5000,11000,.42)):
        s=butter(2,[lo,hi],'band',fs=R,output='sos')
        for c in(0,1): o[int(pre*R):,c]+=sosfilt(s,q.normal(size=L))*np.exp(-6.9*t/(rt*k))
    return o/np.sqrt((o**2).sum(0))
IR=ir(1.7,.028,1); mix=np.zeros((N,2))
for k,(dry,wet) in dict(st=(.8,.42),ww=(.75,.5),br=(.7,.5),hn=(1.0,.5),pc=(.8,.4),hp=(.85,.42),dr=(1.0,.07),sub=(.95,0)).items():
    x=BUS[k].astype(float); mix+=dry*x
    for c in(0,1): mix[:,c]+=wet*fftconvolve(x[:,c],IR[:,c])[:N]
    print(k,'RMS',round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'שיא',round(float(np.abs(x).max()),2))
f=int(.5*R); mix[-f:]*=np.linspace(1,0,f)[:,None]**1.3
mix=mix/np.sqrt((mix[int(80.5*R):int(83*R)]**2).mean())*.16; sf.write('music5.wav',mix.astype(np.float32),R)
e=[20*np.log10(np.sqrt((mix[int(t*R):int((t+2)*R)]**2).mean())+1e-9) for t in np.arange(0,TOT-2,2)]; print('עוצמה כל 2 שניות',np.round(e).astype(int))
