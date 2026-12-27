from playwright.sync_api import sync_playwright as P
import base64,re
from plan import *
b=lambda p:base64.b64encode(open(p,'rb').read()).decode(); V='/home/claude/video5/'
import glob;BN=sorted(glob.glob('/home/claude/video5/ft/node_modules/@fontsource/bona-nova-sc/files/*hebrew-700*.woff2')+glob.glob('/home/claude/video5/ft/node_modules/@fontsource/bona-nova-sc/files/*hebrew-400*.woff2'))[-1]
CSS=f"@font-face{{font-family:G;src:url(data:font/woff2;base64,{b(V+'ft/node_modules/@fontsource/gveret-levin/files/gveret-levin-hebrew-400-normal.woff2')})}}@font-face{{font-family:R;src:url(data:font/ttf;base64,{b(V+'work/fonts/Eitan/desktop/FL-EitanRound-Bold.ttf')})}}@font-face{{font-family:B;font-weight:700;src:url(data:font/woff2;base64,{b(BN)})}}body{{margin:0;direction:rtl}}"
def box(w,h,st,t): return f'<div style="width:{w}px;height:{h}px;display:grid;place-content:center;text-align:center;{st}">{t}</div>'
S={}
for i,(x,y,t) in enumerate(CAP):
    t=re.sub(r'\*(.+?)\*',r'<b style="color:#ffcf4d;font-weight:400">\1</b>',t); S[f'c{i}']=(1080,300,box(1080,300,'font:80px/1.16 R;color:#fff;-webkit-text-stroke:15px #0d0b10e8;paint-order:stroke fill',f'<span>{t}</span>'))
TT=lambda a,b_,w,h,gap:box(w,h,'',f'<span style="font:{a}px/1.15 B;font-weight:700;color:#fff3d6;white-space:nowrap;text-shadow:0 4px 18px #000c">ריאיון ברשת ב\'</span><span style="font:{b_}px/1.3 R;color:#ffcf4d;margin-top:{gap}px;text-shadow:0 3px 14px #000c">לקראת בכורת "הארי פוטר"</span>')
S['title']=(1080,250,TT(104,50,1080,250,2)); S['ti']=(1080,460,TT(148,72,1080,460,14))
S['tag']=(1080,170,box(1080,170,'color:#fff;font:58px/1.15 R;text-shadow:0 3px 14px #000c','<span>איתמר לב אוחנה</span><span style="font-size:38px;color:#ffcf4d">מנהל האתר "קוסם לך?"</span>'))
S['cr']=(1080,50,box(1080,50,'font:27px R;color:#fff;opacity:.78;text-shadow:0 0 8px #000','<span>מתוך: חן ליברמן וליאל קייזר, כאן רשת ב\' &nbsp;|&nbsp; צילום: HBO</span>'))
lb=lambda t,n:box(460,150,'color:#fff;font:46px/1.15 R',f'<span>{t}</span><span style="font-size:38px;color:#ffcf4d">{n}</span>')
S['l1']=(460,150,lb('3 פרקים ראשונים','182 דקות')); S['l2']=(460,150,lb('הסרט הראשון','152 דקות'))
for k,t in(('p1','פרק 1'),('p2','פרק 2'),('p3','פרק 3'),('pf','סרט')): S[k]=(260,80,box(260,80,f'font:42px R;color:{"#2a0f14" if k!="pf" else "#fff"}',f'<span>{t}</span>'))
S['plus']=(420,110,box(420,110,'font:60px R;color:#ffcf4d;-webkit-text-stroke:12px #0d0b10;paint-order:stroke fill','<span>חצי שעה יותר</span>'))
S['when']=(1080,130,box(1080,130,'font:58px R;color:#fff','<span>הבכורה: שישי, 10:00 בבוקר</span>'))
with P() as p:
    br=p.chromium.launch()
    for k,(w,h,x) in S.items():
        g=br.new_page(viewport={'width':w,'height':h}); g.set_content(f'<style>{CSS}</style>{x}'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(90); g.screenshot(path=f'L_{k}.png',omit_background=True); g.close()
