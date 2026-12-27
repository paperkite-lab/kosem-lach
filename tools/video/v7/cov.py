import sys, re
from playwright.sync_api import sync_playwright

src = open('lay_r.py').read()
F = re.search(r'F="""(.*?)"""', src, re.S)[1]
h = ('<div style="font-size:112px;line-height:1.15;text-shadow:0 0 18px #000,0 3px 12px #000">הפרקים כבר כאן</div>'
     '<div style="font-size:62px;margin-top:26px;color:#f6c25c;text-shadow:0 0 14px #000">קוסם לך?</div>')
with sync_playwright() as p:
    b = p.chromium.launch()
    q = b.new_page(viewport={'width': 1080, 'height': 300})
    q.goto('http://localhost:8124/story/wa.html')
    q.evaluate("h=>{document.documentElement.innerHTML='<body>'+h+'</body>'}", F + h)
    q.wait_for_timeout(500)
    q.screenshot(path='L_cov.png', omit_background=True)

s = open('vid_r.py').read().split("if __name__")[0]
exec(s)
T = cv2.imread('L_cov.png', -1)
im = clip('d1', 3.25, .1)[0]
k = K * 1.02
f = cv2.warpAffine(im, np.float32([[k, 0, 540 - 500 * k], [0, k, -60]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
f = cv2.LUT(f, lut(.8))
f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 2), -.35, 0)
f = cv2.multiply(f, SHD, scale=1 / 255)
sparks(f, .55, 1130)
digits(f, 36., 1., 1., 40)
over(f, T, 0, 1365)
cv2.imwrite('/mnt/user-data/outputs/reel7-cover.jpg', f, [1, 95])
g = cv2.copyMakeBorder(f[240:1680], 240, 240, 0, 0, cv2.BORDER_CONSTANT)
cv2.imwrite('cv.jpg', cv2.hconcat([cv2.resize(f, (540, 960)), cv2.resize(g, (540, 960))]))
