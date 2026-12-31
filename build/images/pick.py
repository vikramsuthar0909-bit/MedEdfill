import json,hashlib,os
from PIL import Image
cands=json.load(open('/tmp/imgcands.json'))
def fn(u): return '/tmp/imgcache/'+hashlib.sha1(u.encode()).hexdigest()[:16]+'.img'
info={}
for code,lst in cands.items():
    rows=[]
    for o in lst:
        f=fn(o['url'])
        if not os.path.exists(f): continue
        try:
            im=Image.open(f); im.load()
            w,h=im.size
            rows.append(dict(o, w=w,h=h,fmt=im.format,mode=im.mode,size=os.path.getsize(f)))
        except Exception as e:
            continue
    info[code]=rows
json.dump(info,open('/tmp/imginfo.json','w'))
chosen={}
none=[]
for code,rows in info.items():
    photos=[r for r in rows if r['w']>=400 and r['w']/max(r['h'],1)>=1.25 and r['w']/max(r['h'],1)<=3.2]
    logos=[r for r in rows if 0.55<=r['w']/max(r['h'],1)<=1.8 and min(r['w'],r['h'])>=80]
    pick=None; kind=None
    if photos:
        photos.sort(key=lambda r:(-(r['kind']=='og'), -r['w']))
        pick=photos[0]; kind='photo'
    elif logos:
        logos.sort(key=lambda r:(-min(r['w'],r['h'])))
        pick=logos[0]; kind='logo'
    if pick:
        chosen[code]={'kind':kind,'url':pick['url'],'w':pick['w'],'h':pick['h'],'fmt':pick['fmt'],'src_kind':pick['kind'],'page':pick.get('page')}
    else:
        none.append(code)
json.dump(chosen,open('/tmp/chosen.json','w'))
print('chosen',len(chosen),'none',len(none))
print('none:',none)
for code in sorted(chosen):
    c=chosen[code]
    print('%s %s %s %dx%d %s'%(code,c['kind'],c['src_kind'],c['w'],c['h'],c['url'][:70]))
