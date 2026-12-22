import subprocess
R='\u200f'; L=[]
for l in open('/home/claude/kosem-lach/tools/video/s3.ass',encoding='utf8'):
    if l.startswith(('Dialogue',)) :
        if ',B,,' in l: L.append(l.rstrip().replace('לך?','לך{\\fnBona Nova SC Lat}?'))
    elif not l.startswith('Dialogue'): L.append(l.rstrip())
L.append('Dialogue: 7,0:00:01.30,0:00:07.00,S,,0,0,0,,{\\fad(300,0)\\pos(540,1075)\\fnFL Eitan Round\\b1\\fs52\\c&HF2F0EE&}'+R+'החדשות והביקורות על הארי פוטר, בעברית'+R)
L.append('Dialogue: 7,0:00:01.60,0:00:07.00,S,,0,0,0,,{\\fad(300,0)\\pos(540,1150)\\fnFL Eitan Round\\b1\\fs46\\c&HBAB1A9&}'+R+'הקישור בפרופיל'+R)
open('logo.ass','w',encoding='utf8').write('\n'.join(L))
subprocess.run('ffmpeg -v error -y -f lavfi -i color=c=0x1b2128:s=1080x1920:r=30:d=6.4 -vf "vignette=PI/4,ass=logo.ass:fontsdir=/home/claude/fdir" -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p logo.mp4',shell=True,check=True)
