import cv2,numpy as np,subprocess,sys,collections
W,H,F=1080,1920,30; P0=47; RES=153; END=228   # פריימים: עצירה, המשך, סוף
def rd(a,n):
    x=subprocess.run(f'ffmpeg -v error -ss {a} -i src/t1.mp4 -frames:v {n} -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout
    return np.frombuffer(x,np.uint8).reshape(-1,868,1920,3)
A=rd(45.5-P0/F,P0+1); B=rd(45.5,27); C=rd(46.46,45); print(len(A),len(B),len(C))
g=lambda p:np.uint8(np.clip(255*(np.clip(np.arange(256)-4,0,255)/251)**p,0,255)); LUT=g(.70); L2=g(.82)
def grade(im,l=LUT):
    im=cv2.LUT(im,l); return cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0)
def view(im,cx,k,by,bv=cv2.BORDER_REPLICATE,ip=cv2.INTER_CUBIC):   # cx במקור למרכז, תחתית המקור ב-by
    return cv2.warpAffine(im,np.float32([[k,0,540-cx*k],[0,k,by-868*k]]),(W,H),flags=ip,borderMode=bv)
K0=1920/864; CX=1092
from scipy.ndimage import gaussian_filter1d as g1
CXT=g1(np.interp(np.arange(P0+40),[0,8,18,33,40,47],[1300,1290,1200,1185,1120,CX]),4); CXT+=(CX-CXT[P0])*np.clip(np.arange(P0+40)/P0,0,1)**3
KF=grade(A[-1]); M=cv2.imread('o/k_mask.png',0); M=cv2.LUT(M,np.uint8(np.clip((np.arange(256)-40)*1.3,0,255)))
MB=cv2.dilate(M,np.ones((31,31),np.uint8)); w_=cv2.merge([cv2.resize(255-MB,(480,217),interpolation=cv2.INTER_AREA).astype(np.float32)/255+1e-4]*3); k_=cv2.resize(KF,(480,217),interpolation=cv2.INTER_AREA).astype(np.float32)
far_=cv2.GaussianBlur(k_*w_,(0,0),45)/cv2.GaussianBlur(w_,(0,0),45); near_=k_*w_+far_*(1-w_); s=cv2.GaussianBlur(near_,(0,0),3); s=view(cv2.resize(np.uint8(np.clip(s,0,255)),(1920,868),interpolation=cv2.INTER_CUBIC),CX,K0*1.12,1920+60); s=cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC)
gr=cv2.cvtColor(cv2.cvtColor(s,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); BGD=cv2.convertScaleAbs(cv2.addWeighted(s,.45,gr,.55,0),alpha=.95)
e=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u))); eo=lambda u:1-(1-min(1,max(0,u)))**4
L={k:cv2.imread(f'o/{k}.png',-1) for k in 'name pause play c0 c1 c2 c3 cr'.split()}
# סדר כתיבה: מרחק גאודזי לאורך כל קו, אות אחר אות מימין לשמאל
q=3; al=L['name'][:,:,3]; sm=cv2.resize(al,(360,560//q),interpolation=cv2.INTER_AREA)>90
nc,lb,st,_=cv2.connectedComponentsWithStats(sm.astype(np.uint8),connectivity=8); od=sorted(range(1,nc),key=lambda i:-(st[i,0]+st[i,2])); print('קווים',nc-1)
T=np.full(sm.shape,9.,np.float32); t0=0; spans=[]
for i in od:
    ys,xs=np.where(lb==i); j=np.argmin(ys*1.0+(xs-xs.min())*.6) if st[i,2]>12 else np.argmin(ys); D={(ys[j],xs[j]):0}; dq=collections.deque([(ys[j],xs[j])])
    while dq:
        y,x=dq.popleft()
        for a in(-1,0,1):
            for b in(-1,0,1):
                p=(y+a,x+b)
                if p not in D and 0<=p[0]<sm.shape[0] and 0<=p[1]<360 and lb[p]==i: D[p]=D[(y,x)]+1; dq.append(p)
    m=max(D.values()); d=m/900+.03
    for p,v in D.items(): T[p]=t0+d*v/m
    spans.append((t0,d)); t0+=d+.045
print('כתיבה',round(t0,2)); np.save('o/spans.npy',spans)
Tn=T.copy(); far=T>8; k3=np.ones((3,3),np.uint8)
for _ in range(4): z=cv2.erode(Tn,k3); Tn=np.where(Tn>8,z,Tn)
TT=cv2.GaussianBlur(cv2.resize(Tn,(1080,560),interpolation=cv2.INTER_LINEAR),(0,0),1.2)
def over(fr,im,x,y,a=1.,mask=None,s=1.):
    if s!=1.: im=cv2.warpAffine(im,cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),0,s),(im.shape[1],im.shape[0]))
    h,w=im.shape[:2]; r=fr[y:y+h,x:x+w].astype(np.float32); m=im[:,:,3].astype(np.float32)/255*a
    if mask is not None: m=m*mask
    r+= (im[:,:,:3]-r)*m[...,None]; fr[y:y+h,x:x+w]=np.clip(r,0,255).astype(np.uint8)
SH=np.dstack([np.zeros((560,1080,3),np.uint8),np.full_like(al,150)])
def paused(n):
    u=eo((n-P0)/13) if n<RES-8 else 1-e((n-(RES-8))/8); hold=(n-P0)/F
    k=K0+(1.60-K0)*u+.018*hold*u; bgk=BGD; full=view(KF,CX,K0,1920)
    if u<=0: return full
    fr=cv2.addWeighted(full,1-u,bgk,u,0) if u<1 else bgk.copy()
    f=view(KF,CX,k,1920); m=view(M,CX,k,1920,cv2.BORDER_CONSTANT,cv2.INTER_LINEAR)
    f=cv2.LUT(f,np.uint8(255*(np.arange(256)/255)**(1-.2*u)))
    sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(135,240)),(0,0),5),(W,H)); fr=cv2.multiply(fr,cv2.merge([255-cv2.convertScaleAbs(sh,alpha=.55*u)]*3),scale=1/255)
    m3=cv2.merge([m]*3); return cv2.add(cv2.multiply(fr,255-m3,scale=1/255),cv2.multiply(f,m3,scale=1/255))
NY=165; WS=P0+13; CAP=[(3,45,'c0'),(66,97,'c1'),(98,142,'c2'),(160,222,'c3')]
def frame(n):
    if n<P0: fr=view(grade(A[n]),CXT[n],K0,1920)
    elif n<RES: fr=paused(n)
    elif n-RES<27: fr=view(grade(B[n-RES]),CX,K0,1920)
    else: fr=view(grade(C[min(n-RES-27,len(C)-1)],L2),570,K0,1920)
    fr=np.ascontiguousarray(fr)
    if P0<=n<P0+13: v=n-P0; over(fr,L['pause'],390,300,min(1,(13-v)/5),s=.8+.2*eo(v/4))
    if n>=WS and n<RES:
        t=(n-WS+1)/F; m=np.clip((t-TT)/.03,0,1); 
        o=max(0,(n-(RES-11))/7); a=max(0,1-o)
        over(fr,SH,0,NY+6,.45*a,cv2.GaussianBlur(np.float32((TT<t)&(al>40))*0+np.float32(m*(al>40)),(0,0),14)*1.6); over(fr,L['name'],0,NY,a,m)
    if RES-6<=n<RES+7: v=n-RES+6; over(fr,L['play'],390,300,min(1,(13-v)/5),s=.8+.2*eo(v/4))
    for a,b,k in CAP:
        if a<=n<b: over(fr,L[k],0,1330,min(1,(n-a+1)/3))
    over(fr,L['cr'],630,1660)
    return fr
if __name__=='__main__':
    if len(sys.argv)>1:
        ims=[cv2.resize(frame(int(x)),(270,480),interpolation=cv2.INTER_AREA) for x in sys.argv[1:]]
        cv2.imwrite('o/test.jpg',np.vstack([np.hstack(ims[i:i+7]) for i in range(0,len(ims),7)])); sys.exit()
    p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i mix.wav -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart demo.mp4',shell=True,stdin=subprocess.PIPE)
    for n in range(END): p.stdin.write(cv2.cvtColor(frame(n),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait()
