from smp import *; import mido,subprocess,scipy.io.wavfile as w,sys
VT=36.8667; TOT=43.2; N=int(TOT*R); BUS={k:np.zeros((N,2),np.float32) for k in('st','ww','br','pc','hp')}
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
SEC=dict(A=(0,3.72,4),D=(8.97,13.47,4),E=(13.47,17.5,4),G=(19.07,22.8,4),I=(22.8,27.1,4),J=(27.1,29.1,2),K=(29.1,33.4,4),L=(33.4,35.5,2),Z=(36.87,38.9,2))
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


KW=dict(ins=('vsp','fst'))
# A: דופק מהשנייה הראשונה
timp(.03,38,.9); boom(.03,.7); whoosh(.35,.3); waltz('A',0,H1[:4],.6); ost('A',0,H1[:4],.42); cmel('A',0,TH1[:4],12,.72); mel('cl','A',0,TH1[:4],0,.42); mel('v1','A',2,TH1[2:4],0,.45); [horns(T('A',2+i,q),p-12,d*U('A')*.98,.62,4) for i,b in enumerate(TH1[2:4]) for q,p,d in b]
run(3.1,3.70,62,93,.6,('vsp','fst')); swell(3.72,.5)
# B: מספריים. נפילה כרומטית עם מכה לכל גזירה
n('vtr',3.72,[86,80],2.1,.4,.3); n('vatr',3.72,[62,68],2.1,.4,.3); run(4.0,5.5,98,50,.6,('vsp','fst')); run(4.0,5.5,86,44,.5,('vasp',))
for t,p,g in((4.5,[62,68],.8),(4.8,[61,67],.85),(5.08,[60,66],.95),(5.42,[56,62],1.1)): boom(t,g*.8); timp(t,45 if g<.95 else 38,g*.8); horns(t,p,.24,.85,4); n('tb',t,[p[0]-12,p[1]-12],.24,.8); n('vpz',t,[p[0]+12,p[1]+12],.3,.8)
gliss(5.5,5.9,50,93,.4)
# C: פיבס. מתח, ואז קפיצה
n('vtr',5.9,[81,75],1.2,.28,.9); n('vatr',5.9,[69,63],1.2,.28,.9); n('cb',5.9,38,1.2,.5,.5)
for j in range(4): n('vpza',5.95+.28*j,[62,61,60,59][j],.25,.5)
C0=7.1; timp(C0,38,1.1); boom(C0,.9); fx(CR+'fff_loose_2.wav',C0,.42,.05,dur=2,fade=1.6); u=.31
PVV=[(0,74,.5),(.5,77,.5),(1,81,.5),(1.5,80,.5),(2,77,.5),(2.5,75,.5),(3,74,.5),(3.5,73,.5),(4,77,.5),(4.5,80,.5),(5,81,.9)]
for q,p,d in PVV: n('pic',C0+q*u,p+12,d*u*.8,.75); n('fst',C0+q*u,p+12,.2,.8); n('bn',C0+q*u,p-24,d*u*.8,.75); n('vsp',C0+q*u,p,.15,.7); n('gl',C0+q*u,p+12,.8,.2)
for q in range(6): n('cpz',C0+q*u,[38,45,39,45,38,45][q]+12,.25,.8); n('bpz',C0+q*u,[38,45,39,45,38,45][q],.3,.8) if q%2==0 else n('vpza',C0+q*u,[62,65],.25,.6)
horns(C0,[62,69],.35,.85,4); horns(C0+3*u,[61,67],.3,.8,4); run(8.7,8.95,69,93,.5)
# D: בית הספר. דופק נמוך ומנגינה בקרנות
HD=[(50,[62,65,69]),(46,[58,62,65]),(51,[63,67,70]),(57,[61,64,69])]; timp(8.97,38,.7); boom(8.97,.45); ost('D',0,HD,.5); pad('D',0,HD,.4); [horns(T('D',i,q),p-12,d*U('D')*.98,.72+.05*i,4) for i,b in enumerate(TH1[:4]) for q,p,d in b]
boom(10.46,.6); timp(10.46,38,.7); boom(12.3,.7); horns(12.3,[57,64,69],.6,.8,4); n('tb',12.3,[45,52],.6,.7)
# E: התספורת. פריטה שובבה, ואז עצירה
HE=[(50,[62,65,69]),(55,[62,67,70]),(52,[58,64,67]),(57,[61,64,67])]; waltz('E',0,HE,.72); mel('bn','E',0,TH2[4:8],-24,.62,.7); mel('fst','E',0,TH2[4:8],0,.7,.5); mel('vpz','E',0,TH2[4:8],0,.7,.6)
boom(15.16,.5); 
for t in(15.4,15.75,16.1,16.45): n('vsp',t,[93,86],.1,.6); n('vpza',t,62,.2,.6)
n('bn',17.62,46,.42,.8); n('bn',18.12,45,.75,.75,-.3); n('cl',17.62,[53,58],.42,.5); n('cl',18.12,[52,55],.75,.45,-.3); n('cpz',17.62,46,.4,.7); n('cpz',18.12,45,.5,.7)
# G: החידה. צ'לסטה ונבל, אקורדים זרים
HG=[(50,[62,65,69]),(54,[61,66,69]),(56,[63,68,71]),(51,[63,66,70])]; MG=[[(0,81,2),(2,77,1)],[(0,78,3)],[(0,83,1.5),(1.5,80,.5),(2,75,1)],[(0,78,3)]]
pad('G',0,HG,.42,('vatr','vc','vtr')); cmel('G',0,MG,12,.8); swirl('G',0,HG,.32,12); [n('cb',T('G',i),h[0]-12,U('G')*3,.5) for i,h in enumerate(HG)]; boom(20.3,.6); timp(20.3,38,.6); whoosh(20.3,.4); horns(T('G',2),[56,63],U('G')*5.5,.55,3)
# I: בנייה עד השיא
HI=[(50,[62,65,69]),(53,[60,65,68]),(55,[62,67,70]),(57,[61,64,70])]; MI=[TH1[0],TH2[5],TH1[4],[(0,81,1.5),(1.5,82,.5),(2,85,1)]]; u=U('I')
timp(22.8,38,.8); boom(22.8,.55); ost('I',0,HI,.62,hi=True)
for i,(bs,ch) in enumerate(HI):
    v=.5+.12*i; n('cb',T('I',i),bs-12,3*u,v); n('vc',T('I',i),bs,3*u,v); n('vtr',T('I',i),[x+12 for x in ch],3*u,.3+.13*i); [horns(T('I',i,q),p-12,d*u*.98,.62+.1*i,4,.2,i>1) for q,p,d in MI[i]]; n('tb',T('I',i),[bs-12 if bs>55 else bs,ch[0]-12],3*u,.4+.14*i,.4)
    if i>1: [ (timp(T('I',i,q),45,.4+.15*(i-1)),boom(T('I',i,q),.35+.2*(i-2))) for q in range(3)]
CHO+=[(T('I',i),p,3*u,.4+.2*(i-2)) for i in(2,3) for p in HI[i][1]]
roll(24.8,27.1,45,1.5); swell(27.1,1.2,'4_fff_long'); run(26.35,27.07,62,98,.95,('vsp','fst','pic')); run(26.35,27.07,50,86,.8,('vasp',)); gliss(26.3,27.05,50,98,.5)
def tutti(s,HH,MM,vv=1.):
    u=U(s)
    for i,b in enumerate(MM):
        bs,ch=HH[i]; lo=bs if bs<54 else bs-12
        for q,p,d in b:
            hp=p-12; horns(T(s,i,q),hp,d*u*.99,vv,6,.1,hp<=67); n('v1',T(s,i,q),[min(p+12,98),p],d*u,.95*vv); n('tp',T(s,i,q),p if p<=84 else p-12,d*u,.85*vv); n('tp',T(s,i,q),p-12 if p>76 else p,d*u,.6*vv,det=.05); cel(T(s,i,q),p+12,.9,.7)
        n('cb',T(s,i),lo-12 if lo-12>=30 else lo,3*u,.95); n('vc',T(s,i),[lo,lo+7],3*u,.9); n('va',T(s,i),ch,3*u,.75); n('tb',T(s,i),[lo,ch[0]-12 if ch[0]-12!=lo else lo+7],3*u,.95); n('tu',T(s,i),lo-12,3*u,.95)
        CHO.extend([(T(s,i),p,3*u,.9*vv) for p in ch+[ch[0]+12]]); ost(s,i,[HH[i]],.8,hi=True)
        for q in range(3): timp(T(s,i,q),38,[1.,.6,.8][q]); boom(T(s,i,q),[1.1,.5,.75][q])
# J: שיא ראשון
timp(27.12,38,1.6); boom(27.12,1.5); fx(CR+'fff_loose.wav',27.12,1.1,.05,dur=3,fade=2)
tutti('J',[(50,[62,65,69]),(46,[62,65,70])],[[(0,74,1.5),(1.5,73,.5),(2,77,1)],[(0,82,2),(2,81,1)]]); fx(CR+'fff_loose_2.wav',28.12,.9,.05,dur=2.4,fade=1.8); swell(29.1,.4,'2_cresc')
# K: אחרי כל פרק. הנושא דוהר מתחת לדיבור
HK=[(50,[62,65,69]),(53,[60,65,69]),(55,[62,67,70]),(57,[61,64,67])]; timp(29.1,38,.8); boom(29.1,.6); ost('K',0,HK,.6); waltz('K',0,HK,.5); pad('K',0,HK,.4); [horns(T('K',i,q),p-12,d*U('K')*.98,.68+.05*i,4) for i,b in enumerate(TH2[4:8]) for q,p,d in b]
for t,p in((31.98,[74,81]),(32.36,[77,84]),(32.74,[81,88])): n('gl',t,[x+12 for x in p],1.2,.34); n('harp',t,p,1.2,.6); n('tp',t,[x-12 for x in p],.22,.5); boom(t,.4)
# L: עלייה אחרונה
HL=[(58,[62,65,70]),(57,[61,64,69])]; u=U('L'); pad('L',0,HL,.45,('va','vc','v1'),.3); ost('L',0,HL,.6,hi=True); [horns(T('L',i,q),p-12,d*u*.98,.75+.1*i,4,.3,True) for i,b in enumerate([[(0,74,1),(1,77,1),(2,82,1)],[(0,81,3)]]) for q,p,d in b]; whoosh(33.8,.4); n('tb',T('L',1),[45,52],3*u,.55,.4)
n('vtr',35.5,[93,88],1.35,.35,.8); n('vatr',35.5,[69,64],1.35,.35,.8); n('cb',35.5,33,1.35,.6,.4); n('vc',35.5,45,1.35,.6,.4); roll(35.2,36.87,45,1.3); swell(36.87,1.2,'4_fff_long'); run(36.45,36.85,69,98,.8,('vsp','fst','pic'))
# Z: סיום
timp(36.89,38,1.6); boom(36.89,1.5); fx(CR+'fff_loose.wav',36.89,1.1,.05,dur=3,fade=2)
tutti('Z',[(50,[62,65,69]),(57,[61,64,67])],[[(0,74,1),(1,77,1),(2,81,1)],[(0,85,1.5),(1.5,82,.5),(2,79,1)]]); roll(37.6,38.9,45,1.5); swell(38.9,1.3,'4_fff_long'); run(38.2,38.87,62,98,.95,('vsp','fst','pic')); run(38.2,38.87,50,86,.85,('vasp',))
E0=38.9; L=2.1
for ins,ps,v in(('cb',[38],1.),('vc',[50,57],1.),('va',[62,65],.9),('v1',[69,74,77,86],.85),('tb',[50,57,62],.95),('tu',[38],.95),('tp',[74,77],.8),('fl',[86,89],.5),('pic',[98],.5)): n(ins,E0,ps,L,v,-.35,hum=.005)
horns(E0,[57,62,65,69],L,1.,5,-.2); CHO+=[(E0,p,L,.95) for p in(62,65,69,74,77)]
timp(E0,38,1.7); boom(E0,1.7); fx(CR+'fff_loose.wav',E0,1.3,.05,dur=4,fade=3)
timp(E0+L,38,1.2); boom(E0+L,1.1); n('cb',E0+L,38,.35,.9); n('vc',E0+L,[50,57],.3,.9); horns(E0+L,[50,62],.3,.9,4); n('tb',E0+L,[50,57],.3,.9)
for j,(p,dt) in enumerate([(86,0),(85,.2),(89,.32),(98,.7)]): cel(41.25+dt,p,1.6,.62-.04*j); n('gl',41.25+dt,p,1.4,.2)
whoosh(41.4,.35)

# ===== צ'לסטה ומקהלה
def midi(ev,prog,fn,gain):
    m=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000)); tr.append(mido.Message('program_change',program=prog)); q=[]
    for t,p,d,v in ev: q+=[(t,1,p,int(min(127,max(12,v*118)))),(t+d,0,p,0)]
    q.sort(key=lambda z:(z[0],z[1])); c=0
    for t,o,p,v in q: k=int(round(t*1000)); tr.append(mido.Message('note_on',note=p,velocity=v,time=k-c)); c=k
    m.save(fn+'.mid'); subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g',str(gain),'-r','48000','-F',fn+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',fn+'.mid'],check=True,capture_output=True)
    x,_=sf.read(fn+'.wav',always_2d=True); y=np.zeros((N,2),np.float32); y[:min(N,len(x))]=x[:N]; return y
BUS['hp']+=midi(CEL,8,'cel',.55); BUS['br']+=midi(CHO,52,'cho',.5)*1.15; q=BUS['hn'].astype(float); so=butter(1,[900,3200],'band',fs=R,output='sos'); q=q+.55*np.stack([sosfilt(so,q[:,c]) for c in(0,1)],1); BUS['hn']=np.tanh(q*2.2)/2.2*1.5
# ===== אולם
def ir(rt,pre,seed):
    q=np.random.default_rng(seed); L=int(rt*1.25*R); t=np.arange(L)/R; o=np.zeros((L+int(pre*R),2))
    for lo,hi,k in((120,500,1.1),(500,2000,1.),(2000,5000,.72),(5000,11000,.42)):
        s=butter(2,[lo,hi],'band',fs=R,output='sos')
        for c in(0,1): o[int(pre*R):,c]+=sosfilt(s,q.normal(size=L))*np.exp(-6.9*t/(rt*k))
    return o/np.sqrt((o**2).sum(0))
IR=ir(2.3,.028,1); mix=np.zeros((N,2))
for k,(dry,wet) in dict(st=(.8,.42),ww=(.75,.5),br=(.7,.5),hn=(1.0,.5),pc=(.8,.4),hp=(.85,.42)).items():
    x=BUS[k].astype(float); mix+=dry*x
    for c in(0,1): mix[:,c]+=wet*fftconvolve(x[:,c],IR[:,c])[:N]
    print(k,'RMS',round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'שיא',round(float(np.abs(x).max()),2))
f=int(.5*R); mix[-f:]*=np.linspace(1,0,f)[:,None]**1.3
mix=mix/np.sqrt((mix[int(37*R):int(40*R)]**2).mean())*.16; sf.write('music_raw.wav',mix.astype(np.float32),R)
e=[20*np.log10(np.sqrt((mix[int(t*R):int((t+2)*R)]**2).mean())+1e-9) for t in np.arange(0,TOT-2,2)]; print('עוצמה כל 2 שניות',np.round(e).astype(int))
