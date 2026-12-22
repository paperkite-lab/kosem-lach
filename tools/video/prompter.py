#!/usr/bin/env python3
"""בונה את שלושת סרטוני הפרומפטר הצף (prompter/tp3-*.mp4, tp4-*.mp4) מתוך SCRIPTS שב-prompter/index.html.
הרצה מתיקיית המאגר: python3 tools/video/prompter.py 4   (אחר כך להעלות את ?v= ב-pip.html)"""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, LEAD, TAIL = 720, 540, 24, 3, 4
import re, sys
N = sys.argv[1]  # מספר הסרטון, 3 או 4
SPEEDS = {"3": {"fast": 85, "medium": 98, "slow": 115}, "4": {"fast": 38, "medium": 46, "slow": 56}}[N]
s = open("prompter/index.html", encoding="utf-8").read()
lines = [l.strip() for l in re.search(r'\n' + N + r':`(.*?)`', s, re.S).group(1).split('\n') if l.strip()]
F = "/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf"
def font(size):
    f = ImageFont.truetype(F, size); f.set_variation_by_axes([100, 700] if f.get_variation_axes()[0]["name"] in (b"Width", "Width") else [700, 100]); return f
f = font(54); GOLD, WHITE = (226, 165, 60), (255, 255, 255)
d0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
rows, y = [], 135
for l in lines:
    col = GOLD if l.startswith("#") else WHITE
    cur = ""
    for w in l.lstrip("# ").split():
        t = (cur + " " + w).strip()
        if d0.textlength(t, font=f, direction="rtl", language="he") > 600: rows.append((y, cur, col)); y += 88; cur = w
        else: cur = t
    rows.append((y, cur, col)); last = y; y += 88 + 48
im = Image.new("RGB", (W, last + H + 50)); d = ImageDraw.Draw(im)
for yy, t, col in rows: d.text((W // 2 - 8, yy), t, font=f, fill=col, anchor="ma", direction="rtl", language="he")
strip = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); dist = last - 135
def count(n):
    i = Image.new("RGB", (W, H)); ImageDraw.Draw(i).text((W // 2, H // 2), str(n), font=font(170), fill=GOLD, anchor="mm")
    return cv2.cvtColor(np.array(i), cv2.COLOR_RGB2BGR)
nums = {n: count(n) for n in (3, 2, 1)}
for name, dur in SPEEDS.items():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"prompter/tp{N}-{name}.mp4"], stdin=subprocess.PIPE)
    for i in range(dur * FPS):
        t = i / FPS
        off = dist * min(1, max(0, (t - LEAD) / (dur - LEAD - TAIL)))
        fr = cv2.warpAffine(strip[int(off):int(off) + H + 1], np.float32([[1, 0, 0], [0, 1, -(off % 1)]]), (W, H))
        if t < LEAD: fr = cv2.addWeighted(fr, .35, nums[3 - int(t)], 1, 0)
        cv2.rectangle(fr, (W - 14, 128), (W - 5, 232), GOLD[::-1], -1)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
print(len(lines), "משפטים", len(rows), "שורות")
