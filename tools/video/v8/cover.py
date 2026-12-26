import sys;sys.argv=['x']
from comp import *
from rembg import remove,new_session
SHT=300
t=68.75
fr=talk(t,SHT)
m=remove(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB),session=new_session('u2net_human_seg'),only_mask=True);m=cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),1.2)
bg=cv2.convertScaleAbs(fr,alpha=.42);bg=cv2.addWeighted(bg,1,np.full_like(bg,(70,36,16)),.55,0)
clip=I1(302.6*I1.fps)[72:648];w=900;x=640-450;im=cv2.resize(clip[:,x:x+900],(900,576),interpolation=cv2.INTER_CUBIC)
g=np.zeros_like(bg);g[470:1046,90:990]=im;g=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(108,192)),(0,0),12),(W,H));bg=cv2.add(bg,cv2.convertScaleAbs(g,alpha=.75))
cv2.rectangle(bg,(72,452),(1008,1064),(14,12,12),-1);bg[470:1046,90:990]=im
a=cv2.merge([m]*3);sh=cv2.GaussianBlur(a,(0,0),24);bg=cv2.multiply(bg,255-cv2.convertScaleAbs(sh,alpha=.55),scale=1/255)
out=cv2.add(cv2.multiply(bg,255-a,scale=1/255),cv2.multiply(fr,a,scale=1/255));cv2.imwrite('cv_bg.png',out)
from playwright.sync_api import sync_playwright
FD='file:///home/claude/video5/work/fonts/'
seg=''.join(f'<i style="width:30px;height:62px;background:{"#7dff8a" if j<9 else "#2c3e34"}"></i>' for j in range(14))
h=f'''<meta charset=utf8><style>@font-face{{font-family:Ei;src:url({FD}Eitan/desktop/FL-Eitan-Bold.ttf)}}@font-face{{font-family:Te;src:url({FD}Teletext/desktop/FL-Teletext-Regular.ttf)}}body{{margin:0;direction:rtl;width:1080px;height:1920px;background:url(cv_bg.png);position:relative}}</style>
<div style="position:absolute;top:272px;width:1080px;text-align:center;font:186px/1 Ei;color:#ffd23f;-webkit-text-stroke:22px #0d1118;paint-order:stroke fill">אז קסם לי?</div>
<div style="position:absolute;top:1568px;left:50%;transform:translateX(-50%);background:rgba(9,14,12,.88);border-radius:14px;padding:16px 28px 18px;display:flex;align-items:center;gap:28px"><b style="font:70px/1 Te;font-weight:400;color:#7dff8a">התלהבות</b><span style="display:flex;gap:9px">{seg}</span></div>'''
open('cv.html','w').write(h)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport=dict(width=1080,height=1920));pg.goto('file:///home/claude/video8/cv.html');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(400);pg.screenshot(path='reel8-cover.jpg',type='jpeg',quality=94);b.close()
c=cv2.imread('reel8-cover.jpg');cv2.imwrite('sh/cv.jpg',np.hstack([cv2.resize(c,(540,960)),cv2.copyMakeBorder(cv2.resize(c[240:1680],(540,720)),0,240,0,0,0)]))
