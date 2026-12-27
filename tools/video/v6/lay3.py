from playwright.sync_api import sync_playwright as P
import re
exec(open('lay.py').read().split("S={}")[0]); S={}
for i,t in enumerate(['*איתמר לב אוחנה*, שלום.','שלום, בוקר טוב.','מנהל אתר המעריצים','*"קוסם לך?"*']):
    t=re.sub(r'\*(.+?)\*',r'<b style="color:#ffcf4d;font-weight:400">\1</b>',t); S[f'pc{i}']=(1080,250,box(1080,250,'font:80px/1.16 R;color:#fff;-webkit-text-stroke:15px #0d0b10e8;paint-order:stroke fill',f'<span>{t}</span>'))
S['pn']=(1080,90,box(1080,90,'font:60px R;color:#fff;text-shadow:0 3px 14px #000c','<span>איתמר לב אוחנה, מנהל האתר</span>'))
with P() as p:
    br=p.chromium.launch()
    for k,(w,h,x) in S.items():
        g=br.new_page(viewport={'width':w,'height':h}); g.set_content(f'<style>{CSS}</style>{x}'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(90); g.screenshot(path=f'L_{k}.png',omit_background=True); g.close()
