import json,hashlib,os,re
from PIL import Image
cands=json.load(open('/tmp/imgcands2.json'))
def fn(u): return '/tmp/imgcache2/'+hashlib.sha1(u.encode()).hexdigest()[:16]+'.img'
BAD=re.compile(r'nabh|naac|nba\b|aicte|ugc|iso|gemini|slider|banner|placeholder|loader|sprite|whatsapp|facebook|instagram|youtube|twitter|linkedin|vibrant|summit|favicon|apple-?icon',re.I)
picked={}; miss=[]
for code,lst in cands.items():
    best=None
    for o in lst:
        if BAD.search(o['url']): continue
        f=fn(o['url'])
        if not os.path.exists(f): continue
        try:
            im=Image.open(f); im.load()
        except Exception: continue
        w,h=im.size
        if min(w,h)<90 or max(w,h)/max(min(w,h),1)>6: continue
        score=o['score']+ (2 if min(w,h)>=200 else 1 if min(w,h)>=140 else 0)
        cand=dict(o,w=w,h=h,fmt=im.format,mode=im.mode,size=os.path.getsize(f),rank=score)
        if best is None or cand['rank']>best['rank']: best=cand
    if best: picked[code]=best
    else: miss.append(code)
json.dump(picked,open('/tmp/picked.json','w'))
print('picked',len(picked),'miss',len(miss))
print('miss:',miss)
