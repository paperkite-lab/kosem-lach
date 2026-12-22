import cv2,numpy as np,subprocess,re
from playwright.sync_api import sync_playwright as P
s=open('x2.html').read().replace('if(i<3)','').replace("</script>","document.querySelectorAll('.b').forEach((b,i)=>{const v=b.querySelector('svg');if(v&&i>=+new URLSearchParams(location.search).get('k'))v.style.visibility='hidden'});if(!+new URLSearchParams(location.search).get('n'))document.querySelector('.n').style.visibility='hidden'</script>")
open('li.html','w').write(s)
I=[]
with P() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); g=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1.6)
    for k,n in [(i,0) for i in range(6)]+[(5,1)]:
        g.goto(f'file:///tmp/m/li.html?k={k}&n={n}'); g.wait_for_timeout(600); g.screenshot(path='q.png'); I.append(cv2.imread('q.png'))
    R=[g.evaluate(f"(()=>{{const r=document.querySelectorAll('.r')[{i}].getBoundingClientRect();return [r.x,r.y,r.width,r.height]}})()") for i in range(5)]
Z=1.6; W,H,F=1080,1920,30
bb=[]
for a,b_ in zip(I,I[1:]):
    y,x=np.where(cv2.absdiff(a,b_).max(2)>6); bb.append((x.min()-3,x.max()+4,y.min()-3,y.max()+4))
print([tuple(int(v/Z) for v in q) for q in bb])
T0=[1.0,2.3,3.6,4.9,6.2]; TN=7.4; END=10.2
ease=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
keys=[(0,540,960,1.0)]+[(t-.25,600,R[i][1]+R[i][3]/2+120,1.38) for i,t in enumerate(T0)]+[(TN-.2,540,1240,1.3),(TN+2.0,540,960,1.0)]
def cam(t):
    c=list(keys[0][1:])
    for a in keys[1:]:
        u=ease((t-a[0]+.35)/.7); c=[c[j]+(a[j+1]-c[j])*u for j in range(3)]
    return c
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','/home/claude/reshima.mp4'],stdin=subprocess.PIPE)
cur=I[0].copy()
for n in range(int(END*F)):
    t=n/F
    for i,t0 in enumerate(T0):
        if t0<=t<t0+.5:
            x0,x1,y0,y1=bb[i]; x=int(x0+(x1-x0)*min(1,(t-t0)/.26)); cur[y0:y1,x0:x]=I[i+1][y0:y1,x0:x]
    if t>=TN:
        x0,x1,y0,y1=bb[5]; ym=(y0+y1)//2
        for a,b_,ts,d in((y0,ym,TN,1.1),(ym,y1,TN+1.2,.5)):
            u=min(1,max(0,(t-ts)/d)); x=int(x1-(x1-x0)*u); cur[a:b_,x:x1]=I[6][a:b_,x:x1]
    cx,cy,z=cam(t); cx=min(max(cx,540/z),1080-540/z); cy=min(max(cy,960/z),1920-960/z)
    M=np.float32([[z/Z,0,540-cx*z],[0,z/Z,960-cy*z]])
    p.stdin.write(cv2.warpAffine(cur,M,(W,H),flags=cv2.INTER_AREA if z/Z<.7 else cv2.INTER_LINEAR).tobytes())
p.stdin.close();p.wait()
