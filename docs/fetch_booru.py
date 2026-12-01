
# -*- coding: utf-8 -*-
import os,io,json,time,glob,urllib.request,urllib.parse,concurrent.futures as cf
import xml.etree.ElementTree as ET
from PIL import Image,ImageDraw,ImageFont,ImageFilter
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36'}
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"docs","miku_candidates"); os.makedirs(OUT,exist_ok=True)
for f in glob.glob(os.path.join(OUT,"cand_*.png"))+glob.glob(os.path.join(OUT,"raw_*.png")): os.remove(f)
def api(tags,pid):
    u="https://safebooru.org/index.php?page=dapi&s=post&q=index&limit=100&pid=%d&tags=%s"%(pid,urllib.parse.quote(tags))
    d=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read()
    return [p.attrib for p in ET.fromstring(d).findall('post')]
posts={}
for ts in ["hatsune_miku pixel_art","hatsune_miku pixel"]:
    for pid in (0,1,2,3):
        try:
            for p in api(ts,pid): posts[p['id']]=p
        except Exception: pass
        time.sleep(0.35)
BAD=('blood','gore','2girls','3girls','4girls','5girls','6+girls','multiple_girls','guys','male','comic','multiple_views','censored',
     'bare_hips','breasts','cleavage','underboob','panties','nsfw','no_panties','skirt_lift','topless','nipples','spread_legs','lingerie','bikini','ass','thigh_gap','see_through','wet')
cand=[]
for p in posts.values():
    tg=p.get('tags','')
    try: w=int(p['width']); h=int(p['height'])
    except: continue
    if min(w,h)<300: continue
    if any(b in tg for b in BAD): continue
    cand.append(p)
print("cand",len(cand),flush=True)
def flatness(rgb):
    px=rgb.load(); W,H=rgb.size; same=0; tot=0
    for y in range(0,H-1,2):
        for x in range(0,W-1,2):
            a=px[x,y]
            if a==px[x+1,y] and a==px[x,y+1]: same+=1
            tot+=1
    return same/float(tot or 1)
def fetch(p):
    url=p.get('file_url') or p.get('sample_url')
    try:
        data=urllib.request.urlopen(urllib.request.Request(url,headers={**UA,'Referer':'https://safebooru.org/'}),timeout=15).read()
        if len(data)<1500 or len(data)>9_000_000: return None
        im=Image.open(io.BytesIO(data)); im.load(); W,H=im.size
        if min(W,H)<300: return None
        s=im.convert('RGB'); sc=min(1.0,320.0/max(W,H)); s=s.resize((max(1,int(W*sc)),max(1,int(H*sc))),Image.LANCZOS)
        cols=s.getcolors(1<<20); n=len(cols) if cols else 1<<20
        qz=s.quantize(colors=8,method=Image.MEDIANCUT).convert('RGB'); c2=qz.getcolors(1<<20) or [(1,(0,0,0))]
        dom=max(c2)[0]/float(qz.size[0]*qz.size[1])
        return {"url":url,"w":W,"h":H,"ar":W/float(H),"colors":n,"dom":dom,"flat":flatness(s),"im":im,"title":p.get('tags','')[:90],"id":p.get('id')}
    except Exception: return None
res=[]
with cf.ThreadPoolExecutor(max_workers=18) as ex:
    for r in ex.map(fetch,cand[:280]):
        if r: res.append(r)
FONT_L=os.path.join(ROOT,"resources","fonts","Silkscreen-Bold.ttf"); FONT_R=os.path.join(ROOT,"resources","fonts","Silkscreen-Regular.ttf")
def F(p,s):
    try: return ImageFont.truetype(p,s)
    except Exception: return ImageFont.load_default()
def dominant_border(im,dark=(8,12,16)):
    s=im.convert('RGB'); W,H=s.size; px=s.load(); from collections import Counter
    c=Counter()
    for x in range(0,W,max(1,W//40)): c[px[x,0]]+=1; c[px[x,H-1]]+=1
    for y in range(0,H,max(1,H//40)): c[px[0,y]]+=1; c[px[W-1,y]]+=1
    bg=c.most_common(1)[0][0]
    return dark if sum(bg)>600 else bg
def score(d):
    ars=max(0.0,1-(abs(d["ar"]-1.78)/1.6)); resb=min(1.0,(d["w"]*d["h"])/400000.0)
    return d["flat"]*0.55+d["dom"]*0.1+ars*0.15+resb*0.2
pool=[d for d in res if d["flat"]>=0.35]; pool.sort(key=score,reverse=True); sel=pool[:12]
manifest=[]
for idx,d in enumerate(sel):
    art=d["im"].convert("RGB"); W,H=art.size; bg=dominant_border(art)
    page=Image.new("RGB",(848,480),bg)
    scale=480.0/H; nw=max(1,int(W*scale)); nh=480
    if nw>600: scale=600.0/W; nw=600; nh=int(H*scale)
    art2=art.resize((nw,nh),Image.LANCZOS); page.paste(art2,(848-24-nw,(480-nh)//2))
    scrim=Image.new("L",(848,480),0); sd=ImageDraw.Draw(scrim)
    for x in range(380): sd.line([(x,0),(x,480)],fill=int(235*(1-x/380.0)**1.1))
    page=Image.composite(Image.new("RGB",(848,480),(8,12,16)),page,scrim.filter(ImageFilter.GaussianBlur(8)))
    dr=ImageDraw.Draw(page)
    dr.text((34,36),"MIKU",font=F(FONT_L,42),fill=(57,197,187))
    dr.text((34,90),"PIXEL EDITION",font=F(FONT_L,22),fill=(127,247,232))
    dr.text((34,150),"SYSTEM",font=F(FONT_R,18),fill=(168,255,243))
    dr.text((34,178),"GAMELIST / MENU",font=F(FONT_R,14),fill=(140,216,210))
    dr.line([(34,215),(250,215)],fill=(37,51,46),width=2)
    dr.text((34,232),"SELECTED ITEM",font=F(FONT_R,16),fill=(255,255,255))
    dr.text((34,258),"metadata  year / players / genre",font=F(FONT_R,12),fill=(168,255,243))
    dr.rectangle([832,16,840,464],fill=(57,197,187))
    fn=f"cand_{idx:02d}.png"; page.save(os.path.join(OUT,fn))
    raw=art.copy(); raw.thumbnail((600,600)); raw.save(os.path.join(OUT,f"raw_{idx:02d}.png"))
    manifest.append({"idx":idx,"file":fn,"raw":f"raw_{idx:02d}.png","w":d["w"],"h":d["h"],"aspect":round(d["ar"],2),"colors":d["colors"],"dom":round(d["dom"],3),"flat":round(d["flat"],3),"score":round(score(d),3),"url":d["url"],"title":d["title"],"booru_id":d["id"]})
    print(idx,"%dx%d"%(d["w"],d["h"]),"flat",round(d["flat"],2),"c",d["colors"],flush=True)
json.dump(manifest,open(os.path.join(OUT,"manifest.json"),"w"),ensure_ascii=False,indent=1)
def sheet_of(getter,w,h,cols,lab,tag):
    n=len(manifest); rows=max(1,(n+cols-1)//cols)
    sh=Image.new("RGB",(cols*(w+10)+10,rows*(h+lab+10)+10),(24,26,30)); dr=ImageDraw.Draw(sh); f=F(FONT_L,18)
    for m in manifest:
        im=Image.open(os.path.join(OUT,getter(m))).convert("RGB")
        if tag=="ui": im=im.resize((w,h),Image.LANCZOS)
        else: im.thumbnail((w,h))
        cx=10+(m["idx"]%cols)*(w+10); cy=10+(m["idx"]//cols)*(h+lab+10)
        sh.paste(im,(cx+(w-im.width)//2,cy+(h-im.height)//2)); dr.rectangle([cx,cy,cx+w-1,cy+h-1],outline=(37,51,46))
        dr.text((cx+4,cy+h+4),f"#{m['idx']} {m['w']}x{m['h']} f{int(m['flat']*100)}",fill=(127,247,232),font=f)
    sh.save(os.path.join(OUT,"_candidates.png" if tag=="ui" else "_raws.png"))
sheet_of(lambda m:m["file"],400,226,3,26,"ui")
sheet_of(lambda m:m["raw"],300,200,4,26,"raw")
print("DONE",len(manifest),flush=True)
