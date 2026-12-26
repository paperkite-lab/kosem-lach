from playwright.sync_api import sync_playwright
KF='file:///home/claude/kosem-lach/assets/fonts/';FD='file:///home/claude/video5/work/fonts/'
P='M12 0l2.4 9.6L24 12l-9.6 2.4L12 24l-2.4-9.6L0 12l9.6-2.4z'
st=lambda k:f'<svg class="s s{k}" viewBox="0 0 24 24"><path d="{P}"/></svg>'
BM='<div class="bm"><span class="t">קוסם לך?</span><svg class="u" viewBox="0 0 120 12" preserveAspectRatio="none"><path d="M118 2.5C88 10 42 11.5 2 7.5"/></svg>'+''.join(st(k) for k in(1,2,3,4))+'</div>'
css=f'''@font-face{{font-family:BN;src:url({KF}bona-nova-sc-hebrew-700-normal.woff2);unicode-range:U+0590-05FF}}@font-face{{font-family:BN;src:url({KF}bona-nova-sc-latin-700-normal.woff2);unicode-range:U+0000-00FF}}@font-face{{font-family:Ei;src:url({FD}Eitan/desktop/FL-Eitan-Bold.ttf)}}
body{{margin:0;direction:rtl;background:transparent}}.bm{{position:absolute;display:inline-flex;flex-direction:column;align-items:stretch;padding-right:.42em;font-family:BN;font-weight:700;line-height:1}}.t{{font-size:1.18em;white-space:nowrap}}.u{{width:100%;height:.36em;margin-top:.06em;overflow:visible}}.u path{{fill:none;stroke:#d9992b;stroke-width:.105em;stroke-linecap:round;vector-effect:non-scaling-stroke}}
.s{{position:absolute;right:0;top:1.08em;width:.42em;height:.42em;fill:#d9992b}}.s2{{right:.02em;top:.6em;width:.27em;height:.27em;fill:#ecb64a}}.s3{{right:-.24em;top:.3em;width:.2em;height:.2em;fill:#b8791a}}.s4{{right:-.2em;top:1.5em;width:.17em;height:.17em;fill:#f2c35e}}
.x{{position:relative;overflow:hidden}}'''
only=lambda w:''.join(f'.{c}{{visibility:hidden}}' for c in('t','u','s1','s2','s3','s4') if c!=w)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport=dict(width=1080,height=1920))
    def shot(html,extra,path,w,h,tr=True):
        pg.set_viewport_size(dict(width=w,height=h));open('lg.html','w').write(f'<meta charset=utf8><style>{css}{extra}</style><div class=x style="width:{w}px;height:{h}px">{html}</div>');pg.goto('file:///home/claude/video8/lg.html');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(250);pg.screenshot(path=path,omit_background=tr)
    pos='.bm{font-size:172px;color:#fff6df;top:690px;left:50%;transform:translateX(-50%)}'
    for k in('t','u','s1','s2','s3','s4'): shot(BM,pos+only(k),f'L/g_{k}.png',1080,1920)
    shot('<div style="position:absolute;top:1060px;width:1080px;text-align:center;font:58px/1.35 Ei;color:#fff">כל הביקורות על הסדרה, בעברית</div><div style="position:absolute;top:1160px;width:1080px;text-align:center;font:50px Ei;color:#ffd23f">הקישור בפרופיל</div>','','L/g_txt.png',1080,1920)
    shot(BM+'<div style="position:absolute;top:455px;width:1000px;text-align:center;font:60px Ei;color:#15202b">הקישור בפרופיל</div>','.bm{font-size:160px;color:#15202b;top:120px;left:50%;transform:translateX(-50%)}.x{background:#edf1f3}','L/link.png',1000,640)
    b.close()
