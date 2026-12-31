import sys,os,re,json,html,glob,ssl,urllib.request,urllib.parse,hashlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/med/build/images')
from sites import SITES
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36'
os.makedirs('/tmp/imgcache3',exist_ok=True)
BAD=re.compile(r'nabh|naac|nba\b|aicte|ugc|iso[-_ ]?9001|gemini|slider|banner|placeholder|loader|spinner|sprite|whatsapp|facebook|instagram|youtube|twitter|linkedin|favicon|apple-?icon|\bflag\b|vibrant|summit|share|og-default|default\.(png|jpg)|paytm|qr|sbi|bank',re.I)
GOOD=re.compile(r'logo|brand|emblem|crest|insignia|monogram',re.I)

def attr(tag,name):
    m=re.search(r'\b%s\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))'%re.escape(name),tag,re.I)
    return html.unescape(m.group(2) or m.group(3) or m.group(4) or '') if m else ''
def meta(h,prop):
    for m in re.finditer(r'<meta\b[^>]*>',h,re.I):
        t=m.group(0)
        if attr(t,'property').lower()==prop or attr(t,'name').lower()==prop: return attr(t,'content')
    return ''

def regions(h):
    spans=[]
    for pat in (r'(?is)<header\b.*?</header>', r'(?is)<nav\b.*?</nav>'):
        for m in re.finditer(pat,h):
            spans.append((m.start(),m.end()))
    return spans
def in_region(pos,spans):
    return any(a<=pos<=b for a,b in spans)

def imgs(h,page):
    out=[]
    spans=regions(h)
    for m in re.finditer(r'<img\b[^>]*>',h,re.I):
        t=m.group(0)
        src=attr(t,'src') or attr(t,'data-src') or attr(t,'data-lazy-src')
        if not src or src.startswith('data:'): continue
        ss=attr(t,'srcset')
        if ss:
            parts=[p.strip().split(' ')[0] for p in ss.split(',') if p.strip()]
            if parts: src=parts[-1]
        u=urllib.parse.urljoin(page,src)
        # nearest anchor href
        pre=h[max(0,m.start()-400):m.start()]
        ah=re.findall(r'<a\b[^>]*href\s*=\s*"([^"]*)"[^>]*>[^<]*$',pre)
        href=ah[-1] if ah else ''
        blob=urllib.parse.unquote(u+' '+attr(t,'alt')+' '+attr(t,'class')+' '+attr(t,'id'))
        try: w=int(re.sub(r'px','',attr(t,'width') or 0))
        except: w=0
        out.append({'url':u,'blob':blob[:200],'w':w,'header':in_region(m.start(),spans),'early':m.start()<45000,'rootlink':href in ('/','./','index.html') or href.endswith('/')})
    return out

pages={}
for f in glob.glob('/tmp/pages2/*.html'):
    code=os.path.basename(f).split('__')[0]
    pages.setdefault(code,[]).append(f)

cands={}
for code,site in SITES.items():
    if not site: continue
    seen={}
    npages=len(pages.get(code,[]))
    for f in pages.get(code,[]):
        h=open(f,encoding='utf-8',errors='replace').read()
        for o in imgs(h,site):
            u=o['url']
            if not u.startswith('http'): continue
            if u in seen:
                seen[u]['occ']+=1
                seen[u]['header']=seen[u]['header'] or o['header']
                seen[u]['rootlink']=seen[u]['rootlink'] or o['rootlink']
            else:
                o['occ']=1; seen[u]=o
    lst=[]
    for u,o in seen.items():
        s=0
        if o['occ']>=2: s+=8
        if o['header']: s+=6
        if GOOD.search(o['blob']): s+=5
        if o['rootlink']: s+=2
        if o['early']: s+=2
        if o['w']>=150: s+=2
        if o['w'] and o['w']<60: s-=4
        if BAD.search(o['blob']): s-=12
        if re.search(r'\.gif(\?|$)',u,re.I): s-=8
        if re.search(r'\.svg(\?|$)',u,re.I): s-=2
        o['score']=s; lst.append(o)
    # favicon fallbacks
    for f in pages.get(code,[])[:1]:
        h=open(f,encoding='utf-8',errors='replace').read()
        for m in re.finditer(r'<link\b[^>]*>',h,re.I):
            t=m.group(0); rel=attr(t,'rel').lower(); sz=attr(t,'sizes')
            if 'apple-touch-icon' in rel:
                lst.append({'url':urllib.parse.urljoin(site,attr(t,'href')),'score':1,'occ':1,'header':False,'early':True,'rootlink':False,'w':0,'blob':'apple-icon'})
    lst.sort(key=lambda o:-o['score'])
    cands[code]=lst[:8]

def dl(u):
    h=hashlib.sha1(u.encode()).hexdigest()[:16]
    fn='/tmp/imgcache3/'+h+'.img'
    if os.path.exists(fn) and os.path.getsize(fn)>200: return (u,fn,'cached')
    try:
        req=urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'image/*,*/*','Referer':u})
        ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
        r=urllib.request.urlopen(req,timeout=20,context=ctx)
        data=r.read(8000000)
        if len(data)<400: return (u,None,'tiny')
        open(fn,'wb').write(data); return (u,fn,'ok',len(data))
    except Exception as e:
        return (u,None,'err',str(e)[:60])
jobs=[o['url'] for c in cands.values() for o in c]
with ThreadPoolExecutor(max_workers=30) as ex:
    res=list(ex.map(dl,jobs))
from collections import Counter
print(Counter(r[2] for r in res))
json.dump(cands,open('/tmp/imgcands3.json','w'))
print('codes',len(cands),'cands',len(jobs))
