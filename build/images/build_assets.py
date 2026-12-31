import json,hashlib,os,re
from PIL import Image
p=json.load(open('/tmp/final_pick.json'))
drop={'AD','AHM','AMRMED','BAY','BHHM','BMED','BSVSHM','DBAY'}
p={k:v for k,v in p.items() if k not in drop}
cols={c['code']:c for c in json.load(open('/tmp/med/build/images/colleges.json'))}
def fn(u): return '/tmp/imgcache3/'+hashlib.sha1(u.encode()).hexdigest()[:16]+'.img'
OUT='/tmp/med/assets/colleges'
os.makedirs(OUT,exist_ok=True)
W,H=900,360
paper=(250,247,240); ink=(13,59,59)
meta={}
for code,v in sorted(p.items()):
    slug=cols[code]['slug']
    try:
        im=Image.open(fn(v['url'])).convert('RGBA')
    except Exception as e:
        print('ERR',code,e); continue
    # trim transparent border
    bb=im.split()[3].getbbox()
    if bb: im=im.crop(bb)
    # luminance of opaque pixels
    px=im.resize((min(im.width,200),max(1,int(im.height*min(im.width,200)/max(im.width,1)))))
    tot=0;n=0
    for r,g,b,a in px.getdata():
        if a>40:
            tot+=(0.2126*r+0.7152*g+0.0722*b)/255; n+=1
    lum=tot/max(n,1)
    bg=ink if lum>0.72 else paper
    im.thumbnail((780,300),Image.LANCZOS)
    tile=Image.new('RGB',(W,H),bg)
    tile.paste(im,((W-im.width)//2,(H-im.height)//2),im)
    tile.save(os.path.join(OUT,slug+'.png'),optimize=True)
    meta[code]={'slug':slug,'file':'assets/colleges/%s.png'%slug,'kind':'logo','src_url':v['url'],'lum':round(lum,2),'w':v['w'],'h':v['h'],'bytes':os.path.getsize(os.path.join(OUT,slug+'.png'))}
json.dump(meta,open('/tmp/assets_meta.json','w'),indent=1)
tot=sum(m['bytes'] for m in meta.values())
print('built',len(meta),'total KB',tot//1024,'avg',tot//max(len(meta),1)//1024)
