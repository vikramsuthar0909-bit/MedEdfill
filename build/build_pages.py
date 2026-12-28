import json,re,os,html
from collections import Counter, defaultdict

OUT='/workspace/site'
doc=json.load(open('/workspace/build/data.json'))
cols=doc['colleges']
E=html.escape
CATS=[('OPEN','General (Open)'),('EW','EWS'),('SE','SEBC'),('SC','SC'),('ST','ST')]
QLAB={'GQ':'GQ – Government quota','MQ':'MQ – Management quota','NQ':'NQ – NRI quota','LQ':'LQ','AQ':'AQ'}
QORDER=['GQ','MQ','NQ','LQ','AQ']
COURSELABEL={'MBBS':'MBBS','BDS':'Dental (BDS)','BAMS':'BAMS','BHMS':'BHMS'}

def money(n,cur='INR'):
    if n is None: return '—'
    if cur=='USD': return '$'+format(n,',d')
    if n>=100000: return '₹%s lakh'%('%.2f'%round(n/100000,2)).rstrip('0').rstrip('.')
    return '₹'+format(n,',d')
def seats(n): return '—' if n is None else format(n,',d')
def latest_open(c,quota='GQ'):
    by=c['quotas'].get(quota) or {}
    for y in sorted(by,reverse=True):
        cell=by[y].get('OPEN')
        if cell and cell.get('score') is not None: return y,cell
    return None,None

def cutoff_tables(c, compact=False):
    out=[]
    quotas=[q for q in QORDER if q in c['quotas']]
    if not quotas: return '<p class="fine">No cut-off figure is published for this college in the sources used here.</p>'
    for q in quotas:
        by=c['quotas'][q]
        years=sorted(by,reverse=True)
        rows=[]
        for cat,label in CATS:
            any_=any(by[y].get(cat) and by[y][cat].get('score') is not None for y in years)
            if not any_: continue
            cells=[]
            for y in years:
                cell=by[y].get(cat)
                if cell and cell.get('score') is not None:
                    r='<b>%s</b>'%cell['score']
                    if cell.get('rank') is not None: r+='<small>AIR %s</small>'%format(cell['rank'],',d')
                    cells.append('<td>%s</td>'%r)
                else: cells.append('<td>–</td>')
            rows.append('<tr><td>%s</td>%s</tr>'%(E(label),''.join(cells)))
        head=''.join('<th>%s</th>'%y for y in years)
        out.append('<div class="pg-q"><h3>%s</h3><div class="pg-tw"><table class="pg-t"><thead><tr><th>Category</th>%s</tr></thead><tbody>%s</tbody></table></div></div>'%(E(QLAB.get(q,q)),head,''.join(rows)))
    return ''.join(out)

PAGE_CSS='''
  body{background:#040812;color:#e6edf7;font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;margin:0;line-height:1.6}
  a{color:#5eead4}
  .pg-wrap{max-width:900px;margin:0 auto;padding:0 20px 64px}
  .pg-top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:18px 0;border-bottom:1px solid rgba(255,255,255,.08);margin-bottom:28px;flex-wrap:wrap}
  .pg-brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:#e6edf7}
  .pg-logo{width:36px;height:36px;border-radius:11px;background:linear-gradient(135deg,#0ea5e9,#0d9488);display:grid;place-items:center;font-size:22px;font-weight:700;color:#fff}
  .pg-brand b{font-family:Outfit,system-ui,sans-serif;font-size:17px;display:block;line-height:1.1}
  .pg-brand span{font-size:12px;color:#93a4bd}
  .pg-nav a{font-size:14px;text-decoration:none;color:#93a4bd}
  .pg-nav a:hover{color:#5eead4}
  h1{font-family:Outfit,system-ui,sans-serif;font-size:clamp(26px,4vw,40px);line-height:1.15;margin:.2em 0 .35em}
  .pg-badges{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}
  .pg-b{font-size:12px;padding:4px 10px;border-radius:999px;border:1px solid rgba(255,255,255,.14);color:#cbd5e1;background:rgba(255,255,255,.04)}
  .pg-b.g{color:#5eead4;border-color:rgba(94,234,212,.35)}
  .pg-b.r{color:#fca5a5;border-color:rgba(252,165,165,.4);background:rgba(252,165,165,.08)}
  .pg-b.y{color:#fcd34d;border-color:rgba(252,211,77,.4);background:rgba(252,211,77,.08)}
  .pg-lead{font-size:17px;color:#c7d2e3;margin:0 0 22px}
  .pg-callout{border:1px solid rgba(252,165,165,.35);background:rgba(252,165,165,.07);border-radius:14px;padding:14px 16px;margin:0 0 22px;font-size:15px}
  .pg-callout.y{border-color:rgba(252,211,77,.35);background:rgba(252,211,77,.07)}
  h2{font-family:Outfit,system-ui,sans-serif;font-size:20px;margin:34px 0 12px}
  h3{font-size:14px;letter-spacing:.06em;text-transform:uppercase;color:#93a4bd;margin:18px 0 8px}
  .pg-t{width:100%;border-collapse:collapse;font-size:14px}
  .pg-t th,.pg-t td{text-align:left;padding:9px 10px;border-bottom:1px solid rgba(255,255,255,.07);vertical-align:top}
  .pg-t th{font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:#93a4bd;font-weight:600}
  .pg-t td b{font-size:15px}
  .pg-t td small{display:block;color:#8fa0b8;font-size:11.5px}
  .pg-tw{overflow-x:auto;border:1px solid rgba(255,255,255,.08);border-radius:12px}
  .pg-kv{width:100%;border-collapse:collapse;font-size:15px}
  .pg-kv th{width:44%;text-align:left;padding:10px 12px;border-bottom:1px solid rgba(255,255,255,.07);color:#93a4bd;font-weight:500}
  .pg-kv td{padding:10px 12px;border-bottom:1px solid rgba(255,255,255,.07)}
  .pg-fine{font-size:12.5px;color:#8fa0b8;margin:10px 0 0}
  .pg-cards{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));margin-top:8px}
  .pg-card{display:block;padding:12px 14px;border:1px solid rgba(255,255,255,.09);border-radius:12px;text-decoration:none;color:#e6edf7;background:rgba(255,255,255,.02)}
  .pg-card span{display:block;font-size:12px;color:#93a4bd;margin-top:3px}
  .pg-card:hover{border-color:rgba(94,234,212,.4)}
  .pg-foot{border-top:1px solid rgba(255,255,255,.08);margin-top:40px;padding-top:18px;font-size:13px;color:#8fa0b8}
  /* liquid glass layer */
  body::before{content:"";position:fixed;inset:-10%;z-index:-1;pointer-events:none;
    background:radial-gradient(46% 40% at 14% 8%,rgba(56,189,248,.30),transparent 62%),
      radial-gradient(40% 36% at 86% 12%,rgba(129,140,248,.26),transparent 64%),
      radial-gradient(52% 44% at 72% 82%,rgba(45,212,191,.24),transparent 66%),
      radial-gradient(60% 50% at 50% 45%,rgba(30,58,138,.20),transparent 70%);
    filter:blur(58px) saturate(135%)}
  .pg-top{background:rgba(8,15,29,.42);border:1px solid rgba(255,255,255,.16);border-radius:18px;padding:12px 16px;margin:16px 0 26px;
    -webkit-backdrop-filter:blur(34px) saturate(200%);backdrop-filter:blur(34px) saturate(200%);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.42),0 24px 50px -26px rgba(0,0,0,.85)}
  .pg-kv,.pg-tw,.pg-callout,.pg-card{background-color:rgba(8,15,29,.42);
    background-image:radial-gradient(150% 90% at 8% -30%,rgba(255,255,255,.18),rgba(255,255,255,0) 58%),linear-gradient(155deg,rgba(255,255,255,.10),rgba(255,255,255,.04))}
  .pg-kv,.pg-tw{border:1px solid rgba(255,255,255,.15);border-radius:16px;overflow:hidden;
    -webkit-backdrop-filter:blur(26px) saturate(185%);backdrop-filter:blur(26px) saturate(185%);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.34),0 22px 46px -26px rgba(0,0,0,.85)}
  .pg-tw{border-radius:16px}
  .pg-card{-webkit-backdrop-filter:blur(22px) saturate(180%);backdrop-filter:blur(22px) saturate(180%);
    border:1px solid rgba(255,255,255,.15);box-shadow:inset 0 1px 0 rgba(255,255,255,.30),0 18px 40px -24px rgba(0,0,0,.8);
    transition:transform .35s cubic-bezier(.16,1,.3,1),box-shadow .35s cubic-bezier(.16,1,.3,1)}
  .pg-card:hover{transform:translateY(-2px);border-color:rgba(94,234,212,.45);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.42),0 26px 52px -26px rgba(0,0,0,.9)}
  .pg-t td b{color:#fff;font-variant-numeric:tabular-nums;text-shadow:0 0 20px rgba(186,230,253,.25)}
  .pg-b{background:rgba(8,15,29,.45);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px)}
  @media (max-width:640px){
    .pg-kv,.pg-tw,.pg-card,.pg-top{-webkit-backdrop-filter:blur(18px) saturate(175%);backdrop-filter:blur(18px) saturate(175%)}
    body::before{filter:blur(42px) saturate(130%)}
  }
'''

def page(c):
    y,cell=latest_open(c)
    name=c['name']; city=c['city']; course=c['course']
    seat=(c['seats'] or {}).get('intake')
    fee=(c['fees'] or {}).get('gq'); feeyear=(c['fees'] or {}).get('year')
    st=c['status']
    title='%s — NEET cut-off, seats and fees | MedEdfill'%name
    parts=[]
    parts.append('%s college in %s, Gujarat'%(COURSELABEL[course],city))
    if seat: parts.append('%s sanctioned seats'%seats(seat))
    if y and cell: parts.append('%s GQ OPEN closing score %s (AIR %s)'%(y,cell['score'],format(cell['rank'],',d') if cell.get('rank') else '—'))
    if fee: parts.append('government-quota fee %s'%money(fee))
    desc='. '.join(parts)+'. Independent Gujarat NEET guide.'
    badges=['<span class="pg-b">%s</span>'%E(c['type']),'<span class="pg-b">%s</span>'%E(city),
            '<span class="pg-b g">%s</span>'%E(COURSELABEL[course]),'<span class="pg-b">%s</span>'%E(c['code'])]
    if st=='none': badges.append('<span class="pg-b r">%s</span>'%E(c['permission'] or 'No seats this year'))
    if st=='pending': badges.append('<span class="pg-b y">Permission awaited</span>')
    callout=''
    if st=='none':
        callout='<div class="pg-callout"><b>No seats available this year.</b> %s The cut-offs below are from earlier years and show what the college closed at when it admitted students; they are not an offer of a seat now.</div>'%E(c['permission'] or 'It has no sanctioned intake in the latest official list.')
    elif st=='pending':
        callout='<div class="pg-callout y"><b>Permission awaited.</b> %s Seats for this year are not confirmed, so treat any cut-off below as history rather than an indication of availability.</div>'%E(c['permission'])
    lead=parts[0][0].upper()+parts[0][1:]+('. %s'%parts[1].capitalize() if len(parts)>1 else '')+'.'
    if y and cell: lead+=' In the %s Gujarat counselling round it closed at %s for OPEN candidates in the government quota.'%(y,cell['score'])
    kv=[]
    if c['seats']:
        s=c['seats']
        kv.append(('Sanctioned intake',seats(s.get('intake'))))
        kv.append(('Seats by quota','AIQ %s · GQ %s · MQ %s · NRI %s'%(seats(s.get('aiq')),seats(s.get('gq')),seats(s.get('mq')),seats(s.get('nri')))))
    if c['fees']:
        f=c['fees']
        if f.get('gq'): kv.append(('Government-quota tuition',money(f.get('gq'))))
        if f.get('mq'): kv.append(('Management-quota tuition',money(f.get('mq'))))
        if f.get('nri'): kv.append(('NRI tuition',money(f.get('nri'),f.get('nri_currency') or 'INR')))
        others=[(k.title(),money(f[k])) for k in ('hostel','mess','university','transport','exam') if f.get(k)]
        if others: kv.append(('Other fees',', '.join('%s %s'%(a,b) for a,b in others)))
        kv.append(('Fee list',f.get('year') or '—'))
    if c['address']: kv.append(('Address',E(c['address'])))
    if c['permission']: kv.append(('Permission status',E(c['permission'])))
    kvhtml=''.join('<tr><th>%s</th><td>%s</td></tr>'%(E(a),b if b else '—') for a,b in kv)
    same=[x for x in cols if x['city']==city and x['code']!=c['code']][:6]
    samehtml=''.join('<a class="pg-card" href="%s.html">%s<span>%s · %s</span></a>'%(x['slug'],E(x['name']),COURSELABEL[x['course']],E(x['city'])) for x in same)
    jsonld={"@context":"https://schema.org","@type":"CollegeOrUniversity","name":name,
            "url":"https://vikramsuthar0909-bit.github.io/MedEdfill/college/%s.html"%c['slug'],
            "address":{"@type":"PostalAddress","addressLocality":city,"addressRegion":"Gujarat","addressCountry":"IN"}}
    if c['address']: jsonld['address']['streetAddress']=c['address']
    return '''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://vikramsuthar0909-bit.github.io/MedEdfill/college/{slug}.html">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta name="theme-color" content="#040812">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='9' fill='%230ea5e9'/%3E%3Cpath d='M16 7v18M7 16h18' stroke='white' stroke-width='3.4' stroke-linecap='round'/%3E%3C/svg%3E">
<script type="application/ld+json">{jsonld}</script>
<style>{css}</style>
</head>
<body>
<div class="pg-wrap">
  <div class="pg-top">
    <a class="pg-brand" href="../"><span class="pg-logo">+</span><span><b>MedEdfill</b><span>Gujarat NEET Guide</span></span></a>
    <nav class="pg-nav"><a href="../#colleges">All 148 colleges</a> &nbsp;·&nbsp; <a href="../#neet">NEET score matcher</a></nav>
  </div>
  <p class="pg-fine"><a href="../#colleges">← Back to the Gujarat college directory</a></p>
  <h1>{name}</h1>
  <div class="pg-badges">{badges}</div>
  <p class="pg-lead">{lead}</p>
  {callout}
  <h2>Seats and fees</h2>
  <table class="pg-kv">{kv}</table>
  <p class="pg-fine">Fee figures come from the official Gujarat intake and fee lists for the year shown. Those lists do not state whether the amount is per year or for the whole course, so no period is claimed here. Confirm the current fee with the college or the Fee Regulatory Committee before relying on it.</p>
  <h2>NEET cut-offs</h2>
  {cuts}
  <p class="pg-fine">Closing score and all-India rank of the last admitted candidate, from the ACPUGMEC institute-wise last-rank tables. A dash means that category was not published for that year.</p>
  <h2>Other colleges in {city}</h2>
  <div class="pg-cards">{same}</div>
  <div class="pg-foot">
    <p>Source: Gujarat Admission Committee for Professional Undergraduate Medical Educational Courses (ACPUGMEC), <a href="https://medadmgujarat.org" target="_blank" rel="noopener noreferrer">medadmgujarat.org</a>. MedEdfill is an independent guide and is not affiliated with NTA, MCC, AACCC or any government counselling authority. Cut-offs change every year; a past closing score does not guarantee admission.</p>
  </div>
</div>
</body>
</html>'''.format(title=E(title),desc=E(desc),slug=c['slug'],jsonld=json.dumps(jsonld,ensure_ascii=False),
                 css=PAGE_CSS,name=E(name),badges=''.join(badges),lead=E(lead),callout=callout,kv=kvhtml,
                 cuts=cutoff_tables(c),city=E(city),same=samehtml)

os.makedirs(os.path.join(OUT,'college'),exist_ok=True)
for c in cols:
    open(os.path.join(OUT,'college',c['slug']+'.html'),'w').write(page(c))
print("pages:",len(cols))
