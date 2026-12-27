import reel as r,cv2,numpy as np
from reel import L,over,e,eo,BG,W,H,F
PS=[(54.70,56.50),(57.34,59.46),(59.90,60.96)]; PD=4.96; NP=round(PD*F)   # 149 פריימים
ST=np.concatenate([r.studio(0,a,round((b-a)*F)) for a,b in PS]); LEAD=r.studio(0,54.70-.27,9)
LG=[]
import subprocess
x=np.frombuffer(subprocess.run(f'ffmpeg -v error -i {r.V}work/logo/logo.mp4 -t 3.4 -vf fps=30,crop=1080:300:0:710 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout,np.uint8).reshape(-1,300,1080,3)
for i in x:
    a=np.clip((i.max(2).astype(np.float32)-62)/120,0,1); c=i.astype(np.float32)/np.maximum(i.max(2,keepdims=True),1)*np.clip(i.max(2,keepdims=True)*1.05,0,255); LG.append(cv2.resize(np.dstack([np.uint8(np.clip(c,0,255)),np.uint8(a*255)]),None,fx=1.3,fy=1.3,interpolation=cv2.INTER_CUBIC))
MP=r.rmask(1040,670,22)
CP=[(0.08,1.75,'pc0'),(1.84,2.68,'pc1'),(2.7,3.8,'pc2')]
def frame(t,im=None):
    if im is None: im=ST[min(len(ST)-1,max(0,int(round(t*F))))]
    z=.95+.03*max(0,t)/5; fr=BG.copy(); M=np.float32([[z,0,540-520*z],[0,z,372]]); s=cv2.warpAffine(im[:670],M,(W,H),flags=cv2.INTER_CUBIC); m=cv2.merge([cv2.warpAffine(MP,M,(W,H))]*3)
    fr=cv2.add(cv2.multiply(fr,255-m,scale=1/255),cv2.multiply(s,m,scale=1/255)); over(fr,L['title'],0,112,1)
    if t>=3.8: over(fr,LG[min(len(LG)-1,int((t-3.8)*F*1.5)+11)],-162,1175,1)
    for a,b,k in CP:
        if a<=t<b: over(fr,L[k],0,1345+int(10*(1-eo((t-a)/.12))),min(1,(t-a)/.07+.3))
    over(fr,L['cr'],0,1640); return fr
