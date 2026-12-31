import json,hashlib,os,re
from PIL import Image
cands=json.load(open('/tmp/imgcands3.json'))
def fn(u): return '/tmp/imgcache3/'+hashlib.sha1(u.encode()).hexdigest()[:16]+'.img'
BAD=re.compile(r'nabh|naac|nba\b|aicte|ugc|iso|gemini|slider|banner|placeholder|loader|sprite|whatsapp|facebook|instagram|youtube|twitter|linkedin|vibrant|summit|favicon|apple-?icon|paytm|qr|bank',re.I)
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
        if min(w,h)<80 or max(w,h)/max(min(w,h),1)>7: continue
        sc=o['score']+(2 if min(w,h)>=200 else 0)
        c=dict(o,w=w,h=h,fmt=im.format,mode=im.mode,f=os.path.getsize(f),rank=sc)
        if best is None or c['rank']>best['rank']: best=c
    if best: picked[code]=best
    else: miss.append(code)
json.dump(picked,open('/tmp/picked3.json','w'))
print('picked',len(picked),'miss',miss)
