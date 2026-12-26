import json
from playwright.sync_api import sync_playwright
FD='file:///home/claude/video5/work/fonts/';KF='file:///home/claude/kosem-lach/assets/fonts/'
# (start,end,text)  * = הדגשה
C=[(0,1.38,"בדיוק סיימתי לצפות"),(1.38,2.42,"בשני הפרקים הראשונים"),(2.42,3.5,"של *הארי *פוטר *החדש"),
(3.57,4.79,"התחלתי *בהתלהבות *גדולה"),(4.79,5.55,"ועד הסוף"),(5.55,6.3,"היא *קצת *ירדה"),(6.42,7.4,"אז *מה *קרה *שם?"),
(7.7,8.2,"הפתיחה?"),(8.2,9.02,"*מדהימה"),(9.07,10.1,"יש שם משפטים שבאים"),(10.1,11.55,"*ישר *מהספר"),
(11.8,12.95,"ואז מגיעים *הדרסלים"),(13.02,14.3,"בספר הם *מפחידים"),(14.34,16.1,"פה הם קצת *פרווה"),
(16.23,17.2,"ויש את *הארי"),(17.27,18.6,"באתר שלי, *קוסם *לך,"),(18.6,20.45,"אספתי *יותר *מ־50 *ביקורות"),(20.5,21.2,"רובן *חיוביות"),(21.2,23.05,"וכמעט כולם *מתלהבים *ממנו"),
(23.4,24.1,"אותי"),(24.2,25.6,"הוא עוד לא לגמרי *שכנע"),(25.77,26.5,"מי כן?"),(26.55,27.3,"*הרמיוני"),(27.33,29.2,"אראבלה סטנטון|פשוט *מהממת"),
(29.4,30.15,"ובפרק השני"),(30.15,31.15,"מגיעים *להוגוורטס"),(31.15,32.0,"ומצנפת המיון"),(32.0,33.1,"סוף סוף *שרה!"),
(33.33,34.34,"ומיד אחרי המיון"),(34.34,35.5,"משהו קטן"),(35.5,36.55,"שממש *עצבן *אותי"),
(36.6,37.82,"דמבלדור קם ואומר *באנגלית"),(37.86,39.1,"את ארבע המילים"),(39.1,40.24,"*המשוגעות שלו מהספר"),(40.28,41.75,"בתרגום לעברית הן"),
(44.27,45.15,"ישבתי וחיכיתי"),(45.15,46.35,"לראות אותן *בכתוביות"),(46.4,47.35,"והן *לא *שם!"),(47.39,48.5,"ריבונו של עולם"),(48.55,50.0,"המילים *כבר *כתובות!"),
(50.43,51.4,"אז *קסם *לי?"),(51.67,52.85,"עוד לא עד הסוף"),(53.0,53.95,"אבל אז, ממש"),(53.95,54.95,"בסוף הפרק השני"),(54.98,56.1,"יש רגע שהארי"),(56.1,57.7,"מרגיש סוף סוף *בבית"),
(57.83,59.15,"ופתאום *גם *אני, קצת"),(59.33,60.2,"ובשביל הרגע הזה"),(60.2,61.6,"אני *ממשיך לפרק הבא"),
(61.9,62.7,"ומה איתכם?"),(62.77,63.75,"באתר מחכות לכם"),(63.75,64.85,"*שלוש שאלות קצרות"),(64.85,65.6,"על הפרקים"),(65.7,66.95,"הקישור *בפרופיל"),(67.1,67.65,"אז..."),(67.65,68.95,"*קוסם *לכם?")]
json.dump(C,open('caps.json','w'),ensure_ascii=False)
D=json.load(open('/home/claude/kosem-lach/data/reviews.json'));D=[d for d in D if d['side']=='critic' and 1 in (d.get('ep') or [])]
seen=set();L=[]
for d in D:
    k=(d['outlet'],d['author'])
    if k in seen: continue
    seen.add(k);L.append(d)
import random;random.Random(11).shuffle(L)
from collections import Counter;print(len(L),Counter(d['verdict'] for d in L))
col=dict(pos='#2f9e5b',good='#2f9e5b',mix='#d99a1e',neg='#c8374a',bad='#c8374a')
CSS=f'''@font-face{{font-family:Ei;src:url({FD}Eitan/desktop/FL-Eitan-Bold.ttf)}}@font-face{{font-family:Te;src:url({FD}Teletext/desktop/FL-Teletext-Regular.ttf)}}@font-face{{font-family:Bona;src:url({KF}bona-nova-sc-hebrew-700-normal.woff2)}}@font-face{{font-family:Gv;src:url({KF}gveret-levin-subset.woff2)}}
body{{margin:0;background:transparent;direction:rtl}}.x{{position:relative;overflow:hidden}}
.cap{{width:1080px;height:230px;display:flex;align-items:center;justify-content:center;font:78px/1.2 Ei;color:#fff;text-align:center}}.cap span{{background:rgba(10,12,18,.80);padding:6px 30px 12px;border-radius:10px;-webkit-box-decoration-break:clone;white-space:pre-line}}.cap b{{color:#ffd23f;font-weight:400}}
.w{{width:520px;height:230px;display:flex;align-items:center;justify-content:center;font:140px Gv;color:#ffd23f;-webkit-text-stroke:18px #14131f;paint-order:stroke fill}}'''
H=[]
def add(i,w,h,s,bg=''): H.append(f'<div class="x" id="{i}" style="width:{w}px;height:{h}px;{bg}">{s}</div>')
for i,(a,b,t) in enumerate(C):
    add(f'c{i}',1080,230,'<div class="cap"><span>'+'\n'.join(' '.join(f'<b>{w[1:]}</b>' if w[0]=='*' else w for w in l.split()) for l in t.split('|'))+'</span></div>')
for i,w in enumerate(["פטפוטים","בלאבוש","קוקו","שפיץ"]): add(f'w{i}',520,230,f'<div class="w">{w}</div>')
add('vol',330,90,'<div style="font:62px/90px Te;color:#7dff8a;text-align:right;-webkit-text-stroke:10px #06120a;paint-order:stroke fill;padding-right:8px">התלהבות</div>')
add('cred',330,46,'<div style="font:28px/46px Ei;color:#fff;opacity:.75;text-align:left;direction:ltr;padding-left:6px">HBO Max :קטעים</div>'.replace('HBO Max :קטעים','<bdi dir=rtl>קטעים: HBO Max</bdi>'))
add('sub',620,96,'<div style="box-sizing:border-box;width:620px;height:96px;border:6px dashed #ffd23f;border-radius:10px;background:rgba(0,0,0,.55);font:54px/80px Te;color:#ffd23f;padding-right:22px">כתוביות:</div>')
rows=''.join(f'<div style="display:flex;align-items:center;gap:18px;height:88px;border-bottom:2px solid #d5dadd;padding:0 34px"><i style="flex:none;width:22px;height:22px;border-radius:50%;background:{col.get(d["verdict"],"#888")}"></i><b style="flex:none;max-width:460px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font:38px Ei;font-weight:400;unicode-bidi:plaintext;color:#15202b">{d["outlet"]}</b><span style="font:31px Ei;color:#5a6672;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{d["line"]}</span></div>' for d in L)
add('wall',1000,len(L)*90,rows,'background:#edf1f3')
add('rt',1000,640,'<div style="position:absolute;top:70px;width:1000px;text-align:center;direction:ltr;font:700 64px Archivo Black,sans-serif;color:#fff">Rotten Tomatoes</div><div style="position:absolute;top:150px;width:1000px;text-align:center;font:330px/330px Archivo Black;color:#ffd23f;direction:ltr">81%</div><div style="position:absolute;top:495px;width:1000px;text-align:center;font:46px Ei;color:#fff">מהמבקרים נתנו ביקורת חיובית</div><div style="position:absolute;top:565px;width:1000px;text-align:center;font:32px Ei;color:#f3c9c2">נכון ל־26.12</div>','background:radial-gradient(circle at 50% 40%,#d8412c,#7c140f)')
add('link',1000,640,'<div style="position:absolute;top:120px;width:1000px;text-align:center;font:200px Bona;color:#15202b">קוסם לך?</div><svg style="position:absolute;top:365px;left:250px" width="500" height="44" viewBox="0 0 120 12" preserveAspectRatio="none"><path d="M118 2.5C88 10 42 11.5 2 7.5" fill="none" stroke="#e0a43a" stroke-width="2.6" stroke-linecap="round"/></svg><div style="position:absolute;top:450px;width:1000px;text-align:center;font:60px Ei;color:#15202b">הקישור בפרופיל</div>','background:#edf1f3')
add('end',1080,1920,'''<div style="position:absolute;top:690px;width:1080px;text-align:center;font:215px Bona;color:#fff6df">קוסם לך?</div><svg style="position:absolute;top:955px;left:250px" width="580" height="50" viewBox="0 0 120 12" preserveAspectRatio="none"><path d="M118 2.5C88 10 42 11.5 2 7.5" fill="none" stroke="#e0a43a" stroke-width="2.6" stroke-linecap="round"/></svg><div style="position:absolute;top:1060px;width:1080px;text-align:center;font:58px/1.35 Ei;color:#fff">כל הביקורות על הסדרה, בעברית</div><div style="position:absolute;top:1160px;width:1080px;text-align:center;font:50px Ei;color:#ffd23f">הקישור בפרופיל</div>''')
open('layers.html','w').write('<meta charset=utf8><style>'+CSS+'</style>'+''.join(H))
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport=dict(width=1080,height=1920));pg.goto('file:///home/claude/video8/layers.html');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(700)
    for e in pg.query_selector_all('.x'): e.screenshot(path='L/'+e.get_attribute('id')+'.png',omit_background=True)
    b.close()
