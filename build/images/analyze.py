import re, os, json, html, glob
from urllib.parse import urljoin

STOP=set('''college colleges hospital hospitals medical medicine institute institution research centre center center's
sciences science and of the at post ta dist district gujarat ayurved ayurvedic ayurveda homoeopathic homeopathic
homoeopathy dental dentistry mbbs bds bams bhms government govt municipal corporation shri shree shri's smt dr
university trust foundation campus road near opp society education educational academy school health healthcare
care general pvt ltd private trust's inc mahavidyalaya vidyalaya vidhyapith study studies studies' research's
'''.split())

def toks(s):
    s=s.lower()
    s=re.sub(r'[^a-z0-9 ]',' ',s)
    return [w for w in s.split() if len(w)>=4 and w not in STOP]

def text_of(h):
    t=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',h)
    t=re.sub(r'(?s)<[^>]+>',' ',t)
    return html.unescape(t)

def attrs(tag):
    return dict((m.group(1).lower(), html.unescape(m.group(2) or m.group(3) or '')) for m in re.finditer(r'([a-zA-Z:-]+)\s*=\s*"([^"]*)"|([a-zA-Z:-]+)\s*=\s*\'([^\']*)\'', tag))

def attr(tag,name):
    m=re.search(r'\b%s\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))'%re.escape(name), tag, re.I)
    if not m: return ''
    return html.unescape(m.group(2) or m.group(3) or m.group(4) or '')

def meta(h, prop):
    for m in re.finditer(r'<meta\b[^>]*>', h, re.I):
        tag=m.group(0)
        if attr(tag,'property').lower()==prop or attr(tag,'name').lower()==prop:
            return attr(tag,'content')
    return ''

def parse(h):
    out={'title':'','og':[],'icons':[],'imgs':[],'jsonld':[]}
    m=re.search(r'(?is)<title[^>]*>(.*?)</title>',h)
    if m: out['title']=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>','',m.group(1)))).strip()
    for p in ('og:image','og:image:url','twitter:image','twitter:image:src','og:logo'):
        v=meta(h,p)
        if v: out['og'].append((p,v))
    for m in re.finditer(r'<link\b[^>]*>', h, re.I):
        tag=m.group(0); rel=attr(tag,'rel').lower()
        if 'icon' in rel:
            out['icons'].append((attr(tag,'sizes'), attr(tag,'href')))
    for m in re.finditer(r'<img\b[^>]*>', h, re.I):
        tag=m.group(0)
        out['imgs'].append({'src':attr(tag,'src'),'alt':attr(tag,'alt'),'cls':attr(tag,'class'),'id':attr(tag,'id'),'w':attr(tag,'width'),'h':attr(tag,'height'),'data-src':attr(tag,'data-src'),'srcset':attr(tag,'srcset')})
    for m in re.finditer(r'(?is)<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', h):
        out['jsonld'].append(m.group(1)[:20000])
    return out

names={}
for line in open('/tmp/colleges.txt'):
    code,name,city=line.rstrip('\n').split('|')
    names[code]=(name,city)

report={}
for code,(name,city) in names.items():
    nt=toks(name); ct=set(toks(city))
    best=None
    for f in sorted(glob.glob('/tmp/pages/%s__*.html'%code)):
        dom=os.path.basename(f)[len(code)+2:-5]
        h=open(f,encoding='utf-8',errors='replace').read()
        p=parse(h); txt=text_of(h).lower(); tl=txt[:200000]
        domtok=set(toks(dom.replace('-',' ').replace('.',' ')))
        hit_dom=len(set(nt)&domtok)
        hit_title=len([t for t in nt if t in toks(p['title'])])
        hit_text=len([t for t in nt if t in tl])
        hit_city=1 if city.lower() in tl else 0
        score=hit_dom*4+hit_title*3+min(hit_text,4)*2+hit_city
        rec={'code':code,'name':name,'city':city,'domain':dom,'score':score,'hit_dom':hit_dom,'hit_title':hit_title,'hit_text':hit_text,'hit_city':hit_city,'title':p['title'][:120],'ntoks':nt}
        if best is None or rec['score']>best['score']: best=rec
        rec['_parsed']=p
        if best is rec: best_parsed=p
        rec['_file']=f
    if best:
        report[code]=best
        report[code]['parsed']=best.pop('_parsed')
    else:
        report[code]={'code':code,'name':name,'city':city,'domain':None,'score':0,'ntoks':nt}
json.dump(report,open('/tmp/report.json','w'),ensure_ascii=False)
low=[r for r in report.values() if r['score']<6]
print('total',len(report),'low(<6)',len(low),'zero',len([r for r in report.values() if r['score']==0]))
for r in sorted(report.values(),key=lambda x:x['score'])[:40]:
    print(r['score'],r['code'],r['domain'],'|',r['name'][:44],'|',r['title'][:50])
