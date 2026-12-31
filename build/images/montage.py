import json,hashlib,os
from PIL import Image, ImageDraw
picked=json.load(open('/tmp/final_pick.json'))
def fn(u): return '/tmp/imgcache3/'+hashlib.sha1(u.encode()).hexdigest()[:16]+'.img'
codes=sorted(picked)
TW,TH=230,130
COLS=6
per=COLS*5
sheets=[]
for i in range(0,len(codes),per):
    chunk=codes[i:i+per]
    rows=(len(chunk)+COLS-1)//COLS
    sheet=Image.new('RGB',(COLS*TW,rows*TH),(235,235,235))
    d=ImageDraw.Draw(sheet)
    for j,code in enumerate(chunk):
        x=(j%COLS)*TW; y=(j//COLS)*TH
        # checker
        for cy in range(y,y+TH-16,10):
            for cx in range(x,x+TW,10):
                if ((cx-x)//10+(cy-y)//10)%2==0: d.rectangle([cx,cy,cx+9,cy+9],fill=(225,225,225))
        try:
            im=Image.open(fn(picked[code]['url'])).convert('RGBA')
            im.thumbnail((TW-16,TH-30))
            sheet.paste(im,(x+(TW-im.width)//2,y+(TH-16-im.height)//2),im)
        except Exception as e:
            d.text((x+6,y+6),'ERR',fill=(200,0,0))
        d.text((x+5,y+TH-14),code,fill=(0,0,0))
    p='/tmp/f_%d.png'%(i//per+1)
    sheet.save(p); sheets.append(p)
print(sheets)
