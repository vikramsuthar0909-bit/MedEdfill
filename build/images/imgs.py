import sys,os,re,json,html,glob,ssl,urllib.request,urllib.parse,hashlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/med/build/images')
from sites import SITES
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36'
os.makedirs('/tmp/imgcache',exist_ok=True)

def attr(tag,name):
    m=re.search(r'\b%s\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))'%re.escape(name),tag,re.I)
    return html.unescape(m.group(2) or m.group(3) or m.group(4) or '') if m else ''
def meta(h,prop):
    for m in re.finditer(r'<meta\b[^>]*>',h,re.I):
        t=m.group(0)
        if attr(t,'property').lower()==prop or attr(t,'name').lower()==prop: return attr(t,'content')
    return ''

def extract(h,page_url):
    out=[]
    for p in ('og:image','og:image:url','twitter:image','twitter:image:src'):
        v=meta(h,p)
        if v: out.append({'url':urllib.parse.urljoin(page_url,v),'kind':'og','tag':p})
    for m in re.finditer(r'<link\b[^>]*>',h,re.I):
        t=m.group(0); rel=attr(t,'rel').lower()
        if 'apple-touch-icon' in rel: out.append({'url':urllib.parse.urljoin(page_url,attr(t,'href')),'kind':'apple','sizes':attr(t,'sizes')})
        elif 'icon' in rel:
            sz=attr(t,'sizes')
            if sz and 'x' in sz:
                try:
                    w=int(sz.split('x')[0])
                    if w>=96: out.append({'url':urllib.parse.urljoin(page_url,attr(t,'href')),'kind':'icon','sizes':sz})
                except: pass
    for m in re.finditer(r'(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>',h):
        for mm in re.finditer(r'"logo"\s*:\s*("([^"]+)"|\{[^}]*"url"\s*:\s*"([^"]+)")',m.group(1)):
            u=mm.group(2) or mm.group(3)
            if u: out.append({'url':urllib.parse.urljoin(page_url,u),'kind':'jsonld'})
    for m in re.finditer(r'<img\b[^>]*>',h,re.I):
        t=m.group(0)
        src=attr(t,'src') or attr(t,'data-src')
        if not src or src.startswith('data:'): continue
        blob=(src+' '+attr(t,'alt')+' '+attr(t,'class')+' '+attr(t,'id')).lower()
        if re.search(r'logo|brand|emblem|crest|insignia',blob):
            out.append({'url':urllib.parse.urljoin(page_url,src),'kind':'logoimg','alt':attr(t,'alt')[:60]})
    seen=set(); res=[]
    for o in out:
        u=o['url'].split('#')[0]
        if u in seen or not u.startswith('http'): continue
        if re.search(r'\.(svg)(\?|$)',u,re.I): continue
        seen.add(u); o['url']=u; res.append(o)
    return res

pages={}
for f in glob.glob('/tmp/pages2/*.html'):
    code=os.path.basename(f).split('__')[0]
    pages.setdefault(code,[]).append(f)

cands={}
for code,site in SITES.items():
    if not site: continue
    seen=set(); lst=[]
    for f in pages.get(code,[]):
        h=open(f,encoding='utf-8',errors='replace').read()
        base=site
        for o in extract(h,base):
            if o['url'] in seen: continue
            seen.add(o['url']); o['page']=os.path.basename(f); lst.append(o)
    # order: og, apple, jsonld, icon, logoimg
    order={'og':0,'apple':1,'jsonld':2,'icon':3,'logoimg':4}
    lst.sort(key=lambda o:order.get(o['kind'],9))
    cands[code]=lst[:12]

def dl(u):
    h=hashlib.sha1(u.encode()).hexdigest()[:16]
    for ext in ('.img',):
        fn='/tmp/imgcache/'+h+ext
        if os.path.exists(fn) and os.path.getsize(fn)>200: return (u,fn,'cached')
    try:
        req=urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'image/*,*/*'})
        ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
        r=urllib.request.urlopen(req,timeout=20,context=ctx)
        data=r.read(6000000)
        if len(data)<300: return (u,None,'tiny')
        open(fn,'wb').write(data)
        return (u,fn,'ok',len(data))
    except Exception as e:
        return (u,None,'err',str(e)[:70])

jobs=[o['url'] for c in cands.values() for o in c]
with ThreadPoolExecutor(max_workers=28) as ex:
    res=list(ex.map(dl,jobs))
from collections import Counter
print(Counter(r[2] for r in res))
json.dump(cands,open('/tmp/imgcands.json','w'))
print('codes with cands',len(cands),'total cands',len(jobs))
