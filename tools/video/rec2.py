import asyncio,os,json,shutil
from playwright.async_api import async_playwright
FPS=25; S=json.load(open('/tmp/s3/sec2.json')); D=json.load(open('/tmp/s3/durs.json'))
def y_at(k,t):
  if t<=k[0][0]: return k[0][1]
  for (t0,y0),(t1,y1) in zip(k,k[1:]):
    if t<=t1:
      u=(t-t0)/(t1-t0); u=u*u*(3-2*u); return y0+(y1-y0)*u
  return k[-1][1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':693},device_scale_factor=1080/390)
        cdp=await pg.context.new_cdp_session(pg); cur=None
        for n,s in S.items():
            d=f"/tmp/s3/fr2/{n}"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
            if s['p']!=cur:
                await pg.goto('http://localhost:8765/'+s['p'],wait_until='networkidle'); await pg.wait_for_timeout(2500); cur=s['p']
                await pg.add_style_tag(content='html{scrollbar-width:none;scroll-behavior:auto!important}::-webkit-scrollbar{display:none}')
                await cdp.send('Animation.enable'); await cdp.send('Animation.setPlaybackRate',{'playbackRate':0.25})
            N=int((D[n]+s['pad'])*FPS)+2
            for i in range(N):
                await pg.evaluate(f"window.scrollTo(0,{y_at(s['k'],i/FPS):.1f})")
                await pg.screenshot(path=f'{d}/{i:04d}.jpg',type='jpeg',quality=88)
        await b.close()
asyncio.run(main())
