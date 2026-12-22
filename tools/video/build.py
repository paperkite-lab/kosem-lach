import subprocess,random,json,os
SEC=json.load(open('/tmp/s3/sec2.json'))
from PIL import ImageFont
random.seed(7)
SRC='/mnt/user-data/uploads/prompter-12-20-2153.mp4'; FPS=25; B='/tmp/s3/b'
R='\u200f'
def run(c): subprocess.run(c,shell=True,check=True)
# (name, audio pieces [(s,e)], kind, title)
SEG=[('A',[(0.60,7.95)],'live',None),
 ('s1',[(8.60,13.29)],'site','עמוד הבית'),
 ('s2',[(13.29,16.97)],'site','דואר ינשופים'),
 ('s3',[(16.97,21.39)],'site','השורה התחתונה'),
 ('s4',[(21.39,25.11)],'site','מד ההתלהבות'),
 ('s5',[(25.11,30.59)],'site','הביקורות'),
 ('s6',[(33.03,37.13)],'site','הליהוקים'),
 ('s7',[(37.13,40.47)],'site','ציר הזמן'),
 ('s8',[(40.47,45.95)],'site','מתחילים כאן'),
 ('B',[(45.95,51.05)],'live',None)]
OUTRO=4.0; XF=0.35
# timeline map
T=0; tl=[]; parts=[]
for n,pcs,k,title in SEG:
  d=sum(e-s for s,e in pcs)+(SEC[n]['pad'] if n in SEC else 0); tl.append((n,T,d,pcs)); T+=d
def m(src):
  for n,t0,d,pcs in tl:
    acc=0
    for s,e in pcs:
      if s-0.05<=src<=e+0.05: return t0+acc+min(max(src-s,0),e-s)
      acc+=e-s
  raise Exception(src)
# audio
af=[]; ins=''
alist=[]
for n,t0,d,pcs in tl:
  for s,e in pcs: alist.append((s,e))
  if n in SEC: alist.append(('Z',SEC[n]['pad']))
fc=';'.join((f'aevalsrc=0:d={e}:s=48000:c=mono[a{i}]' if s=='Z' else f'[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aformat=channel_layouts=mono,afade=t=in:d=0.012,afade=t=out:st={e-s-0.012:.3f}:d=0.012[a{i}]') for i,(s,e) in enumerate(alist))
fc+=';'+''.join(f'[a{i}]' for i in range(len(alist)))+f'concat=n={len(alist)}:v=0:a=1[ao]'
run(f'ffmpeg -v error -y -i {SRC} -filter_complex "{fc}" -map "[ao]" -ar 48000 -ac 1 {B}/raw.wav')
run(f'python3 /tmp/s3/clean.py {B}/raw.wav {B}/clean.wav')
run(f'ffmpeg -v error -y -i {B}/clean.wav -af "highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,apad=pad_dur={OUTRO-XF+0.1},loudnorm=I=-14:TP=-1.5:LRA=7" -ar 48000 {B}/audio.wav')
# video parts
vids=[]
for n,t0,d,pcs in tl:
  o=f'{B}/{n}.mp4'; vids.append(o)
  if n in('A','B'):
    s,e=pcs[0]
    if n=='B': e=50.25
    run(f'ffmpeg -v error -y -ss {s} -to {e} -i {SRC} -an -vf "fps={FPS},scale=1080:1920,setsar=1" -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {o}')
  else:
    crop='crop=771:1371:309:0,' if n=='s2' else ''
    tb=SEC[n]['tb']; te=tb+1.6
    v=(f'[0:v]{crop}scale=1080:1920,setsar=1,tpad=stop_mode=clone:stop_duration=2,trim=0:{d:.3f},setpts=PTS-STARTPTS,split[a][b];'
       f'[b]scale=270:480,boxblur=10:2,scale=1080:1920,eq=brightness=-0.42:saturation=0.7,format=yuva420p,'
       f'fade=t=in:st={tb:.2f}:d=0.4:alpha=1,fade=t=out:st={te:.2f}:d=0.45:alpha=1[bb];[a][bb]overlay=format=auto,format=yuv420p[v]')
    run(f'ffmpeg -v error -y -framerate {FPS} -i /tmp/s3/fr2/{n}/%04d.jpg -filter_complex "{v}" -map "[v]" -c:v libx264 -preset veryfast -crf 17 {o}')
# outro bg
run(f'ffmpeg -v error -y -f lavfi -i color=c=0x1b2128:s=1080x1920:r={FPS}:d={OUTRO} -vf "vignette=PI/4" -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {B}/outro_bg.mp4')
open(f'{B}/list.txt','w').write(''.join(f"file '{v}'\n" for v in vids))
run(f'ffmpeg -v error -y -f concat -safe 0 -i {B}/list.txt -c copy {B}/main.mp4')
json.dump({'T':T,'tl':[(n,t0,d) for n,t0,d,p in tl]},open(f'{B}/tl.json','w'))
print('T',T)
