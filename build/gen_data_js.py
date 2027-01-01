import json,re
doc=json.load(open('/workspace/build/data.json'))
cols=doc['colleges']
def status(r):
    perm=(r.get('permission') or '')
    if r['code']=='SILMED': return 'none'
    if perm in ('Denied','Not in 2026-27 NCISM list') or 'withdrew' in perm: return 'none'
    if perm=='Awaited': return 'pending'
    if not r.get('seats') or not r['seats'].get('intake'): return 'none'
    return 'open'
for r in cols:
    r['status']=status(r)
    r['slug']=re.sub(r'[^a-z0-9]+','-', r['name'].lower()).strip('-')[:60].strip('-')+'-'+r['code'].lower()
json.dump(doc, open('/workspace/build/data.json','w'), indent=1, ensure_ascii=False)
print("status counts:", {s:sum(1 for r in cols if r['status']==s) for s in ('open','pending','none')})
print("slugs unique:", len({r['slug'] for r in cols})==len(cols))
print("sample:", cols[0]['slug'])
pub=json.loads(json.dumps(doc))
for c in pub['colleges']: c.pop('cutoff_cats',None)
js='window.MEDEDFILL_DATA='+json.dumps(pub,ensure_ascii=False,separators=(',',':'))+';\n'
open('/workspace/build/data.js','w').write(js)
print("data.js bytes:", len(js))
