from smp import *; import mido,subprocess,scipy.io.wavfile as w,sys
VT=69.0; TOT=74.6; N=int(TOT*R); BUS={k:np.zeros((N,2),np.float32) for k in('st','ww','br','pc','hp')}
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
SEC=dict(A=(.05,3.1,2),A2=(3.1,4.5,1),B=(8.23,11.68,3),C=(11.68,15.38,3),E=(16.2,23.3,6),G=(26.55,29.3,2),H=(29.3,33.25,3),J=(36.55,41.8,4),K=(47.4,50.3,3),M=(52.95,57.8,4),N=(57.8,61.75,3),O=(61.8,67.0,4),Z=(69.34,71.74,2))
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

# A: מול הטלוויזיה. הנושא בצ'לסטה, שקט ומסתורי
cmel('A',0,TH1[:2],12,.8); pad('A',0,H1[:2],.36,('vatr','vc'),.4); swirl('A',0,H1[:2],.16,24); swell(3.1,.4); run(2.6,3.08,69,93,.5)
# A2: התלהבות גדולה
timp(3.1,38,1.1); boom(3.1,1.); HA=[(50,[62,65,69])]; ost('A2',0,HA,.6); horns(3.1,[50,57,62,69],1.3,.85,4,.5); mel('v1','A2',0,[TH1[4]],12,.7); gliss(3.9,4.5,62,98,.5,(0,3,7,10))
timp(4.5,38,.9); n('v1',4.5,[81,86],.5,.8); horns(4.5,[62,65],.4,.8,3)
# היא קצת ירדה
for j,(t,p) in enumerate([(5.58,77),(5.78,74),(5.98,70),(6.18,65)]): n('vpz',t,p,.3,.75-.06*j); n('bn',t,p-24,.18,.7); n('cpz',t,p-24,.3,.7)
n('vtr',6.4,[69,74],1.2,.28,.6); n('cb',6.4,38,1.1,.3)
# B: הפתיחה. אור ירוק ופיצוץ
n('vtr',7.5,[80,86],.72,.5,1.4); n('vatr',7.5,[68,74],.72,.5,1.4); roll(7.45,8.22,38,1.2); swell(8.23,.6)
timp(8.23,38,1.6); boom(8.23,1.6); fx(CR+'fff_loose.wav',8.23,1.,.05,dur=3,fade=2)
HB=[H1[4],H1[5],H1[6]]; ost('B',0,HB,.55); pad('B',0,HB,.42); n('tb',8.23,[38,50],1.,.85); n('tu',8.23,38,1.,.85)
for i,b in enumerate(TH1[4:7]):
    for q,p,d in b: horns(T('B',i,q),p-12,d*U('B')*.98,.8,4)
for i in(1,2): timp(T('B',i),38,.7)
# C: הדרסלים. ואלס מגוחך של בסון
HC=[(50,[62,65,69]),(55,[62,67,70]),(57,[61,64,67])]; waltz('C',0,HC,.72); mel('bn','C',0,[[(0,50,.5),(.5,53,.5),(1,57,.5),(1.5,56,.5),(2,57,.8)],[(0,58,.5),(.5,57,.5),(1,55,.5),(1.5,53,.5),(2,52,.8)],[(0,57,.5),(.5,56,.5),(1,55,.5)]],0,.85,.6); mel('fst','C',0,[[(1,81,.4),(2,80,.4)],[(1,82,.4),(2,79,.4)],[]],0,.6,.6)
n('tu',15.38,45,.18,.7); n('bn',15.38,45,.18,.8); n('tu',15.72,38,.32,.7); n('bn',15.72,38,.3,.85); n('bpz',15.72,38,.5,.9)
# E: הארי והאתר. פלא
HE=[H1[0],H1[1],H1[2],H1[3],H1[4],H1[5]]; waltz('E',0,HE,.5); mel('fl','E',0,TH1[:4],0,.62); cmel('E',0,TH1[:4],12,.5); swirl('E',0,HE,.2,12); mel('v1','E',4,TH1[4:6],0,.62); mel('cl','E',4,TH1[4:6],-12,.5); pad('E',2,HE[2:],.3,('va','vc'),.2); whoosh(20.45,.3); timp(20.45,38,.6)
# עוד לא שכנע: צליל תלוי
n('vtr',23.35,[68,74],2.2,.24,-.4); n('cpz',23.35,45,.4,.6); n('cpz',24.95,44,.4,.6); n('bn',24.95,44,.5,.5); n('cel' if False else 'vpz',25.8,[73,76],.3,.5)
# G: הרמיוני. שירה חמה
HG=[(53,[60,65,69]),(57,[61,64,69])]; pad('G',0,HG,.42,('va','vc','v1'),.3); mel('v1','G',0,[TH2[4],[(0,81,1.5),(1.5,79,.5),(2,76,1)]],0,.75); mel('ob','G',0,[TH2[4],[(0,81,1.5),(1.5,79,.5),(2,76,1)]],0,.5); [n('harp',T('G',i,j*.5),p,1.2,.42) for i,(b,c) in enumerate(HG) for j,p in enumerate([b,c[0],c[1],c[2],c[1]+12,c[2]+12])]
# H: הוגוורטס. שיא ראשון
roll(28.4,29.28,38,1.); run(28.8,29.28,69,93,.6); timp(29.3,38,1.5); boom(29.3,1.4); fx(CR+'fff_loose.wav',29.3,.8,.05,dur=3,fade=2)
HH=[H1[4],H1[5],H1[7]]; ost('H',0,HH,.62,hi=True); pad('H',0,HH,.5); n('cb',29.3,38,3.8,.6)
for i,b in enumerate([TH1[4],TH1[5],[(0,82,1),(1,81,1),(2,86,1)]]):
    for q,p,d in b: horns(T('H',i,q),p-12,d*U('H')*.98,.92,5); n('v1',T('H',i,q),p+(12 if p<84 else 0),d*U('H'),.75)
for i in(1,2): timp(T('H',i),38,1.); boom(T('H',i),.8)
CHO+=[(29.3,p,3.9,.62) for p in(62,65,69)]; timp(33.25,38,1.2); boom(33.25,1.1); horns(33.25,[50,62,69],.3,.9,4)
# משהו קטן שעצבן
for j,(t,p) in enumerate([(34.35,74),(34.7,73),(35.05,72),(35.4,71)]): n('vpz',t,p,.3,.5+.05*j); n('cpz',t,p-24,.3,.5)
n('vtr',35.7,[68,69],.75,.5,1.2); timp(36.2,45,.6)
# J: דמבלדור. קלרינט קונדסי
HJ=[(50,[62,65,69]),(55,[62,67,70]),(52,[62,67,70]),(57,[61,64,67])]; waltz('J',0,HJ,.55); mel('cl','J',0,TH1[:2]+TH2[5:7],-12,.7,.7); mel('fst','J',2,TH2[5:7],0,.45,.5)
for j,(t,p) in enumerate([(41.9,62),(42.72,65),(43.2,69),(43.5,74)]): n('vpz',t,[p,p+12],.35,.95); n('fst',t,p+12,.12,.8); n('cpz',t,p-12,.35,.9); timp(t,38 if j%2==0 else 45,.7); cel(t,p+12,.6,.8)
# מחכה: שעון
for j in range(6): t=44.35+j*.36; n('fst',t,93 if j%2 else 88,.06,.35); cel(t,86 if j%2 else 81,.25,.4); n('cpz',t,38,.2,.28)
# K: ריבונו של עולם
HK=[(50,[62,65,69]),(51,[63,67,70]),(57,[61,64,69])]; ost('K',0,HK,.72); [ (timp(T('K',i),38,1.1),boom(T('K',i),.9),horns(T('K',i),[HK[i][0],HK[i][1][0]],.35,.85,4)) for i in range(3)]
timp(50.2,38,1.); n('tb',50.2,[38,45],.2,.8); n('v1',50.2,[81,86],.15,.8)
n('vatr',51.6,[62,68],1.2,.24,.3); n('cpz',51.65,45,.4,.5)
# M: בבית. הנושא חם, במז'ור
HM_=[(53,[60,65,69]),(58,[62,65,70]),(55,[62,67,70]),(57,[61,64,69])]; pad('M',0,HM_,.5,('va','vc','v1'),.3); gliss(52.4,52.95,53,89,.4,(3,7,10))
MM=[[(0,72,1.5),(1.5,70,.5),(2,77,1)],[(0,77,2),(2,74,1)],[(0,79,1.5),(1.5,77,.5),(2,82,1)],[(0,81,2),(2,76,1)]]; mel('v1','M',0,MM,0,.75); [horns(T('M',i,q),p-12,d*U('M')*.98,.6,3) for i,b in enumerate(MM) for q,p,d in b]; mel('fl','M',2,MM[2:],12 if False else 0,.5)
[n('harp',T('M',i,j*.5),p,1.2,.4) for i,(b,c) in enumerate(HM_) for j,p in enumerate([b,c[0],c[1],c[2],c[1]+12,c[2]+12])]; CHO+=[(52.95+i*1.21,p,1.25,.42) for i,(b,c) in enumerate(HM_) for p in c]
# N: גם אני, קצת
HN=[H1[0],H1[1],H1[7]]; cmel('N',0,TH1[:2]+[TH1[7]],12,.75); pad('N',0,HN,.32); n('bpz',57.8,38,1.,.6)
# O: ומה איתכם. בנייה
HO=[H2[4],H2[5],H1[5],H2[6]]; waltz('O',0,HO,.66); mel('v1','O',0,TH2[4:6]+[[(0,84,1.5),(1.5,82,.5),(2,81,1)],TH2[6]],0,.68,1,None,.4); mel('cl','O',0,TH2[4:6],0,.5); ost('O',2,HO[2:],.5); swirl('O',0,HO,.2,12); roll(65.7,67.0,45,.9); swell(67.0,.45)
timp(67.0,45,1.1); boom(67.0,.9); n('vtr',67.05,[69,73],1.85,.25,1.); n('vatr',67.05,[57,61],1.85,.25,1.)
def tutti(s,HH,MM,vv=1.):
    u=U(s)
    for i,b in enumerate(MM):
        bs,ch=HH[i]; lo=bs if bs<54 else bs-12
        for q,p,d in b:
            hp=p-12; horns(T(s,i,q),hp,d*u*.99,vv,6,.1,hp<=67); n('v1',T(s,i,q),[min(p+12,98),p],d*u,.95*vv); n('tp',T(s,i,q),p if p<=84 else p-12,d*u,.85*vv); n('tp',T(s,i,q),p-12 if p>76 else p,d*u,.6*vv,det=.05); cel(T(s,i,q),p+12,.9,.7)
        n('cb',T(s,i),lo-12 if lo-12>=30 else lo,3*u,.95); n('vc',T(s,i),[lo,lo+7],3*u,.9); n('va',T(s,i),ch,3*u,.75); n('tb',T(s,i),[lo,ch[0]-12 if ch[0]-12!=lo else lo+7],3*u,.95); n('tu',T(s,i),lo-12,3*u,.95)
        CHO.extend([(T(s,i),p,3*u,.9*vv) for p in ch+[ch[0]+12]]); ost(s,i,[HH[i]],.8,hi=True)
        for q in range(3): timp(T(s,i,q),38,[1.,.6,.8][q]); boom(T(s,i,q),[1.1,.5,.75][q])
run(69.0,69.33,62,93,.75); roll(68.5,69.33,45,1.1); fx(CR+'fff_loose.wav',69.34,1.2,.05,dur=4,fade=3)
tutti('Z',[(50,[62,65,69]),(51,[63,67,70])],[[(0,74,1),(1,77,1),(2,81,1)],[(0,82,1.5),(1.5,79,.5),(2,85,1)]]); run(71.2,71.72,62,98,.9,('vsp','fst','pic')); roll(70.6,71.74,45,1.4)
E0=71.74; L=1.35
horns(E0,[57,62,65,69],L,1.,5,-.2); CHO+=[(69.34,p,1.2,.8) for p in(62,65,69)]+[(70.54,p,1.2,.85) for p in(63,67,70)]+[(E0,p,L,.95) for p in(62,65,69,74)]
n('v1',E0,[81,86],L,.95); n('vtr',E0,[86,93],L,.7); n('tb',E0,[38,50,57],L,.95); n('tu',E0,38,L,.95); n('tp',E0,[74,81],L,.75); n('cb',E0,38,L,.9)
timp(E0,38,1.7); boom(E0,1.7); fx(CR+'fff_loose.wav',E0,1.3,.05,dur=3,fade=2.2)
for j,(p,dt) in enumerate([(86,0),(85,.16),(89,.3),(98,.55)]): cel(72.9+dt,p,1.4,.6-.04*j)
# ===== צ'לסטה ומקהלה
def midi(ev,prog,fn,gain):
    m=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000)); tr.append(mido.Message('program_change',program=prog)); q=[]
    for t,p,d,v in [(max(0,z[0]),*z[1:]) for z in ev]: q+=[(t,1,p,int(min(127,max(12,v*118)))),(t+d,0,p,0)]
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
f=int(.7*R); mix[-f:]*=np.linspace(1,0,f)[:,None]**1.3
mix=mix/np.sqrt((mix[int(69.5*R):int(73*R)]**2).mean())*.16; sf.write('music_raw.wav',mix.astype(np.float32),R)
e=[20*np.log10(np.sqrt((mix[int(t*R):int((t+2)*R)]**2).mean())+1e-9) for t in np.arange(0,TOT-2,2)]; print('עוצמה כל 2 שניות',np.round(e).astype(int))
