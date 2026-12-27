import partp as pp,reel as r,cv2,numpy as np,subprocess,sys
from reel import L,over,e,eo,full,BG,W,H,F
D=2.1; NI=int(D*F); LAND=1.45; CUTI=1.83; rng=np.random.default_rng(8)
FL=[(.10,.30,'t1',21.5,960,.7),(.42,.62,'d2',37.3,960,.8),(.74,.92,'t2',51.0,1250,.75),(1.04,1.20,'d2',61.0,760,.8),(1.30,1.45,'d1',4.2,960,.8)]
cl=[]
for a,b,f,t,cx,g in FL:
    x=np.frombuffer(subprocess.run(f'ffmpeg -v error -ss {t} -i {r.V}src/{f}.mp4 -frames:v 8 -vf fps=30 -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout,np.uint8).reshape(-1,868,1920,3); lut=np.uint8(255*(np.arange(256)/255)**g); cl.append([full(cv2.LUT(i,lut),cx,1.06) for i in x])
def freq(t):   # המחוג מחפש, מפספס קצת וחוזר
    k=[(0,87.4),(.36,91.2),(.68,97.4),(.98,103.6),(1.25,97.0),(1.45,95.5)]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<b: return x+(y-x)*e((t-a)/(b-a))
    return 95.5
def snow(n):
    s=rng.integers(0,256,(480,270),np.uint8); s=cv2.resize(s,(W,H),interpolation=cv2.INTER_NEAREST); s=cv2.merge([s]*3); s=cv2.convertScaleAbs(s,alpha=.42)
    y=(n*170)%H; s[y:y+90]=cv2.convertScaleAbs(s[y:y+90],alpha=1.8); s[::6]//=2; return s
def pre(n):   # תחילת השאלה: "איתמר" במלואו
    t=n/F; fr=r.studio_frame(n,t,0); over(fr,L['title'],0,112,1); over(fr,L['cr'],0,1640)
    if n>=-11: over(fr,L['c0'],0,1318+int(10*(1-eo((n+11)/F/.12))),min(1,(n+11)/F/.07+.3))
    return fr
def frame(n):
    t=n/F
    if t>=CUTI: return pp.frame(t-D,pp.LEAD[min(len(pp.LEAD)-1,int(round((t-CUTI)*F)))])
    act=[i for i,q in enumerate(FL) if q[0]<=t<q[1]]
    if act:
        i=act[0]; c=cl[i]; im=c[min(len(c)-1,int((t-FL[i][0])*F))].copy(); fr=cv2.addWeighted(im,.86,snow(n),.22,0)
        for _ in range(5): y=int(rng.integers(0,H-120)); h=int(rng.integers(12,90)); fr[y:y+h]=np.roll(fr[y:y+h],int(rng.integers(-70,70)),1)
    elif t<LAND: fr=cv2.addWeighted(snow(n),.75,BG,.8,0)
    else: fr=cv2.addWeighted(BG,1,snow(n),.5*max(0,1-(t-LAND)/.12),0)
    fr=np.ascontiguousarray(fr)
    Y=1010; fr[Y-110:Y+150]=np.uint8(fr[Y-110:Y+150]*.28+np.array([22,12,30])*.72)
    f=freq(t); PX=88
    for q in np.arange(82,110.01,.2):
        x=int(540+(q-f)*PX)
        if -5<x<W+5:
            b=abs(q-round(q))<.01; h=62 if b else (40 if abs(q*2-round(q*2))<.01 else 24); cv2.line(fr,(x,Y-80),(x,Y-80+h),(255,255,255) if b else (190,180,190),5 if b else 3,cv2.LINE_AA)
            if b and int(round(q))%2==0 and f'n{int(round(q))}' in L: over(fr,L[f'n{int(round(q))}'],x-80,Y+20)
    cv2.line(fr,(540,Y-125),(540,Y+135),(60,60,235),9,cv2.LINE_AA)
    for y in(Y-110,Y+150): cv2.line(fr,(0,y),(W,y),(77,207,255),4,cv2.LINE_AA)
    over(fr,L['ti'],0,360,1)
    if t>=LAND:
        s=1+.35*(1-eo((t-LAND)/.18)); im=L['fm']; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR); over(fr,im,540-im.shape[1]//2,1290-im.shape[0]//2,e((t-LAND)/.07))
        fl=max(0,1-(t-LAND)/.12); fr=cv2.addWeighted(fr,1,np.full_like(fr,255),.45*fl,0)
    over(fr,L['cr'],0,1640); return fr
if __name__=='__main__':
    if len(sys.argv)>1:
        A=[cv2.resize(frame(int(float(x)*F)) if float(x)<D else pp.frame(float(x)-D),(270,480),interpolation=cv2.INTER_AREA) for x in sys.argv[1:]]; cv2.imwrite('t.jpg',np.hstack(A)); sys.exit()
    p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i mix4.wav -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart reel4.mp4',shell=True,stdin=subprocess.PIPE)
    w=lambda x:p.stdin.write(cv2.cvtColor(x,cv2.COLOR_BGR2RGB).tobytes())
    for n in range(NI): w(frame(n))
    for n in range(pp.NP): w(pp.frame(n/F))
    for n in range(-17,0): w(pre(n))
    for n in range(r.NF): w(r.frame(n))
    p.stdin.close(); p.wait()
