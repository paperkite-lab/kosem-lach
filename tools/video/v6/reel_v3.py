import cv2,numpy as np,subprocess,sys,glob,soundfile as sf
from plan import *
W,H,F=1080,1920,30; NF=int(TOT*F); V='/home/claude/video5/'
L={k[2:-4]:cv2.imread(k,-1) for k in glob.glob('L_*.png')}
e=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u))); eo=lambda u:1-(1-min(1,max(0,u)))**4
SH=[(3.54,5.24,'d1',2.95,510,510,.85),(5.24,6.3,'d2',73.93,960,960,.58),(6.3,6.93,'d2',58.75,960,960,.95),(6.93,7.97,'d2',62.47,1010,1090,.95),(7.97,9.16,'d1',66.98,960,960,.9),
(9.16,10.5,'d1',36.38,1130,1150,.6),(10.5,11.94,'d1',22.0,1000,1000,.8),(11.94,12.94,'d1',70.95,1000,1060,.85),
(12.94,13.64,'t2',16.6,960,960,.62),(13.64,14.24,'d1',20.98,960,960,.85),(14.24,14.79,'t2',28.45,990,990,.9),(14.79,15.29,'d1',30.4,1060,1060,.75),(15.29,15.74,'d2',49.0,900,900,.95),(15.74,16.14,'t2',34.6,950,950,.7),(16.14,16.52,'t2',37.1,960,960,.9),(16.52,16.82,'t2',37.48,960,960,.9),
(16.82,18.34,'d2',10.4,700,690,.7),(18.34,19.9,'d2',27.75,1250,1250,.8),(19.9,21.04,'d1',34.3,1150,1150,.75),(21.04,21.94,'d2',8.4,1270,1270,.75),
(21.94,22.98,'d2',52.98,960,960,.65),(22.98,23.88,'d1',44.4,990,990,.9),(23.88,24.94,'t2',48.1,620,620,.8),(24.94,25.95,'t2',49.95,1200,1200,.75),(25.95,26.96,'t1',43.97,1300,1190,.7),(26.96,32.4,'t2',16.0,960,960,.7)]
_C=[None,None,None]
def shot(t):
    for s in SH:
        if s[0]<=t+1e-4<s[1]: break
    else: return None,0
    if _C[0]!=s:
        n=int(np.ceil((s[1]-s[0])*F))+2; x=subprocess.run(f'ffmpeg -v error -ss {s[3]} -i {V}src/{s[2]}.mp4 -frames:v {n} -vf fps=30 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout
        _C[0]=s; _C[1]=np.frombuffer(x,np.uint8).reshape(-1,868,1920,3); _C[2]=np.uint8(np.clip(255*(np.clip(np.arange(256)-3,0,255)/252)**s[6],0,255))
    u=(t-s[0])/(s[1]-s[0]); i=min(len(_C[1])-1,int(round((t-s[0])*F))); im=cv2.LUT(_C[1][i],_C[2]); return im,s[4]+(s[5]-s[4])*u
def full(im,cx,z=1.,dx=0,dy=0):
    k=H/868*z; f=cv2.warpAffine(im,np.float32([[k,0,540-cx*k+dx],[0,k,960-434*k+dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(f,1.3,cv2.GaussianBlur(f,(0,0),1.6),-.3,0)
def over(fr,im,x,y,a=1.):
    h,w=im.shape[:2]; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or a<=0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; r=fr[y0:y1,x0:x1].astype(np.float32); m=s[:,:,3:].astype(np.float32)/255*a; r+=(s[:,:,:3]-r)*m; fr[y0:y1,x0:x1]=np.uint8(np.clip(r,0,255))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=np.exp(-(((xx-540)/800)**2+((yy-880)/1100)**2))[...,None]
BG=np.uint8(np.clip(np.array([30,16,58])*vg*1.15+np.array([14,8,16]),0,255))
LG=np.uint8(255*np.clip((np.linspace(0,1,H)-.6)*2.2,0,.62))[:,None]  # הצללה תחתונה
# חומר האולפן
BC={}
def studio(t0,rad0,n):
    x=subprocess.run(f'ffmpeg -v error -ss {rad0+361.53:.3f} -i v.mp4 -frames:v {n} -vf fps=30,crop=520:432:291:22,scale=1040:864:flags=lanczos,unsharp=5:5:.6 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout
    return np.frombuffer(x,np.uint8).reshape(-1,864,1040,3)
def rmask(w,h,r): m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(r,0),(w-r,h),255,-1); cv2.rectangle(m,(0,r),(w,h-r),255,-1); [cv2.circle(m,c,r,255,-1,cv2.LINE_AA) for c in((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1))]; return m
v,_=sf.read('voice.wav'); ENV=np.array([np.sqrt((v[max(0,int((i/F-.03)*48000)):int((i/F+.04)*48000)]**2).mean()+1e-12) for i in range(NF+1)]); ENV/=np.percentile(ENV,97)
def wave(fr,n,y=1262):   # גל הקול של איתמר
    for j in range(-17,18):
        k=n-abs(j)*.8; i=int(max(0,k)); a=ENV[i]*(.55+.45*np.cos(j*1.7+n*.55))*np.exp(-(j/13)**2); h=int(4+44*min(1.2,max(0,a)))
        cv2.line(fr,(540+j*15,y-h),(540+j*15,y+h),(77,207,255),7,cv2.LINE_AA)
def studio_frame(n,t,t0):
    k0=('a' if t0==0 else 'z'); 
    if k0 not in BC: BC[k0]=np.concatenate([studio(0,78.26,29),studio(0,79.90,82)]) if t0==0 else studio(t0,OUT['S9'][1],int(4.22*F)+3)  # S1B
    A=BC[k0]; im=A[min(len(A)-1,int(round((t-t0)*F)))]; fr=BG.copy(); z=.95+.03*(t-t0)/4
    if t0==0: z*=1+.06*(1-eo((t-t0)/.35)) if t<.967 else 1.045
    s=cv2.warpAffine(im,np.float32([[z,0,540-520*z],[0,z,790-432*z]]),(W,H),flags=cv2.INTER_CUBIC); m=cv2.warpAffine(MR,np.float32([[z,0,540-520*z],[0,z,790-432*z]]),(W,H)); m3=cv2.merge([m]*3)
    return cv2.add(cv2.multiply(fr,255-m3,scale=1/255),cv2.multiply(s,m3,scale=1/255))
MR=rmask(1040,864,22)
def squeeze(t):   # רוחב הפס כחלק מהמסך
    if t<12.94: return 1.
    if t<16.52:   # נדחס בקפיצות, בכל תמונה עוד קצת
        ws=[1,.74,.58,.46,.37,.30,.25,.21]; ts=[12.94,13.64,14.24,14.79,15.29,15.74,16.14,16.52]
        for i in range(7):
            if t<ts[i+1]: return ws[i]+(ws[i+1]-ws[i])*eo((t-ts[i])/.22)
    if t<21.94: return .21-.03*(e((t-16.82)/5))
    return .18+.82*e((t-21.94)/.85)**1.2 if t<22.8 else 1.
def bars(fr,t):
    base,X1,X2,bw=1120,770,310,250; px=4.2; y=base; segs=[(62,27.42,'p1'),(66,27.95,'p2'),(54,28.5,'p3')]; col=[(77,207,255),(60,178,236),(44,150,214)]
    for (mn,ts,k),c in zip(segs,col):
        u=eo((t-ts)/.4); h=int(mn*px*u)
        if h>3:
            cv2.rectangle(fr,(X1-bw//2,y-h),(X1+bw//2,y-4),c,-1,cv2.LINE_AA)
            if u>.5: over(fr,L[k],X1-130,y-h//2-42-(58 if k=='p3' else 0),(u-.5)*2)
        y-=int(mn*px*(1 if u>0 else 0))
    u=e((t-30.45)/.9); h=int(152*px*u)
    if h>3: cv2.rectangle(fr,(X2-bw//2,base-h),(X2+bw//2,base-4),(74,42,120),-1,cv2.LINE_AA)
    if u>.5: over(fr,L['pf'],X2-130,base-h//2-42,(u-.5)*2)
    over(fr,L['l1'],X1-230,base+2,e((t-27.42)/.25)); over(fr,L['l2'],X2-230,base+2,e((t-30.45)/.25))
    if t>31.44:
        u=eo((t-31.44)/.3); yt=base-int(152*px); x0,x1=X2-bw//2,X1+bw//2
        for x in range(x0,int(x0+(x1-x0)*u),34): cv2.line(fr,(x,yt),(min(x+18,x1),yt),(255,255,255),5,cv2.LINE_AA)
        over(fr,L['plus'],X2-210,yt-int(30*px)//2-65,e((t-31.55)/.2))
LOGO=None
def frame(n):
    global LOGO
    t=n/F
    if t<3.54: fr=studio_frame(n,t,0); over(fr,L['title'],0,112,1)
    elif 32.4<=t+1e-4<VEND: fr=studio_frame(n,t,32.4)
    elif t>=VEND-1e-4:
        if LOGO is None: LOGO=np.frombuffer(subprocess.run(f'ffmpeg -v error -i {V}work/logo/logo.mp4 -vf fps=30 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
        i=int(round((t-VEND)*F))+11; fr=LOGO[min(i,len(LOGO)-1)].copy(); over(fr,L['when'],0,1290,e((t-VEND-2.1)/.4)); 
        if t>TOT-.35: fr=np.uint8(fr*max(0,(TOT-t)/.35))
        return fr
    else:
        im,cx=shot(t); st=next(s for s in SH if s[0]<=t+1e-4<s[1]); z=1.02+.035*(t-st[0]); dx=dy=0
        if 5.24<=t<6.3: a=26*np.exp(-(t-5.24)*2.4); dx=a*np.sin(n*2.9); dy=a*np.cos(n*3.7); z+=.05+.10*np.exp(-(t-5.24)*5)
        if 26.96<=t<32.4:
            f=full(im,cx,1.05); f=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),(0,0),6),(W,H)); fr=cv2.convertScaleAbs(f,alpha=.42); bars(fr,t)
        else:
            f=full(im,cx,z,dx,dy); q=squeeze(t)
            if q<.999:   # הדחיסה עצמה: התמונה נמעכת לרוחב
                w=max(8,int(W*q)); w-=w%2; keep=.55 if t<21.94 else 0; g=cv2.resize(f,(w,H),interpolation=cv2.INTER_AREA); fr=BG.copy(); x0=(W-w)//2; jt=0
                if 16.52<=t<16.82: jt=int(10*np.sin(n*3)*(16.82-t)/.3)
                fr[:,x0+jt:x0+jt+w]=g
                for x in(x0+jt,x0+jt+w): cv2.line(fr,(x,0),(x,H),(77,207,255),4,cv2.LINE_AA)
            else: fr=f
        if t>=26.96 or squeeze(t)>=.999: fr=np.uint8(fr*(1-LG[...,None]/255.*np.ones(3))) if t<26.96 else fr
        fr=np.ascontiguousarray(fr); wave(fr,n) if not(26.96<=t<32.4) else None
        if 3.7<t<8.2: over(fr,L['tag'],0,150,min(e((t-3.7)/.25),e((8.2-t)/.2)))
    if 0<t<VEND: over(fr,L['cr'],0,1640)
    for i,(x,y,_) in enumerate(CAP):
        a,b=o(x)-.04,o(y)+.02; nx=o(CAP[i+1][0])-.04 if i+1<len(CAP) else 99
        if a<=t<(nx if nx-b<.45 else b+.2) and t<VEND: over(fr,L[f'c{i}'],0,1318+int(10*(1-eo((t-a)/.12))),min(1,(t-a)/.07+.3)); break
    return fr
if __name__=='__main__':
    if len(sys.argv)>1:
        A=[cv2.resize(frame(int(float(x)*F)),(270,480),interpolation=cv2.INTER_AREA) for x in sys.argv[1:]]; A+=[np.zeros_like(A[0])]*(-len(A)%8); cv2.imwrite('t.jpg',np.vstack([np.hstack(A[i:i+8]) for i in range(0,len(A),8)])); sys.exit()
    p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i mix.wav -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart reel.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(NF): p.stdin.write(cv2.cvtColor(frame(n),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait()
