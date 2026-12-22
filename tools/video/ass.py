import json,random,re,subprocess
SEC2=json.load(open('/tmp/s3/sec2.json'))
from PIL import ImageFont
random.seed(11)
B='/tmp/s3/b'; J=json.load(open(f'{B}/tl.json')); T=J['T']; TL={n:(t0,d) for n,t0,d in J['tl']}
R='\u200f'
SEGS={'A':[(0.60,7.95)],'s1':[(8.60,13.29)],'s2':[(13.29,16.97)],'s3':[(16.97,21.39)],'s4':[(21.39,25.11)],'s5':[(25.11,30.59)],'s6':[(33.03,37.13)],'s7':[(37.13,40.47)],'s8':[(40.47,45.95)],'B':[(45.95,51.05)]}
def m(src):
  for n,t0,d in J['tl']:
    acc=0
    for s,e in SEGS[n]:
      if s-0.06<=src<=e+0.06: return t0+acc+min(max(src-s,0),e-s)
      acc+=e-s
  raise Exception(src)
def ts(t):
  t=max(t,0); h=int(t//3600); mm=int(t%3600//60); s=t%60; return f'{h}:{mm:02d}:{s:05.2f}'
ev=[]
def rl(txt): return '\\N'.join(R+l+R for l in txt.split('\\N'))
CAPS=[(0.70,1.95,'תראו את האוצר החדש שלי.'),(2.40,4.25,'בניתי אתר, קוראים לו ״קוסם לך?״'),
(4.60,7.75,'והוא עוקב אחרי סדרת הארי פוטר\\Nהחדשה של HBO, בעברית.'),(8.70,9.30,'הנה מה יש בו.'),
(9.48,13.20,'למעלה יש ספירה לאחור לבכורה,\\Nוכותרת ראשית שמתחלפת כל יום.'),
(13.50,16.25,'ברצועת ״דואר ינשופים״\\Nרצים העדכונים האחרונים.'),
(17.10,19.10,'ב״שורה התחתונה״\\Nרואים מה אוהבים בסדרה,'),(19.30,20.95,'על מה מתלוננים,\\Nומה עוד לא ידוע.'),
(21.50,22.85,'יש מד התלהבות לכל טריילר,'),(22.94,25.0,'ואתם יכולים להצביע\\Nולתת ציון בעצמכם.'),
(25.66,28.2,'בעמוד הביקורות:\\Nמה המבקרים בעולם כותבים,'),(28.2,30.4,'בעד ונגד, עם מקורות.'),
(33.03,35.14,'בעמוד הליהוקים:\\Nמי מגלם את מי,'),(35.14,36.98,'ואיך הבחירה התקבלה\\Nאצל המעריצים.'),
(37.26,40.32,'ציר הזמן מסדר הכול,\\Nמההכרזה ועד הבכורה.'),(40.56,42.96,'ומי שלא מכיר בכלל,\\Nמתחיל כאן:'),
(43.08,45.78,'הדמויות והמושגים הבסיסיים,\\Nבלי ספוילרים.'),
(46.5,48.35,'והכול מתעדכן כמה פעמים ביום.'),(48.8,49.7,'הקישור בפרופיל.')]
for s,e,t in CAPS:
  a,b=m(s),m(e)
  live = a<TL['s1'][0] or a>=TL['B'][0]
  ev.append((5,a,b+0.08,'C',('{\\pos(540,1470)}' if live else '{\\pos(540,1540)}')+rl(t)))
# wand titles
FONT='/root/.fonts/'+[f for f in __import__('os').listdir('/root/.fonts') if 'Gveret' in f or 'gveret' in f.lower()][0]
def star(t,x,y,col,sc,dx,dy,rot):
  return (4,t,t+0.7,'P',f'{{\\an5\\move({x:.0f},{y:.0f},{x+dx:.0f},{y+dy:.0f})\\c{col}\\fscx{sc}\\fscy{sc}\\t(0,700,\\fscx5\\fscy5\\frz{rot})\\fad(0,250)\\p1}}m 12 0 l 14.4 9.6 l 24 12 l 14.4 14.4 l 12 24 l 9.6 14.4 l 0 12 l 9.6 9.6{{\\p0}}')
COLS=['&H3CA5E2&','&H1A79B8&','&H6FD0FF&','&HB8EEFF&']
TITLES={'s1':'עמוד הבית','s2':'דואר ינשופים','s3':'השורה התחתונה','s4':'מד ההתלהבות','s5':'הביקורות','s6':'הליהוקים','s7':'ציר הזמן','s8':'מתחילים כאן'}
for n,title in TITLES.items():
  t0,d=TL[n]; tb=SEC2[n]['tb']; st=t0+tb+0.15; en=t0+tb+1.75
  size=150
  while ImageFont.truetype(FONT,size).getlength(title)>940: size-=6
  f=ImageFont.truetype(FONT,size); W=f.getlength(title); y=880
  per=min(0.075,0.85/len(title)); txt=''; acc=0
  for i,ch in enumerate(title):
    a=int(i*per*1000); txt+=f'{{\\alpha&HFF&\\blur8\\t({a},{a+160},\\alpha&H00&\\blur3)}}{ch}'
    w=f.getlength(ch); x=540+W/2-acc-w/2; acc+=w
    if ch!=' ':
      for k in range(6):
        ev.append(star(st+i*per+random.uniform(0,.05),x+random.uniform(-w/2,w/2),y+random.uniform(-45,45),random.choice(COLS),random.choice([35,35,50,80]),random.uniform(-45,45),random.uniform(-60,10),random.choice([90,-90])))
  ev.append((2,st,en,'T',f'{{\\pos(540,{y})\\fs{size}\\c&H3CA5E2&\\bord0\\blur18\\fad(0,350)}}'+R+txt.replace('\\alpha&H00&','\\alpha&H50&')+R))
  ev.append((3,st,en,'T',f'{{\\pos(540,{y})\\fs{size}\\c&HC8EEFA&\\3c&H1E7FC9&\\bord2\\fad(0,350)}}'+R+txt.replace('\\blur3','\\blur0.6')+R))
  for j in range(12):
    tw=st+len(title)*per*0.6+random.uniform(0,0.9); x=random.uniform(540-W/2-60,540+W/2+60); yy=random.choice([random.uniform(y-140,y-75),random.uniform(y+70,y+130)])
    sc=random.choice([40,55,70,95,120]); col=random.choice(COLS)
    ev.append((4,tw,en,'P',f'{{\\an5\\pos({x:.0f},{yy:.0f})\\c{col}\\fscx0\\fscy0\\t(0,180,\\fscx{sc}\\fscy{sc})\\t(400,900,\\fscx{int(sc*.45)}\\fscy{int(sc*.45)}\\alpha&H90&)\\t(900,1400,\\fscx{sc}\\fscy{sc}\\alpha&H00&)\\fad(0,350)\\p1}}m 12 0 l 14.4 9.6 l 24 12 l 14.4 14.4 l 12 24 l 9.6 14.4 l 0 12 l 9.6 9.6{{\\p0}}'))
# outro logo from story s3.ass
o0=TL['B'][0]+4.30; LEND=o0+3.63
for line in open('/tmp/logo/st/s3.ass',encoding='utf8'):
  if line.startswith('Dialogue') and ',B,,' in line:
    p=line.rstrip('\n').split(',',9)
    def tt(x): h,mm,s=x.split(':'); return int(h)*3600+int(mm)*60+float(s)
    ev.append((int(p[0].split(':')[1])+6,o0+tt(p[1]),LEND,'L',p[9]))
ev.append((7,o0+1.7,LEND,'S','{\\fad(300,0)\\pos(540,1075)\\fnNoto Sans Hebrew ExtraBold\\fs50\\c&HF2F0EE&}'+R+'החדשות והביקורות על הארי פוטר, בעברית'+R))
ev.append((7,o0+1.9,LEND,'S','{\\fad(300,0)\\pos(540,1145)\\fs42\\c&HBAB1A9&}'+R+'הקישור בפרופיל'+R))
hdr='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Gveret Levin,150,&H00A8E6FF,&H00A8E6FF,&H602C9BD8,&H00000000,0,0,0,0,100,100,0,0,1,7,0,5,0,0,0,-1
Style: G,Gveret Levin,150,&H003CA5E2,&H003CA5E2,&H001E7FC9,&H00000000,0,0,0,0,100,100,0,0,1,14,0,5,0,0,0,-1
Style: P,Noto Sans Hebrew,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,-1
Style: C,Noto Sans Hebrew ExtraBold,52,&H00FFFFFF,&H00FFFFFF,&H38281B1B,&H38281B1B,0,0,0,0,100,100,0,0,3,12,0,5,0,0,0,-1
Style: L,Bona Nova SC,220,&H00F2F0EE,&H00F2F0EE,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,-1
Style: S,Noto Sans Hebrew Medium,46,&H00BAB1A9,&H00BAB1A9,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,-1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
ev.sort(key=lambda e:e[1])
open(f'{B}/v.ass','w',encoding='utf8').write(hdr+''.join(f'Dialogue: {l},{ts(s)},{ts(e)},{st},,0,0,0,,{t}\n' for l,s,e,st,t in ev))
print(len(ev),'events', 'T',T)
