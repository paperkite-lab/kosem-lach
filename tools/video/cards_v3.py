from playwright.sync_api import sync_playwright as P
import cv2,numpy as np,subprocess,math
N=[(0,'הארי','דומיניק מקלוקלין'),(1,'הרמיוני','אראבלה סטנטון'),(2,'רון','אליסטר סטאוט'),(4,'דמבלדור',"ג'ון לית'גו"),(6,'סנייפ','פאפא אסיידו'),(5,'מקגונגל',"ג'נט מקטיר")]
css=open('e.html').read().split('<style>')[1].split('</style>')[0]
D='/home/claude/video3/el/'
with P() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); g=b.new_page(viewport={'width':760,'height':1040})
    for i,(k,n,a) in enumerate(N):
        open('card.html','w').write(f'<meta charset=utf8><style>{css}body{{width:760px;height:1040px;background:transparent}}.ph{{box-shadow:none}}</style><body><div class=ph style="left:30px;top:30px;width:700px;height:980px"><div class=im style=height:748px><img src=char{k}.png style="object-position:50% 20%"></div><div class=n style="font-size:92px">{n}</div><div class=a style="font-size:40px">{a}</div></div>')
        g.goto('file:///tmp/m/card.html'); g.wait_for_timeout(400); g.screenshot(path=f'{D}card{i}.png',omit_background=True)
    g.set_viewport_size({'width':1080,'height':1920})
    w=open('e.html').read(); w=w[:w.index('<div class=p style=right:0>')]
    open('bg.html','w').write(w+'<div class=p style="right:auto;left:0"><svg class=w><rect width=100% height=100% filter=url(#w) /><path d="M360 0V1920M745 0V1920" stroke=#0a0503 stroke-width=5 opacity=.75 /></svg><div class=v></div><div class=cr style="left:60px;bottom:330px;direction:rtl">צילום: HBO</div></div>')
    g.goto('file:///tmp/m/bg.html'); g.evaluate("document.body.style.direction='ltr';document.body.style.width='1080px'"); g.wait_for_timeout(500); g.screenshot(path=D+'table.png')
bg=cv2.imread(D+'table.png'); C=[cv2.imread(f'{D}card{i}.png',-1) for i in range(6)]
pos=[(500,800,-6),(590,850,5),(490,900,-3),(585,810,7),(500,870,-7),(560,850,2)]; W,H=1080,1920; FPS=30
def put(fr,c,cx,cy,ang,s,lift):
    M=cv2.getRotationMatrix2D((380,520),ang,s); M[0,2]+=cx-380; M[1,2]+=cy-520
    M2=M.copy(); M2[0,2]+=6+lift*70; M2[1,2]+=14+lift*110
    q=cv2.resize(c[:,:,3],None,fx=.25,fy=.25); A=M2.copy(); A[:,:2]=M2[:,:2]; A[:,2]*=.25
    sh=cv2.warpAffine(q,A,(W//4,H//4)); k=int(5+lift*22)|1; sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),k/2),(W,H)); a=255-(sh*(.62-.3*lift)).astype(np.uint8)
    fr=cv2.multiply(fr,cv2.merge([a]*3),scale=1/255)
    w=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR); al=w[:,:,3]
    if al.max()==0: return fr
    m=cv2.merge([al]*3); return cv2.add(cv2.multiply(fr,255-m,scale=1/255),cv2.multiply(w[:,:,:3],m,scale=1/255))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','/home/claude/tnuat-tmunot.mp4'],stdin=subprocess.PIPE)
gap,dur=1.15,.36; base=bg.copy(); done=0
f=cv2.putText; 
for n in range(int((.4+6*gap+.9)*FPS)):
    t=n/FPS-.4; i=int(t//gap) if t>=0 else -1
    while done<min(i,6): x,y,r=pos[done]; base=put(base,C[done],x,y,r,1,0); done+=1
    fr=base
    if 0<=i<6:
        u=min(1,(t-i*gap)/dur); e=1-(1-u)**3; x,y,r=pos[i]; sd=1 if i%2 else -1
        fr=put(base.copy(),C[i],x+sd*820*(1-e),y+640*(1-e),r+sd*34*(1-e),1+.32*(1-e),1-e)
        j=(t-i*gap-dur*.8)
        if 0<j<.14: d=5*math.sin(j*70)*(1-j/.14); fr=cv2.warpAffine(fr,np.float32([[1.01,0,-5+d],[0,1.01,-9+d]]),(W,H))
    p.stdin.write(fr.tobytes())
p.stdin.close();p.wait()
