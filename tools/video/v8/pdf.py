from playwright.sync_api import sync_playwright
FD='file:///home/claude/video5/work/fonts/Eitan/desktop/'
Q=[("אז איך היה?",["הפתיחה מדהימה, עם משפטים ישר מהספר","מצנפת המיון סוף סוף שרה","הרמיוני גונבת את ההצגה","פחות: הדרסלים פרווה. בספר הם מפחידים"]),
("מה אומרים המבקרים?",["81% ב־Rotten Tomatoes, מתוך 26 ביקורות (נכון ל־26.12)","הסרט הראשון: 80%, כלומר כמעט תיקו","באתר 55 ביקורות: 39 חיוביות, 13 מעורבות, 3 שליליות"]),
("והילד שמשחק את הארי?",["״כמעט כל המבקרים מתלהבים ממנו. אותי הוא עוד לא לגמרי שכנע, אבל אלה רק שני פרקים. אני נותן לו זמן.״"]),
("זה מתאים לילדים?",["״ב־HBO Max זה מסומן לגיל 9 ומעלה. הייתי רואה ביחד, כי הפתיחה קצת מפחידה.״"]),
("צריך לקרוא קודם את הספר?",["״לא חייבים. אבל מי שקרא ייהנה מהרבה רגעים קטנים.״"]),
("מתי הפרק הבא?",["ביום שני, 4 בינואר"])]
qs=''.join(f'<section><h2>״{q}״</h2>'+(''.join(f'<p>{x}</p>' for x in a) if len(a)==1 else '<ul>'+''.join(f'<li>{x}</li>' for x in a)+'</ul>')+'</section>' for q,a in Q)
h=f'''<!doctype html><html lang=he dir=rtl><meta charset=utf8><title>נקודות לראיון</title><style>
@font-face{{font-family:E;src:url({FD}FL-Eitan-Regular.ttf)}}@font-face{{font-family:E;font-weight:700;src:url({FD}FL-Eitan-Bold.ttf)}}
@page{{size:A4;margin:14mm 17mm 12mm}}body{{margin:0;font:12.2pt/1.42 E;color:#17212c}}h1{{font-size:25pt;margin:0;line-height:1.1}}.sub{{color:#5b6673;margin:1mm 0 5mm}}
.key{{background:#17212c;color:#fff;border-radius:3mm;padding:4mm 6mm;font-size:14pt;font-weight:700;line-height:1.4;break-inside:avoid}}.key small{{display:block;font-size:10.5pt;font-weight:400;color:#f0bd55}}
.st{{border:.5mm solid #d9992b;border-radius:3mm;padding:3mm 6mm;margin:4mm 0;break-inside:avoid}}.st b{{color:#8f5f0d}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:3.5mm 9mm}}section{{break-inside:avoid}}h2{{font-size:13.5pt;margin:0 0 .8mm;color:#8f5f0d}}p{{margin:0}}ul{{margin:0;padding-right:5mm}}li{{margin:.4mm 0}}
.f{{display:grid;grid-template-columns:1fr 1fr;gap:9mm;margin-top:5mm;border-top:.4mm solid #cdd4da;padding-top:4mm}}</style>
<h1>נקודות לראיון: הארי פוטר, פרקים 1–2</h1><div class=sub>איתמר, ״קוסם לך?״ · 27.12.2026</div>
<div class=key><small>אם יש רק משפט אחד</small>״התחלתי בהתלהבות גדולה, היא קצת ירדה, ואז בסוף הפרק השני הארי מרגיש בבית, ופתאום גם אני.״</div>
<div class=st><b>הסיפור (לספר רק אחד)</b><br>״דמבלדור קם ואומר ארבע מילים משוגעות. בעברית הן פטפוטים, בלאבוש, קוקו, שפיץ. ישבתי וחיכיתי לראות אותן בכתוביות, והן לא שם. המילים כבר כתובות!״</div>
<div class=g>{qs}</div>
<div class=f><section><h2>המשפט האחרון</h2><p>״אצלי באתר, ׳קוסם לך׳, יש את כל הביקורות בעברית, ושלוש שאלות קצרות. בואו לספר אם קסם לכם.״</p></section>
<section><h2>לזכור</h2><ul><li>קודם תשובה, אחר כך הסבר</li><li>להזכיר את האתר פעם באמצע ופעם בסוף</li><li>לא לדבר על קווירל ועל ההמשך. ״את זה אני לא מקלקל לאף אחד.״</li></ul></section></div></html>'''
open('p.html','w').write(h)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('file:///home/claude/video8/p.html');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(300);pg.pdf(path='נקודות לראיון.pdf',prefer_css_page_size=True,print_background=True);b.close()
