from playwright.sync_api import sync_playwright as P
exec(open('lay.py').read().split("S={}")[0])
S={'ti':(1080,460,box(1080,460,'font:176px/1.12 G;color:#fff3d6;text-shadow:0 6px 26px #000c','<span>דיברתי ברדיו<br>על הארי פוטר</span>')),
 'fm':(700,220,'<div style="width:700px;height:220px;display:flex;direction:ltr;align-items:baseline;justify-content:center;gap:18px;color:#ffcf4d;font:170px/220px R;text-shadow:0 4px 20px #000a">95.5<span style="font-size:64px;color:#fff">FM</span></div>')}
for i in range(84,109,2): S[f'n{i}']=(160,70,box(160,70,'font:50px R;color:#fff;direction:ltr',f'<span>{i}</span>'))
with P() as p:
    br=p.chromium.launch()
    for k,(w,h,x) in S.items():
        g=br.new_page(viewport={'width':w,'height':h}); g.set_content(f'<style>{CSS}</style>{x}'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(90); g.screenshot(path=f'L_{k}.png',omit_background=True); g.close()
