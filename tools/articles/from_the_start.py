"""Builds articles/from-the-start/index.html from from_the_start.md (three versions, one per reader level), and the list page articles/index.html.
Then run: python3 tools/build_pages.py"""
import json,pathlib,re
R=pathlib.Path(__file__).resolve().parents[2]; A=R/'tools/articles'
e=lambda s:s.replace('"','״')
T='זה היה כתוב שם מההתחלה'; SLUG='from-the-start'
DESC='לחיצת היד של קווירל, השאלה הראשונה של סנייפ וההבטחה של דמבלדור: הרמזים שהספר הראשון מניח על השולחן. כתבה אחת בשלוש גרסאות, לפי מה שכבר קראתם.'
md=(A/'from_the_start.md').read_text(encoding='utf-8')
LV={'קראתי הכול':3,'קראתי את הראשון':2,'אני רק מתחיל':1}
out='';wc={}
for part in re.split(r'^## גרסה: ',md,flags=re.M)[1:]:
    name,body=part.split('\n',1); l=LV[name.strip()]; secs=re.split(r'^### ',body,flags=re.M)
    P=lambda t:''.join(f'<p>{e(x.strip())}</p>' for x in t.split('\n\n') if x.strip())
    h=f'<div class="lede">{P(secs[0])}</div>'
    for s in secs[1:]:
        t,b=s.split('\n',1); h+=f'<section><h2>{e(t.strip())}</h2><div class="tx">{P(b)}</div></section>'
    out+=f'<div data-l="{l}"{" data-nosnippet" if l>1 else ""}>{h}</div>'; wc[l]=max(1,round(len(body.split())/200))
print(wc)
site=(R/'index.html').read_text(encoding='utf-8'); i=site.index('const AB="https://abacus'); COUNT=site[i:site.index('const vhash=',i)]
t=(A/'template.html').read_text(encoding='utf-8')
def sub(a,b,n=None):
    global t
    assert a in t,a
    t=t.replace(a,b)
sub('כל מה שהסרט הראשון דילג עליו',T); sub('movie-skipped',SLUG)
sub('חנות הגלימות, הדו־קרב בחצות, פיבס והחידה של סנייפ: מה נשאר בספר, ומה חוזר בסדרה של HBO. כתבה אחת בשלוש גרסאות, לפי מה שכבר קראתם.',DESC)
t=re.sub(r'<p class="src">.*?</p>','<p class="src">הציטוטים: ״הארי פוטר ואבן החכמים״, ג׳יי קיי רולינג, תרגום: גילי בר־הלל.</p>',t,flags=re.S)
sub('if(y!==null&&!r.hidden)','if(y!==null&&!r.offsetParent)$("m").scrollIntoView();else if(y!==null)')
sub('.st{font-size:15px','.tx{margin-top:12px}.st{font-size:15px')
sub('.lede,.end,.src,.start{margin-inline-start:340px}','.tx{grid-row:1;margin-top:0}.lede,.end,.src,.start{margin-inline-start:340px}')
sub('<a class="bk" href="../../">לכל האתר ←</a>','<a class="bk" href="../">לכל הכתבות ←</a>')
t=t.replace('@@COUNT@@',COUNT).replace('@@BODY@@',out).replace('@@WC@@',json.dumps(wc))
o=R/f'articles/{SLUG}/index.html'; o.parent.mkdir(parents=True,exist_ok=True); o.write_text(t,encoding='utf-8')
# list page
L=[(SLUG,T,'הרמזים שהספר הראשון מניח על השולחן, וממשיך הלאה כאילו כלום.'),('movie-skipped','כל מה שהסרט הראשון דילג עליו','מה נשאר בספר, ומה חוזר בסדרה.')]
src=(A/'template.html').read_text(encoding='utf-8'); css=src[:src.index('</style>')]
css=css.replace('כל מה שהסרט הראשון דילג עליו','דרך דלת הסתרים').replace('articles/movie-skipped/','articles/').replace('../../','../')
css=re.sub(r'(name="description" content="|og:description" content=")[^"]*',r'\1כתבות שיורדות לעומק הספרים של הארי פוטר. כל כתבה נכתבה בשלוש גרסאות, לפי מה שכבר קראתם.',css)
css+='.ls{list-style:none;margin:0;padding:0}.ls li{border-top:1px solid var(--ln)}.ls a{display:block;padding:30px 0 34px;color:inherit;text-decoration:none}.ls h2{text-decoration:underline transparent;text-underline-offset:.2em}.ls a:hover h2,.ls a:focus-visible h2{text-decoration-color:var(--ac)}.ls p{margin:10px 0 0;color:var(--mu)}'
items=''.join(f'<li><a href="{s}/"><h2>{e(h)}</h2><p>{e(d)}</p></a></li>' for s,h,d in L)
(R/'articles/index.html').write_text(css+f'</style></head><body><div class="top"><a href="../">קוסם לך?</a><a class="bk" href="../">לכל האתר ←</a></div><header><p class="kick">כתבות שיורדות לעומק</p><h1>דרך דלת הסתרים</h1></header><main><p class="start" style="margin-inline-start:0">כל כתבה נכתבה בשלוש גרסאות: למי שרק מתחיל, למי שקרא את הספר הראשון ולמי שקרא הכול. בוחרים בפנים, ורואים רק מה שמותר לדעת.</p><ul class="ls">{items}</ul></main></body></html>',encoding='utf-8')
