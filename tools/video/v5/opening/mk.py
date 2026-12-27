import cv2,numpy as np,subprocess
from playwright.sync_api import sync_playwright as P
S=2.4
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1300,'height':2200},device_scale_factor=S);g.goto('file:///home/claude/video5/boat/page.html');g.wait_for_timeout(700);g.screenshot(path='page.png');r=g.eval_on_selector('.ph','e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]}');print(r,g.evaluate('document.body.scrollHeight'))
    g=b.new_page(viewport={'width':1080,'height':600});g.goto('file:///home/claude/video5/boat/cap.html');g.wait_for_timeout(500)
    for i in range(3): g.locator(f'#c{i}').screenshot(path=f'c{i}.png',omit_background=True)
W,H,F=1080,1920,30
pg=cv2.imread('page.png').astype(np.float32); h,w=pg.shape[:2]; rng=np.random.default_rng(3)
n=cv2.resize(rng.normal(0,1,(h//60,w//60)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*4+cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),1.5)*9
Y,X=np.mgrid[0:h,0:w].astype(np.float32); fold=-10*np.exp(-((Y-h*.5)/9)**2)-7*np.exp(-((X-w*.5)/9)**2)
pg=np.uint8(np.clip(pg+(n+fold)[...,None],0,255)); pgs=cv2.resize(pg,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def rd(a,d):
    x=subprocess.run(f'ffmpeg -v error -ss {a} -t {d} -i /mnt/user-data/uploads/IMG_5125.mov -vf fps={F},scale=1620:2880 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout
    return np.frombuffer(x,np.uint8).reshape(-1,2880,1620,3)
A=rd(3.6,5.4);B=rd(27.9,3.0);print(len(A),len(B))
rx,ry,rw,rh=r; Cx,Cy=rx+rw/2,ry+rh/2
CY0=600 # חיתוך 3:4 מהמקור: 1620x2160
cut=[0,int(1620*.0)]
e=lambda u:(lambda v:v*v*v*(v*(6*v-15)+10))(min(1,max(0,u)))
Z0,Z1=2.3,3.1; T1=5.3; T2=T1+2.6; N=int(T2*F)
caps=[cv2.imread(f'c{i}.png',-1).astype(np.float32) for i in range(3)]; CT=[(.25,2.35,0,1475),(3.65,5.22,1,250),(5.42,7.8,2,250)]
ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -movflags +faststart demo.mp4',shell=True,stdin=subprocess.PIPE)
vg=np.clip(1.06-.34*(((np.mgrid[0:H,0:W][1]-540)/760.)**2+((np.mgrid[0:H,0:W][0]-960)/1350.)**2),0,1).astype(np.float32)
for n in range(N):
    t=n/F
    if t<T1:
        u=e((t-Z0)/(Z1-Z0)); k0=.772+.018*t; k=np.exp(np.log(k0)*(1-u)+np.log(H/rh)*u); a=np.radians(-3.2*(1-u))
        c,s=np.cos(a)*k,np.sin(a)*k; fx,fy=650*(1-u)+(Cx+18)*u,1125*(1-u)+Cy*u  # נקודת הדף שבמרכז
        M=lambda q:np.float32([[c/q,-s/q,540-(c*fx-s*fy)],[s/q,c/q,960-(s*fx+c*fy)]])
        base=np.full((H,W,3),(24,30,38),np.uint8)
        if u<1: base=cv2.warpAffine(pgs if k<1.2 else pg,M(S/2 if k<1.2 else S),(W,H),dst=base,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_TRANSPARENT)
        im=A[min(n,len(A)-1)][CY0:CY0+2160]; q=1620/rw
        im=cv2.resize(im,(810,1080),interpolation=cv2.INTER_AREA) if k<1.2 else im; q=im.shape[1]/rw
        m=M(q).copy(); m[:,2]=[c*rx-s*ry+540-(c*fx-s*fy),s*rx+c*ry+960-(s*fx+c*fy)]
        ph=cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_LINEAR); mk=cv2.warpAffine(np.full(im.shape[:2],255,np.uint8),m,(W,H),flags=cv2.INTER_LINEAR)
        if u<1:
            gy=cv2.cvtColor(ph,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; gy=np.clip((gy-.08)*1.18,0,1)**.9
            old=np.dstack([gy*192+18,gy*216+20,gy*228+24]); ce=e((t-Z0-.25)/.55); ph=np.uint8(np.clip(old*(1-ce)+ph*ce,0,255))
            m3=(mk.astype(np.float32)/255)[...,None]; fr=base*(1-m3)+ph*m3; vv=vg*(1-u)+u; fr=np.uint8(np.clip(fr*vv[...,None],0,255))
        else:
            v=e((t-Z1)/.75); z=(1920/2160)*(1-v)+(1080/1620)*v; cx=(810+18*1620/rw)*(1-v)+810*v; cy=(CY0+1080)*(1-v)+1440*v
            fr=cv2.warpAffine(A[min(n,len(A)-1)],np.float32([[z,0,540-cx*z],[0,z,960-cy*z]]),(W,H),flags=cv2.INTER_AREA if z<.7 else cv2.INTER_LINEAR)
    else:
        j=min(int((t-T1)*F),len(B)-1); z=1080/1620*(1.0+.02*(t-T1)); fr=cv2.warpAffine(B[j],np.float32([[z,0,540-810*z],[0,z,960-1440*z]]),(W,H),flags=cv2.INTER_AREA)
    for a0,b0,i,y in CT:
        if a0<=t<b0:
            al=min(1,(t-a0)/.12,(b0-t)/.1); q=caps[i]; m=q[:,:,3:]/255*al; z=fr[y:y+200].astype(np.float32); fr=fr.copy(); fr[y:y+200]=np.uint8(z*(1-m)+q[:,:,:3]*m)
    ff.stdin.write(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB).tobytes())
ff.stdin.close();ff.wait()
