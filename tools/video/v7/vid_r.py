import cv2,numpy as np,subprocess,sys
W,H,F=1080,1920,30; NF=int(43.4*F)
L={k:cv2.imread(f'reel/L_{k}.png',-1) for k in 'a b c d e f g z end cr col'.split()+[f'n{i}' for i in range(10)]}
# (התחלה, סוף, מקור, כניסה, מהירות, מרכז, זום התחלה, זום סוף, בהירות)
SH=[(0,3.2,'t1',46.45,.6,620,1.0,1.07,.8),
(3.2,5.75,'t1',26.1,.62,730,1.0,1.06,.72),(5.75,8.0,'t1',28.21,.59,1000,1.02,1.08,.95),
(8.0,10.3,'t1',51.18,.9,1010,1.0,1.06,.85),(10.3,12.8,'t1',54.36,.66,900,1.0,1.05,.9),
(12.8,15.5,'t1',58.85,.42,1340,1.0,1.05,.8),(15.5,17.6,'t2',42.15,.39,860,1.0,1.06,.6),
(17.6,20.6,'d1',67.0,.46,640,1.0,1.08,.95),(20.6,22.4,'d2',53.12,.42,960,1.0,1.08,.78),
(22.4,24.0,'d1',3.0,1,500,1.0,1.05,.85),(24.0,25.6,'d2',29.64,1,985,1.0,1.05,.8),(25.6,27.2,'d2',32.12,.76,1170,1.0,1.05,.8)]
CUT=[27.2,27.95,28.7,29.4,30.1,30.7,31.3,31.85,32.35,32.8,33.2]
G=[('t2',4.7,1250),('d2',40.2,960),('t2',27.55,720),('t2',29.2,960),('d2',49.92,1000),('t2',35.12,960),('d2',62.75,1060),('d2',58.78,900),('t2',41.3,1180),('d2',73.85,890)]
SH+=[(CUT[i],CUT[i+1],s,t,1,c,1.04,1.1,.8) for i,(s,t,c) in enumerate(G)]
K=H/868
def clip(s,t,d):
    n=int(d*30)+4; x=subprocess.run(f'ffmpeg -v error -ss {t} -i ../video5/src/{s}.mp4 -frames:v {n} -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout
    return np.frombuffer(x,np.uint8).reshape(-1,868,1920,3)
lut=lambda p:np.uint8(np.clip(255*(np.clip(np.arange(256)-3,0,255)/252)**p,0,255))
yy=np.linspace(0,1,H)[:,None]; SHD=np.clip((yy-.37)/.24,0,1); SHD=1-.8*SHD*SHD*(3-2*SHD); SHD*=1-.35*np.clip(1-yy/.12,0,1); SHD=np.repeat(np.repeat(np.uint8(SHD*255),W,1)[:,:,None],3,2)
def over(f,im,x,y,a=1.):
    x,y=int(round(x)),int(round(y)); h,w=im.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if a<=0 or x1<=x0 or y1<=y0: return
    p=im[y0-y:y1-y,x0-x:x1-x].astype(np.float32); al=p[:,:,3:]*(a/255); r=f[y0:y1,x0:x1]; r[:]=np.uint8(r*(1-al)+p[:,:,:3]*al)
e=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
# גלגל הספרות: מצבים לאורך הזמן
DY=985; CWD=216; STR=cv2.vconcat([L[f'n{i%10}'] for i in range(11)])
KEY=[(0,'2026',0),(2.62,'1997',0),(7.62,'2001',0),(12.3,'2011',0),(17.08,'2023',0),(21.95,'2025',0),(26.75,'0101',1)]
ML=[31,28,31,30,31,30,31,31,30,31,30,31]
def state(t):   # ערך רציף לכל עמודה, ונוכחות הנקודתיים
    if t>=33.2: a,b=[2,4,1,2],[2,5,1,2]; u=e((t-33.95)/.25); return [9+u if False else (a[i]+((b[i]-a[i])%10)*u) for i in range(4)],1.,(0<u<1)
    if t>=27.25:
        q=min(1,((t-27.25)/(33.0-27.25)))**1.5*357.001; k=int(q); mo=0
        while k>=ML[mo]: k-=ML[mo]; mo+=1
        d=k+1; fr=q-int(q) if q<357 else 0; return [d//10,d%10+(fr if d%10<9 and d<ML[mo] else 0),(mo+1)//10,(mo+1)%10],1.,q<357
    j=max(i for i,k in enumerate(KEY) if t>=k[0]); cur=[int(c) for c in KEY[j][1]]
    if j==0: return cur,0.,False
    pr=[int(c) for c in KEY[j-1][1]]; D=.58; v=[]; mv=False
    for i in range(4):
        u=(t-KEY[j][0]-.0)/(D-.05*(3-i)); q=1-(1-min(1,max(0,u)))**3; d=(cur[i]-pr[i])%10; d+=10 if i>=2 else 0
        if j in(1,6): d+=10 if i<2 else 10
        if u<1: mv=True
        v.append(pr[i]+d*q)
    c0,c1=KEY[j-1][2],KEY[j][2]; return v,c0+(c1-c0)*e((t-KEY[j][0])/D),mv
def digits(f,t,s=1.,a=1.,dy=0):
    v,c,mv=state(t); v2,_,_=state(max(0,t-1/F)); gap=60*c; tot=4*CWD+gap*1.4; x=(W-tot)/2; lay=np.zeros((340,W,4),np.uint8)
    for i in range(4):
        o=(v[i]%10)*340; k=int(o); p=STR[k:k+340,7:223].copy(); sp=min(12,abs(v[i]-v2[i]))*340
        if sp>12: p=cv2.blur(p,(1,int(min(260,sp*.7))|1))
        xi=int(x+i*CWD+(gap*1.4 if i>1 else 0)); lay[:,max(0,xi):xi+CWD]=p[:,max(0,-xi):][:,:W-max(0,xi)]
    if mv: fd=np.clip(np.minimum(np.arange(340),339-np.arange(340))/45,0,1)[:,None]; lay[:,:,3]=np.uint8(lay[:,:,3]*fd)
    if c>.02:
        bl=1. if (t>=34.2 or t>27.2 and t<33.2) else (1. if (t%1.0667)<.6 or t>2.4 else .25); xi=int(x+2*CWD+gap*.7-60); r=lay[:,xi:xi+120].astype(np.float32); q=L['col'].astype(np.float32); al=q[:,:,3:]*c*bl/255; pa=r[:,:,3:]/255
        oa=al+pa*(1-al); rgb=(q[:,:,:3]*al+r[:,:,:3]*pa*(1-al))/np.maximum(oa,1e-4); lay[:,xi:xi+120]=np.uint8(np.dstack([rgb,oa*255]))
    if s!=1: lay=cv2.resize(lay,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
    sh=lay.copy(); sh[:,:,:3]=0; sh[:,:,3]=cv2.GaussianBlur(lay[:,:,3],(0,0),12); over(f,sh,(W-lay.shape[1])/2,DY+dy-(lay.shape[0]-340)/2+4,a*.9); over(f,lay,(W-lay.shape[1])/2,DY+dy-(lay.shape[0]-340)/2,a)
TX=[('a',.15,2.75),('b',3.35,7.75),('c',8.15,12.45),('d',12.95,17.2),('e',17.75,22.1),('f',22.55,26.9),('g',27.4,33.1),('z',34.45,38.85)]
rng=np.random.default_rng(4); NP=260; PA=rng.uniform(0,2*np.pi,NP); PV=rng.gamma(2.2,210,NP)+60; PS=rng.uniform(1.2,4.2,NP); PD=rng.uniform(1.4,5.2,NP); PP=rng.uniform(0,9,NP)
def sparks(f,tau,cy):
    q=np.zeros((H//2,W//2,3),np.uint8)
    for a,v,s,d,p in zip(PA,PV,PS,PD,PP):
        if tau>d: continue
        r=v*(1-np.exp(-1.7*tau))*1.5; x=W/2+np.cos(a)*r*1.0; y=cy+np.sin(a)*r*1.15+38*tau*tau; b=(1-tau/d)*(.65+.35*np.sin(p+tau*9)); cv2.circle(q,(int(x*4),int(y*4)),max(4,int(s*4.4)),(int(90*b),int(190*b),int(255*b)),-1,cv2.LINE_AA,3)
    q=cv2.resize(q,(W,H)); g=cv2.resize(cv2.GaussianBlur(cv2.resize(q,(270,480),interpolation=cv2.INTER_AREA),(0,0),4),(W,H)); cv2.add(f,q,f); cv2.addWeighted(f,1,g,1.6,0,f)
C={}
def frame(n):
    t=n/F; s=next((i for i,z in enumerate(SH) if z[0]-1e-6<=t<z[1]-1e-6),None)
    if s is not None:
        t0,t1,src,ti,sp,cx,z0,z1,g=SH[s]
        if s not in C: C.clear(); C[s]=clip(src,ti,(t1-t0)*sp)
        V=C[s]; q=min(len(V)-1.001,(t-t0)*30*sp); i=int(q); w=q-i; im=V[i] if w<.03 or sp>.7 else cv2.addWeighted(V[i],1-w,V[i+1],w,0)
        k=K*(z0+(z1-z0)*(t-t0)/(t1-t0))*(1+.05*np.exp(-(t-t0)*9)); f=cv2.warpAffine(im,np.float32([[k,0,540-cx*k],[0,k,820-(820/K)*k]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        f=cv2.LUT(f,lut(g)); f=cv2.addWeighted(f,1.3,cv2.GaussianBlur(f,(0,0),2),-.3,0); f=cv2.multiply(f,SHD,scale=1/255)
        if t<.35: f=cv2.convertScaleAbs(f,alpha=.35+.65*e(t/.35))
        fl=np.exp(-(t-17.6)*7)*.5 if 17.6<=t<18.2 else 0
        if fl: f=cv2.addWeighted(f,1,np.full_like(f,(150,215,255)),fl,0)
    else:
        f=np.zeros((H,W,3),np.uint8)
        if t>=34.2: 
            z=1+.03*(t-34.2)/9; f=cv2.warpAffine(BG,np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]),(W,H)); f=cv2.convertScaleAbs(f,alpha=.6+.9*np.exp(-(t-34.2)*2.2))
    if t<33.2: digits(f,t)
    elif t<34.2: digits(f,t,1.,1.)
    elif t<39.2:
        a=1-e((t-38.85)/.3); sparks(f,t-34.2,900); digits(f,t,1.0+.09*np.exp(-(t-34.2)*5),a,-235)
    if t>=39: 
        sparks(f,t-39+.25,760); u=t-39; a=e(u/.25)*(1-e((t-43.0)/.35)); over(f,L['end'],0,620+18*(1-e(u/.5)),a)
    for k,x,y in TX:
        if x<=t<=y+.25: over(f,L[k],0,(1360 if k!='z' else 1165)+16*(1-e((t-x)/.35)),e((t-x)/.3)*(1-e((t-y)/.25)))
    if t<33.2: over(f,L['cr'],0,1560,.8)
    return f
# רקע לסיום: הטירה של האתר, בלילה
def bg():
    b=np.zeros((H,W,3),np.uint8)
    for n in('sky','castle','front'):
        im=cv2.imread(f'../kosem-lach/img/hero/L_{n}_2016.webp',-1); k=H/im.shape[0]; im=cv2.resize(im,None,fx=k,fy=k); x=int((im.shape[1]-W)*.36); im=im[:,x:x+W]
        if im.shape[2]==4: over(b,im,0,0)
        else: b[:]=im
    b=np.float32(b); gr=b.mean(2,keepdims=True); b=(gr*.75+b*.25)*np.float32([.42,.27,.2]); v=1-.5*np.clip(np.abs(yy-.45)*1.6,0,1)[:,:,None]; return np.uint8(np.clip(b*v,0,255))
BG=bg()
if __name__=='__main__':
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if o=='sheet':
        T=[26.8,27.1,27.3,27.6,28,28.6,29.2,30,30.8,31.5,32,32.6,33.1,33.7,34.08,34.3,36,41]
        S=[cv2.resize(frame(int(t*F)),(216,384),interpolation=cv2.INTER_AREA) for t in T]; S+=[S[0]*0]*(-len(S)%12); cv2.imwrite('sheet_r.jpg',cv2.vconcat([cv2.hconcat(S[i:i+12]) for i in range(0,len(S),12)])); sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p {o}',shell=True,stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(cv2.cvtColor(frame(n),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait()
