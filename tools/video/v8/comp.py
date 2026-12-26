import cv2,numpy as np,json,math,subprocess,sys
cv2.setNumThreads(1)
W,H,F=1080,1920,30
E=json.load(open('edl.json'));S=E['S'];VT=E['VT'];C=json.load(open('caps.json'));OFF=69.0;END=74.2
def pre(p):
    im=cv2.imread(p,-1);a=im[:,:,3:].astype(np.float32)/255;return np.dstack([im[:,:,:3]*a,im[:,:,3]]).astype(np.uint8)
CAP=[pre(f'L/c{i}.png') for i in range(len(C))];WD=[pre(f'L/w{i}.png') for i in range(4)];VOL,CRED,SUB,ENDL=[pre(f'L/{n}.png') for n in('vol','cred','sub','end')]
rs=lambda n:cv2.resize(cv2.imread(f'L/{n}.png')[:716],(1000,640),interpolation=cv2.INTER_AREA)
HOME=rs('s_home');TELL=cv2.imread('L/s_tellfull.png');TELL=cv2.resize(TELL,(1000,int(TELL.shape[0]*1000/TELL.shape[1])),interpolation=cv2.INTER_AREA);RT=cv2.imread('L/rt.png')[:,:,:3];LINK=cv2.imread('L/link.png')[:,:,:3];WALL=cv2.imread('L/wall.png')[:,:,:3]
G={k:pre(f'L/g_{k}.png') for k in('t','u','s1','s2','s3','s4','txt')};GC={k:tuple(np.argwhere(G[k][:,:,3]>40).mean(0)[::-1]) for k in('s1','s2','s3','s4')}
def put(fr,im,x,y,al=1.):
    x,y=int(round(x)),int(round(y));h,w=im.shape[:2];x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or al<=0: return
    q=im[y0-y:y1-y,x0-x:x1-x]
    if al<1: q=cv2.convertScaleAbs(q,alpha=al)
    r=fr[y0:y1,x0:x1];r[:]=cv2.add(cv2.multiply(r,cv2.merge([255-q[:,:,3]]*3),scale=1/255),q[:,:,:3])
def scl(im,s): return im if abs(s-1)<.004 else cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
def rot(im,s,a):
    h,w=im.shape[:2];d=int(math.hypot(w,h));M=cv2.getRotationMatrix2D((w/2,h/2),a,s);M[0,2]+=d/2-w/2;M[1,2]+=d/2-h/2;return cv2.warpAffine(im,M,(d,d))
ez=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)));eo=lambda u:1-(1-min(1,max(0,u)))**3
back=lambda u:(lambda v:1+2.7*(v-1)**3+1.7*(v-1)**2)(min(1,max(0,u)))
class Rd:
    def __init__(s,p): s.c=cv2.VideoCapture(p);s.n=int(s.c.get(7));s.fps=s.c.get(5);s.i=-1;s.f=None
    def __call__(s,k):
        k=min(max(0,int(k)),s.n-1)
        if k==s.i: return s.f
        if k<s.i or k>s.i+60: s.c.set(1,k);s.i=k-1
        while s.i<k:
            ok,f=s.c.read();s.i+=1
            if ok: s.f=f
        return s.f
TK,WF,I1,I2=Rd('src/talk.mp4'),Rd('src/w.mp4'),Rd('src/i1.mp4'),Rd('src/i2.mp4')
smap=np.zeros(VT+300,int)
for i,q in enumerate(S):
    e=q['t']+q['n']+q['k'];smap[q['t']:e]=np.arange(q['s'],q['s']+q['n']+q['k'])
    if i+1<len(S): h=min(q['k']//2,6);smap[e-h:e]=np.arange(S[i+1]['s']-h,S[i+1]['s'])
smap[VT:]=smap[VT-1]
ZM=[1,1.0,1.07,1,1,1.06,1,1,1,1.0,1.06,1.0,1,1,1,1.05,1,1,1.0,1.0,1.06,1,1.06,1.0,1,1,1,1.1]
def seg(n):
    for i,q in enumerate(S):
        if n<q['t']+q['n']+q['k']-min(q['k']//2,6): return i
    return len(S)-1
LUT=np.clip(((np.arange(256)/255.)**.94-.5)*1.1+.5,0,1);LUT=(LUT*255).astype(np.uint8)
def talk(t,sh=0):
    n=min(int(round(t*F)),VT-1);i=seg(n);z=ZM[i]+.004*min(6,max(0,(n-S[i]['t'])/F))
    if 47.36<=t<50.3: z=1.13+.01*(t-47.36)
    im=cv2.LUT(TK(smap[n]),LUT);return cv2.warpAffine(im,np.float32([[z,0,540-540*z],[0,z,860-860*z+sh]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---- קטעים: התחלה, סוף, מקור, זמן, מרכז אופקי, מהירות
CL=[(3.1,4.95,I2,31.9,.5,1),(7.5,9.1,I1,47.5,.47,1),(9.1,10.4,I1,62.8,.36,1),(10.4,11.68,I1,60.8,.42,1),(11.68,12.95,I1,264.76,.5,1),(12.95,13.65,I1,181.85,.5,1),(13.65,14.34,I1,302.0,.5,1),(14.34,15.45,I1,410.5,.45,1),
(16.1,17.27,I2,50.5,.42,1),(21.95,23.3,I2,260.8,.45,1),(26.5,27.9,I2,250.8,.5,1),(27.9,29.3,I2,386.35,.47,1),(29.3,30.55,I2,289.0,.44,1),(30.55,31.75,I2,304.4,.5,1),(31.75,32.5,I2,327.25,.5,1),(32.5,33.25,I2,368.3,.5,1),
(36.5,37.9,I2,324.03,.52,1),(37.9,40.2,I2,362.9,.66,1),(40.2,44.27,I2,324.03,.52,.36),(53.0,54.25,I2,413.93,.5,1),(54.25,55.45,I2,415.95,.74,1),(55.45,56.6,I2,428.75,.5,1),(56.6,57.8,I2,434.35,.5,1)]
SITE=[(17.27,18.6),(18.6,20.45),(20.45,21.95),(61.8,65.66),(65.66,67.02)]
def screen(t):
    for a,b,R,s,cx,sp in CL:
        if a<=t<b:
            f=R((s+(t-a)*sp)*R.fps);z=1+.03*(t-a);w=int(900/z);h=int(576/z);x=int(min(max(cx*1280-w/2,0),1280-w));y=72+(576-h)//2
            return cv2.resize(f[y:y+h,x:x+w],(1000,640),interpolation=cv2.INTER_CUBIC),1
    if t<17.27: return RT*0,1
    if t<18.6: z=1+.05*(t-17.27);h=int(640/z);w=int(1000/z);return cv2.resize(HOME[0:h,1000-w:],(1000,640)),0
    if t<20.45: y=int(3400*ez((t-18.6)/2.1)*.9);k=int(1+60*math.sin(math.pi*min(1,(t-18.6)/2.1)))|1;im=WALL[y:y+640];return cv2.blur(im,(1,k//3|1)),0
    if t<21.95:
        z=1+.06*(1-eo((t-20.45)/.3));im=cv2.resize(RT,None,fx=z,fy=z);a=(im.shape[0]-640)//2;b=(im.shape[1]-1000)//2;return im[a:a+640,b:b+1000],0
    if t<65.66: y=int(440*ez((t-63.75)/.7));return TELL[y:y+640].copy(),0
    return LINK,0
MASK=np.zeros((640,1000),np.uint8);cv2.rectangle(MASK,(18,0),(982,640),255,-1);cv2.rectangle(MASK,(0,18),(1000,622),255,-1);[cv2.circle(MASK,c,18,255,-1) for c in((18,18),(982,18),(18,622),(982,622))]
M3=cv2.merge([MASK]*3)
TV=[(3.1,4.86),(7.5,15.4),(16.1,23.25),(26.48,33.25),(36.5,44.27),(52.93,57.8),(61.8,67.05)]
def tvu(t):
    for a,b in TV:
        if a-.02<=t<=b+.22: return (1 if a==3.1 else eo((t-a)/.3))*(1-ez((t-b)/.22))
    return 0
PX,PY,SH=40,170,430
yy=np.arange(H,dtype=np.float32);DU=np.random.default_rng(3).random((70,3))
def tv(t,u,base):
    fr=talk(t,SH*u);im,film=screen(min(t,next(b for a,b in TV if t<=b+.22)-.001))
    # החדר מוחשך, והמסך מאיר עליו
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(50,32),interpolation=cv2.INTER_AREA),(0,0),7),(W,H),interpolation=cv2.INTER_LINEAR)
    fall=np.clip(1.0-(yy-300)/1250,0,1)[:,None]*(.62 if film else .32)
    d=(.80-.16*np.clip(1-(yy-500)/900,0,1))[:,None]; d=1-(1-d)*u
    fr=cv2.multiply(fr,np.repeat(d,W,1)[:,:,None].repeat(3,2).astype(np.float32),dtype=cv2.CV_8U)
    fr=cv2.add(fr,cv2.multiply(g,np.repeat(fall*u,W,1)[:,:,None].repeat(3,2).astype(np.float32),dtype=cv2.CV_8U))
    y=int(PY-900*(1-u));
    if y>-700:
        a0=max(0,y-16);cv2.rectangle(fr,(PX-16,y-16),(PX+1016,y+656),(16,14,14),-1,cv2.LINE_AA);cv2.rectangle(fr,(PX-16,y-16),(PX+1016,y+656),(70,64,60),2,cv2.LINE_AA)
        a=max(0,-y)
        if a<640: r=fr[y+a:y+640,PX:PX+1000];r[:]=cv2.add(cv2.multiply(r,255-M3[a:],scale=1/255),cv2.multiply(im[a:],M3[a:],scale=1/255))
        if film: put(fr,CRED,PX+14,y+590,.9*u)
    return fr
# ---- הצילום של אשתו
def wife(s,x,y,w): # מלבן חיתוך ביחס 9:16
    f=WF(s*F);h=w*16/9;M=np.float32([[1080/w,0,-x*1080/w],[0,1080/w,-y*1080/w]]);return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_AREA if w>1080 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
R0=(0,130,1540);TVR=(888,870,607) # מסך הטלוויזיה בצילום
def opening(t):
    u=ez((t-2.45)/.62);w=1540*(1-.05*t/2.5);x1,y1,w1=0,130,w
    k=1080/1000*TVR[2]; tx=TVR[0]-PX*TVR[2]/1000;ty=TVR[1]-PY*TVR[2]/1000
    lw=math.exp(math.log(w)+(math.log(k)-math.log(w))*u);q=(w-lw)/(w-k) if w!=k else 1
    return cv2.LUT(wife(.6+t,x1+(tx-x1)*q,y1+(ty-y1)*q,lw),LUT)
# ---- מד התלהבות
KV=[(3.6,2),(4.45,13),(5.6,13),(6.15,10),(8.2,10),(8.7,13),(15.3,13),(15.7,10),(24.95,10),(25.3,9),(28.35,9),(28.8,12),(32.4,12),(32.75,13),(35.6,13),(36.05,7),(56.9,7),(57.4,9),(58.5,9),(58.9,10),(99,10)]
SHOW=[(3.55,7.15),(8.1,9.6),(14.9,16.05),(24.75,26.3),(28.2,29.25),(32.2,33.2),(35.4,36.45),(56.7,59.25)]
def bar(fr,t,tvm):
    for a,b in SHOW:
        if a<=t<b:
            al=min(ez((t-a)/.12),ez((b-t)/.15));v=np.interp(t,[k[0] for k in KV],[k[1] for k in KV]);y=PY+34 if tvm else 1512
            o=fr.copy() if al<1 else fr
            put(o,VOL,690,y-14)
            for j in range(14):
                x=664-j*42;on=j<round(v);cv2.rectangle(o,(x-5,y-1),(x+29,y+61),(18,14,6),-1);cv2.rectangle(o,(x,y+4),(x+24,y+56),(138,255,125) if on else (52,62,44),-1)
            if al<1: cv2.addWeighted(o,al,fr,1-al,0,fr)
WT=[41.9,42.72,43.2,43.5];WP=[(300,330,7),(770,400,-6),(330,600,-5),(760,650,8)]
def words(fr,t):
    if not 41.75<t<44.4: return
    o=1-ez((t-44.15)/.12)
    for i,(w,(x,y,a)) in enumerate(zip(WT,WP)):
        if t>=w-.02: im=rot(WD[i],(.4+.6*back((t-w+.05)/.2))*.98,a+1.5*math.sin(t*5+i));put(fr,im,x-im.shape[1]/2,y-im.shape[0]/2,o)
def caps(fr,t,u):
    for i,(a,b,p) in enumerate(C):
        if a-.03<=t<b:
            y=1370+(880-1370)*(1 if u>.82 else 0)
            if 44.27<=t<46.95: y=1330
            s=.93+.07*eo((t-a+.03)/.1);im=scl(CAP[i],s);put(fr,im,540-im.shape[1]/2,y-im.shape[0]/2,min(1,(t-a+.09)/.1));return
def base(t):
    if t<3.1:
        fr=opening(t)
        if t>2.9: fr=cv2.addWeighted(fr,1-ez((t-2.9)/.18),tv(3.1,1,None),ez((t-2.9)/.18),0)
        return fr,0
    if 44.27<=t<46.37:
        q=t-44.27;w=1250-70*q;fr=cv2.LUT(wife(12.6+q*1.1,0+20*q,330+20*q,w),LUT)
        x,y=430,985;put(fr,SUB,x,y+10*0,ez((t-44.9)/.15))
        if t>45 and int((t-45)*3.4)%2==0: cv2.rectangle(fr,(x+318,y+22),(x+346,y+74),(63,210,255),-1)
        return fr,0
    u=tvu(t)
    if u<=0.001: return talk(t),0
    fr=tv(t,u,None)
    if 41.6<t<44.4: # החשכה מתחת למילים
        v=ez((t-41.6)/.25)*.55;r=fr[PY:PY+640,PX:PX+1000];r[:]=cv2.convertScaleAbs(r,alpha=1-v)
    return fr,u
def frame(n):
    t=n/F
    if t>=OFF:
        q=t-OFF
        if q<.34: # כיבוי טלוויזיה
            b=np.zeros((H,W,3),np.uint8);f=frame(int(OFF*F)-1)
            h=max(4,int(H*(1-eo(q/.17))));w=W if q<.17 else max(4,int(W*(1-eo((q-.17)/.14))))
            im=cv2.convertScaleAbs(cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA),alpha=1+2.5*q/.17,beta=min(255,int(240*q/.17)));y=(H-h)//2;x=(W-w)//2;b[y:y+h,x:x+w]=im;return b
        b=np.zeros((H,W,3),np.uint8);b[:]=(26,18,13);u=(q-.34)
        z=1+.035*eo(u/4.6);A=np.float32([[z,0,540-540*z],[0,z,960-960*z]]);wa=lambda im:cv2.warpAffine(im,A,(W,H))
        put(b,wa(G['t']),0,18*(1-eo(u/.4)),ez(u/.2))
        w=int(W*(1-eo((u-.35)/.6)));mid=wa(G['u']);mid[:,:w]=0;put(b,mid,0,0);put(b,wa(G['txt']),0,0,ez((u-.9)/.35))
        for k,t0 in(('s1',71.74),('s2',71.94),('s3',72.1),('s4',72.24)):
            if t>=t0:
                cx,cy=GC[k];sc=max(.02,back((t-t0)/.3))*(1+.22*math.exp(-6*abs(t-72.95-.12*int(k[1]))));m=np.float32([[z*sc,0,540-540*z+z*cx*(1-sc)],[0,z*sc,960-960*z+z*cy*(1-sc)]]);put(b,cv2.warpAffine(G[k],m,(W,H)),0,0)
        if t>END-.35: b=cv2.convertScaleAbs(b,alpha=max(0,(END-t)/.35))
        return b
    fr,u=base(t);fr=np.ascontiguousarray(fr)
    bar(fr,t,u>.82);words(fr,t);caps(fr,t,u);return fr
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]!='r':
        ims=[cv2.resize(frame(int(round(float(x)*F))),(300,533),interpolation=cv2.INTER_AREA) for x in a[1:]]
        while len(ims)%7: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(a[0],np.vstack([np.hstack(ims[i:i+7]) for i in range(0,len(ims),7)]));sys.exit()
    p0,p1,out=int(a[1]),int(a[2]),a[3]
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-g','60',out],stdin=subprocess.PIPE)
    for n in range(p0,p1): w.stdin.write(cv2.cvtColor(frame(n),cv2.COLOR_BGR2RGB).tobytes())
    w.stdin.close();w.wait()
