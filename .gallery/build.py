import json, sys, os, datetime
sys.path.insert(0,'/tmp/build')
from cats import CATS

REPO = os.environ.get('OUT','/tmp/dw/demos')
items = [i for i in json.load(open('/tmp/build/items.json'))
         if not i.get('bad') and os.path.exists(os.path.join(REPO,'thumbs',i['slug']+'.webp'))
         and os.path.getsize(os.path.join(REPO,'thumbs',i['slug']+'.webp'))>=4500]
AR = str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
def ar(n): return str(n).translate(AR)

labels = {cid:label for cid,label,icon,codes in CATS}
order  = [cid for cid,label,icon,codes in CATS]
groups = []
for cid in order:
    its = [i for i in items if i['cat']==cid]
    if its: groups.append((cid, labels[cid], its))
# anything with an unknown cat
rest = [i for i in items if i['cat'] not in order]
if rest:
    print('WARNING unknown cats:', sorted({i['cat'] for i in rest}), [i['code'] for i in rest])
    groups.append(('apps', labels['apps'], rest))
total = sum(len(g[2]) for g in groups)

now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2)))
stamp = now.strftime('%d/%m/%Y').replace('/',' / ')

def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

def card(d):
    return f'''        <article class="card" data-cat="{d['cat']}" data-code="{d['code']}" data-name="{esc(d['name'])}" data-desc="{esc(d['desc'])}">
          <a class="shot" href="{d['url']}" target="_blank" rel="noopener">
            <img src="thumbs/{d['slug']}.webp" alt="{esc(d['name'])}" loading="lazy" width="720" height="450">
            <span class="go">افتح الديمو <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg></span>
          </a>
          <div class="body">
            <span class="code">{d['code']}</span>
            <h3>{esc(d['name'])}</h3>
            <p>{esc(d['desc'])}</p>
          </div>
        </article>'''

sections = []
for cid,label,its in groups:
    cards = '\n'.join(card(dict(d, cat=cid)) for d in its)
    sections.append(f'''      <section class="group" id="g-{cid}" data-cat="{cid}">
        <header class="group-head">
          <h2>{label}</h2>
          <span class="badge"><b data-count>{ar(len(its))}</b> ديمو</span>
        </header>
        <div class="grid">
{cards}
        </div>
      </section>''')

chips = [f'<button class="chip is-active" data-cat="all">كل المجالات <span>{ar(total)}</span></button>']
for cid,label,its in groups:
    chips.append(f'<button class="chip" data-cat="{cid}">{label} <span>{ar(len(its))}</span></button>')

tpl = open('/tmp/build/template.html',encoding='utf-8').read()
html = (tpl.replace('{{TOTAL_AR}}',ar(total))
           .replace('{{GROUPS_AR}}',ar(len(groups)))
           .replace('{{SECTIONS}}','\n'.join(sections))
           .replace('{{CHIPS}}','\n        '.join(chips))
           .replace('{{STAMP}}',stamp))

os.makedirs(REPO, exist_ok=True)
open(os.path.join(REPO,'index.html'),'w',encoding='utf-8').write(html)
data=[dict(code=d['code'],name=d['name'],desc=d['desc'],cat=cid,url=d['url'],thumb=f"thumbs/{d['slug']}.webp")
      for cid,label,its in groups for d in its]
json.dump(data, open(os.path.join(REPO,'data.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('groups',len(groups),'cards',total,'html bytes',len(html))
