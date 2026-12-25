import cv2,numpy as np,json,math,subprocess,sys
W,H,F=1080,1920,30
E=json.load(open('edl.json'));S=E['S'];VT=E['VT'];C=json.load(open('caps.json'));M=json.load(open('marks.json'));NM=M['NM'];K=M['T'];END=86.4
def pre(p,flip=0,s=1):
    im=cv2.imread(p,-1)
    if flip: im=im[:,::-1]
    if s!=1: im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    a=im[:,:,3:].astype(np.float32)/255; return np.dstack([(im[:,:,:3]*a),im[:,:,3]]).astype(np.uint8)
CAP=[pre(f'L/c{i}.png') for i in range(len(C))];NAME=[pre(f'L/n{i}.png') for i in range(8)]
L0,L1,BT,WV=pre('L/l0.png'),pre('L/l1.png'),pre('L/boat.png',1),pre('L/wave.png');SKY=cv2.imread('L/sky.png')[:,:,:3];ENDL=pre('L/end.png')
def put(fr,im,x,y,al=1.):
    x,y=int(round(x)),int(round(y));h,w=im.shape[:2];x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or al<=0: return
    q=im[y0-y:y1-y,x0-x:x1-x]
    if al<1: q=cv2.convertScaleAbs(q,alpha=al)
    r=fr[y0:y1,x0:x1];r[:]=cv2.add(cv2.multiply(r,cv2.merge([255-q[:,:,3]]*3),scale=1/255),q[:,:,:3])
def scl(im,s): return im if abs(s-1)<.004 else cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
ez=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)));eo=lambda u:1-(1-min(1,max(0,u)))**3
back=lambda u:(lambda v:1+2.7*(v-1)**3+1.7*(v-1)**2)(min(1,max(0,u)))
# readers (קדימה בלבד, עם קפיצה)
class Rd:
    def __init__(s,p): s.c=cv2.VideoCapture(p);s.n=int(s.c.get(7));s.i=-1;s.f=None
    def __call__(s,k):
        k=min(max(0,int(k)),s.n-1)
        if k==s.i: return s.f.copy()
        if k<s.i or k>s.i+90: s.c.set(1,k);s.i=k-1
        while s.i<k:
            ok,f=s.c.read();s.i+=1
            if ok: s.f=f
        return s.f.copy()
TK,B1,TK2,B2=Rd('talk.mp4'),Rd('boat.mp4'),Rd('talk.mp4'),Rd('boat.mp4')
smap=np.zeros(VT+300,int)
for i,q in enumerate(S):
    e=q['t']+q['n']+q['k'];smap[q['t']:e]=np.arange(q['s'],q['s']+q['n']+q['k'])
    if i+1<len(S) and q['k']<30: h=q['k']//2;smap[e-h:e]=np.arange(S[i+1]['s']-h,S[i+1]['s'])
smap[VT:]=smap[VT-1]
ZM=[1.0,1.0,1.0,1.07,1.0,1.07,1.0,1.07,1.0,1.07,1.0,1.0,1.0,1.07,1.0,1.08,1.0,1.1]
def zoom(im,z,cx=540,cy=760): return im if z<1.002 else cv2.warpAffine(im,np.float32([[z,0,cx-cx*z],[0,z,cy-cy*z]]),(W,H),flags=cv2.INTER_LINEAR)
def seg(n):
    for i,q in enumerate(S):
        h=q['k']//2 if q['k']<30 else 0
        if n<q['t']+q['n']+q['k']-h: return i
    return len(S)-1
def talk(n,R=TK):
    i=seg(n);z=ZM[i]+.0045*min(6,max(0,(n-S[i]['t'])/F)); return zoom(R(smap[min(n,VT-1)]),z)
def boat(t,R=B1):
    if t<3.72: s=4.05+t;z=1.04+.02*t;c=(560,1150)
    elif t<10: s=28.86+(t-3.72)*.66;z=1.12;c=(620,900)
    else: s=13.0+(t-48.4);z=1.02 if t<50.4 else 1.22-.05*ez((t-50.4)/2);c=(640,1450)
    return zoom(R(s*F),z,*c)
def night(im,u):
    f=im.astype(np.float32)/255;g=f@np.float32([.2,.5,.3]);o=np.dstack([g*.62+f[:,:,0]*.12,g*.36+f[:,:,1]*.05,g*.2+f[:,:,2]*.06])**1.25
    return np.clip((f*(1-u)+o*u)*255,0,255).astype(np.uint8)
# סצנת הלילה
ca=cv2.imread('castle.png',-1);ca=ca[:,:900];s=1300/900;ca=cv2.resize(ca,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);CH=ca.shape[0]
al=ca[:,:,3:].astype(np.float32)/255;al[:,:]*=np.clip((np.arange(CH)[::-1]/420),0,1)[:,None,None];rgb=ca[:,:,:3].astype(np.float32)
g=rgb.mean(2,keepdims=True)/255;dark=(g**1.15*np.float32([96,62,44])[None,None]);
CAS=np.dstack([dark*al,al[:,:,0]*255]).astype(np.uint8)
rng=np.random.default_rng(4);LIT=np.zeros((CH,1300,3),np.float32);mask=al[:,:,0]>.95;k=0
while k<85:
    x,y=int(rng.integers(60,1230)),int(rng.integers(int(CH*.27),int(CH*.61)))
    if y+16<CH and mask[y-10:y+16,x-8:x+12].all() and (g[y,x,0]<.6): cv2.rectangle(LIT,(x,y),(x+4,y+9),(70,190,255),-1);k+=1
LIT=np.clip(LIT+cv2.GaussianBlur(LIT,(0,0),9)*2.2+cv2.GaussianBlur(LIT,(0,0),40)*3.,0,255).astype(np.uint8)
YW=1225
def lake(t,cap=True):
    u=t-54.45;on=ez((t-57.55)/.16);pre_=ez((t-56.2)/1.2)
    fr=cv2.convertScaleAbs(SKY,alpha=.85+.25*on).copy();z=1+.035*u+.05*ez((t-57.6)/.5)
    cw,ch=int(1300*z*.92),int(CH*z*.92);c=cv2.resize(CAS,(cw,ch));x=540-cw//2+20;y=YW-ch+30
    put(fr,cv2.convertScaleAbs(c,alpha=1),x,y,.25+.45*pre_+.3*on)
    if on>0:
        l=cv2.resize(LIT,(cw,ch));fl=on*(.92+.08*math.sin(t*17));put(fr,cv2.convertScaleAbs(np.dstack([l,np.zeros((ch,cw),np.uint8)]),alpha=float(fl)),x,y)
    # השתקפות
    hh=H-YW;yy=np.arange(hh);src=np.clip(YW-1-(yy*.92),0,YW-1).astype(np.float32);dx=(3+yy*.03)*np.sin(yy*.16+t*3.2)+2*np.sin(yy*.41-t*5)
    mx=(np.arange(W)[None]+dx[:,None]).astype(np.float32);my=np.repeat(src[:,None],W,1);rf=cv2.remap(fr,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    rf=rf.astype(np.float32)*(.62-.42*yy/hh)[:,None,None]+np.float32([20,10,4]);fr[YW:]=np.clip(rf,0,255)
    for k,(bx,by,bs,sp) in enumerate(((770,1290,.55,-16),(400,1330,.75,-20),(880,1420,1.05,-28),(520,1560,1.7,-38))):
        X=bx+sp*u*2.2;Y=by+4*math.sin(t*2.2+k*1.7)*bs;im=cv2.resize(BT,None,fx=bs,fy=bs)
        gl=np.zeros((int(260*bs),int(260*bs)),np.uint8);cv2.circle(gl,(gl.shape[1]//2,)*2,int(30*bs),255,-1);gl=cv2.GaussianBlur(gl,(0,0),34*bs)
        lx,ly=X+42*bs,Y+24*bs;put(fr,cv2.merge([(gl*.25).astype(np.uint8),(gl*.7).astype(np.uint8),gl,(gl*0).astype(np.uint8)]),lx-gl.shape[1]/2,ly-gl.shape[0]/2,.9);put(fr,cv2.convertScaleAbs(im,alpha=1),X,Y)
    return fr
LX=lambda j:930-(j*98 if j<5 else j*98+118)
def strip(fr,t):
    a0=10.95
    if t<a0: return
    if 48.2<t<58.9: return
    a=ez((t-a0)/.3)
    if t>79: a*=1-ez((t-79)/.3)
    if t>58.9: a*=ez((t-58.9)/.3)
    y=238;put(fr,WV,90,y+52+2*math.sin(t*2),a*.95)
    demo=t<13.7;bxm=LX(4)-108
    for j in range(8):
        lit=0
        if demo: lit=ez((t-K['five']-.09*j)/.12) if j<5 else ez((t-K['three']-.09*(j-5))/.12)
        else: lit=ez((t-NM[j][1])/.15)
        if t<14.1 and not demo: lit=max(lit,1-ez((t-13.7)/.3))
        px=LX(j);bob=3*math.sin(t*2+j)
        put(fr,L0,px-45,y-30+bob,a*(1-lit))
        if lit>0: p=1+.55*math.exp(-6*max(0,t-NM[j][1])) if not demo else 1; im=scl(L1,p);put(fr,im,px-im.shape[1]/2,y+15+bob-im.shape[0]/2,a*lit)
    # הסירה: בהדגמה באמצע, אחר כך מתקדמת עם הדמויות
    if demo:
        if t>=K['boat']: s=max(.05,back((t-K['boat'])/.3));im=scl(BT,.72*s);put(fr,im,bxm-im.shape[1]/2+8,y+48-im.shape[0]+3*math.sin(t*2.2),a)
    else:
        pts=[(13.7,bxm),(14.4,1010)]+[(q[1]-.05,None) for q in NM]
        x=bxm+(1030-bxm)*ez((t-13.7)/.6)
        for j,(nm,tn) in enumerate(NM[:5]): x+=(LX(j)-52-x)*ez((t-tn+.35)/.6)
        if t>47.4: x+=(bxm-x)*ez((t-47.4)/.5)
        for j in(5,6,7): x+=(LX(j)-52-x)*ez((t-NM[j][1]+.35)/.6)
        im=scl(BT,.72);put(fr,im,x-im.shape[1]/2,y+48-im.shape[0]+3*math.sin(t*2.2),a)
def names(fr,t):
    for j,(nm,tn) in enumerate(NM):
        nx=NM[j+1][1] if j<7 else 1e9;hold=min(2.3,nx-tn-.2)
        if tn-.03<=t<tn+hold:
            u=(t-tn+.03)/.32;o=1-ez((t-tn-hold+.25)/.25);im=NAME[j];q=im.copy();w=int(1080*(1-ez(u)))
            if w>0: q[:,:w]=0
            put(fr,q,0,1195-30*(1-o),o)
def caps(fr,t):
    for i,(a,b,p) in enumerate(C):
        if a-.03<=t<b:
            y=215 if t<4.95 or 48.6<t<54.4 else (270 if 54.4<=t<58.7 else 1445)
            s=.86+.14*back((t-a+.03)/.16);im=scl(CAP[i],s);put(fr,im,540-im.shape[1]/2,y+85-im.shape[0]/2,min(1,(t-a+.08)/.12));return
def slide(A,B,u,d): # גלישה עם טשטוש תנועה
    v=ez(u);x=int(W*v);o=np.empty_like(A)
    if d>0: o[:,:x]=B[:,W-x:];o[:,x:]=A[:,:W-x]
    else: o[:,:W-x]=A[:,x:];o[:,W-x:]=B[:,:x]
    k=int(90*math.sin(math.pi*min(1,max(0,u))))|1;return cv2.blur(o,(k,1)) if k>2 else o
def frame(n):
    t=n/F
    if t<4.85: fr=boat(t)
    elif t<5.13: fr=slide(boat(t),talk(n,TK2),(t-4.85)/.28,1)
    elif t<48.45: fr=talk(n)
    elif t<48.75: fr=slide(talk(n),boat(t,B2),(t-48.45)/.3,-1)
    elif t<54.45:
        u=ez((t-53.75)/.3);fr=boat(t,B2);fr=night(fr,u) if u>0 else fr
        if t>54.2: fr=cv2.addWeighted(fr,1-ez((t-54.2)/.25),lake(t),ez((t-54.2)/.25),0)
    elif t<58.95:
        fr=lake(t)
        if t>58.55: # חזרה דרך אור הפנס
            u=ez((t-58.55)/.38);r=int(5+1500*u*u);m=np.zeros((H,W),np.uint8);c=(560,1600-int(700*u));cv2.circle(m,c,r,255,-1,cv2.LINE_AA);B=talk(n);m3=cv2.merge([m]*3);fr=cv2.add(cv2.multiply(fr,255-m3,scale=1/255),cv2.multiply(B,m3,scale=1/255))
            cv2.circle(fr,c,r,(120,216,255),max(2,int(26*(1-u))),cv2.LINE_AA)
    elif t<VT/F: fr=talk(n)
    else:
        u=t-VT/F;fr=cv2.GaussianBlur(cv2.resize(lake(57.9+u*.35),(270,480)),(0,0),2.2);fr=cv2.convertScaleAbs(cv2.resize(fr,(W,H)),alpha=.42)
        put(fr,ENDL,0,int(30*(1-eo(u/.4))),ez(u/.25))
        if u<.3: fr=cv2.addWeighted(talk(VT-1),1-ez(u/.3),fr,ez(u/.3),0)
        if t>END-.5: fr=cv2.convertScaleAbs(fr,alpha=max(0,(END-t)/.5))
        return fr
    if 50.4<=t<50.65: fr=cv2.add(fr,(int(60*(1-(t-50.4)/.25)),)*3+(0,))
    strip(fr,t);names(fr,t);caps(fr,t);return fr
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]!='r':
        ims=[cv2.resize(frame(int(round(float(x)*F))),(300,533),interpolation=cv2.INTER_AREA) for x in a]
        while len(ims)%6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('test.jpg',np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]));sys.exit()
    p0,p1,out=int(a[1]),int(a[2]),a[3]
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-g','60',out],stdin=subprocess.PIPE)
    for n in range(p0,p1): w.stdin.write(np.ascontiguousarray(frame(n)).tobytes())
    w.stdin.close();w.wait()
