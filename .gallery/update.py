import json, os, re, subprocess, sys, urllib.parse, concurrent.futures
MAX_SHOTS=int(os.environ.get('MAX_SHOTS','14'))
sys.path.insert(0,'/tmp/build')
from classify import classify, short_desc

BASE='/tmp/dw'; SITE=os.path.join(BASE,'demos')
REPOS=['misc','logistics-retail','education-fitness','beauty','food','medical']
TOKEN=open('/home/sandbox/.vault/github-portfolio-deploy-token-182f9b/password').read().strip()
REMOTE=f"https://x-access-token:{TOKEN}@github.com/nexora-01-eg/demos.git"
items=json.load(open('/tmp/build/items.json'))
known={i['code']:i for i in items}

def slug(n): return re.sub(r"[^a-z0-9]+","-",n.lower()).strip('-')

changed_dirs=set()
for r in REPOS:
    d=os.path.join(BASE,r)
    if not os.path.isdir(d):
        subprocess.run(['git','clone','-q',f"https://x-access-token:{TOKEN}@github.com/nexora-01-eg/mr-demos-{r}.git",d],capture_output=True)
        continue
    old=subprocess.run(['git','-C',d,'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
    subprocess.run(['git','-C',d,'pull','-q','--ff-only'],capture_output=True)
    new=subprocess.run(['git','-C',d,'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
    if old and new and old!=new:
        out=subprocess.run(['git','-C',d,'diff','--name-only',old,new],capture_output=True,text=True).stdout
        for line in out.splitlines():
            parts=line.split('/')
            if len(parts)>1: changed_dirs.add(parts[0])

real=[]
for r in REPOS:
    root=os.path.join(BASE,r)
    if not os.path.isdir(root): continue
    for name in sorted(os.listdir(root)):
        f=os.path.join(root,name,'index.html')
        if not os.path.isfile(f): continue
        if os.path.getsize(f)<3000: continue
        try: html=open(f,encoding='utf-8',errors='ignore').read()
        except Exception: continue
        if re.search(r'coming\s*soon',html,re.I): continue
        m=re.match(r'(MR\d+)\s*-\s*(.*)',name)
        code,short=(m.group(1),m.group(2)) if m else ('',name)
        if not code: continue
        real.append(dict(code=code,name=short,repo=r,folder=name,
                         url=f"https://nexora-01-eg.github.io/mr-demos-{r}/{urllib.parse.quote(name)}/",
                         slug=slug(name)))

def meta_of(d):
    html=open(os.path.join(BASE,d['repo'],d['folder'],'index.html'),encoding='utf-8',errors='ignore').read()
    def grab(pat):
        m=re.search(pat,html,re.I|re.S)
        return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',m.group(1))).strip() if m else ''
    return dict(title=grab(r'<title>(.*?)</title>'),
                desc=grab(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']'),
                h1=grab(r'<h1[^>]*>(.*?)</h1>'))

new=[]; need_shot=[]
SHOOT_ALL=os.environ.get('SHOOT_ALL')=='1'
for d in real:
    if d['code'] in known:
        if d['folder'] in changed_dirs or known[d['code']].get('stale') or SHOOT_ALL: need_shot.append(d)
        continue
    m=meta_of(d)
    d['desc']=short_desc(m['desc'],m['h1'],m['title'],d['name'])
    d['cat']=classify(d['name']+' '+m['desc']+' '+m['title'])
    new.append(d); need_shot.append(d)

def shoot(d):
    out=f"/tmp/shots/{d['slug']}.png"
    ud=f"/tmp/chrome-upd-{d['code']}"
    ok=False
    for attempt in range(3):
        url=d['url'] if attempt==0 else d['url']+('&' if '?' in d['url'] else '?')+'r=%d'%attempt
        subprocess.run(["google-chrome","--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
            "--force-device-scale-factor=1","--window-size=1440,900","--virtual-time-budget=%d"%(9000+attempt*3000),
            "--run-all-compositor-stages-before-draw",f"--user-data-dir={ud}",f"--screenshot={out}",url],
            capture_output=True,timeout=120)
        ok=os.path.exists(out) and os.path.getsize(out)>26000
        if ok: break
    if not ok: return (d['code'],False)
    wp=f"{SITE}/thumbs/{d['slug']}.webp"
    subprocess.run(["/opt/instinct/media/bin/convert",out,"-resize","760x","-strip","-quality","80",wp],capture_output=True)
    if os.path.exists(wp) and os.path.getsize(wp)<5000:
        print('THUMB SUSPICIOUS',d['code'],os.path.getsize(wp)); return (d['code'],False)
    return (d['code'],True)

new_codes={d['code'] for d in new}
need_shot.sort(key=lambda d: (d['code'] not in new_codes))
deferred=[]
if len(need_shot)>MAX_SHOTS:
    deferred=need_shot[MAX_SHOTS:]
    print('deferred shots:',len(deferred))
    need_shot=need_shot[:MAX_SHOTS]
for d in deferred:
    if d['code'] in known: known[d['code']]['stale']=True
if need_shot:
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for code,ok in ex.map(shoot,need_shot):
            if not ok: print('SHOT FAILED',code)
            if code in known and ok: known[code].pop('stale',None)

for d in new:
    items.append(dict(code=d['code'],name=d['name'],desc=d['desc'],cat=d['cat'],url=d['url'],slug=d['slug'],repo=d['repo']))
json.dump(items,open('/tmp/build/items.json','w'),ensure_ascii=False,indent=1)

# --- live validation: a page only counts if its URL really serves content now
def live_ok(it):
    try:
        out=subprocess.run(['curl','-s','-L','--max-time','20','-w','\n@@%{http_code}',it['url']],
                           capture_output=True,text=True,timeout=30).stdout
        body,_,code=out.rpartition('\n@@')
        if code.strip()!='200': return False
        if len(body)<1500: return False
        if re.search(r'coming\s*soon',body,re.I): return False
        if not re.search(r'[\u0600-\u06FF]',body): return False
        return True
    except Exception:
        return False

with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    results=list(ex.map(live_ok,items))
flipped=[]
for it,ok in zip(items,results):
    if ok and it.get('bad'): flipped.append(('back',it['code'])); it.pop('bad',None)
    elif not ok and not it.get('bad'): flipped.append(('out',it['code'])); it['bad']=True
json.dump(items,open('/tmp/build/items.json','w'),ensure_ascii=False,indent=1)
if flipped: print('VALIDATION',flipped)

r=subprocess.run(['python3','/tmp/build/build.py'],capture_output=True,text=True)
print(r.stdout.strip(), r.stderr.strip())

st=subprocess.run(['git','-C',SITE,'status','--porcelain'],capture_output=True,text=True).stdout.strip()
pushed=False
if st:
    msg=f"Gallery update: +{len(new)} new demos ({len(items)} total)" if new else f"Gallery refresh: {len(need_shot)} updated demos"
    subprocess.run(['git','-C',SITE,'add','-A'],capture_output=True)
    subprocess.run(['git','-C',SITE,'-c','user.name=Mohamed Sadek','-c','user.email=mohamed_sadek07@outlook.com',
                    'commit','-q','-m',msg],capture_output=True)
    p=subprocess.run(['git','-C',SITE,'push','-q',REMOTE,'main'],capture_output=True,text=True)
    pushed = p.returncode==0
    if not pushed: print('PUSH FAIL',p.stderr[:400])
print(json.dumps(dict(bad=[i['code'] for i in items if i.get('bad')],
                      live=len([i for i in items if not i.get('bad')]),
                      new=[{k:d[k] for k in ('code','name','cat','desc')} for d in new],
                      changed=sorted(changed_dirs), total=len(items), pushed=pushed, files_changed=bool(st)),
                 ensure_ascii=False))
