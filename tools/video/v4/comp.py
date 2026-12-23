import cv2,numpy as np,json,math,subprocess,sys
W,H,F=1080,1920,30; B='/home/claude/video4/b/'; SEG=json.load(open('seg.json')); CAP=json.load(open('caps.json'))
VT=sum(s[1]+s[2] for s in SEG); LOGO=190; YC=800
smap=np.zeros(VT,int)
for i,(s,n,k,t) in enumerate(SEG):
    smap[t:t+n+k]=np.arange(s,s+n+k)
    if i+1<len(SEG): h=k//2; s2=SEG[i+1][0]; smap[t+n+k-h:t+n+k]=np.arange(s2-h,s2)
smap=np.clip(smap,0,1070)
fc=np.fromfile('/dev/null',np.uint8)
cap=cv2.VideoCapture('v30.mp4'); FACE=[]
want=set(smap.tolist()); i=0
while True:
    ok,f=cap.read()
    if not ok: break
    FACE.append(cv2.imencode('.jpg',f,[1,96])[1] if i in want else None); i+=1
face=lambda n:cv2.imdecode(FACE[min(smap[min(n,VT-1)],len(FACE)-1)],1)
rd=lambda p:cv2.imread(B+p,-1)
def pre(im): a=cv2.merge([im[:,:,3]]*3); return cv2.merge([cv2.multiply(im[:,:,:3],a,scale=1/255),im[:,:,3]])
PC={k:pre(rd(f'p_{k}.png')) for k in 'castle owl train cauld broom candle l0 l1 l2 l3 bot blank black'.split()}
TP=[pre(rd(f'tape{k}.png')) for k in range(3)]; SC=[pre(rd(f'sc{k}.png')) for k in(0,1)]; WR={k:pre(rd(f'w_{k}.png')) for k in('yours','follow','check','q')}
BG=cv2.imread(B+'bg.png')[:,:,:3]; CR=pre(rd('cr.png')); capI=[pre(rd(f'c{i:02d}.png')) for i in range(len(CAP))]
# ---- קטעי הסדרה: (קובץ, התחלה, משך על הציר, מהירות, היסט אופקי, הבהרה)
MI='fps=24,setpts=PTS*2,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,'
def clip(f,a,dur,sp,off,gam=1.,sat=1.,mi=0):
    p=subprocess.run(f'ffmpeg -v error -ss {a} -t {dur*sp+(.1 if not mi else .0)} -i {f}.mp4 -vf "{MI if mi else ""}fps=30,crop=1457:949:{230+int(off*2096)}:113,scale=1075:700:flags=lanczos,setsar=1" -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout
    x=np.frombuffer(p,np.uint8).reshape(-1,700,1075,3); bk=7 if gam>1.3 else 2; L=np.clip(255*(np.clip(np.arange(256)-bk,0,255)/(255-bk))**(1/gam),0,255).astype(np.uint8); o=[]
    for j in range(round(dur*F)):
        im=cv2.LUT(x[min(int(j*(1 if mi else sp)),len(x)-1)],L)
        if sat!=1: h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h[:,:,1]=cv2.convertScaleAbs(h[:,:,1],alpha=sat); im=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
        o.append(im)
    return o
CL={2:clip('r2',94.72,1.2,.62,.12,1.62,1.12)+clip('r2',93.86,.76,1,.11,1.58,1.12)+clip('r2',95.57,1.25,.5,.15,1.5,1.12,1),
    4:clip('r1',8.80,.5,1,.15,1.1)+clip('r1',10.95,1.3,1,.09,1.18)+clip('r1',14.05,1.5,.86,.02,1.12),
    6:clip('r1',17.57,1.52,1,.06,1.12)+clip('r1',19.17,1.1,1,.08,1.1)+clip('r1',23.27,1.6,1,.10,1.1)}
LAND={2:5.90,4:10.28,6:14.98,8:20.12}; SNIP={2:4.50,4:4.80,6:5.08,8:5.42}; LAB={2:'l0',4:'l1',6:'l2',8:'l3'}
FIX={-1:'candle',0:'castle',1:'castle',3:'owl',5:'train',7:'cauld',9:'broom',10:'blank',11:'candle',12:'blank',13:'owl',14:'train'}
DK={k:np.dstack([cv2.convertScaleAbs(v[:,:,:3],alpha=.42),v[:,:,3]]) for k,v in PC.items()}
MK=np.zeros((700,1075),np.uint8); cv2.rectangle(MK,(20,0),(1054,699),255,-1); cv2.rectangle(MK,(0,20),(1074,679),255,-1)
for x,y in((20,20),(1054,20),(20,679),(1054,679)): cv2.circle(MK,(x,y),20,255,-1)
MK3=cv2.merge([MK]*3)
def filled(img):   # פריים עם תוכן חי
    p=PC['black'].copy(); r=p[50:750,87:1162]; r[:,:,:3]=cv2.multiply(img,MK3,scale=1/255); return p
ease=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u))); eo=lambda u:1-(1-min(1,max(0,u)))**3
# ---- מצלמה: (זמן, חריץ, זום, סיבוב) בתוך כל קטע רצועה
Z0=4.2; Z1=1.07
SCN=[(3.72,5.93,[(3.72,0,Z0,0),(4.14,0,1.0,0),(5.48,8,.92,0),(5.55,8,.92,0),(5.93,2,Z1,-1.2)]),
     (5.93,9.03,[(5.90,2,Z1,-1.2),(7.02,2,Z1+.03,-.8),(7.12,2,Z1+.12,.3),(8.97,2,Z1+.2,.9)]),
     (10.25,13.53,[(10.25,3.6,Z1,1),(10.5,4,Z1,1.),(13.47,4,Z1+.12,-.6)]),
     (14.95,19.13,[(14.95,5.6,Z1,-1),(15.2,6,Z1,-1),(17.55,6,Z1+.08,.4),(17.7,6,Z1+.14,.6),(19.07,6,Z1+.24,.9)]),
     (20.08,22.83,[(20.08,7.6,Z1,1),(20.35,8,Z1,.8),(22.72,8,Z1+.14,-.5)]),
     (26.62,29.20,[(26.62,9,Z0,0),(27.08,9,1.0,0),(27.40,5.6,.5,3),(27.82,5.2,.47,1.5),(28.10,10,Z1,0),(29.08,10,Z1+.1,0)]),
     (30.92,35.93,[(30.92,3.35,.49,-2),(33.25,3.85,.52,1.5),(33.62,12,Z1,0),(35.48,12,Z1+.08,0),(35.90,12,Z0,0)])]
EX=[(8.56,9.03,3),(13.06,13.53,5),(18.64,19.13,7),(22.36,22.83,9),(28.76,29.20,11)]  # חזרה אליו: הרצועה מתקדמת פריים והמצלמה נכנסת
def cam(t,K):
    for a,b,sl in EX:
        if a<=t<=b+.05 and K[0][0]<a:
            c,z,ro=cam0(a-1e-4,K); u=(t-a)/(b-a); return c+(sl-c)*ease(u/.62),math.exp(math.log(z)+(math.log(Z0)-math.log(z))*ease((u-.34)/.66)),ro*(1-ease(u/.4))
    return cam0(t,K)
def cam0(t,K):
    for (a,*p),(b,*q) in zip(K,K[1:]):
        if t<=b:
            u=ease((t-a)/(b-a)); z=math.exp(math.log(p[1])*(1-u)+math.log(q[1])*u); return p[0]+(q[0]-p[0])*u,z,p[2]+(q[2]-p[2])*u
    return K[-1][1:]
def scr(cm,x,y): # יחידות רצועה למסך
    c,z,r=cm; a=math.radians(r); x,y=z*x,z*(y-c*640); return 540+x*math.cos(a)-y*math.sin(a),YC+x*math.sin(a)+y*math.cos(a)
def blit(fr,im,cm,x,y,rot=0,s=1.,sh=0,hot=None,al=1.):
    h,w=im.shape[:2]; hx,hy=hot or (w/2,h/2); sx,sy=scr(cm,x,y); k=cm[1]*s/1.25; M=cv2.getRotationMatrix2D((hx,hy),-(cm[2]+rot),k); M[0,2]+=sx-hx; M[1,2]+=sy-hy
    c=cv2.transform(np.float32([[[0,0],[w,0],[0,h],[w,h]]]),M)[0]; x0,y0=np.floor(c.min(0)).astype(int); x1,y1=np.ceil(c.max(0)).astype(int); x0,y0=max(0,x0),max(0,y0); x1,y1=min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0: return
    M[0,2]-=x0; M[1,2]-=y0; q=cv2.warpAffine(im,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR)
    if al<1: q=cv2.convertScaleAbs(q,alpha=al)
    r=fr[y0:y1,x0:x1]; ia=cv2.merge([255-q[:,:,3]]*3); r[:]=cv2.add(cv2.multiply(r,ia,scale=1/255),q[:,:,:3])
def wipe(im,u): # כתיבה מימין לשמאל
    if u>=1: return im
    o=im.copy(); x=int(1165-(1165-85)*max(0,u)); o[:,:x]=0; return o
def wipeL(im,u):
    if u>=1: return im
    o=im.copy(); o[:,int(830+400*max(0,u)):]=0; return o
def live_in(fr,im,cm,al=1.):
    c,z,r=cm; fw,fh=860*z,560*z; sy=YC+(FS-c)*640*z; k=max(1.,0) if fw>=1080 else fw/1080
    M=np.float32([[k,0,540-540*k],[0,k,sy-805*k+(5 if k==1 else 0)*0]]); 
    if k==1.: M[1,2]=sy-YC
    q=cv2.warpAffine(im,M,(W,H)); x0,x1=max(0,int(540-fw/2)),min(W,int(540+fw/2)); y0,y1=max(0,int(sy-fh/2)),min(H,int(sy+fh/2))
    if y1<=y0: return
    m=np.zeros((y1-y0,x1-x0),np.uint8); rr=int(16*z); a,b=int(540-fw/2)-x0,int(sy-fh/2)-y0; A,B_=int(540+fw/2)-x0,int(sy+fh/2)-y0
    cv2.rectangle(m,(a+rr,b),(A-rr,B_),255,-1); cv2.rectangle(m,(a,b+rr),(A,B_-rr),255,-1)
    for X in(a+rr,A-rr):
        for Y in(b+rr,B_-rr): cv2.circle(m,(X,Y),rr,255,-1,cv2.LINE_AA)
    if al<1: m=cv2.convertScaleAbs(m,alpha=al)
    m=cv2.merge([m]*3); rg=fr[y0:y1,x0:x1]; rg[:]=cv2.add(cv2.multiply(rg,255-m,scale=1/255),cv2.multiply(q[y0:y1,x0:x1],m,scale=1/255))
FS=0; rng=np.random.default_rng(2)
def strip(t,K,n):
    global FS
    c,z,r=cam(t,K); jx=1.3*math.sin(t*23)+.8*math.sin(t*41); 
    for tl in LAND.values():
        j=t-tl-.18
        if 0<j<.16: c+=.018*math.sin(j*60)*(1-j/.16)
    cm=(c+jx*.0008,z,r); fr=cv2.convertScaleAbs(BG,alpha=.86) if z<.7 else BG.copy()
    # צל
    d=abs(cam(t+.017,K)[0]-cam(t-.017,K)[0])*640*z
    L=int(c-2.2/z)-1; R_=int(c+2.6/z)+2; late=[]
    p1=scr(cm,-500,L*640-320); p2=scr(cm,500,L*640-320); p3=scr(cm,500,R_*640+320); p4=scr(cm,-500,R_*640+320)
    sh=np.full((H//8,W//8),255,np.uint8); cv2.fillPoly(sh,[(np.array([p1,p2,p3,p4])/8+[2,4]).astype(np.int32)],120); sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),4),(W,H)); fr=cv2.multiply(fr,cv2.merge([sh]*3),scale=1/255)
    face_slot={0:(3.72,6),9:(26.62,27.98)}
    for s in range(max(-1,L),min(14,R_)+1):
        if s in LAB:
            if t<SNIP[s]+.03: blit(fr,PC[LAB[s]],cm,0,s*640)
            elif t<SNIP[s]+.6: late.append(s)
            if t>=LAND[s]: 
                u=eo((t-LAND[s])/.2); sd=1 if s%4 else -1
                if s==8:
                    lum=min(1,max(0,(t-LAND[8]-.15)/.9))*(.86+.10*math.sin(t*13)+.06*math.sin(t*31)); im=PC['bot'].copy(); im[50:750,87:1162,:3]=cv2.convertScaleAbs(im[50:750,87:1162,:3],alpha=.25+1.1*lum)
                else: q=CL[s]; j=int((t-LAND[s])*F+.01); im=filled(q[j if j<len(q) else j%len(q)])
                blit(fr,im,cm,sd*1150*(1-u),s*640+120*(1-u),sd*16*(1-u),1+.12*(1-u))
                for k,(dt,yy,ro) in enumerate(((.2,-320,-1.5),(.32,320,1.2))):
                    if t>LAND[s]+dt: v=eo((t-LAND[s]-dt)/.1); blit(fr,TP[(s//2+k)%3],cm,0,s*640+yy,ro,1.18-.18*v,al=.4+.6*v)
        else:
            blit(fr,(DK if z>1.02 and s!=round(c) and not(t<4.2 or 26.6<t<27.2) else PC)[FIX[s]],cm,0,s*640)
            if s in face_slot and face_slot[s][0]<=t<face_slot[s][1]: FS=s; live_in(fr,face(n),cm)
            for a,b,sl in EX:
                if s==sl and a<=t<=b+.05: FS=s; live_in(fr,face(n),cm,ease((t-a)/.13))
    if t>28.09 and 10 in range(L,R_+1): blit(fr,wipe(WR['yours'],(t-28.10)/.32),cm,0,10*640)
    if t>33.6: blit(fr,wipe(WR['follow'],(t-33.75)/.75),cm,0,12*640)
    if t>21.5: blit(fr,wipeL(WR['q'],(t-21.62)/.3),cm,0,8*640)
    for s,tc in((2,31.98),(4,32.36),(6,32.74)):
        if t>tc: blit(fr,wipeL(WR['check'],(t-tc)/.22),cm,-90,s*640,0,1.25)
    if t>35.45: FS=12; live_in(fr,face(n),cm,ease((t-35.5)/.22))
    for s in late:
        u=(t-SNIP[s])/.6; sd=1 if s%4 else -1; blit(fr,PC[LAB[s]],cm,-sd*1500*u*u-sd*60*u,s*640+500*u*u,-sd*38*u,1+.25*u)
    for s,ts in SNIP.items():
        v=t-ts
        if -.13<v<.14:
            op=26*(1-ease((v+.13)/.13)); x=120-260*ease((v+.13)/.16)+(700*max(0,v-.05)/.09)
            for k in(0,1): blit(fr,SC[k],cm,x+130,s*640-320,(op if k==0 else -op),2.1,hot=(412,188))
    if d>26: k=int(min(d*.34,150))|1; fr=cv2.blur(fr,(1,k))
    # הבזק בנחיתה, אור בשיא
    fl=0
    for tl,a in((3.72,0),(7.08,38),(17.55,30),(28.10,80)):
        if 0<=t-tl<.25: fl=max(fl,a*(1-(t-tl)/.25)**2)
    if fl>1: fr=cv2.add(fr,(int(fl*.35),int(fl*.75),int(fl),0))
    if any(5.9<=t<8.6 or 10.4<=t<13.1 or 15.1<=t<18.68 for _ in(0,)):
        c_=CR; fr=cv2.add(cv2.multiply(fr,cv2.merge([255-c_[:,:,3]]*3),scale=1/255),c_[:,:,:3])
    return fr
ZK=[(0,1.0),(.84,1.05),(2.38,1.12),(9.03,1.0),(13.53,1.0),(19.13,1.0),(22.83,1.0),(23.87,1.1),(25.4,1.0),(29.2,1.0),(30.0,1.08),(35.9,1.0)]
def live(n,t):
    z,k0=1.,0
    for a,b in ZK:
        if t>=a-.001: z,k0=b,a
    z+=.013*min(3,t-k0) if not(25.4<=t<27 or 35.9<=t) else 0
    if 3.3<t<3.8: z=1+(z-1)*(1-ease((t-3.3)/.4))
    im=face(n)
    return cv2.warpAffine(im,np.float32([[z,0,540-540*z],[0,z,YC-YC*z]]),(W,H),flags=cv2.INTER_LINEAR) if z>1.001 else im
def capt(fr,t):
    for i,(a,b,_) in enumerate(CAP):
        if a-.03<=t<b:
            u=min(1,(t-a+.03)/.1); y=1290+int(16*(1-u)); q=cv2.convertScaleAbs(capI[i],alpha=max(.3,u)); r=fr[y:y+340]; r[:]=cv2.add(cv2.multiply(r,cv2.merge([255-q[:,:,3]]*3),scale=1/255),q[:,:,:3]); break
    return fr
def frame(n):
    t=n/F
    for a,b,K in SCN:
        if a-1e-6<=t<b: return capt(np.ascontiguousarray(strip(t,K,n)),t)
    return capt(live(n,t).copy(),t)
if __name__=='__main__':
    only=[float(x) for x in sys.argv[1:]]
    if only:
        ims=[cv2.resize(frame(int(round(t*F))),(270,480),interpolation=cv2.INTER_AREA) for t in only]; R=[]
        for i in range(0,len(ims),8): q=ims[i:i+8]; q+=[np.zeros((480,270,3),np.uint8)]*(8-len(q)); R.append(np.hstack(q))
        cv2.imwrite('test.jpg',np.vstack(R)); sys.exit()
    lg=cv2.VideoCapture('/home/claude/video3/b/logo.mp4')
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','pic.mp4'],stdin=subprocess.PIPE)
    for n in range(VT+LOGO):
        if n<VT: fr=frame(n); prev=fr
        else:
            fr=lg.read()[1]; j=n-VT
            if j<10: fr=cv2.addWeighted(prev,1-(j+1)/11,fr,(j+1)/11,0)
        wr.stdin.write(np.ascontiguousarray(fr).tobytes())
    wr.stdin.close(); wr.wait(); print('פריימים',VT+LOGO,(VT+LOGO)/F)
