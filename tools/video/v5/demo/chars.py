import cv2,numpy as np,subprocess,json,sys
import onnxruntime as o
from huggingface_hub import hf_hub_download as h
o.set_default_logger_severity(3)
#   קובץ, שנייה, מרכז, זום מזערי, גמא, חיתוך מסכה x0,x1
C={'quir':('d1',77.1,830,0,.95,0,1500),'malf':('t2',24.43,960,2.3,.62,700,1250),'ron':('t2',45.8,1200,0,.68,500,1920),'herm':('d2',30.97,980,0,.78,300,1800),'mcg':('t2',11.43,1090,0,.66,300,1800),'dumb':('d2',.77,725,0,.72,0,1150),'snape':('d1',30.6,1140,1.75,.72,500,1700)}
W,H=1080,1920; so=o.SessionOptions(); so.enable_cpu_mem_arena=False; S=o.InferenceSession(h('tomjackson2023/rembg','isnet-general-use.onnx'),so); nm=S.get_inputs()[0].name; J={}
for k,(f,t,cx,z,g,x0,x1) in C.items():
    subprocess.run(f'ffmpeg -v error -y -ss {t} -i src/{f}.mp4 -frames:v 1 o/f_{k}.png',shell=True); im=cv2.imread(f'o/f_{k}.png')
    c=cv2.LUT(im,np.uint8(255*(np.arange(256)/255)**(.3 if k=='mcg' else g)))[:,x0:x1]; x=cv2.resize(c,(1024,1024))[:,:,::-1]/255.-.5
    y=S.run(None,{nm:x.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze(); y=(y-y.min())/(y.max()-y.min()); m=np.zeros((868,1920),np.uint8); m[:,x0:x1]=cv2.resize((y*255).astype(np.uint8),(x1-x0,868)); m=cv2.LUT(m,np.uint8(np.clip((np.arange(256)-150)*2.6 if k=='malf' else (np.arange(256)-40)*1.3,0,255)))
    n,lb,st,_=cv2.connectedComponentsWithStats((m>60).astype(np.uint8)); b=1+np.argmax(st[1:,4]); keep=cv2.dilate((lb==b).astype(np.uint8),np.ones((9,9))); m=m*keep
    if k in('quir','mcg'): m=np.uint8(m*np.clip(np.arange(868)/(230 if k=='quir' else 110),0,1)[:,None]**1.4)
    cv2.imwrite(f'o/m_{k}.png',m); top=0 if k=='quir' else int(st[b,1])
    K=max(z,1290/(868-top)); by=int(640+(868-top)*K); J[k]=dict(file=f,t=t,cx=cx,k=round(K,3),by=by,top=top,gamma=g)
    kf=cv2.LUT(im,np.uint8(255*(np.clip(np.arange(256)-3,0,255)/252)**g)); kf=cv2.addWeighted(kf,1.3,cv2.GaussianBlur(kf,(0,0),1.6),-.3,0)
    w=cv2.merge([cv2.resize(255-cv2.dilate(m,np.ones((31,31))),(480,217),interpolation=cv2.INTER_AREA).astype(np.float32)/255+1e-4]*3); s=cv2.resize(kf,(480,217),interpolation=cv2.INTER_AREA).astype(np.float32)
    far=cv2.GaussianBlur(s*w,(0,0),45)/cv2.GaussianBlur(w,(0,0),45); s=cv2.GaussianBlur(s*w+far*(1-w),(0,0),4); s=cv2.resize(np.uint8(np.clip(s,0,255)),(1920,868),interpolation=cv2.INTER_CUBIC)
    V=lambda a,q,b_,bv=1:cv2.warpAffine(a,np.float32([[q,0,540-cx*q],[0,q,b_-868*q]]),(W,H),flags=cv2.INTER_CUBIC if a.ndim==3 else 1,borderMode=bv)
    bg=V(s,2.5,1980); gr=cv2.merge([cv2.cvtColor(bg,6)]*3); bg=cv2.convertScaleAbs(cv2.addWeighted(bg,.45,gr,.55,0),alpha=.42 if gr.mean()>70 else .75)
    F,M=V(kf,K,by),V(m,K,by,0); sh=cv2.resize(cv2.GaussianBlur(cv2.resize(M,(135,240)),(0,0),5),(W,H)); fr=bg*(1-sh[...,None]/255*.5); a=M[...,None]/255.; fr=fr*(1-a)+F*a
    N=cv2.imread(f'o/n_{k}.png',-1); r=fr[165:725]; sd=cv2.GaussianBlur(N[:,:,3],(0,0),14)[...,None]/255*.6; r*=1-sd; al=N[:,:,3:]/255.; r[:]=r*(1-al)+N[:,:,:3]*al
    cv2.imwrite(f'o/s_{k}.png',np.uint8(np.clip(fr,0,255)))
json.dump(J,open('chars.json','w'),indent=1); print(J)
ims=[cv2.resize(cv2.imread(f'o/s_{k}.png'),(405,720),interpolation=cv2.INTER_AREA) for k in C]; f4=cv2.resize(cv2.imread('o/hag.png'),(405,720),interpolation=cv2.INTER_AREA)
seq=[f4]+ims; pad=lambda i:cv2.copyMakeBorder(i,8,8,8,8,cv2.BORDER_CONSTANT,value=(20,20,20))
rows=[np.hstack([pad(i) for i in seq[j:j+4]][::-1]) for j in(0,4)]; cv2.imwrite('o/all.jpg',np.vstack(rows),[1,92])
