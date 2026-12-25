import json,random,math
E=json.load(open('edl.json'));W=E['W']
PH="""גם אני עליתי|על *סירה להוגוורטס|רק שאצל הארי|הסירות שטות *לבד|אני הייתי|צריך *לנהוג
שני הפרקים הראשונים|כבר *בחוץ|ואם הלכתם *לאיבוד|בין השמות|בואו נכיר את כולם|לפי *הסדר שהארי|פוגש אותם בספר|*חמישה לפני הסירה|*ושלושה אחריה
ראשון מגיע *האגריד|ענק, שעיר|והכי *טוב *לב שיש|הוא זה שמספר להארי|שהוא *קוסם
אחריו *קווירל|המורה להתגוננות|מפני *כוחות *האופל|מפחד *מהתלמידים|וגם ממה שהוא *מלמד
בחנות הבגדים|עומד ילד *חיוור|שלא מפסיק *להשוויץ|והם מדברים כמה דקות|ונפרדים *בלי להגיד *שמות|זה דראקו *מאלפוי
ברכבת הארי|פוגש את *רון|חמישה אחים ואחות|וכל דבר שיש לו|כבר היה של *מישהו *מהם
ואת *הרמיוני|שהספיקה ללמוד *בעל *פה|את כל ספרי הלימוד|*לפני היום הראשון
ואז|עולים על *הסירות|*ארבעה בסירה|*לילה|אגם *שחור|ופתאום|רואים את *הטירה
בכניסה מחכה *מקגונגל|סגנית המנהל|איתה *לא מתחכמים
בפנים יושב *דמבלדור|המנהל|יודע *הכול|מספר *חצי
ובאותו שולחן|*סנייפ|המורה לשיקויים|הארי עוד לא פתח את הפה|וסנייפ כבר *לא *סובל אותו
זהו|עכשיו אתם יודעים|*מי זה מי|אפשר *לרדת מהסירה|*קוסם *לך?"""
ph=[p for l in PH.split('\n') for p in l.split('|')]
n=sum(len(p.split()) for p in ph);print(n,len(W));assert n==len(W)
i=0;C=[]
for p in ph:
    k=len(p.split());C.append([W[i][0],W[i+k-1][1],p]);i+=k
for a,b in zip(C,C[1:]): a[1]=b[0] if b[0]-a[1]<.45 else a[1]+.25
C[-1][1]=80.35
json.dump(C,open('caps.json','w'),ensure_ascii=False)
def at(s,j=0): return [w[0] for w in W if s in w[2]][j]
NM=[("האגריד",at('הגריד')),("קווירל",at('קווירל')),("דראקו מאלפוי",at('דראקו')),("רון",at('רון')),("הרמיוני",at('הרמיוני')),("מקגונגל",at('מגונגל')),("דמבלדור",at('דמבלדור')),("סנייפ",at('סנייפ'))]
T0=dict(five=at('חמישה'),boat=at('הסירה'),three=at('ושלושה'),climb=at('עולים'),four=at('ארבעה'),night=at('לילה'),lake=at('אגם'),castle=at('רואים'),off=at('לרדת'))
json.dump(dict(NM=NM,T=T0),open('marks.json','w'),ensure_ascii=False);print(NM,T0)
ICON=['<path d="M35 38h50l8 62H27z M27 100h66 M42 38c0-26 36-26 36 0 M60 62v22 M60 62c-9 9-9 20 0 22c9-2 9-13 0-22 M60 12v8"/>',
'<path d="M60 22c-4 14-34 26-34 52c0 22 18 28 34 28s34-6 34-28c0-26-30-38-34-52z M60 24V10 M60 40c-14 16-18 40-10 60 M60 40c14 16 18 40 10 60"/>',
'<path d="M60 26c0-14 18-10 12 0c-3 5-12 5-12 12L18 62h84L60 38 M30 62l-6 46h72l-6-46 M60 62v46 M46 62l14 16l14-16"/>',
'<path d="M42 22c8 8 28 8 36 0l26 16l-10 28l-12-5v45H38V61l-12 5l-10-28z M50 66h22l-10 14z"/>',
'<path d="M18 84h78v18H18z M26 64h74v20H26z M16 44h76v20H16z M34 26h62v18H34z M30 84v18 M88 64v20 M28 44v20 M84 26v18"/>',
'<path d="M12 96c26 12 70 12 96 0c-10-8-20-9-24-10L68 14c-10 4-18 8-14 22L36 86c-6 1-16 3-24 10z M36 86c14 7 34 7 48 0 M39 76c14 7 28 7 42 0"/>',
'<path d="M12 52h42c0 32-42 32-42 0z M66 52h42c0 32-42 32-42 0z M54 54c4-6 8-6 12 0 M12 52L4 40 M108 52l8-12"/>',
'<path d="M46 14h28 M50 14v32L24 96c-4 8 2 12 8 12h56c6 0 12-4 8-12L70 46V14 M36 74h48 M52 90h.1 M66 84h.1 M60 98h.1"/>']
BOAT='<path d="M4 34h92c-8 20-20 26-46 26S12 54 4 34z" fill="#5a3b22" stroke="#f3e3bd" stroke-width="4" stroke-linejoin="round"/><path d="M14 44h72" stroke="#f3e3bd" stroke-width="2.5" opacity=".6"/><path d="M80 34V8h-8" fill="none" stroke="#f3e3bd" stroke-width="4"/><circle cx="70" cy="14" r="7" fill="#ffd86b"/>'
CSS='''@font-face{font-family:Bona;src:url(bona-nova-sc-hebrew-700-normal.woff2)}@font-face{font-family:BonaL;src:url(bona-nova-sc-latin-700-normal.woff2)}
body{margin:0;background:transparent;direction:rtl}.x{position:relative;overflow:hidden}
.cap{width:1080px;height:170px;display:flex;align-items:center;justify-content:center;font:800 80px Rubik;color:#fff;-webkit-text-stroke:14px #101a28;paint-order:stroke fill;white-space:pre;letter-spacing:-.5px}.cap b{color:#ffd24a;font-weight:900}
.nm{width:1080px;height:260px;display:flex;align-items:center;justify-content:center;gap:26px;font:170px "Gveret Levin";color:#fff3d2;-webkit-text-stroke:16px #13203a;paint-order:stroke fill}
.ic{fill:none;stroke-linecap:round;stroke-linejoin:round}'''
H=[]
def add(id,w,h,html): H.append(f'<div class="x" id="{id}" style="width:{w}px;height:{h}px">{html}</div>')
for i,(a,b,p) in enumerate(C):
    add(f'c{i}',1080,170,'<div class="cap"><span>'+' '.join(f'<b>{q[1:]}</b>' if q[0]=='*' else q for q in p.split())+'</span></div>')
for i,(nm,_) in enumerate(NM):
    ic=f'<svg class="ic" width="190" height="190" viewBox="-6 -2 132 124"><g stroke="#13203a" stroke-width="15">{ICON[i]}</g><g stroke="#ffd24a" stroke-width="5.5">{ICON[i]}</g></svg>'
    fs=130 if len(nm)>9 else 170
    add(f'n{i}',1080,260,f'<div class="nm" style="font-size:{fs}px">{ic}<span>{nm}</span></div>')
LAMP=lambda on:f'<svg width="90" height="90" viewBox="0 0 90 90" class="ic">{"<circle cx=45 cy=48 r=40 fill=url(#g) /><defs><radialGradient id=g><stop offset=0 stop-color=#ffcf5a stop-opacity=.85 /><stop offset=1 stop-color=#ffcf5a stop-opacity=0 /></radialGradient></defs>" if on else ""}<path d="M33 36h24l4 28H29z M37 36c0-13 16-13 16 0" fill="{"#ffd86b" if on else "rgba(16,26,40,.55)"}" stroke="#fff3d2" stroke-width="4"/></svg>'
add('l0',90,90,LAMP(0));add('l1',90,90,LAMP(1))
add('boat',150,110,f'<svg width="150" height="110" viewBox="-4 0 108 68" style="direction:ltr">{BOAT}</svg>')
import math as m
wv='M0 20 '+' '.join(f'q15 {-14 if k%2 else 14} 30 0' for k in range(30))
add('wave',900,40,f'<svg width="900" height="40" class="ic"><path d="{wv}" stroke="#101a28" stroke-width="11" opacity=".5"/><path d="{wv}" stroke="#fff3d2" stroke-width="4.5"/></svg>')
STAR=''.join(f'<circle cx="{random.Random(k).random()*1080:.0f}" cy="{random.Random(k+999).random()**1.3*1000:.0f}" r="{1+random.Random(k+5).random()*2.2:.1f}" fill="#fff" opacity="{.25+random.Random(k+7).random()*.7:.2f}"/>' for k in range(170))
add('sky',1080,1920,f'<svg width="1080" height="1920"><defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="#050a1a"/><stop offset=".5" stop-color="#13264d"/><stop offset=".62" stop-color="#2b4470"/><stop offset=".64" stop-color="#0b1630"/><stop offset="1" stop-color="#03060f"/></linearGradient><radialGradient id="m"><stop stop-color="#fffbe6"/><stop offset=".22" stop-color="#fff6d0"/><stop offset=".24" stop-color="#cfdcff" stop-opacity=".35"/><stop offset="1" stop-color="#cfdcff" stop-opacity="0"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#s)"/>{STAR}<circle cx="935" cy="190" r="230" fill="url(#m)"/></svg>')
add('end',1080,1920,'''<div style="position:absolute;top:700px;width:1080px;text-align:center;font:700 210px BonaL,Bona;color:#fff3d2">קוסם לך?</div>
<svg style="position:absolute;top:955px;left:250px" width="580" height="50" viewBox="0 0 120 12" preserveAspectRatio="none"><path d="M118 2.5C88 10 42 11.5 2 7.5" fill="none" stroke="#e0a43a" stroke-width="2.6" stroke-linecap="round"/></svg>
<div style="position:absolute;top:1050px;width:1080px;text-align:center;font:700 54px Rubik;color:#fff">החדשות והביקורות על הארי פוטר, בעברית</div>
<div style="position:absolute;top:1140px;width:1080px;text-align:center;font:500 46px Rubik;color:#ffd24a">הקישור בפרופיל</div>''')
open('layers.html','w').write('<meta charset=utf8><style>'+CSS+'</style>'+''.join(H))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport=dict(width=1080,height=1920));pg.goto('file://'+__import__('os').path.abspath('layers.html'));pg.evaluate('document.fonts.ready');pg.wait_for_timeout(500)
    for e in pg.query_selector_all('.x'): e.screenshot(path='L/'+e.get_attribute('id')+'.png',omit_background=True)
    b.close()
