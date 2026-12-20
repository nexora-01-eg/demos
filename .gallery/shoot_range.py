import json,subprocess,os,sys,concurrent.futures
start=int(sys.argv[1]); count=int(sys.argv[2])
items=json.load(open('/tmp/build/items.json'))
sel=items[start:start+count]
def shoot(d):
    out=f"/tmp/shots/{d['slug']}.png"
    ok=False
    for attempt in range(3):
        url=d['url'] if attempt==0 else d['url']+('&' if '?' in d['url'] else '?')+'r=%d'%attempt
        subprocess.run(["google-chrome","--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
          "--force-device-scale-factor=1","--window-size=1440,900","--virtual-time-budget=%d"%(9000+attempt*3000),
          "--run-all-compositor-stages-before-draw",f"--user-data-dir=/tmp/chrome-r-{d['code']}",
          f"--screenshot={out}",url],capture_output=True,timeout=90)
        ok=os.path.exists(out) and os.path.getsize(out)>26000
        if ok: break
    if ok:
        subprocess.run(["/opt/instinct/media/bin/convert",out,"-resize","760x","-strip","-quality","80",
          f"/tmp/dw/demos/thumbs/{d['slug']}.webp"],capture_output=True)
    return d['code'],ok
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    res=list(ex.map(shoot,sel))
print('shot',len(res),'failed',[c for c,ok in res if not ok])
