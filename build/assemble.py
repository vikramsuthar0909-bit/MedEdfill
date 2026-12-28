import json,re,difflib

SRC='/workspace/mededfill/'
s=open(SRC+'script.js').read()
data=json.loads(re.search(r'window\.MEDEDFILL_DATA=(\{.*?\});\s*\n', s, re.S).group(1))
cols=data['colleges']

parsed=json.load(open('/tmp/parsed.json'))
md=parsed['md']; ah=parsed['ah']
cl26=json.load(open('/workspace/cl26_by_code.json'))

def norm(x):
    x=re.sub(r'\s+',' ',(x or '')).strip().lower().replace('&',' and ')
    x=re.sub(r'[^a-z0-9 ]',' ',x)
    x=re.sub(r'\b(college|medical|med|institute|of|and|the|hospital|research|centre|center|sciences|science|society|trust)\b',' ',x)
    return re.sub(r'\s+',' ',x).strip()
def n(x):
    x=re.sub(r'\s+','',(x or '')).replace(',','')
    if x=='' or x.upper() in ('NA','N/A','…','....','..'): return None
    return int(x) if re.match(r'^\d+$',x) else None
def lakh(x):
    x=re.sub(r'\s+','',(x or '')).replace(',','')
    m=re.match(r'^(\d+(?:\.\d+)?)$',x)
    return round(float(m.group(1))*100000) if m else None
def addr_clean(x): return re.sub(r'\s+',' ',x or '').strip()

med=[x for x in md if x['src']=='medical']; den=[x for x in md if x['src']=='dental']
ahcode={a['code']:a for a in ah}

# town-level city map for the 36 colleges that had no city
CITY_FIX={
 'KARAY':('Gandhinagar','address: Bhoyan Rathod, Gandhinagar'),
 'KOAY':('Mahisagar','college name: Dist. Mahisagar'),
 'VHAY':('Mehsana','address: Vadasma, Ta & Dist. Mehsana'),
 'PJAY':('Panchmahal','address: Shivpuri, Dist. Panchamahals'),
 'DMAY':('Ahmedabad','address: Vahelal, Naroda-Dahegam Road, Ta. Daskroi'),
 'JNLAY':('Junagadh','address: Bamangam, Junagadh'),
 'BPAY':('Vadodara','address: Sayajipura, Vadodara'),
 'NSAY':('Navsari','address: Gandevi road, Navsari'),
 'SSAY':('Surendranagar','address: Vaghada, Ta-Dasada, Dist. Surendranagar'),
 'RMAY':('Valsad','address: Waghaldhara, Valsad'),
 'LAY':('Gandhinagar','address: Lodra, TA-Mansa, Dist: Gandhinagar'),
 'VMAY':('Jamnagar','address: Anandpar, Dist. Jamnagar'),
 'ASAY':('Amreli','address: Dhari Road, Amreli'),
 'TORHM':('Junagadh','address: Khadiya, Bilkha road, Junagadh'),
 'KARHM':('Gandhinagar','address: Bhoyan Rathod, Gandhinagar'),
 'SARHM':('Sabarkantha','address: Navi Metral, Sabarkantha'),
 'DBHM':('Anand','address: Vidyagram, Dist. Anand'),
 'CDHM':('Surat','address: Surat'),
 'VHM':('Vyara','address: Vyara, Dist: Tapi'),
 'VCHM':('Vallabh Vidyanagar','address: New Vallabh Vidyanagar, Anand'),
 'SGHM':('Siddhpur','address: Gokul Foundation, Siddhpur'),
 'JJHM':('Panchmahal','address: Morva (Rena), Dist: Panchmahal'),
 'BLHM':('Mehsana','address: Bhandu, Dist. Mehsana'),
 'MMRHM':('Visnagar','address: Basna, Ta-Visnagar (same campus as Merchant Ayurved)'),
 'DMHM':('Ahmedabad','address: Vahelal, Naroda, Ahmedabad'),
 'NHM':('Junagadh','address: Bamangam, Dist: Junagadh'),
 'BMSPHM':('Vadodara','address: Vadodara'),
 'SSHM':('Navsari','address: Navsari'),
 'HNHM':('Rajkot','address: Amargadh (Bhikhari), Rajkot'),
 'BMLXHM':('Vadodara','address: Vadodara'),
 'JSHM':('Jamnagar','address: Jamnagar-Okha highway'),
 'MAHM':('Morbi','address: Morbi'),
 'KHM':('Vadodara','address: Miyagam Karjan, Dist: Vadodara'),
 'AMVHM':('Amreli','address: Jesingpara, Amreli'),
 'KVHM':('Vadodara','address: Palej, Karjan, Dist. Vadodara'),
 'VHSHM':('Surat','address: Anita (Kim), Dist: Surat'),
}

out=[]
for c in cols:
    rec={'code':c['code'],'course':c['course'],'name':c['name'],'type':c['type'],
         'city':c['city'],'quotas':c['quotas'],'seats':None,'fees':None,'permission':None,
         'address':None,'city_source':None,'notes':None}
    if c['code'] in CITY_FIX:
        rec['city']=CITY_FIX[c['code']][0]; rec['city_source']=CITY_FIX[c['code']][1]
    # seats + fees
    if c['course'] in ('MBBS','BDS'):
        pool=med if c['course']=='MBBS' else den
        best=None;bs=0
        for x in pool:
            sc=difflib.SequenceMatcher(None,norm(x['name']),norm(c['name'])).ratio()
            if sc>bs: bs=sc;best=x
        if best and bs>=0.66:
            rec['seats']={'intake':n(best['intake']),'aiq':n(best['aiq']),'gq':n(best['gq']),'mq':n(best['mq']),'nri':n(best['nri'])}
            cur=best['curr'] or 'Rs.'
            rec['fees']={'year':'2025-26','gq':n(best['gq_fee']),'mq':n(best['mq_fee']),
                         'nri':n(best['nri_fee']),'nri_currency':('USD' if '$' in cur else 'INR'),
                         'hostel':n(best['hostel']),'mess':n(best['mess']),'university':n(best['univ_fee']),
                         'transport':n(best['transport']),'exam':n(best['exam'])}
            rec['permission']=best['status'] or None
            rec['match']=round(bs,2)
    else:
        a=ahcode.get(c['code'])
        if a:
            rec['seats']={'intake':n(a['total']),'aiq':n(a['aiq']),'gq':n(a['gq']),'mq':n(a['mq']),'nri':n(a['nri'])}
            nri=a['nri_fee'] or ''
            usd='$' in nri
            rec['fees']={'year':('2026-27' if a['src']=='ayur' else '2025-26'),
                         'gq':lakh(a['govt_fee']),'mq':lakh(a['mq_fee']),
                         'nri':(n(re.sub(r'[^0-9]','',nri)) if usd else lakh(nri)),
                         'nri_currency':('USD' if usd else 'INR'),
                         'hostel':None,'mess':None,'university':None,'transport':None,'exam':None}
            rec['permission']=a['perm'] or None
            rec['address']=addr_clean(a['name'])
        elif c['course']=='BAMS':
            rec['permission']='Not in 2026-27 NCISM list'
    # 2026 cutoffs
    if c['code'] in cl26:
        q26=cl26[c['code']]['quotas']
        for q,cats in q26.items():
            rec['quotas'].setdefault(q,{})['2026']=cats
    out.append(rec)

# add the two new MBBS colleges from the official lists
NEW=[
 {'code':'ESICMED','course':'MBBS','name':'ESIC Medical College, Naroda, Ahmedabad','type':'Government','city':'Ahmedabad'},
 {'code':'MPKBMED','course':'MBBS','name':'Matushri Prabhaben Khodabhai Boghara Medical College & Research Institute','type':'Private / Trust','city':'Surat'},
]
for nc in NEW:
    best=[x for x in med if x['name'].lower().startswith(nc['name'].lower()[:18])]
    b=best[0] if best else None
    rec={'code':nc['code'],'course':nc['course'],'name':nc['name'],'type':nc['type'],'city':nc['city'],
         'city_source':'new in the 2025-26 intake list','quotas':{},'seats':None,'fees':None,'permission':None,'address':None,'notes':'New college: no 2024 cut-off published','match':None}
    if b:
        rec['seats']={'intake':n(b['intake']),'aiq':n(b['aiq']),'gq':n(b['gq']),'mq':n(b['mq']),'nri':n(b['nri'])}
        cur=b['curr'] or 'Rs.'
        rec['fees']={'year':'2025-26','gq':n(b['gq_fee']),'mq':n(b['mq_fee']),'nri':n(b['nri_fee']),
                     'nri_currency':('USD' if '$' in cur else 'INR'),'hostel':n(b['hostel']),'mess':n(b['mess']),
                     'university':n(b['univ_fee']),'transport':n(b['transport']),'exam':n(b['exam'])}
        rec['permission']=b['status'] or None
    if nc['code'] in cl26:
        rec['quotas']=cl26[nc['code']]['quotas']
    out.append(rec)

# SILMED note
for r in out:
    if r['code']=='SILMED':
        r['notes']='No 2026 allotment published and not in the 2025-26 intake list; last figure is 2024.'

doc={'source':'Gujarat ACPUGMEC institute-wise last rank (UG 2026, UG 2024) and seat intake & fee lists (2025-26, Ayurveda 2026-27)',
     'updated':'2026-12-29','colleges':out}
json.dump(doc, open('/workspace/build/data.json','w'), indent=1, ensure_ascii=False)
# summary
import collections
print("colleges:", len(out))
print("by course:", dict(collections.Counter(r['course'] for r in out)))
print("cities:", len({r['city'] for r in out}))
print("no seats:", [(r['code'],r['permission']) for r in out if not r['seats'] or (r['seats'].get('intake') in (0,None))])
print("with 2026:", sum(1 for r in out if any('2026' in y for q in r['quotas'].values() for y in [q])))
print("fees present:", sum(1 for r in out if r['fees']))
print("address present:", sum(1 for r in out if r['address']))
