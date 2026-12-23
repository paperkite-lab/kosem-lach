import json,re,os,random
from playwright.sync_api import sync_playwright as P
O='/home/claude/video4/b/'; os.chdir('/tmp/m')
FT="@font-face{font-family:R;src:url(/home/claude/fonts/Eitan/desktop/FL-EitanRound-Bold.ttf)}@font-face{font-family:G;src:url(node_modules/@fontsource/gveret-levin/files/gveret-levin-hebrew-400-normal.woff2)}@font-face{font-family:G2;src:url(node_modules/@fontsource/gveret-levin/files/gveret-levin-latin-400-normal.woff2)}@font-face{font-family:H;src:url(/home/claude/fonts/Eitan/desktop/FL-Eitan-Bold.ttf)}"
random.seed(5)
CAPS=json.load(open('/home/claude/video4/caps.json'))
holes=''.join(f'<rect x={x} y={y} width=44 height=62 rx=11 />' for x in(26,930) for y in(33,161,289,417,545))
def piece(inner,edge='24',clear=False):
    fill='#1a1210'
    return f'''<svg viewBox="0 0 1000 640" width=1000 height=640 style="position:absolute;inset:0"><defs><mask id=m><rect width=1000 height=640 fill=#fff /><g fill=#000>{holes}</g></mask>
<linearGradient id=g x1=0 x2=1><stop offset=0 stop-color=#2a1a12 /><stop offset=.08 stop-color=#150e0c /><stop offset=.92 stop-color=#150e0c /><stop offset=1 stop-color=#2a1a12 /></linearGradient>
<filter id=gr x=0 y=0 width=1 height=1><feTurbulence baseFrequency=.8 numOctaves=2 seed=3 /><feColorMatrix values="0 0 0 0 .5 0 0 0 0 .4 0 0 0 0 .3 0 0 0 .5 -.1"/></filter></defs>
<g mask=url(#m)><rect width=1000 height=640 fill=url(#g) /><rect width=1000 height=640 filter=url(#gr) opacity=.18 />
<rect x=0 y=0 width=1000 height=2 fill=#000 /><path d="M8 0V640M992 0V640" stroke=#6b4a30 stroke-width=2 opacity=.5 />
<g font-family=H font-size=17 fill=#e08a2e opacity=.85 letter-spacing=2><text transform="translate(16 600) rotate(-90)">KOSEM LACH  5219</text><text transform="translate(984 40) rotate(90)">{edge}   ▸   {edge}A</text></g>
<g transform="translate(70 40)">{inner}</g></g></svg>'''
sep='<rect width=860 height=560 rx=16 fill="{}"/>'
def scene(sh,c1='#a9713c',c2='#3a2114'):
    return f'<defs><radialGradient id=s cx=.5 cy=.42 r=.75><stop offset=0 stop-color={c1} /><stop offset=1 stop-color={c2} /></radialGradient><clipPath id=c><rect width=860 height=560 rx=16 /></clipPath></defs><g clip-path=url(#c)><rect width=860 height=560 fill=url(#s) /><g fill=#160c08 stroke=#160c08 stroke-linejoin=round stroke-linecap=round>{sh}</g></g>'
castle='<path d="M0 560V470L120 430 170 380V250L200 190 230 250V330H300V170L340 80 380 170V320H450V230L475 170 500 230V320H560V120L605 20 650 120V340L700 380V300L725 250 750 300V430L860 480V560Z" stroke-width=2 /><g fill=#f0b860 stroke=none><rect x=332 y=200 width=16 height=30 rx=8 /><rect x=597 y=160 width=16 height=34 rx=8 /><rect x=597 y=240 width=16 height=34 rx=8 /><rect x=193 y=280 width=14 height=26 rx=7 /><rect x=470 y=260 width=12 height=24 rx=6 /></g>'
owl='<path d="M0 430Q300 405 860 440V462Q300 428 0 455Z"/><ellipse cx=430 cy=290 rx=105 ry=150 /><path d="M330 190L335 110 395 150H465L525 110 530 190Z"/><circle cx=392 cy=215 r=34 fill=#eab766 stroke=none /><circle cx=468 cy=215 r=34 fill=#eab766 stroke=none /><circle cx=392 cy=215 r=15 stroke=none /><circle cx=468 cy=215 r=15 stroke=none /><path d="M420 240H440L430 268Z" fill=#eab766 stroke=none />'
train='<path d="M0 470H860V486H0Z"/><rect x=560 y=210 width=190 height=200 /><rect x=540 y=190 width=230 height=26 /><rect x=230 y=270 width=340 height=140 rx=30 /><rect x=270 y=180 width=46 height=100 /><rect x=258 y=170 width=70 height=18 /><rect x=420 y=230 width=50 height=50 rx=20 /><path d="M170 440L240 400H760V440Z"/><g fill=#a9713c stroke-width=14><circle cx=290 cy=440 r=36 /><circle cx=400 cy=440 r=36 /><circle cx=530 cy=430 r=48 /><circle cx=680 cy=430 r=48 /></g><rect x=610 y=245 width=90 height=70 fill=#f0b860 stroke=none /><g fill=#d9ab76 stroke=none opacity=.75><circle cx=300 cy=130 r=36 /><circle cx=370 cy=95 r=48 /><circle cx=470 cy=80 r=60 /><circle cx=590 cy=72 r=52 /></g>'
cauld='<path d="M270 260H590Q650 420 540 470H320Q210 420 270 260Z"/><ellipse cx=430 cy=258 rx=180 ry=26 /><path d="M330 470L310 520M530 470L550 520" stroke-width=20 /><g fill=none stroke=#e7b678 stroke-width=12 opacity=.8><path d="M360 215Q330 170 365 130T360 50M435 205Q405 160 440 115T432 30M505 215Q475 170 510 130T505 50"/></g>'
broom='<circle cx=215 cy=150 r=62 fill=#f3cf8e stroke=none /><g transform="rotate(-24 430 280)"><rect x=110 y=270 width=430 height=16 rx=8 /><path d="M530 250Q600 205 770 190L745 235 790 245 750 278 795 300 745 320 770 365Q600 350 530 305Z"/><rect x=520 y=244 width=26 height=68 rx=8 /></g>'
candle='<g><rect x=150 y=230 width=56 height=210 rx=8 /><rect x=400 y=170 width=60 height=270 rx=8 /><rect x=650 y=250 width=54 height=190 rx=8 /></g><g fill=#ffd98c stroke=none><path d="M178 140Q205 190 178 222Q151 190 178 140M430 78Q460 130 430 162Q400 130 430 78M677 160Q704 210 677 242Q650 210 677 160"/></g>'
def label(t): # נייר דבק עם כתב יד
    return f'<rect width=860 height=560 rx=16 fill=#3b2a20 /><rect width=860 height=560 rx=16 filter=url(#gr) opacity=.5 /><g transform="rotate(-3 430 280)"><path d="M120 205L135 200 740 198 744 210 738 225 745 240 738 262 744 290 738 320 744 345 736 362 130 364 118 350 126 330 117 305 126 280 118 250 126 228Z" fill=#efe2bd /><text x=430 y=322 text-anchor=middle font-family="G,G2" font-size=128 fill=#23283a direction=rtl>{t}</text></g>'
def bottle(x,h,w,k,c):
    y=440-h; return f'<g transform="translate({x} 0)" fill="{c}" fill-opacity=.16 stroke=#b9a58a stroke-width=4 stroke-opacity=.62><path d="'+[f'M{-w*.22} {y}V{y+h*.32}Q{-w/2} {y+h*.42} {-w/2} {y+h*.7}V432Q{-w/2} 440 {-w/2+8} 440H{w/2-8}Q{w/2} 440 {w/2} 432V{y+h*.7}Q{w/2} {y+h*.42} {w*.22} {y+h*.32}V{y}Z',f'M{-w*.18} {y}V{y+h*.45}Q{-w*.62} {y+h*.62} {-w*.55} {y+h*.85}Q{-w*.45} 440 0 440Q{w*.45} 440 {w*.55} {y+h*.85}Q{w*.62} {y+h*.62} {w*.18} {y+h*.45}V{y}Z',f'M{-w*.2} {y}V{y+h*.2}L{-w/2} {y+h*.34}V440H{w/2}V{y+h*.34}L{w*.2} {y+h*.2}V{y}Z'][k]+f'"/><rect x={-w*.16} y={y-20} width={w*.32} height=22 rx=4 /></g>'
bot='<defs><radialGradient id=k cx=.5 cy=.62 r=.62><stop offset=0 stop-color=#241a16 /><stop offset=1 stop-color=#070505 /></radialGradient></defs><rect width=860 height=560 rx=16 fill=url(#k) />'+''.join(bottle(x,h,w,k,c) for x,h,w,k,c in[(112,210,82,0,'#7a9'),(218,130,92,1,'#a77'),(326,250,74,2,'#79a'),(432,170,100,0,'#aa7'),(544,110,78,2,'#97a'),(646,235,88,1,'#7a7'),(752,160,76,0,'#a87')])+'<path d="M50 441H815" stroke=#b9a58a stroke-width=4 opacity=.45 />'
blank='<defs><radialGradient id=b cx=.5 cy=.5 r=.75><stop offset=0 stop-color=#fff6df /><stop offset=.7 stop-color=#fbe3b2 /><stop offset=1 stop-color=#e6bd7c /></radialGradient></defs><rect width=860 height=560 rx=16 fill=url(#b) /><path d="M210 0V560M214 30V300M640 100V560M455 0V140" stroke=#a07a45 stroke-width=1.5 opacity=.35 />'
black='<rect width=860 height=560 rx=16 fill=#000 />'
S=dict(castle=scene(castle),owl=scene(owl,'#5d6f7d','#1a232c'),train=scene(train),cauld=scene(cauld,'#6f7d4a','#1d2413'),broom=scene(broom,'#55708c','#141d2b'),candle=scene(candle,'#8a4b2c','#240f0a'),l0=label('פיבס'),l1=label('בית הספר'),l2=label('התספורת'),l3=label('הבקבוקים'),bot=bot,blank=blank,black=black)
with P() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files'])
    def shot(pg,html,name,tr=True,w=90):
        open('q4.html','w').write(f'<meta charset=utf8><style>{FT}body{{margin:0;background:transparent}}</style>'+html); pg.goto('file:///tmp/m/q4.html'); pg.wait_for_timeout(w); pg.screenshot(path=O+name,omit_background=tr)
    g=b.new_page(viewport={'width':1000,'height':640},device_scale_factor=1.25)
    for i,(k,v) in enumerate(S.items()): shot(g,piece(v,str(17+i)),f'p_{k}.png')
    hw=lambda t,sz,y,c:f'<div style="position:absolute;left:70px;width:860px;top:{y}px;text-align:center;direction:rtl;font:{sz}px/1 G,G2;color:{c};white-space:nowrap">{t}</div>'
    shot(g,hw('ומה שלכם?',190,225,'#b3261e'),'w_yours.png'); shot(g,hw('שימו עוקב',205,215,'#b3261e'),'w_follow.png')
    chk='<svg viewBox="0 0 1000 640" width=1000 height=640><defs><filter id=r><feTurbulence baseFrequency=.09 numOctaves=2 seed=4 /><feDisplacementMap in=SourceGraphic scale=9 /></filter></defs><g filter=url(#r) fill=none stroke-linecap=round stroke-linejoin=round>{}</g></svg>'
    shot(g,chk.format('<path d="M690 330L770 440L960 130" stroke=#ffd23a stroke-width=30 />'),'w_check.png')
    shot(g,chk.format('<path d="M700 230Q720 130 815 140Q915 160 880 260Q850 320 800 345V400M800 470V476" stroke=#ff5a45 stroke-width=30 />'),'w_q.png')
    g=b.new_page(viewport={'width':1160,'height':110},device_scale_factor=1.25)
    for k in range(3):
        R=random.Random(k); zig=lambda x0,x1:' '.join(f'{x0 if i%2 else x1} {i*10+5}' for i in range(11))
        shot(g,f'<svg width=1160 height=110><defs><linearGradient id=t x2=0 y2=1><stop offset=0 stop-color=#fff8dc stop-opacity=.62 /><stop offset=.5 stop-color=#f3e3b0 stop-opacity=.5 /><stop offset=1 stop-color=#fff8dc stop-opacity=.66 /></linearGradient></defs><path d="M{zig(12,20)} L{" ".join(f"{1140 if i%2 else 1148} {105-i*10}" for i in range(11))}Z" fill=url(#t) /><path d="M{R.randint(100,300)} 6L{R.randint(160,400)} 104M{R.randint(600,800)} 6L{R.randint(700,1000)} 104" stroke=#fff opacity=.35 stroke-width=5 /></svg>',f'tape{k}.png')
    g=b.new_page(viewport={'width':700,'height':300},device_scale_factor=1.25)
    for k in(0,1): # להב מספריים, ציר בנקודה 330,150
        f='' if k==0 else 'transform="translate(0 300) scale(1 -1)"'
        shot(g,f'<svg width=700 height=300><defs><linearGradient id=t x2=0 y2=1><stop offset=0 stop-color=#f4f1ea /><stop offset=.6 stop-color=#a9a8a6 /><stop offset=1 stop-color=#6c6b6c /></linearGradient></defs><g {f}><path d="M14 152Q160 118 352 128L372 168Q200 160 14 152Z" fill=url(#t) stroke=#4b4a4c stroke-width=2 /><path d="M340 128Q430 120 500 160L488 196Q420 172 352 170Z" fill=#17171a /><ellipse cx=575 cy=212 rx=92 ry=56 fill=none stroke=#17171a stroke-width=30 /><ellipse cx=575 cy=208 rx=92 ry=56 fill=none stroke=#55555c stroke-width=5 opacity=.6 /><circle cx=335 cy=150 r=14 fill=#d9d5cb stroke=#444 stroke-width=3 /></g></svg>',f'sc{k}.png')
    g=b.new_page(viewport={'width':1080,'height':1920})
    shot(g,'''<body style="background:#0d0907"><svg width=1080 height=1920><defs><radialGradient id=a cx=.5 cy=.43 r=.72 gradientTransform="translate(0 0)"><stop offset=0 stop-color=#fff1cf /><stop offset=.38 stop-color=#f3cf90 /><stop offset=.7 stop-color=#9a5f2c /><stop offset=1 stop-color=#26130a /></radialGradient><filter id=n x=0 y=0 width=1 height=1><feTurbulence baseFrequency=".012 .3" numOctaves=3 seed=8 /><feColorMatrix values="0 0 0 0 .3 0 0 0 0 .18 0 0 0 0 .08 0 0 0 .9 -.35"/></filter></defs><rect width=1080 height=1920 fill=url(#a) /><rect width=1080 height=1920 filter=url(#n) opacity=.16 /></svg>''','bg.png',False,400)
    shot(g,'<div style="position:absolute;left:60px;bottom:300px;font:30px H;color:#fff;opacity:.8;text-shadow:0 0 8px #000;direction:rtl">צילום: HBO</div>','cr.png')
    g=b.new_page(viewport={'width':1080,'height':340})
    for i,(t0,t1,t) in enumerate(CAPS):
        t=re.sub(r'\*(.+?)\*',r'<b>\1</b>',t).replace('|','<br>')
        shot(g,f'<style>body{{direction:rtl}}p{{position:absolute;inset:0;margin:0;display:grid;place-content:center;text-align:center;font:78px/1.18 R;color:#fff;-webkit-text-stroke:15px #0d0b10e6;paint-order:stroke fill;white-space:nowrap}}b{{color:#ffcf4d;font-weight:400}}</style><p><span>{t}</span></p>',f'c{i:02d}.png')
        w=g.evaluate("document.querySelector('span').getBoundingClientRect().width")
        if w>930: print('רחב',i,w,t)
