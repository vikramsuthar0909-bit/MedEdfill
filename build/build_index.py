import json,re,html,os
from collections import Counter, defaultdict
OUT='/workspace/site'
doc=json.load(open('/workspace/build/data.json')); cols=doc['colleges']
E=html.escape
h=open(os.path.join(OUT,'index.html')).read()
def money(n):
    if n is None: return '—'
    if n>=100000: return '₹%s lakh'%('%.2f'%round(n/100000,2)).rstrip('0').rstrip('.')
    return '₹'+format(n,',d')

def rng(course,year,typ,quota='GQ'):
    v=[]
    for c in cols:
        if c['course']!=course or c['type']!=typ: continue
        o=(c['quotas'].get(quota) or {}).get(year,{}).get('OPEN')
        if o and o.get('score') is not None: v.append(o['score'])
    return (min(v),max(v),len(v)) if v else None
def rngtxt(course,year,typ):
    r=rng(course,year,typ)
    if not r: return None
    lo,hi,n=r
    if lo==hi: return '%s (%d college%s)'%(lo,n,'' if n==1 else 's')
    return '%s to %s (%d colleges)'%(lo,hi,n)
def feeline(course,typ,which='gq'):
    v=[c['fees'][which] for c in cols if c['course']==course and c['type']==typ and c['fees'] and c['fees'].get(which)]
    if not v: return None
    lo,hi=min(v),max(v)
    return money(lo) if lo==hi else '%s to %s'%(money(lo),money(hi))

# 1. data.js before script.js
h=h.replace('<script src="script.js" defer></script>','<script src="data.js" defer></script>\n  <script src="script.js" defer></script>',1)

# 1b. wrap hero + metrics into one band so they can sit side by side on desktop
_i=h.find('<div class="hero">'); _j=h.find('<div class="chips"')
if _i!=-1 and _j!=-1 and _i<_j and 'hero-band' not in h:
    h = h[:_i] + '<div class="hero-band">\n' + h[_i:_j] + '</div>\n      ' + h[_j:]

# 2. hero sub
h=re.sub(r'<p class="sub">Explore 40 MBBS.*?</p>',
 '<p class="sub">Explore 42 MBBS, 13 dental, 45 BAMS and 48 BHMS colleges with the latest closing NEET scores, sanctioned seats, government and management-quota fees, and city-wise cut-offs.</p>',h,count=1,flags=re.S)

# 3. metrics
h=h.replace('<div><b>146</b><span>Colleges listed</span></div>','<div><b>148</b><span>Colleges listed</span></div>',1)
h=h.replace('<div><b>37</b><span>Gujarat cities</span></div>','<div><b>41</b><span>Gujarat cities</span></div>',1)
h=h.replace('<div><b>2024–25</b><span>Closing scores</span></div>','<div><b>2024–26</b><span>Closing scores</span></div>',1)

# 4. meta descriptions
old_desc=re.search(r'<meta name="description" content="([^"]*)">',h).group(1)
new_desc='Gujarat NEET UG college guide: 42 MBBS, 13 dental, 45 BAMS and 48 BHMS colleges with 2026 closing scores, sanctioned seats, government and management-quota fees, and city-wise cut-offs.'
h=h.replace(old_desc,new_desc)
h=re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m:m.group(1)+new_desc+m.group(2), h)
h=re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m:m.group(1)+new_desc+m.group(2), h)
h=re.sub(r'"description":"Gujarat NEET UG college guide:[^"]*"','"description":"%s"'%new_desc.replace('"','\\"'),h)

# 5. city browse
by=defaultdict(list)
for c in cols: by[c['city']].append(c)
order=sorted(by.items(), key=lambda kv:(-len(kv[1]), kv[0]))
blocks=[]
for city,items in order:
    lis=''.join('<li><a href="college/%s.html">%s</a> <span>%s · %s</span></li>'%(c['slug'],E(c['name']),c['course'],E(c['type'])) for c in sorted(items,key=lambda x:x['name']))
    blocks.append('          <details><summary>%s <small>%d</small></summary>\n            <ul>%s</ul>\n            <button type="button" data-city="%s">Show in directory</button>\n          </details>'%(E(city),len(items),lis,E(city)))
city_html='        <div class="cities">\n'+'\n'.join(blocks)+'\n        </div>'
start=h.index('<div class="cities">')
end=h.index('</div>\n      </section>',start)+len('</div>')
h=h[:start]+city_html.strip()+h[end:]
h=h.replace('<span class="hint">38 groups</span>','<span class="hint">%d groups</span>'%len(order),1)

# 6. FAQ
faq=[]
faq.append(('How many medical colleges are there in Gujarat?','MedEdfill lists 148 colleges from the Gujarat counselling tables: 42 MBBS, 13 dental (BDS), 45 BAMS and 48 BHMS colleges.'))
m=rngtxt('MBBS','2026','Government'); g=rngtxt('MBBS','2026','GMERS'); mu=rngtxt('MBBS','2026','Municipal'); p=rngtxt('MBBS','2026','Private / Trust')
faq.append(('What NEET score is needed for MBBS in Gujarat?','In the 2026 Gujarat government-quota round, the last OPEN-category closing NEET scores were: Government colleges %s; GMERS colleges %s; Municipal colleges %s; Private / Trust colleges %s. Cut-offs change every year, so use them as a guide only.'%(m,g,mu,p)))
b1=rngtxt('BDS','2026','Government'); b2=rngtxt('BDS','2026','Municipal'); b3=rngtxt('BDS','2026','Private / Trust')
faq.append(('What NEET score is needed for Dental (BDS) in Gujarat?','In the 2026 Gujarat government-quota round, the last OPEN-category closing NEET scores were: Government colleges %s; Municipal colleges %s; Private / Trust colleges %s. Cut-offs change every year, so use them as a guide only.'%(b1,b2,b3)))
a1=rngtxt('BAMS','2025','Government'); a2=rngtxt('BAMS','2025','Private / Trust')
faq.append(('What NEET score is needed for BAMS in Gujarat?','In the 2025 Gujarat government-quota round, the last OPEN-category closing NEET scores were: Government colleges %s; Private / Trust colleges %s. The 2026 Ayurveda round is not in this site yet, so BAMS still shows 2025.'%(a1,a2)))
c1=rngtxt('BHMS','2025','Government'); c2=rngtxt('BHMS','2025','Private / Trust')
faq.append(('What NEET score is needed for BHMS in Gujarat?','In the 2025 Gujarat government-quota round, the last OPEN-category closing NEET scores were: Government colleges %s; Private / Trust colleges %s. Cut-offs change every year, so use them as a guide only.'%(c1,c2)))
faq.append(('What are the fees for MBBS in Gujarat?','In the official 2025-26 intake and fee list, government-quota tuition is %s at state government medical colleges (the state\'s annual MBBS fee), %s at GMERS colleges, and %s at private colleges. Management-quota tuition at private colleges is %s. The list does not state whether the private figures are per year or for the whole course, so confirm with the college before relying on them.'%(feeline('MBBS','Government'),feeline('MBBS','GMERS'),feeline('MBBS','Private / Trust'),feeline('MBBS','Private / Trust','mq'))))
nos=[c for c in cols if c['status']!='open']
faq.append(('Are any colleges in this list not taking students this year?','Yes. %d of the %d colleges have no seats in the latest official list: %d Ayurvedic colleges whose NCISM permission was denied or is awaited, 2 Ayurvedic colleges that are not in the 2026-27 list, and 1 medical college with no 2026 allotment. Their cards and pages say so, and their cut-offs are shown as history only.'%(len(nos),len(cols),sum(1 for c in nos if c['course']=='BAMS' and c['permission'] and ('Denied' in c['permission'] or 'Awaited' in c['permission'])),)))
faq.append(('What are GQ, MQ and NQ?','GQ is the government quota, MQ the management quota and NQ the NRI quota. Management and NRI seats publish only an OPEN cut-off.'))
faq.append(('Is MedEdfill an official website?','No. MedEdfill is an independent, free guide. Always confirm dates, fees and cut-offs on the official Gujarat admissions website, medadmgujarat.org.'))
faq_html='      <div class="faqs">\n'+'\n'.join('        <details><summary>%s</summary><p>%s</p></details>'%(E(q),E(a)) for q,a in faq)+'\n      </div>'
s=h.index('<div class="faqs">'); e=h.index('</div>',h.index('</details>',s))+len('</div>')
h=h[:s]+faq_html.strip()+h[e:]

# 7. JSON-LD FAQPage
ld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]},ensure_ascii=False)
h=re.sub(r'\{"@type":"FAQPage","mainEntity":\[.*?\]\}', ld[len('{"@context":"https://schema.org",'):-1] if False else ld, h, count=1, flags=re.S)

# 8. disclaimer
old_disc=h[h.index('<p>Data comes from institute-wise last rank tables'):]
old_disc=old_disc[:old_disc.index('</div>')]
new_disc='''<p>Cut-offs come from the ACPUGMEC institute-wise last-rank tables: MBBS and BDS for the 2024 and 2026 counselling rounds, BAMS and BHMS for 2024 and 2025. It is not All India Quota data.</p>
        <p>Seats, quota split and fees come from the official Gujarat intake and fee lists: medical and dental 2025-26, homoeopathy 2025-26, Ayurveda 2026-27. Those lists quote a fee by quota only, not by category, and they do not say whether the amount is annual or for the whole course, so this site shows the figure with the year of its list and claims no period. The ₹25,000 government-quota figure at state medical colleges matches the state's annual MBBS fee.</p>
        <p>Some colleges have no sanctioned intake this year: NCISM or NCH permission denied, awaited or withdrawn, or the college is missing from the current list. Their cards and pages say so, and their cut-offs are history, not availability.</p>
        <p>Closing scores shift every year with paper difficulty and seat counts. Treat results as a guide, not a guarantee of admission.</p>
        <p>GQ is the government quota, MQ the management quota and NQ the NRI quota. Management and NRI seats publish only an OPEN cut-off. Where a category was not published, OPEN is shown and labelled.</p>
        <p>College types and cities are curated from the source tables with key government colleges verified directly. Always confirm final details on official notices.</p>
        '''
h=h.replace(old_disc,new_disc,1)

open(os.path.join(OUT,'index.html'),'w').write(h)
print("index.html bytes:",len(h))

# 9. sitemap
urls=['https://vikramsutar0909-bit.github.io/MedEdfill/']  # placeholder replaced below
base='https://vikramsutar0909-bit.github.io/MedEdfill/'
base='https://vikramsutar0909-bit.github.io/MedEdfill/'
lines=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
lines.append('  <url><loc>%s</loc><lastmod>2026-12-29</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>'%base)
for c in sorted(cols,key=lambda x:x['slug']):
    lines.append('  <url><loc>%scollege/%s.html</loc><lastmod>2026-12-29</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>'%(base,c['slug']))
lines.append('</urlset>')
open(os.path.join(OUT,'sitemap.xml'),'w').write('\n'.join(lines)+'\n')
print("sitemap urls:",len(lines)-2)
