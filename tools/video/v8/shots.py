import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/kosem-lach')
class Q(http.server.ThreadingHTTPServer): pass
H.log_message=lambda *a:None
s=Q(('127.0.0.1',8131),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport=dict(width=560,height=358),device_scale_factor=2,is_mobile=True,reduced_motion='reduce',has_touch=True)
    c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url else r.abort())
    pg=c.new_page()
    for name,u in [('home','index.html'),('rev','reviews/'),('tell','index.html?tell')]:
        pg.goto('http://127.0.0.1:8131/'+u);pg.wait_for_timeout(2500);pg.screenshot(path=f'L/s_{name}.png')
        if name=='rev':
            for y in(400,800,1200,1600): pg.evaluate(f'window.scrollTo(0,{y})');pg.wait_for_timeout(500);pg.screenshot(path=f'L/s_rev{y}.png')
        if name=='home': pg.screenshot(path='L/s_homefull.png',full_page=True)
    pg.set_viewport_size(dict(width=560,height=760));pg.wait_for_timeout(600);pg.screenshot(path='L/s_tellfull.png')
    b.close()
