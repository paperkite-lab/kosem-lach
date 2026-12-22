# שכבות: רשימה, חולצה, כתוביות, טלטקסט
import json,re,os
os.chdir('/tmp/m')
from playwright.sync_api import sync_playwright as P
O='/home/claude/video3/b/'
s=open('x2.html').read().replace('if(i<3)','').replace("</script>","const q=new URLSearchParams(location.search);document.querySelectorAll('.b').forEach((b,i)=>{const v=b.querySelector('svg');if(v&&i>=+q.get('k'))v.style.visibility='hidden'});if(!+q.get('n'))document.querySelector('.n').style.visibility='hidden'</script>")
open('li.html','w').write(s)
e=open('e.html').read(); sty=e.split('<style>')[1].split('</style>')[0]; flt=e[e.index('<svg width=0'):e.index('<div class=p style=right:0>')]
sh=e[e.index('<svg style="position:absolute;inset:0;filter:drop-shadow'):]; sh=sh[:sh.index('</svg>')+6]
sh=sh.replace('#b9443c','#7393ba').replace('#7d2a26','#26354f').replace('#e6ddc9','#7393ba').replace('fill=#efe7d4','fill=#b8474a').replace('stroke=#3a1512','stroke=#2b2f45')
sh=re.sub(r'<path d="M157 520H523M158 548H522"[^>]*/>','',sh)
wood='<svg class=w><rect width=100% height=100% filter=url(#w) /><path d="M360 0V1920M745 0V1920" stroke=#0a0503 stroke-width=5 opacity=.75 /></svg>'
sh=sh.replace('translate(150 230)','translate(150 150)').replace('translate(190 960)','translate(190 800)')
def shirt(k):
    x=sh
    if k<1: x=x.replace('>26</text>','></text>')
    if k<2: x=x.replace('>697</text>','></text>')
    return f'<meta charset=utf8><style>{sty}body{{margin:0;background:#1d120b;direction:ltr}}.p{{left:0}}</style><body>{flt}<div class=p>{wood}{x}<div class=v></div></div>'
FT="@font-face{font-family:R;src:url(/home/claude/fonts/Eitan/desktop/FL-EitanRound-Bold.ttf)}@font-face{font-family:T;src:url(/home/claude/fonts/Teletext/desktop/FL-Teletext-Regular.ttf)}@font-face{font-family:G;src:url(node_modules/@fontsource/gveret-levin/files/gveret-levin-hebrew-400-normal.woff2)}@font-face{font-family:G2;src:url(node_modules/@fontsource/gveret-levin/files/gveret-levin-latin-400-normal.woff2)}@font-face{font-family:H;src:url(/home/claude/fonts/Eitan/desktop/FL-Eitan-Bold.ttf)}"
CAP=json.load(open(O+'caps.json'))
with P() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files'])
    g=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1.6)
    for k,n in [(i,0) for i in range(6)]+[(5,1)]:
        g.goto(f'file:///tmp/m/li.html?k={k}&n={n}'); g.wait_for_timeout(500); g.screenshot(path=f'{O}li{k}{n}.png')
    R=[g.evaluate(f"(()=>{{const r=document.querySelectorAll('.r')[{i}].getBoundingClientRect();return [r.x,r.y,r.width,r.height]}})()") for i in range(5)]
    json.dump(R,open(O+'rows.json','w'))
    g=b.new_page(viewport={'width':1080,'height':1920})
    for k in range(3):
        open('sh.html','w').write(shirt(k)); g.goto('file:///tmp/m/sh.html'); g.wait_for_timeout(500); g.screenshot(path=f'{O}sh{k}.png')
    g.goto('file:///tmp/m/a.html#E'); g.wait_for_timeout(500); g.screenshot(path=O+'env.png')
    g=b.new_page(viewport={'width':1080,'height':340})
    for i,(t0,t1,t) in enumerate(CAP):
        t=re.sub(r'\*(.+?)\*',r'<b>\1</b>',t).replace('|','<br>')
        open('c.html','w').write(f'<meta charset=utf8><style>{FT}body{{margin:0;direction:rtl;background:transparent}}p{{position:absolute;inset:0;margin:0;display:grid;place-content:center;text-align:center;font:78px/1.18 R;color:#fff;-webkit-text-stroke:15px #0d0b10e6;paint-order:stroke fill;white-space:nowrap}}b{{color:#f6bd45;font-weight:400}}</style><p><span>{t}</span></p>')
        g.goto('file:///tmp/m/c.html'); g.wait_for_timeout(90); g.screenshot(path=f'{O}c{i:02d}.png',omit_background=True)
        w=g.evaluate("document.querySelector('span').getBoundingClientRect().width")
        if w>930: print('רחב',i,w,t)
    g.set_viewport_size({'width':1080,'height':1920})
    for sec in range(8):
        for pl in (0,1):
            v='visible' if pl else 'hidden'
            open('v.html','w').write(f'<meta charset=utf8><style>{FT}body{{margin:0;background:transparent;font:84px T;color:#f4f4f4;text-shadow:4px 0 #e33a,-4px 0 #3bf9,0 0 14px #000a;direction:rtl}}div{{position:absolute;line-height:1.15}}svg{{width:58px;height:66px;vertical-align:-4px;filter:drop-shadow(4px 0 #e33a) drop-shadow(-4px 0 #3bf9)}}</style><div style="right:80px;top:270px;visibility:{v}">ניגון <svg viewBox="0 0 8 9" shape-rendering=crispEdges><path fill=#f4f4f4 d="M0 0h2v1h2v1h2v1h2v3h-2v1h-2v1h-2v1h-2z"/></svg></div><div style="left:80px;top:270px;direction:ltr">10:00:0{sec}</div><div style="right:80px;top:1100px">ספטמבר<br>1991</div>')
            g.goto('file:///tmp/m/v.html'); g.wait_for_timeout(120); g.screenshot(path=f'{O}v{sec}{pl}.png',omit_background=True)
    def tag(n,txt,css):
        open('t.html','w').write(f'<meta charset=utf8><style>{FT}body{{margin:0;direction:rtl;background:transparent}}</style><div style="position:absolute;{css}">{txt}</div>'); g.goto('file:///tmp/m/t.html'); g.wait_for_timeout(120); g.screenshot(path=O+n,omit_background=True)
    tag('t_shirt.png','איור','left:60px;bottom:330px;font:34px H;color:#e9dcc3;opacity:.75')
    tag('t_date.png','26 ביוני 1997','left:0;right:0;top:640px;text-align:center;font:150px G,G2;color:#fbe7b2;text-shadow:0 4px 18px #000,0 0 40px #000')
