import sys,os,re,json,html,glob,ssl,urllib.request,urllib.parse,hashlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/med/build/images')
from sites import SITES
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36'
os.makedirs('/tmp/imgcache2',exist_ok=True)

BAD=re.compile(r'nabh|naac|nba\b|aicte|ugc|iso[-_ ]?9001|gemini|slider|banner|placeholder|loader|spinner|sprite|whatsapp|facebook|instagram|youtube|twitter|linkedin|favicon|apple-?icon|\bflag\b|vibrant|summit|logo-white|white-logo|share|og-default|default\.(png|jpg)',re.I)
GOOD=re.compile(r'logo|brand|emblem|crest|insignia|monogram',re.I)

def attr(tag,name):
    m=re.search(r'\b%s\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))'%re.escape(name),tag,re.I)
    return html.unescape(m.group(2) or m.group(3) or m.group(4) or '') if m else ''
def meta(h,prop):
    for m in re.finditer(r'<meta\b[^>]*>',h,re.I):
        t=m.group(0)
        if attr(t,'property').lower()==prop or attr(t,'name').lower()==prop: return attr(t,'content')
    return ''

def candidates(h,page,dom):
    out=[]
    for m in re.finditer(r'<img\b[^>]*>',h,re.I):
        t=m.group(0)
        early = m.start()<45000
        src=attr(t,'src') or attr(t,'data-src') or attr(t,'data-lazy-src')
        if not src or src.startswith('data:'): continue
        srcset=attr(t,'srcset')
        if srcset:
            parts=[p.strip().split(' ')[0] for p in srcset.split(',') if p.strip()]
            if parts: src=parts[-1]
        u=urllib.parse.urljoin(page,src)
        blob=urllib.parse.unquote(u+' '+attr(t,'alt')+' '+attr(t,'class')+' '+attr(t,'id'))
        w=attr(t,'width'); hh=attr(t,'height')
        try: w=int(re.sub(r'px','',w)) if w else 0
        except: w=0
        score=0
        if GOOD.search(blob): score+=6
        if dom.split('.')[0].lower().replace('-','') in blob.lower().replace('-','').replace('_',''): score+=3
        if re.search(r'header|navbar|brand|masthead|top-bar|topbar',blob,re.I): score+=2
        if early and w>=100: score+=1
        if w>=150: score+=2
        elif w and w<60: score-=4
        if BAD.search(blob): score-=9
        if re.search(r'\.(gif)(\?|$)',u,re.I): score-=6
        if re.search(r'\.(svg)(\?|$)',u,re.I): score-=3
        out.append({'url':u,'score':score,'src':'img','blob':blob[:160],'w':w})
    for m in re.finditer(r'<link\b[^>]*>',h,re.I):
        t=m.group(0); rel=attr(t,'rel').lower(); sz=attr(t,'sizes')
        if 'apple-touch-icon' in rel:
            out.append({'url':urllib.parse.urljoin(page,attr(t,'href')),'score':3,'src':'apple','blob':sz,'w':0})
        elif 'icon' in rel and sz and 'x' in sz:
            try:
                ww=int(sz.split('x')[0])
                if ww>=144: out.append({'url':urllib.parse.urljoin(page,attr(t,'href')),'score':2,'src':'icon','blob':sz,'w':ww})
            except: pass
    for p in ('og:image','twitter:image'):
        v=meta(h,p)
        if v: out.append({'url':urllib.parse.urljoin(page,v),'score':0,'src':'og','blob':p,'w':0})
    for m in re.finditer(r'(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>',h):
        for mm in re.finditer(r'"logo"\s*:\s*(?:"([^"]+)"|\{[^}]*"url"\s*:\s*"([^"]+)")',m.group(1)):
            u=mm.group(1) or mm.group(2)
            if u: out.append({'url':urllib.parse.urljoin(page,u),'score':7,'src':'jsonld','blob':'logo','w':0})
    return out

pages={}
for f in glob.glob('/tmp/pages2/*.html'):
    code=os.path.basename(f).split('__')[0]
    pages.setdefault(code,[]).append(f)

cands={}
for code,site in SITES.items():
    if not site: continue
    dom=urllib.parse.urlparse(site).netloc
    seen={}
    for f in pages.get(code,[]):
        h=open(f,encoding='utf-8',errors='replace').read()
        for o in candidates(h,site,dom):
            if not o['url'].startswith('http'): continue
            if o['url'] in seen:
                seen[o['url']]['score']=max(seen[o['url']]['score'],o['score']); continue
            seen[o['url']]=o
    lst=sorted(seen.values(),key=lambda o:-o['score'])
    cands[code]=lst[:10]

def dl(u):
    h=hashlib.sha1(u.encode()).hexdigest()[:16]
    fn='/tmp/imgcache2/'+h+'.img'
    if os.path.exists(fn) and os.path.getsize(fn)>200: return (u,fn,'cached')
    try:
        req=urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'image/*,*/*','Referer':u})
        ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
        r=urllib.request.urlopen(req,timeout=20,context=ctx)
        data=r.read(8000000)
        if len(data)<400: return (u,None,'tiny')
        open(fn,'wb').write(data); return (u,fn,'ok',len(data))
    except Exception as e:
        return (u,None,'err',str(e)[:70])

jobs=[o['url'] for c in cands.values() for o in c]
with ThreadPoolExecutor(max_workers=30) as ex:
    res=list(ex.map(dl,jobs))
from collections import Counter
print(Counter(r[2] for r in res))
json.dump(cands,open('/tmp/imgcands2.json','w'))
print('codes',len(cands),'cands',len(jobs))
