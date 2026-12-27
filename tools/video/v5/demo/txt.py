from playwright.sync_api import sync_playwright as P
G='ft/node_modules/@fontsource/gveret-levin/files/gveret-levin-hebrew-400-normal.woff2'
import base64
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
CSS=f"@font-face{{font-family:G;src:url(data:font/woff2;base64,{b(G)})}}@font-face{{font-family:R;src:url(data:font/ttf;base64,{b('work/fonts/Eitan/desktop/FL-EitanRound-Bold.ttf')})}}body{{margin:0;direction:rtl}}"
cap=lambda t:f'<div style="width:1080px;height:340px;display:grid;place-content:center;text-align:center;font:78px/1.18 R;color:#fff;-webkit-text-stroke:15px #0d0b10e6;paint-order:stroke fill">{t}</div>'
y=lambda t:f'<b style="color:#ffcf4d;font-weight:400">{t}</b>'
S={'name':(1080,560,'<div style="width:1080px;height:560px;display:grid;place-content:center;font:296px/1.2 G;color:#fff3d6">האגריד</div>'),
'c0':(1080,340,cap('<span>ראשון מגיע '+y('האגריד')+'.</span>')),'c1':(1080,340,cap('<span>ענק, שעיר,</span>')),'c2':(1080,340,cap('<span>והכי '+y('טוב לב')+' שיש.</span>')),'c3':(1080,340,cap('<span>הוא זה שמספר להארי<br>שהוא '+y('קוסם')+'.</span>')),
'cr':(400,60,'<div style="font:30px R;color:#fff;opacity:.8;text-shadow:0 0 8px #000;padding:8px">צילום: HBO</div>')}
sk='<svg width=300 height=300 viewBox="0 0 300 300" fill=none stroke="#fff3d6" stroke-width=26 stroke-linecap=round stroke-linejoin=round>'
S['pause']=(300,300,sk+'<path d="M108 62C104 118 112 176 106 240"/><path d="M194 58C198 120 189 182 195 238"/></svg>')
S['play']=(300,300,sk+'<path d="M96 60C100 122 92 184 98 242C146 214 192 184 232 152C190 122 146 90 96 60Z"/></svg>')
with P() as p:
    br=p.chromium.launch(); 
    for k,(w,h,x) in S.items():
        g=br.new_page(viewport={'width':w,'height':h}); g.set_content(f'<style>{CSS}</style>{x}'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(150); g.screenshot(path=f'o/{k}.png',omit_background=True); g.close()
with P() as p:
    br=p.chromium.launch()
    for k,t in dict(quir='קווירל',malf='מאלפוי',ron='רון',herm='הרמיוני',mcg='מקגונגל',dumb='דמבלדור',snape='סנייפ').items():
        g=br.new_page(viewport={'width':1080,'height':560}); g.set_content(f'<style>{CSS}</style><div style="width:1080px;height:560px;display:grid;place-content:center;color:#fff3d6;font:296px/1.2 G"><span id=s style="white-space:nowrap">{t}</span></div>'); g.wait_for_timeout(200)
        g.evaluate('()=>{const s=document.getElementById("s"),w=s.getBoundingClientRect().width;s.style.fontSize=Math.min(320,296*900/w)+"px"}'); g.screenshot(path=f'o/n_{k}.png',omit_background=True); g.close()
