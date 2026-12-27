from playwright.sync_api import sync_playwright
F="""<style>@font-face{font-family:B;src:url(/kosem-lach/assets/fonts/bona-nova-sc-hebrew-700-normal.woff2);unicode-range:U+0590-05FF}
@font-face{font-family:B;src:url(/kosem-lach/assets/fonts/bona-nova-sc-latin-700-normal.woff2)}
*{margin:0;box-sizing:border-box}body{font-family:B;direction:rtl;text-align:center;color:#fff6e2;overflow:hidden;font-feature-settings:"lnum","tnum"}b{color:#f6c25c}</style>"""
T={'a':'הפרקים כבר כאן.<br><b>אבל הסיפור הזה התחיל מזמן</b>','b':'הספר הראשון יוצא.<br><b>ילד אחד מקבל מכתב</b>','c':'הסרט הראשון.<br><b>וכולנו מחכים למכתב משלנו</b>','d':'הסרט האחרון.<br><b>היינו בטוחים שזו פרידה</b>','e':'HBO מכריזה:<br><b>חוזרים להוגוורטס, הפעם בסדרה</b>','f':'יותר מ-30 אלף מועמדים.<br><b>נבחרו שלושה</b>','g':'<span style="font-size:92px;font-feature-settings:normal">2026</span>','z':'שני הפרקים הראשונים<br><b>עכשיו ב-HBO Max</b>'}
S={k:(1080,300,f'<div style="font-size:70px;line-height:1.32;text-shadow:0 0 16px #000,0 3px 10px #000,0 0 40px #000c">{t}</div>') for k,t in T.items()}
S['end']=(1080,560,'<div style="font-size:176px;line-height:1.1;text-shadow:0 0 60px #f0b54955">קוסם לך?</div><svg width="520" height="40" viewBox="0 0 520 40" style="margin-top:4px"><path d="M8 14Q260 44 512 12" fill="none" stroke="#e2a53c" stroke-width="7" stroke-linecap="round"/></svg><div style="font-size:60px;line-height:1.36;margin-top:52px">אז מה חשבתם?<br><b>ספרו לי בתגובות</b></div>')
S['cr']=(1080,50,'<div style="font-size:26px;opacity:.7;text-shadow:0 0 8px #000">מתוך הטריילרים: HBO</div>')
G='font-size:330px;line-height:340px;color:#f6c25c;direction:ltr'
for d in range(10): S[f'n{d}']=(230,340,f'<div style="{G}">{d}</div>')
S['col']=(120,340,f'<div style="{G}">.</div>')
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(); q.goto('http://localhost:8124/story/wa.html')
    for k,(w,h,x) in S.items():
        q.set_viewport_size({'width':w,'height':h}); q.evaluate("h=>{document.documentElement.innerHTML='<body>'+h+'</body>'}",F+x); q.evaluate('document.fonts.ready'); q.wait_for_timeout(120); q.screenshot(path=f'reel/L_{k}.png',omit_background=True)
