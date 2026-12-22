import cv2,numpy as np,subprocess,math,re
from playwright.sync_api import sync_playwright as P
s=open('x1.html').read().replace('background:url(2v.png)','background:transparent')
O={}
with P() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); g=b.new_page(viewport={'width':1080,'height':1920})
    g.goto('file:///tmp/m/a.html#E'); g.wait_for_timeout(700); g.screenshot(path='q.png'); env=cv2.imread('q.png')
    for sec in range(6):
        for pl in(0,1):
            t=s.replace('10:00',f'10:00:0{sec}').replace('ניגון',f'<span style="visibility:{"visible" if pl else "hidden"}">ניגון')
            if not pl: t=t.replace('<svg ','<svg style="visibility:hidden" ')
            open('vv.html','w').write(t); g.goto('file:///tmp/m/vv.html'); g.wait_for_timeout(200); g.screenshot(path='q.png',omit_background=True); O[sec,pl]=cv2.imread('q.png',-1)
W,H,F=1080,1920,30; rng=np.random.default_rng(4)
noise=[cv2.resize(rng.integers(0,64,(960,540),np.uint8),(W,H),interpolation=cv2.INTER_NEAREST) for _ in range(8)]
scan=np.full((H,W,3),255,np.uint8); scan[::4]=205; scan[1::4]=225
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','/home/claude/vhs.mp4'],stdin=subprocess.PIPE)
lut=np.clip(np.arange(256)*.86+26,0,255).astype(np.uint8)
yy=np.arange(H)
for n in range(6*F):
    t=n/F; z=1+.035*t
    M=np.float32([[z,0,540*(1-z)+2*math.sin(t*3)],[0,z,960*(1-z)]]); fr=cv2.warpAffine(env,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    sm=cv2.resize(cv2.resize(fr,(360,1920),interpolation=cv2.INTER_AREA),(W,H)); bl,gr,re_=cv2.split(sm)
    fr=cv2.merge([np.roll(bl,-7,1),gr,np.roll(re_,7,1)]); fr=cv2.LUT(fr,lut)
    o=O[int(t),1 if (t%1)<.65 else 0]; al=o[:,:,3]; m=cv2.merge([al]*3); fr=cv2.add(cv2.multiply(fr,255-m,scale=1/255),cv2.multiply(o[:,:,:3],m,scale=1/255))
    fr=cv2.add(fr,cv2.merge([noise[n%8]]*3)); fr=cv2.subtract(fr,(24,24,24,0)); fr=cv2.multiply(fr,scan,scale=1/255)
    k=(max(0,1-t/.55) if t<.55 else max(0,(t-5.65)/.35))
    by=int(H*1.15-(t*420)%(H*1.35)); dx=np.round(1.6*np.sin(yy/31+t*9)).astype(np.float32)
    band=np.abs(yy-by)<48; dx[band]+=rng.normal(0,26,band.sum()); dx+=k*90*np.sin(yy/60+t*40)
    roll=int(k*k*700); mx=(np.arange(W)[None]+dx[:,None]).astype(np.float32); my=np.repeat(((yy+roll)%H)[:,None],W,1).astype(np.float32)
    fr=cv2.remap(fr,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    a,b_=max(0,by-48),min(H,by+48)
    if b_>a:
        nz=cv2.resize(rng.integers(0,255,((b_-a+3)//4,W//12),np.uint8),(W,b_-a),interpolation=cv2.INTER_NEAREST); nz=cv2.threshold(nz,190,170,cv2.THRESH_TOZERO)[1]; fr[a:b_]=cv2.add(fr[a:b_],cv2.merge([nz//2]*3))
    if k>.75: q=noise[(n*3)%8]; fr=cv2.addWeighted(fr,1-(k-.75)*3,cv2.merge([q*3]*3),(k-.75)*3,0)
    p.stdin.write(fr.tobytes())
p.stdin.close();p.wait()
