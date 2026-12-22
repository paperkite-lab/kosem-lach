import cv2,numpy as np,json,math,subprocess,sys
W,H,F=1080,1920,30; B='/home/claude/video3/b/'
SEG=json.load(open('/home/claude/video3/take2/seg.json')); CAP=json.load(open(B+'caps.json')); ROW=json.load(open(B+'rows.json'))
VT=sum(s[1] for s in SEG); INS=60; INA=2389; TT=int(105.6*F); SIG=100; LOGO=TT-VT-SIG-INS; TOT=VT+SIG+LOGO
only=[float(x) for x in sys.argv[1:]]   # פריימים לבדיקה
smap=np.zeros(VT,int); piece=np.zeros(VT,int)
for i,(s,n,t) in enumerate(SEG): smap[t:t+n]=np.arange(s,s+n); piece[t:t+n]=i
rgba=lambda p:cv2.imread(p,-1)
def pre(im): a=im[:,:,3]; return cv2.multiply(im[:,:,:3],cv2.merge([a]*3),scale=1/255),cv2.merge([255-a]*3)
capI=[pre(rgba(f'{B}c{i:02d}.png')) for i in range(len(CAP))]
LI=[cv2.imread(f'{B}li{k}{n}.png') for k,n in [(i,0) for i in range(6)]+[(5,1)]]; Z=1.6
bb=[]
for a,b in zip(LI,LI[1:]):
    y,x=np.where(cv2.absdiff(a,b).max(2)>6); bb.append((x.min()-3,x.max()+4,y.min()-3,y.max()+4))
SH=[cv2.imread(f'{B}sh{k}.png') for k in range(3)]; ENV=cv2.imread(B+'env.png'); tS=pre(rgba(B+'t_shirt.png')); tD=pre(rgba(B+'t_date.png'))
D='/home/claude/video3/el/'; TAB=cv2.imread(D+'table.png'); CARD=[rgba(f'{D}card{i}.png') for i in range(6)]
VO={(s,p):pre(rgba(f'{B}v{s}{p}.png')) for s in range(8) for p in(0,1)}
ease=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
def over(fr,L,y=0,al=1.):
    c,ia=L; h=c.shape[0]; r=fr[y:y+h]
    if al<1: c=cv2.convertScaleAbs(c,alpha=al); ia=cv2.convertScaleAbs(ia,alpha=al,beta=255*(1-al))
    fr[y:y+h]=cv2.add(cv2.multiply(r,ia,scale=1/255),c); return fr
def zoom(im,cx,cy,z,sc=1.,rot=0):
    if rot: M=cv2.getRotationMatrix2D((cx*sc,cy*sc),rot,z/sc); M[0,2]+=540-cx*sc; M[1,2]+=960-cy*sc
    else:
        cx=min(max(cx,540/z),1080-540/z); cy=min(max(cy,960/z),1920-960/z); M=np.float32([[z/sc,0,540-cx*z],[0,z/sc,960-cy*z]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if z/sc<.65 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# --- חי
ZK=[(0,1.0),(6.3,1.07),(13.3,1.0),(15.9,1.08),(18.45,1.0),(22.4,1.09),(27.05,1.0),(44.55,1.0),(46.9,1.09),(51.2,1.0),(56.95,1.0),(59.4,1.09),(67.7,1.0),(69.25,1.09),(71.1,1.02),(79.7,1.0),(84.5,1.08),(86.6,1.0),(87.95,1.1),(90.9,1.0),(92.35,1.07)]
def live(fr,t):
    z=1.;k0=0
    for a,b in ZK:
        if t>=a: z,k0=b,a
    z+=.012*min(3,t-k0)
    return zoom(fr,540,830,z)
# --- רשימה: (התחלה, סוף, שורה, זמן סימון)
LS=[(7.72,10.05,-1,0),(11.5,13.3,0,12.45),(28.9,31.1,1,29.85),(49.45,51.2,2,50.35),(62.7,64.8,3,63.65),(82.4,84.5,4,83.35)]
def lst(t,s):
    a,b,k,tc=s
    if k<0: z=1.0+.05*(t-a); return zoom(LI[0],540,900,z,Z)
    cur=LI[k]; 
    if t>=tc:
        cur=cur.copy(); x0,x1,y0,y1=bb[k]; x=int(x0+(x1-x0)*min(1,(t-tc)/.26)); cur[y0:y1,x0:x]=LI[k+1][y0:y1,x0:x]
    u=ease((t-a)/.9); cy=ROW[k][1]+ROW[k][3]/2+90
    return zoom(cur,540+16*u,880+(cy-880)*u,1.03+.2*u+.02*(t-a),Z)
def sig(n):
    t=n/F; cur=LI[5].copy(); x0,x1,y0,y1=bb[5]; ym=(y0+y1)//2
    for a,b,ts,d in((y0,ym,.25,.95),(ym,y1,1.25,.4)):
        x=int(x1-(x1-x0)*min(1,max(0,(t-ts)/d))); cur[a:b,x:x1]=LI[6][a:b,x:x1]
    return zoom(cur,540,1180-60*ease(t/2.2),1.28-.13*ease(t/3.3),Z)
# --- כרטיסים
CT=[31.2,33.36,35.46,37.5,39.42,41.95]; POS=[(500,800,-6),(590,850,5),(490,900,-3),(585,810,7),(500,870,-7),(560,850,2)]; CA,CB=31.1,44.55
def put(fr,c,cx,cy,ang,s,lift):
    M=cv2.getRotationMatrix2D((380,520),ang,s); M[0,2]+=cx-380; M[1,2]+=cy-520; M2=M.copy(); M2[0,2]+=6+lift*70; M2[1,2]+=14+lift*110
    q=cv2.resize(c[:,:,3],None,fx=.25,fy=.25); A=M2.copy(); A[:,2]*=.25; sh=cv2.warpAffine(q,A,(W//4,H//4)); k=int(5+lift*22)|1
    sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),k/2),(W,H)); fr=cv2.multiply(fr,cv2.merge([255-(sh*(.62-.3*lift)).astype(np.uint8)]*3),scale=1/255)
    w=cv2.warpAffine(c,M,(W,H)); m=cv2.merge([w[:,:,3]]*3); return cv2.add(cv2.multiply(fr,255-m,scale=1/255),cv2.multiply(w[:,:,:3],m,scale=1/255))
BASE=[TAB]
for c,(x,y,r) in zip(CARD,POS): BASE.append(put(BASE[-1].copy(),c,x,y,r,1,0))
def cards(t):
    i=sum(t>=c for c in CT)-1
    if i<0: fr=TAB
    else:
        u=min(1,(t-CT[i])/.36); fr=BASE[i+1]
        if u<1: e=1-(1-u)**3; x,y,r=POS[i]; sd=1 if i%2 else -1; fr=put(BASE[i].copy(),CARD[i],x+sd*820*(1-e),y+640*(1-e),r+sd*34*(1-e),1+.32*(1-e),1-e)
    z=1.03+.05*((t-CA)/(CB-CA)); 
    if i==5: z+=.13*ease((t-43.3)/1.0)
    j=t-(CT[i] if i>=0 else 0)-.3; dy=6*math.sin(j*70)*(1-j/.14) if i>=0 and 0<j<.14 else 0
    return zoom(fr,540,850+dy,z)
# --- קלטת
VA,VB=52.55,56.98; rng=np.random.default_rng(4); NS=[cv2.resize(rng.integers(0,64,(960,540),np.uint8),(W,H),interpolation=cv2.INTER_NEAREST) for _ in range(8)]
SC=np.full((H,W,3),255,np.uint8); SC[::4]=205; SC[1::4]=226; yy=np.arange(H); LUT=np.clip(np.arange(256)*.88+20,0,255).astype(np.uint8)
def vhs(fr,t,n):
    u=t-VA; sm=cv2.resize(cv2.resize(fr,(400,1920),interpolation=cv2.INTER_AREA),(W,H)); b,g,r=cv2.split(sm); fr=cv2.LUT(cv2.merge([np.roll(b,-7,1),g,np.roll(r,7,1)]),LUT)
    hsv=cv2.cvtColor(fr,cv2.COLOR_BGR2HSV); hsv[:,:,1]=cv2.convertScaleAbs(hsv[:,:,1],alpha=1.25); fr=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR); fr=cv2.add(fr,(0,6,16,0))
    fr=over(fr,VO[int(u),1 if u%1<.65 else 0]); fr=cv2.subtract(cv2.add(fr,cv2.merge([NS[n%8]]*3)),(24,24,24,0)); fr=cv2.multiply(fr,SC,scale=1/255)
    k=max(0,1-u/.4) if u<.4 else max(0,(t-VB+.3)/.3)
    by=int(H*1.15-((u+1)*420)%(H*1.35)); dx=np.round(1.5*np.sin(yy/31+t*9)).astype(np.float32); bd=np.abs(yy-by)<44; dx[bd]+=rng.normal(0,24,bd.sum()); dx+=k*70*np.sin(yy/60+t*40)
    fr=cv2.remap(fr,(np.arange(W)[None]+dx[:,None]).astype(np.float32),np.repeat(((yy+int(k*k*600))%H)[:,None],W,1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    a,b_=max(0,by-44),min(H,by+44)
    if b_>a: q=cv2.resize(rng.integers(0,255,((b_-a+3)//4,W//12),np.uint8),(W,b_-a),interpolation=cv2.INTER_NEAREST); q=cv2.threshold(q,190,150,cv2.THRESH_TOZERO)[1]; fr[a:b_]=cv2.add(fr[a:b_],cv2.merge([q//2]*3))
    return fr
def env(t):
    u=ease((t-65.0)/1.7); return zoom(ENV,540,930+20*u,1.04+1.0*u+.03*(t-64.8))
blur=cv2.GaussianBlur(SH[2],(0,0),26)
def shirt(t):
    if t<4: return zoom(blur,540,800,1.25+.12*(t-2.2))
    k=(t>=72.95)+(t>=74.4); fr=SH[k]; pop=0
    for tt in(72.95,74.4):
        if 0<=t-tt<.18: pop=.035*math.sin((t-tt)/.18*math.pi)
    fr=over(zoom(fr,540,880,1.0+.012*(t-72.7)+pop),tS)
    if t>76.9:
        d=ease((t-76.9)/.5); fr=cv2.convertScaleAbs(fr,alpha=1-.66*d)
        w=min(1,max(0,(t-77.5)/1.1))
        if w>0: c,ia=tD; x=int(1000-920*w); fr[:,x:]=cv2.add(cv2.multiply(fr[:,x:],ia[:,x:],scale=1/255),c[:,x:])
    return fr
def capt(fr,t,paper,dy=0):
    for i,(a,b,_) in enumerate(CAP):
        if a-.03<=t<b:
            u=min(1,(t-a+.03)/.1); y=1300+int(16*(1-u)) if not paper else 1350+dy+int(16*(1-u)); return over(fr,capI[i],y,max(.3,u))
    return fr
def frame(n,src):
    t=n/F
    if n>=VT: return sig(n-VT) if n<VT+SIG else None
    paper=False
    for s in LS:
        if s[0]<=t<s[1]: return lst(t,s) if s[2]>=0 else capt(lst(t,s),t,True)
    if CA<=t<CB: return capt(cards(t),t,True,120)
    if 2.25<=t<3.12 or 72.7<=t<79.7: return capt(shirt(t),t,True)
    if 64.8<=t<67.72: return capt(env(t),t,True)
    fr=live(src(n),t)
    if VA<=t<VB: fr=vhs(fr,t,n)
    return capt(fr.copy(),t,False)
if only:
    cap=cv2.VideoCapture('/home/claude/video3/take2/v30.mp4')
    def src(n): cap.set(cv2.CAP_PROP_POS_FRAMES,int(smap[n])); return cap.read()[1]
    ims=[cv2.resize(frame(int(t*F),src),(270,480)) for t in only]; R=[]
    for i in range(0,len(ims),9): q=ims[i:i+9]; q+=[np.zeros((480,270,3),np.uint8)]*(9-len(q)); R.append(np.hstack(q))
    cv2.imwrite(B+'test.jpg',np.vstack(R)); sys.exit()
rd=subprocess.Popen(['ffmpeg','-v','error','-i','/home/claude/video3/take2/v30.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=1<<24); pos=-1; last=None
def src(n):
    global pos,last
    while pos<smap[n]: last=np.frombuffer(rd.stdout.read(W*H*3),np.uint8).reshape(H,W,3); pos+=1
    return last
lg=cv2.VideoCapture(B+'logo.mp4')
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',B+'pic.mp4'],stdin=subprocess.PIPE)
prev=None
rg=np.random.default_rng(8); K=150; an=rg.uniform(0,2*np.pi,K); sp=rg.uniform(120,980,K); px=540+rg.uniform(-400,400,K); py=770+rg.uniform(-60,60,K); sz=rg.uniform(5,19,K); lf=rg.uniform(.7,2.1,K); ph=rg.uniform(0,6.28,K)
def burst(base,k):
    t=k/F; pop=.07*math.exp(-t*7); fr=zoom(base,540,790,1.0+.045*(t/2)+pop); L=np.zeros((H,W,3),np.uint8)
    for i in range(K):
        if t>lf[i]: continue
        q=(1-math.exp(-2.6*t))/2.6; x=px[i]+math.cos(an[i])*sp[i]*q*1.5; y=py[i]+math.sin(an[i])*sp[i]*q*1.5+60*t*t; a=(1-t/lf[i])*(.65+.35*math.sin(ph[i]+t*13)); z=sz[i]*(.6+.6*a); c=tuple(int(v*a) for v in((110,205,255) if i%3 else (200,240,255)))
        pts=np.array([[x+math.cos(j*math.pi/4+.2*ph[i])*(z if j%2==0 else z*.24),y+math.sin(j*math.pi/4+.2*ph[i])*(z if j%2==0 else z*.24)] for j in range(8)]); cv2.fillPoly(L,[np.round(pts*16).astype(np.int32)],c,cv2.LINE_AA,4)
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),7),(W,H)); fr=cv2.add(cv2.add(fr,L),cv2.convertScaleAbs(g,alpha=2.2))
    e=math.exp(-t*4.2); 
    if e>.03: fr=cv2.add(fr,cv2.convertScaleAbs(GL,alpha=.85*e))
    return fr
yy_,xx_=np.mgrid[0:H,0:W]; GL=np.exp(-(((xx_-540)/520.)**2+((yy_-770)/330.)**2)); GL=(GL[:,:,None]*np.array([95,175,235])).astype(np.uint8)
for n in range(VT+SIG+LOGO):
    fr=frame(n,src)
    if fr is None:
        fr=lg.read()[1]; j=n-VT-SIG
        if j<10: fr=cv2.addWeighted(prev,1-(j+1)/11,fr,(j+1)/11,0)
    elif n<VT+SIG: prev=fr
    wr.stdin.write(np.ascontiguousarray(fr).tobytes())
    if n==INA:
        for k in range(INS): wr.stdin.write(burst(fr,k).tobytes())
wr.stdin.close(); wr.wait(); rd.kill(); print('frames',TOT,TOT/F)
