import urllib.request, urllib.parse, urllib.error, ssl, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor

UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36'
BLOCK={'facebook.com','instagram.com','twitter.com','x.com','youtube.com','linkedin.com','wikipedia.org',
 'collegedunia.com','careers360.com','shiksha.com','justdial.com','targetadmission.com','pathmio.com',
 'medadmgujarat.org','medadmgujarat.ncode.in','nmc.org.in','ayurveduniversity.edu.in','gujaratuniversity.ac.in',
 'indiamart.com','practo.com','sulekha.com','mapsofindia.com','vymaps.com','yellowpages.in','tripadvisor.com',
 'blogspot.com','wordpress.com','edu.in.w3s','sarvgyan.com','getmyuni.com','collegepravesh.com','vidyarthimitra.org',
 'admissionfever.com','collegebatch.com','coursesafter10th.com','collegesearch.in','universitykart.com','medium.com',
 'quora.com','reddit.com','pinterest.com','whatsapp.com','telegram.me','google.com','bing.com','mciindia.org',
 'mcc.nic.in','aicte-india.org','ugc.ac.in','acpugmec.org','medadmission.com','gujcet.nic.in','gov.in'}

def clean_name(n):
    n=re.sub(r'(?i)\b(at\s*&\s*post|at\s*post|post|ta|dist\.?|district|opp\.?|near)\b.*$','',n)
    return n.strip(' ,.-')

def get(url, timeout=15):
    req=urllib.request.Request(url, headers={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-IN,en;q=0.9'})
    ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
    return urllib.request.urlopen(req, timeout=timeout, context=ctx)

rows=[]
for line in open('/tmp/cands.tsv'):
    p=line.rstrip('\n').split('\t')
    if len(p)>=5: rows.append(p)

names={}
for line in open('/tmp/colleges.txt'):
    code,name,city=line.rstrip('\n').split('|')
    names[code]=(name,city)

def cands_for(code):
    seen=[]; out=[]
    for code2,rank,dom,url,title in rows:
        if code2!=code: continue
        if dom in BLOCK or dom.endswith('.gov.in'): continue
        if any(dom==d or dom.endswith('.'+d) for d in BLOCK): continue
        if dom in seen: continue
        seen.append(dom); out.append((rank,dom,url,title))
    return out[:3]

jobs=[]
for code,(name,city) in names.items():
    for rank,dom,url,title in cands_for(code):
        base=('https://' if not url.startswith('http:') else 'http://')+dom+'/'
        jobs.append((code,dom,base))

def work(j):
    code,dom,base=j
    out='/tmp/pages/%s__%s.html'%(code,dom)
    if os.path.exists(out) and os.path.getsize(out)>500: return (code,dom,'cached',os.path.getsize(out))
    for url in ([base, base.replace('https://','http://')] if base.startswith('https') else [base]):
        try:
            r=get(url,14); data=r.read(400000)
            open(out,'wb').write(data)
            return (code,dom,'ok',len(data),r.geturl())
        except Exception as e:
            err=str(e)[:120]
    return (code,dom,'err',err)

with ThreadPoolExecutor(max_workers=24) as ex:
    res=list(ex.map(work, jobs))
from collections import Counter
print(Counter(r[2] for r in res))
print('pages', len(os.listdir('/tmp/pages')))
