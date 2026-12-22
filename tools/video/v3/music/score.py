from smp import *; import mido,subprocess,scipy.io.wavfile as w,sys
VT=94.3667; TOT=VT+2.2+4.0; N=int(TOT*R); BUS={k:np.zeros((N,2),np.float32) for k in('st','ww','br','pc','hp')}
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
def cel(t,p,d=.9,v=.6):
    for q in (p if isinstance(p,(list,tuple)) else [p]): CEL.append((t+rng.uniform(-.006,.006),q,d,v))
# ---- לוח זמנים: (שם, התחלה, סוף, תיבות)
SEC=dict(A=(2.0,11.5,9),B=(11.5,28.9,16),C=(28.9,44.55,16),D=(44.55,52.55,8),V=(52.55,56.98,4),P=(56.98,62.7,6),S=(62.7,72.7,10),X=(72.7,77.5,5),Y=(77.5,82.4,5),W=(82.4,94.2,12),Z=(94.2,97.2,3))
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

# ===== A: פתיחה. צ'לסטה לבדה, רעד כינורות, נצנוץ
whoosh(2.15,.42); u=U('A')
n('vtr',1.95,[86,81],4.2,.2,.5); n('vtr',T('A',4),[85,81],T('A',8)-T('A',4),.24,.6)
cmel('A',0,TH1,12,.74); swirl('A',4,H1[4:8],.24,0); n('cb',T('A',0),38,u*11,.28,.4); n('cb',T('A',4),45,u*11,.3,.3); n('vatr',T('A',2),[56+6,65],u*5.8,.2)
for i in(3,7): gliss(T('A',i,1),T('A',i,2.8),62,98,.24)
gliss(T('A',8),T('A',8,2.7),50,93,.4); run(T('A',8,.6),T('A',9)-.03,69,93,.42); swell(11.5,.32); roll(T('A',8),11.5,38,.4)
# ===== B: קרן יער ראשונה, ואלס על פריטה. נשאר מקום לדיבור
timp(11.5,38,.42); waltz('B',0,H1+H2,.46); mel('horn','B',0,TH1,-12,.5,.97); pad('B',4,H1[4:],.24)
swirl('B',0,H1[:4],.2,12)
mel('cl','B',8,TH2,-12,.44,.97); mel('fl','B',12,TH2[4:],0,.34,.95); pad('B',8,H2,.27); swirl('B',12,H2[4:],.2,12)
for i in(3,7,11): run(T('B',i,1),T('B',i+1)-.04,74,98 if i!=7 else 93,.3,('fst',)); 
gliss(T('B',7,.5),T('B',7,2.8),50,86,.3); n('vtr',T('B',11),[80,76],u*3,.2,.8)
run(T('B',15,.3),28.87,62,93,.5,('vsp','fst')); swell(28.9,.32); whoosh(28.9,.3)
# ===== C: היכרות עם הפנים. שובב, תזמור משתנה, כל תמונה מקבלת מענה
timp(28.9,45,.4); waltz('C',0,H2[:2]+H1[:4]+H2[4:8]+H1[4:8]+H1[:2],.5)
mel('bn','C',0,TH2[:2],-24,.46); 
C=[31.2+.3,33.36+.3,35.46+.3,37.5+.3,39.42+.3,41.95+.3]
mel('ob','C',2,TH1[:4],0,.44); mel('horn','C',6,TH2[4:8],-12,.52); cmel('C',10,TH1[4:8],12,.55); mel('v1','C',10,TH1[4:8],0,.42); pad('C',2,H1[:4]+H2[4:8]+H1[4:8],.27)
for i,t in enumerate(C):
    n('harp',t,[62,69,74,81],1.5,.34); n('gl',t,[86,93][i%2],1.5,.22); run(t-.34,t-.02,[74,69,74,62,69,62][i],[93,88,98,86,91,86][i],.3,('fst','pic') if i%2 else ('vsp',)); 
n('tb',C[3],[50,57],1.6,.3); n('tu',C[3],38,1.6,.3); timp(C[3],38,.36); n('cl',C[4],[50,56],1.4,.42); n('bn',C[4],44,1.4,.45)     # דמבלדור, סנייפ
mel('v1','C',14,TH1[:2],0,.42); gliss(T('C',14),T('C',15,2.8),50,93,.3); 
# ===== D: חם ועצור
pad('D',0,H1[4:8]+H2[4:8],.36,('va','vc','v1')); mel('fl','D',0,TH1[4:8],0,.38); mel('horn','D',4,TH2[4:8],-12,.4); swirl('D',4,H2[4:8],.2,12)
for i in range(8): n('bpz',T('D',i),(H1[4:8]+H2[4:8])[i][0]-12,.8,.4)
timp(49.5,38,.3); gliss(50.3,51.9,45,81,.26)
# ===== V: קטע הקלטת (יעבור סינון של רמקול ישן)
waltz('V',0,[H1[0],H1[1],H1[4],H1[7]],.6); mel('v1','V',0,[TH1[0],TH1[1],TH1[6],TH1[7]],0,.66); mel('cl','V',0,[TH1[0],TH1[1],TH1[6],TH1[7]],-12,.5)
# ===== P: פיבס. שובבות של בסון, פיקולו ופריטה
PV=[[(0,50,.5),(.5,53,.5),(1,57,.5),(1.5,56,.5),(2,53,1)],[(0,51,.5),(.5,55,.5),(1,58,.5),(1.5,57,.5),(2,49,1)]]
for i in range(6):
    b=PV[i%2]
    for q,p,d in b: n('bn',T('P',i,q),p,d*U('P')*.6,.55); n('cpz',T('P',i,q),p,.3,.45)
    n('vpz',T('P',i,1),[74,77],.3,.4); n('vpz',T('P',i,2),[73,76],.3,.4)
    if i%2: run(T('P',i,1.4),T('P',i,2.6),98,81,.34,('fst','pic'))
n('cl',T('P',4),[62,65],U('P')*5.6,.3,.5); swell(62.7,.26)
# ===== S: מסתורין. צ'לסטה, נבל, אקורדים זרים
HS=[(50,[62,65,69]),(54,[61,66,69]),(50,[62,65,69]),(56,[63,68,71]),(55,[62,67,70]),(49,[61,64,68]),(50,[62,65,69]),(54,[61,66,69]),(51,[63,66,70]),(57,[61,64,69])]
MS=[[(0,81,2),(2,77,1)],[(0,78,3)],[(0,81,1.5),(1.5,80,.5),(2,77,1)],[(0,75,3)],[(0,79,1),(1,82,1),(2,86,1)],[(0,85,2),(2,80,1)],[(0,81,2),(2,74,1)],[(0,78,3)],[(0,75,1),(1,78,1),(2,82,1)],[(0,81,3)]]
pad('S',0,HS,.3,('vatr','vc','vtr')); cmel('S',0,MS,12,.6)
for i,(bs,ch) in enumerate(HS):
    for j,p in enumerate([bs,ch[0],ch[1],ch[2],ch[0]+12,ch[1]+12]): n('harp',T('S',i,j*.5),p,1.3,.3)
timp(62.75,38,.3); whoosh(66.2,.42); mel('horn','S',4,[MS[4],MS[5],MS[6],MS[7]],-12,.4)
# ===== X: בנייה לקראת התאריך
u=U('X'); HX=[(50,[62,65,69]),(51,[63,66,70]),(52,[64,67,70]),(54,[66,69,72]),(57,[61,64,70])]
timp(72.95,38,.5); timp(74.4,45,.55)
for i,(bs,ch) in enumerate(HX):
    n('cb',T('X',i),bs-12,3*u,.4+.09*i); n('vc',T('X',i),bs,3*u,.4+.09*i); n('vtr',T('X',i),[c+12 for c in ch],3*u,.26+.12*i); n('vatr',T('X',i),ch,3*u,.26+.1*i)
    for j in range(6): n('vasp',T('X',i,j*.5),[bs+12,bs+15,bs+19][j%3],.2,.34+.09*i); n('cpz',T('X',i,j*.5),bs,.2,.3+.06*i)
    n('horn',T('X',i),ch[0]-0,3*u,.3+.1*i,.5)
n('gl',72.95,[86,98],1.5,.26); n('gl',74.4,[88,100],1.5,.28)
n('tb',T('X',3),[54,57],6*u,.42,1.0); roll(75.3,77.5,45,.9); swell(77.5,.75,'4_fff_long'); run(76.75,77.48,69,98,.7,('vsp','fst','pic')); gliss(76.6,77.45,50,98,.4)
# ===== Y: התאריך נחשף. קרנות בעוצמה
u=U('Y'); timp(77.52,38,1.); fx(CR+'ff_loose.wav',77.52,.55,.05,dur=4,fade=2.5); whoosh(77.7,.4)
HY=[H1[0],H1[5],(51,[63,67,70]),(57,[61,64,67]),H1[7]]; MY=[[(0,74,1.5),(1.5,73,.5),(2,77,1)],[(0,81,2),(2,80,1)],[(0,79,1.5),(1.5,75,.5),(2,73,1)],[(0,76,1.5),(1.5,74,.5),(2,73,1)],[(0,74,3)]]
for i,b in enumerate(MY):
    v=[.95,.86,.7,.5,.4][i]
    for q,p,d in b:
        for det in(-.04,.04): n('horn',T('Y',i,q),p-12,d*u,v*.8,det=det)
        n('v1',T('Y',i,q),p+12 if i<3 else p,d*u,v*.62)
    bs,ch=HY[i]; n('cb',T('Y',i),bs-12,3*u,v*.7); n('vc',T('Y',i),bs,3*u,v*.7); n('va',T('Y',i),ch,3*u,v*.5)
    if i<2: n('tb',T('Y',i),[bs,bs+7],3*u,.6); n('tu',T('Y',i),bs-12,3*u,.6)
for i in range(2): 
    for j in range(6): n('harp',T('Y',i,j*.5),[62,65,69,74,77,81][j]+12*(i),1.,.36)
# ===== W: בפעם הראשונה בהוגוורטס. חום, ואז עלייה
HW=H1[4:8]+[(58,[62,65,70]),(53,[60,65,69]),(55,[62,67,70]),(57,[61,64,69])]+[(50,[62,65,69]),(56,[62,65,71]),(55,[62,64,70]),(57,[61,64,67])]
timp(82.45,38,.35); pad('W',0,HW,.36,('va','vc','v1')); 
for i,(bs,ch) in enumerate(HW):
    n('bpz',T('W',i),bs-12 if bs<56 else bs-24,.9,.42)
    for j,p in enumerate([ch[0],ch[1],ch[2],ch[0]+12,ch[2],ch[1]]): n('harp',T('W',i,j*.5),p,1.1,.26+.012*i)
mel('cl','W',0,TH1[4:8],-12,.42)
MW=[[(0,74,1),(1,77,1),(2,82,1)],[(0,81,2),(2,77,1)],[(0,79,1.5),(1.5,77,.5),(2,82,1)],[(0,81,3)],[(0,86,1.5),(1.5,85,.5),(2,89,1)],[(0,86,2),(2,83,1)],[(0,82,1.5),(1.5,79,.5),(2,76,1)],[(0,79,1),(1,76,1),(2,81,1)]]
mel('v1','W',4,MW,0,.56,1.,cres=.4); mel('horn','W',4,MW,-12,.42,1.); cmel('W',8,MW[4:],0,.45); swirl('W',4,HW[4:8],.2,12)
for a,b in((T('W',3,1),T('W',4)-.03),(T('W',7,1),T('W',8)-.03)): run(a,b,69,93,.4,('vsp','fst'))
whoosh(87.95,.34); roll(92.3,94.2,45,.75); swell(94.2,.6,'4_fff_long'); run(93.4,94.17,62,98,.62,('vsp','fst','pic')); n('vtr',T('W',11),[88,85],3*U('W'),.3,1.)
# ===== Z: שיא וסיום על הלוגו
u=U('Z'); timp(94.22,38,1.); fx(CR+'ff_loose.wav',94.22,.5,.05,dur=3.5,fade=2.)
HZ=[(50,[62,65,69]),(58,[62,65,70]),(57,[61,64,67])]; MZ=[[(0,74,1.5),(1.5,73,.5),(2,77,1)],[(0,82,2),(2,81,1)],[(0,79,1),(1,76,1),(2,73,1)]]
for i,b in enumerate(MZ):
    for q,p,d in b:
        for det in(-.04,.04): n('horn',T('Z',i,q),p-12,d*u,.82,det=det)
        n('v1',T('Z',i,q),p+12,d*u,.7); n('tp',T('Z',i,q),p,d*u,.36)
        cel(T('Z',i,q),p+12,.9,.6)
    bs,ch=HZ[i]; n('cb',T('Z',i),(bs-12 if bs<56 else bs-24),3*u,.7); n('vc',T('Z',i),bs-(12 if bs>56 else 0),3*u,.75); n('va',T('Z',i),ch,3*u,.55); n('tb',T('Z',i),[bs-(12 if bs>56 else 0),ch[0]-5 if i==9 else ch[0]-12],3*u,.55); n('tu',T('Z',i),bs-12-(12 if bs>56 else 0),3*u,.5)
    CHO+= [(T('Z',i),p,3*u,.6) for p in ch]
    for q in(1,2): timp(T('Z',i,q),38 if i<2 else 45,.4)
roll(96.2,97.2,45,.8); run(96.45,97.17,69,98,.62,('vsp','fst','pic')); gliss(96.3,97.15,50,98,.45); swell(97.2,.6,'2_cresc')
E0=97.2; L=2.5   # אקורד סיום: רה מז'ור
for ins,ps,v in(('cb',[38],.75),('vc',[50,57],.8),('va',[62,66],.7),('v1',[69,74,86],.66),('horn',[62,66,69],.72),('horn',[57],.7),('tb',[50,57],.6),('tu',[38],.6),('tp',[74],.36),('fl',[86,90],.4)): n(ins,E0,ps,L,v,-.7,hum=.006)
CHO+=[(E0,p,L,.62) for p in(62,66,69,74)]
timp(E0,38,1.1); fx(CR+'ff_loose.wav',E0,.6,.05,dur=3.3,fade=2.6); whoosh(97.9,.5); cel(E0,[86,90,93,98],2.5,.6); n('gl',E0+.02,[86,98],2.5,.32)
for j,p in enumerate([74,78,81,86,90,93,98]): cel(97.75+j*.11,p,1.6,.5-.03*j); n('gl',97.75+j*.11,p+12 if p<92 else p,1.5,.14)

# ===== צ'לסטה ומקהלה
def midi(ev,prog,fn,gain):
    m=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000)); tr.append(mido.Message('program_change',program=prog)); q=[]
    for t,p,d,v in ev: q+=[(t,1,p,int(min(127,max(12,v*118)))),(t+d,0,p,0)]
    q.sort(key=lambda z:(z[0],z[1])); c=0
    for t,o,p,v in q: k=int(round(t*1000)); tr.append(mido.Message('note_on',note=p,velocity=v,time=k-c)); c=k
    m.save(fn+'.mid'); subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g',str(gain),'-r','48000','-F',fn+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',fn+'.mid'],check=True,capture_output=True)
    x,_=sf.read(fn+'.wav',always_2d=True); y=np.zeros((N,2),np.float32); y[:min(N,len(x))]=x[:N]; return y
BUS['hp']+=midi(CEL,8,'cel',.55); BUS['br']+=midi(CHO,52,'cho',.32)*.8
# ===== אולם
def ir(rt,pre,seed):
    q=np.random.default_rng(seed); L=int(rt*1.25*R); t=np.arange(L)/R; o=np.zeros((L+int(pre*R),2))
    for lo,hi,k in((120,500,1.1),(500,2000,1.),(2000,5000,.72),(5000,11000,.42)):
        s=butter(2,[lo,hi],'band',fs=R,output='sos')
        for c in(0,1): o[int(pre*R):,c]+=sosfilt(s,q.normal(size=L))*np.exp(-6.9*t/(rt*k))
    return o/np.sqrt((o**2).sum(0))
IR=ir(2.3,.028,1); mix=np.zeros((N,2))
for k,(dry,wet) in dict(st=(.8,.42),ww=(.75,.5),br=(.62,.62),pc=(.8,.4),hp=(.85,.42)).items():
    x=BUS[k].astype(float); mix+=dry*x
    for c in(0,1): mix[:,c]+=wet*fftconvolve(x[:,c],IR[:,c])[:N]
    print(k,'RMS',round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'שיא',round(float(np.abs(x).max()),2))
f=int(.5*R); mix[-f:]*=np.linspace(1,0,f)[:,None]**1.3
mix=mix/np.abs(mix).max()*.8; sf.write('music_raw.wav',mix.astype(np.float32),R)
e=[20*np.log10(np.sqrt((mix[int(t*R):int((t+2)*R)]**2).mean())+1e-9) for t in np.arange(0,TOT-2,2)]; print('עוצמה כל 2 שניות',np.round(e).astype(int))
