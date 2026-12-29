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
  :root{
    --font-sans:"SF Pro Text",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
    --ink-1:rgba(255,255,255,.95); --ink-2:rgba(255,255,255,.68); --ink-3:rgba(255,255,255,.46);
    --hair:rgba(255,255,255,.10); --accent:#67e2f5;
    --s2:8px; --s3:12px; --s4:16px; --s5:20px; --s6:24px; --s8:32px; --s10:40px; --s12:48px;
    --r-sm:12px; --r-md:16px; --r-lg:22px; --r-pill:999px;
    --gutter:clamp(16px,3.2vw,28px);
    color-scheme:dark;
  }
  *{box-sizing:border-box}
  body{background:radial-gradient(120% 80% at 50% -10%,#0a1730 0%,#050a16 45%,#040812 100%);color:var(--ink-1);font-family:var(--font-sans);font-size:.9375rem;line-height:1.62;letter-spacing:-.006em;margin:0;-webkit-font-smoothing:antialiased}
  a{color:var(--accent);text-decoration:none}
  a:hover{text-decoration:underline}
  :where(a,button,summary):focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:8px}
  .pg-wrap{max-width:1200px;margin:0 auto;padding:0 var(--gutter) 80px}
  .pg-top{display:flex;align-items:center;justify-content:space-between;gap:var(--s3);padding:18px 0;border-bottom:1px solid var(--hair);margin-bottom:var(--s6);flex-wrap:wrap}
  .pg-brand{display:flex;align-items:center;gap:10px;color:var(--ink-1)}
  .pg-logo{width:36px;height:36px;border-radius:11px;background:linear-gradient(135deg,#0ea5e9,#0d9488);display:grid;place-items:center;font-size:22px;font-weight:700;color:#fff}
  .pg-brand b{font-size:.9375rem;font-weight:650;display:block;line-height:1.15;letter-spacing:-.012em}
  .pg-brand span span,.pg-brand span{font-size:.6875rem;color:var(--ink-3)}
  .pg-nav{display:flex;gap:var(--s4);font-size:.8125rem}
  .pg-nav a{color:var(--ink-3)}
  .pg-nav a:hover{color:var(--accent)}
  .pg-grid{display:grid;gap:var(--s8)}
  @media (min-width:1024px){
    .pg-grid{grid-template-columns:minmax(0,1fr) 316px;align-items:start;column-gap:var(--s12)}
    .pg-side{position:sticky;top:24px}
  }
  h1{font-size:clamp(1.75rem,1.2rem+2.1vw,2.65rem);line-height:1.08;letter-spacing:-.03em;font-weight:680;margin:.35em 0 .4em;text-wrap:balance}
  h2{font-size:1.25rem;line-height:1.3;letter-spacing:-.018em;font-weight:640;margin:var(--s10) 0 var(--s3)}
  h2:first-of-type{margin-top:var(--s8)}
  h3{font-size:.6875rem;letter-spacing:.085em;text-transform:uppercase;color:var(--ink-3);margin:var(--s5) 0 var(--s2);font-weight:600}
  .pg-fine{font-size:.8125rem;line-height:1.55;color:var(--ink-3);margin:var(--s2) 0 0}
  .pg-badges{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:var(--s4)}
  .pg-b{font-size:.6875rem;letter-spacing:.02em;height:22px;display:inline-flex;align-items:center;padding:0 9px;border-radius:var(--r-pill);border:1px solid var(--hair);color:var(--ink-2);background:rgba(255,255,255,.04)}
  .pg-b.g{color:var(--accent);border-color:rgba(103,226,245,.35);background:rgba(103,226,245,.08)}
  .pg-b.r{color:#fca5a5;border-color:rgba(252,165,165,.4);background:rgba(252,165,165,.08)}
  .pg-b.y{color:#fcd34d;border-color:rgba(252,211,77,.4);background:rgba(252,211,77,.08)}
  .pg-lead{font-size:1.0625rem;line-height:1.55;color:var(--ink-2);margin:0 0 var(--s5);max-width:62ch}
  .pg-callout{border:1px solid rgba(252,165,165,.32);background:rgba(252,165,165,.06);border-radius:var(--r-md);padding:var(--s4);margin:0 0 var(--s5);font-size:.9375rem;color:var(--ink-1)}
  .pg-callout.y{border-color:rgba(252,211,77,.32);background:rgba(252,211,77,.06)}
  .pg-t{width:100%;border-collapse:collapse;font-size:.875rem;font-variant-numeric:tabular-nums}
  .pg-t th,.pg-t td{text-align:left;padding:11px 12px;border-bottom:1px solid var(--hair);vertical-align:top}
  .pg-t th{font-size:.6875rem;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-3);font-weight:600}
  .pg-t td b{font-size:.9375rem;font-weight:660;letter-spacing:-.01em}
  .pg-t td small{display:block;color:var(--ink-3);font-size:.6875rem;margin-top:2px}
  .pg-tw{overflow-x:auto;border:1px solid var(--hair);border-radius:var(--r-md);background:rgba(255,255,255,.025)}
  .pg-kv{width:100%;border-collapse:collapse;font-size:.9375rem;border:1px solid var(--hair);border-radius:var(--r-md);overflow:hidden;background:rgba(255,255,255,.025)}
  .pg-kv th{width:42%;text-align:left;padding:12px 14px;border-bottom:1px solid var(--hair);color:var(--ink-3);font-weight:500;font-size:.8125rem}
  .pg-kv td{padding:12px 14px;border-bottom:1px solid var(--hair);font-variant-numeric:tabular-nums}
  .pg-kv tr:last-child th,.pg-kv tr:last-child td{border-bottom:0}
  .pg-side-card{border:1px solid var(--hair);border-radius:var(--r-lg);padding:var(--s5);background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.028));box-shadow:0 18px 44px -24px rgba(0,0,0,.6)}
  .pg-side-card h3{margin-top:0}
  .pg-side-row{display:flex;align-items:baseline;justify-content:space-between;gap:var(--s3);padding:9px 0;border-bottom:1px solid var(--hair);font-size:.8125rem}
  .pg-side-row:last-of-type{border-bottom:0}
  .pg-side-row span{color:var(--ink-3)}
  .pg-side-row b{font-weight:640;font-variant-numeric:tabular-nums;text-align:right}
  .pg-side-big{font-size:1.5rem;font-weight:680;letter-spacing:-.02em;line-height:1.1}
  .pg-side-cta{display:flex;align-items:center;justify-content:center;height:40px;margin-top:var(--s4);border-radius:var(--r-pill);background:var(--accent);color:#04222b;font-weight:650;font-size:.8125rem}
  .pg-side-cta:hover{text-decoration:none;filter:brightness(1.05)}
  .pg-cards{display:grid;gap:var(--s2);grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr))}
  .pg-card{display:block;padding:var(--s3) var(--s4);border:1px solid var(--hair);border-radius:var(--r-sm);color:var(--ink-1);font-size:.875rem;font-weight:560;background:rgba(255,255,255,.03)}
  .pg-card span{display:block;color:var(--ink-3);font-size:.75rem;font-weight:400;margin-top:2px}
  .pg-card:hover{border-color:rgba(103,226,245,.35);text-decoration:none}
  .pg-foot{margin-top:var(--s12);padding-top:var(--s5);border-top:1px solid var(--hair);font-size:.8125rem;line-height:1.6;color:var(--ink-3)}
  .pg-foot a{color:var(--ink-2)}
  @media (max-width:560px){
    .pg-kv th{width:46%}
    h2{margin-top:var(--s8)}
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
    side=[]
    side.append(('Course',COURSELABEL[course]))
    side.append(('City',E(city)))
    if seat: side.append(('Sanctioned seats',seats(seat)))
    if fee: side.append(('Government-quota fee',money(fee)))
    if y and cell: side.append(('%s GQ OPEN closing'%y,'<b class="pg-side-big">%s</b>'%cell['score']))
    if y and cell and cell.get('rank'): side.append(('All-India rank',format(cell['rank'],',d')))
    if st=='none': side.append(('This year','No seats'))
    elif st=='pending': side.append(('This year','Permission awaited'))
    sidehtml=''.join('<div class="pg-side-row"><span>%s</span>%s</div>'%(a, b if str(b).startswith('<b') else '<b>%s</b>'%b) for a,b in side)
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
<meta name="theme-color" content="#170d38">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='9' fill='%230ea5e9'/%3E%3Cpath d='M16 7v18M7 16h18' stroke='white' stroke-width='3.4' stroke-linecap='round'/%3E%3C/svg%3E">
<script type="application/ld+json">{jsonld}</script>
<link rel="stylesheet" href="../college.css">
<link rel="stylesheet" href="../liquid.css">
<script src="../motion.js" defer></script>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<filter id="lg-refract" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency="0.008 0.014" numOctaves="2" seed="11" result="lgNoise"/>
<feGaussianBlur in="lgNoise" stdDeviation="4.5" result="lgSoft"/>
<feDisplacementMap in="SourceGraphic" in2="lgSoft" scale="24" xChannelSelector="R" yChannelSelector="G"/>
</filter>
</defs></svg>
<div class="pg-wrap">
  <div class="pg-top">
    <span class="lg-refract" aria-hidden="true"></span>
    <a class="pg-brand" href="../"><span class="pg-logo">+</span><span><b>MedEdfill</b><span>Gujarat NEET Guide</span></span></a>
    <nav class="pg-nav"><a href="../#colleges">All 148 colleges</a> &nbsp;·&nbsp; <a href="../#neet">NEET score matcher</a></nav>
  </div>
  <p class="pg-fine"><a href="../#colleges">← Back to the Gujarat college directory</a></p>
  <div class="pg-grid">
  <main class="pg-main">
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
  </main>
  <aside class="pg-side"><div class="pg-side-card"><h3>At a glance</h3>{side}<a class="pg-side-cta" href="../#neet">Check my NEET score</a></div></aside>
  </div>
  <div class="pg-foot">
    <p>Source: Gujarat Admission Committee for Professional Undergraduate Medical Educational Courses (ACPUGMEC), <a href="https://medadmgujarat.org" target="_blank" rel="noopener noreferrer">medadmgujarat.org</a>. MedEdfill is an independent guide and is not affiliated with NTA, MCC, AACCC or any government counselling authority. Cut-offs change every year; a past closing score does not guarantee admission.</p>
  </div>
</div>
<div class="capsule" id="lg-capsule" data-open="false">
  <button class="capsule-btn" type="button" aria-expanded="false" aria-controls="lg-capsule-card">
    <svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/></svg>
    <span class="capsule-lab">Quick jump</span>
    <svg class="capsule-chev" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 5l7 7-7 7"/></svg>
  </button>
  <div class="capsule-card" id="lg-capsule-card" role="region" aria-label="Quick jump">
    <div class="capsule-in">
      <p class="capsule-title">Jump straight to</p>
      <a class="capsule-row" href="../#neet">Check my NEET score<span>Match it against last year's closing scores</span></a>
      <a class="capsule-row" href="../#colleges">All 148 colleges<span>Gujarat MBBS, BDS, BAMS and BHMS</span></a>
      <a class="capsule-row" href="../#about">How cut-offs work<span>Quotas, categories and caveats</span></a>
    </div>
  </div>
</div>
</body>
</html>'''.format(title=E(title),desc=E(desc),slug=c['slug'],jsonld=json.dumps(jsonld,ensure_ascii=False),
                 name=E(name),badges=''.join(badges),lead=E(lead),callout=callout,kv=kvhtml,
                 cuts=cutoff_tables(c),city=E(city),same=samehtml,side=sidehtml)

open(os.path.join(OUT,'college.css'),'w').write(PAGE_CSS)
os.makedirs(os.path.join(OUT,'college'),exist_ok=True)
for c in cols:
    open(os.path.join(OUT,'college',c['slug']+'.html'),'w').write(page(c))
print("pages:",len(cols))
