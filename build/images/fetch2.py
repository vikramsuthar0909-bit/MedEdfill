import sys, os, re, json, html, ssl, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/med/build/images')
from sites import SITES
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36'
os.makedirs('/tmp/pages2',exist_ok=True)

cands={}
for line in open('/tmp/cands.tsv'):
    p=line.rstrip("\n").split("\t")
    if len(p)<5: continue
    cands.setdefault(p[0],[]).append(p[3])

def root(u):
    p=urllib.parse.urlparse(u)
    return p.scheme+'://'+p.netloc+'/'

jobs=[]
for code,site in SITES.items():
    if not site: continue
    dom=urllib.parse.urlparse(site).netloc
    urls=[site]
    for u in cands.get(code,[]):
        if urllib.parse.urlparse(u).netloc==dom and u not in urls:
            urls.append(u)
    for u in urls[:3]:
        jobs.append((code,u))

def get(u,timeout=18):
    req=urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'text/html','Accept-Language':'en-IN,en;q=0.9'})
    ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
    r=urllib.request.urlopen(req,timeout=timeout,context=ctx)
    return r.read(500000), r.geturl()

def work(j):
    code,u=j
    fn='/tmp/pages2/%s__%s.html'%(code,re.sub(r'[^a-zA-Z0-9]+','_',u)[-90:])
    if os.path.exists(fn) and os.path.getsize(fn)>400: return (code,u,'cached')
    try:
        data,final=get(u)
        open(fn,'wb').write(data)
        return (code,u,'ok',len(data))
    except Exception as e:
        return (code,u,'err',str(e)[:80])

with ThreadPoolExecutor(max_workers=24) as ex:
    res=list(ex.map(work,jobs))
from collections import Counter
print(Counter(r[2] for r in res))
print('files',len(os.listdir('/tmp/pages2')))
