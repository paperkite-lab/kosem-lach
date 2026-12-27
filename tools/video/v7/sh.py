import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport={'width':1080,'height':1920}); q.goto('http://localhost:8124/story/'+sys.argv[1]); q.wait_for_timeout(600); q.screenshot(path=sys.argv[2],omit_background=True)
