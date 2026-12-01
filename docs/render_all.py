
# -*- coding: utf-8 -*-
import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.getcwd()
FDIR = os.path.join(ROOT, "resources", "fonts")
OUT  = os.path.join(ROOT, "docs", "preview_all")
os.makedirs(OUT, exist_ok=True)

W, H = 1280, 720
BG=(0x0A,0x0E,0x12); PANEL=(0x12,0x1A,0x1F); LISTBG=(0x08,0x10,0x12); DARK=(0x1A,0x23,0x2B)
BORDER=(0x25,0x33,0x2E); LOGO=(0x39,0xC5,0xBB); SEL=(0x7F,0xF7,0xE8); UNSEL=(0x8C,0xD8,0xD2)
MET=(0xA8,0xFF,0xF3); DESC=(0xD8,0xF7,0xF4); PINK=(0xFF,0x5D,0x8F); MENUSEL=(0x2E,0x9E,0x96)
WHITE=(0xFF,0xFF,0xFF); RED=(0xE2,0x3E,0x57); DIM=(0x5C,0x7A,0x78)
FILES={"cjk":"FusionPixel12pxProportional-zh_hans.ttf","latin":"Silkscreen-Regular.ttf","latinB":"Silkscreen-Bold.ttf","logo":"PressStart2P-Regular.ttf"}
_fc={}
def F(n,s):
    k=(n,int(s))
    if k not in _fc: _fc[k]=ImageFont.truetype(os.path.join(FDIR,FILES[n]),int(s))
    return _fc[k]
REPORT={}; CHECKS=[]; ALLCJK=set()
ART=Image.open(os.path.join(ROOT,"_inc","images","pixel","miku-art.png")).convert("RGBA")
SPLASH=os.path.join(ROOT,"_inc","images","pixel","miku-splash.png")

def paste_art(im,cx,cy,h,border=False,outline=BORDER):
    th=int(h); sc=th/ART.height; tw=int(ART.width*sc)
    a=ART.resize((tw,th),Image.NEAREST)
    x=int(cx-tw/2); y=int(cy-th/2)
    im.paste(a,(x,y),a)
    if border:
        dd=ImageDraw.Draw(im); dd.rectangle((x-2,y-2,x+tw+1,y+th+1),outline=outline,width=2)
    return x,y,tw,th

def put(im,d,view,xy,text,fname,size,fill,bg,maxw=None,align="left",min_size=14):
    f=F(fname,size); w=f.getlength(text); sz=size; shrunk=0
    if maxw:
        while w>maxw and sz>min_size:
            sz-=2; f=F(fname,sz); w=f.getlength(text); shrunk+=1
    x,y=xy
    if align=="center": x=x-w/2
    elif align=="right": x=x-w
    x=int(round(x)); y=int(round(y))
    d.text((x,y),text,font=f,fill=fill)
    for ch in text:
        if ord(ch)>0x2e80 and ch not in "　": ALLCJK.add(ch)
    bb=f.getbbox(text); cnt=0
    if bb:
        bx0,by0,bx1,by1=max(0,x+bb[0]),max(0,y+bb[1]),min(W,x+bb[2]),min(H,y+bb[3])
        if bx1>bx0 and by1>by0:
            reg=im.crop((bx0,by0,bx1,by1)).convert("RGB")
            cols=reg.getcolors(reg.width*reg.height)
            cnt=sum(c for c,col in cols if col!=bg) if cols else reg.width*reg.height
    flags=[]
    if maxw and w>maxw: flags.append("OVERFLOW")
    if x<0 or x+w>W+1: flags.append("OFFSCREEN")
    if y<0 or y+sz>H+1: flags.append("VCLIP")
    if cnt==0: flags.append("EMPTY")
    CHECKS.append({"view":view,"text":text,"x":x,"y":y,"w":int(w),"sz":sz,"shrunk":shrunk,"flags":flags})
    return int(w)

def rect(d,box,fill=None,outline=None,width=1): d.rectangle(box,fill=fill,outline=outline,width=width)

def draw_miku(d,cx,cy,h,body=LOGO,hair=SEL,accent=PINK):
    head_r=h*0.30; hx,hy=cx,cy-h*0.20
    for s in (-1,1):
        tw=head_r*0.55
        d.ellipse((hx+s*head_r*0.9-tw,hy-head_r*0.2,hx+s*head_r*0.9+tw,hy+head_r*1.7),fill=hair)
    d.ellipse((hx-head_r,hy-head_r,hx+head_r,hy+head_r),fill=body)
    d.rectangle((hx-head_r,hy-head_r,hx+head_r,hy-head_r*0.35),fill=hair)
    by0=hy+head_r*0.9
    d.rectangle((hx-h*0.30,by0,hx+h*0.30,by0+h*0.42),fill=body)
    d.rectangle((hx-6,by0+4,hx+6,by0+h*0.30),fill=accent)
    d.rectangle((hx-head_r*0.45,hy-head_r*0.1,hx-head_r*0.18,hy+head_r*0.18),fill=(15,20,25))
    d.rectangle((hx+head_r*0.18,hy-head_r*0.1,hx+head_r*0.45,hy+head_r*0.18),fill=(15,20,25))

def menu_icon(d,x,y,kind,col,bg):
    rect(d,(x,y,x+23,y+23),fill=col)
    rect(d,(x+4,y+4,x+19,y+19),fill=bg)
    m=lambda a,b,w=1,h=1: d.rectangle((x+a,y+b,x+a+w-1,y+b+h-1),fill=col)
    if kind=="gear":  m(9,6,6,3); m(9,15,6,3); m(6,9,3,6); m(15,9,3,6); m(10,10,4,4)
    elif kind=="note":m(14,6,3,9); m(9,6,6,3); m(7,12,5,5)
    elif kind=="pad": m(6,11,12,4); m(6,9,3,2); m(15,9,3,2)
    elif kind=="cart":m(6,9,12,8); m(8,6,3,3); m(13,6,3,3)
    elif kind=="ui":  m(7,8,10,2); m(7,12,10,2); m(7,16,6,2)
    elif kind=="adv": m(6,10,12,2); m(9,7,4,3); m(12,14,4,3)
    else:             m(8,11,8,3); m(14,8,3,9)

def indicators(im,d,view):
    x=W-30
    x-=put(im,d,view,(x,24),"22:45","latinB",24,SEL,BG,align="right"); x-=16
    bx=x-46; by=28
    rect(d,(bx,by,bx+40,by+22),outline=SEL,width=3); d.rectangle((bx+44,by+8,bx+50,by+14),fill=SEL); rect(d,(bx+4,by+4,bx+30,by+18),fill=SEL)
    x=bx-18
    for i,hh in enumerate((9,15,21)): d.rectangle((x-i*8-6,52-hh,x-i*8-2,52),fill=SEL)

def helpbar(im,d,view,hints):
    hb=int(H*0.1145833); rect(d,(0,H-hb,W,H),fill=DARK); cy=H-hb/2; seg=W/(len(hints)+1); prev=-1e9
    for i,(k,lab) in enumerate(hints):
        cx=seg*(i+1); ksz=20
        kw=F("latinB",ksz).getlength(k); lw=F("cjk",24).getlength(lab)
        bw=int(max(32,kw+28)); gap=14; total=bw+gap+lw
        x0=int(round(cx-total/2))
        rect(d,(x0,cy-17,x0+bw,cy+17),fill=LOGO,outline=(0x7F,0xF7,0xE8),width=2)
        put(im,d,view,(x0+bw/2,cy-int(ksz*0.56)),k,"latinB",ksz,(10,16,20),LOGO,align="center")
        put(im,d,view,(x0+bw+gap,cy-10),lab,"cjk",24,MET,DARK)
        kx0=x0+bw/2-kw/2; kx1=x0+bw/2+kw/2; flags=[]
        if kx0<x0+6 or kx1>x0+bw-6: flags.append("KEYOVERFLOW")
        if x0<2 or x0+total>W-2: flags.append("HELPBAR_OFFSCREEN")
        if x0<prev+10: flags.append("HELPBAR_OVERLAP")
        prev=x0+total
        CHECKS.append({"view":view,"text":k+" "+lab,"x":x0,"y":int(cy-15),"w":int(total),"sz":24,"shrunk":0,"flags":flags})
    return

def render_system():
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im); view="system"
    # theme.xml: <image name="background"> = ${systemBackgroundColor}
    rect(d,(0,0,W,H),fill=BG)
    # theme.xml: system-logo / system-name 都 0.5 0.5 居中, fontSize 0.1 (48px@480)
    put(im,d,view,(W//2,282),"SUPER NINTENDO","logo",72,LOGO,BG,align="center",maxw=W-320)
    # theme.xml: system-count pos 0.5 0.78 center, color 7FF7E8
    put(im,d,view,(W//2,int(H*0.78)-14),"12 个游戏","cjk",30,SEL,BG,align="center")
    # theme.xml: carousel 全屏 size 1 1, logoScale 1 — 底部系统横排
    names=["NES","SFC","MD","PS1","GBA"]; cy=int(H*0.842); step=150; cx0=W//2-step*2-120
    for i,n in enumerate(names):
        cx=cx0+i*step; sel=(i==1); blo=(cx-52,cy-26,cx+52,cy+26)
        if sel:
            rect(d,(blo[0]-3,blo[1]-3,blo[2]+3,blo[3]+3),outline=SEL,width=3); rect(d,blo,fill=(0x1E,0x2A,0x2C))
            put(im,d,view,(cx,cy-10),n,"logo",20,SEL,(0x1E,0x2A,0x2C),align="center")
        else:
            put(im,d,view,(cx,cy-10),n,"latinB",20,DIM,BG,align="center")
    # theme.xml 新增: miku-artwork pos 0.88 0.80 size 0.16 0.16
    paste_art(im,int(W*0.88),int(H*0.77),int(H*0.16))
    indicators(im,d,view); helpbar(im,d,view,[("A","选择"),("B","返回"),("START","菜单")])
    return im,view

def render_basic():
    im=Image.new("RGB",(W,H),PANEL); d=ImageDraw.Draw(im); view="basic"
    put(im,d,view,(W//2,40),"CHRONO TRIGGER","logo",32,LOGO,PANEL,align="center",maxw=W-120)
    put(im,d,view,(W//2,86),"超时空之轮 · SUPER NINTENDO","cjk",24,UNSEL,PANEL,align="center")
    games=["超时空之轮","最终幻想 VI","浪漫沙加 3","圣剑传说 2","马里奥 RPG","火焰纹章 纹章之谜","地球冒险 2","星之卡比 3","洛克人 X"]
    y0=146; rowh=50; sel=0
    for i,g in enumerate(games):
        y=y0+i*rowh
        if y+rowh>H-100: break
        if i==sel:
            rect(d,(100,y-4,W-100,y+rowh-8),fill=(0x1B,0x2A,0x2C))
            put(im,d,view,(W//2,y),"» "+g+" «","cjk",28,SEL,(0x1B,0x2A,0x2C),align="center")
        else:
            put(im,d,view,(W//2,y),g,"cjk",26,UNSEL,PANEL,align="center")
    d.rectangle((W-14,146,W-8,H-110),fill=DARK); d.rectangle((W-14,146,W-8,300),fill=LOGO)
    indicators(im,d,view); helpbar(im,d,view,[("A","开始"),("B","返回"),("Y","收藏")])
    return im,view

def render_detailed():
    im=Image.new("RGB",(W,H),PANEL); d=ImageDraw.Draw(im); view="detailed"
    LW=470; rect(d,(0,0,LW,H),fill=LISTBG); rect(d,(LW-2,0,LW,H),fill=BORDER)
    put(im,d,view,(LW//2,44),"Super Nintendo","logo",24,LOGO,LISTBG,align="center",maxw=LW-60)
    games=["超时空之轮","最终幻想 VI","浪漫沙加 3","圣剑传说 2","马里奥 RPG","火焰纹章","地球冒险 2","星之卡比 3"]
    y0=104; rowh=52; sel=0
    for i,g in enumerate(games):
        y=y0+i*rowh
        if y+rowh>H-90: break
        if i==sel:
            rect(d,(0,y-6,LW-2,y+rowh-10),fill=(0x25,0x3A,0x3C)); rect(d,(0,y-6,6,y+rowh-10),fill=SEL)
            put(im,d,view,(40,y),g,"cjk",26,SEL,(0x25,0x3A,0x3C))
        else:
            put(im,d,view,(40,y),g,"cjk",24,UNSEL,LISTBG)
    ax0,ay0,ax1,ay1=500,50,1250,404
    rect(d,(ax0,ay0,ax1,ay1),fill=DARK,outline=BORDER,width=3)
    paste_art(im,1082,ay0+177,330)
    put(im,d,view,(ax0+28,ay0+30),"CHRONO TRIGGER","logo",28,LOGO,DARK,maxw=ax1-ax0-56)
    put(im,d,view,(ax0+28,ay1-52),"SQUARE · 1995 · RPG","latin",20,MET,DARK)
    desc_lines=["从远古的魔法王国到未来的废土，一群少年少女跨越时空，为拯救世界而战。","像素 RPG 的不朽经典：随机遇敌、技能组合、多结局。"]
    ly=430
    for ln in desc_lines:
        put(im,d,view,(500,ly),ln,"cjk",22,DESC,PANEL,maxw=740); ly+=36
    metas=[("评分","★★★★☆"),("发行","1995-03-11"),("玩家","1-2 人"),("类型","角色扮演")]
    my=548
    for i,(k,v) in enumerate(metas):
        sx=500+i*182
        put(im,d,view,(sx,my),k,"cjk",20,MET,PANEL)
        put(im,d,view,(sx+48,my),v,"cjk",20,DESC,PANEL,maxw=130)
    indicators(im,d,view); helpbar(im,d,view,[("A","开始"),("B","返回"),("Y","收藏"),("X","信息")])
    return im,view

def render_menu():
    im=Image.new("RGB",(W,H),LISTBG); d=ImageDraw.Draw(im); view="menu"
    # theme.xml menu: menubg = ${menuBackgroundColor}; menutitle 0.02916 (14px@480); menutext 0.03333 (16px)
    put(im,d,view,(W//2,38),"主菜单","cjk",26,LOGO,LISTBG,align="center")
    d.line((W//2-110,84,W//2+110,84),fill=BORDER,width=2)
    items=["系统设置","声音设置","手柄设置","游戏设置","界面设置","高级设置","退出"]
    kinds=["gear","note","pad","cart","ui","adv","exit"]
    x0=110; y0=138; step=54; sel=1
    for i,it in enumerate(items):
        y=y0+i*step
        if y+step>H-90: break
        if i==sel:
            rect(d,(x0-40,y-8,x0+380,y+step-12),fill=MENUSEL)
            menu_icon(d,x0-4,y+4,kinds[i],WHITE,MENUSEL)
            put(im,d,view,(x0+40,y),it,"cjk",24,WHITE,MENUSEL)
        else:
            menu_icon(d,x0-4,y+4,kinds[i],LOGO,LISTBG)
            put(im,d,view,(x0+40,y),it,"cjk",24,UNSEL,LISTBG)
        base=MENUSEL if i==sel else LISTBG
        reg=im.crop((x0-4,y+4,x0+20,y+28)).convert("RGB")
        cnt=sum(c for c,cc in (reg.getcolors(24*24) or []) if cc!=base)
        CHECKS.append({"view":view,"text":it+"/icon","x":x0-4,"y":y+4,"w":24,"sz":24,"shrunk":0,"flags":[] if cnt>=200 else ["ICON_EMPTY"]})
    # theme.xml 新增: miku-artwork pos 0.87 0.72 size 0.22 0.22
    paste_art(im,int(W*0.87),int(H*0.72),int(H*0.22))
    put(im,d,view,(W//2,H-40),"MIKU PIXEL EDITION · ART BOOK NEXT · v40","latin",16,DIM,LISTBG,align="center")
    return im,view

def render_splash():
    im=Image.open(SPLASH).convert("RGB").resize((W,H),Image.LANCZOS); d=ImageDraw.Draw(im); view="splash"
    # ES 真实布局: progressbar 居中(0.5,0.5), label 居中(0.5,0.6)
    bx0,by0,bx1,by1=340,352,940,368
    rect(d,(bx0,by0,bx1,by1),outline=BORDER,width=2)
    inner=(bx1-bx0-8)
    rect(d,(bx0+4,by0+4,bx0+4+int(inner*0.66),by1-4),fill=LOGO)
    rect(d,(bx0+6+int(inner*0.66),by0+4,bx1-4,by1-4),fill=(0x12,0x1A,0x1F))
    put(im,d,view,(W//2,432),"Loading... 66%","latin",18,UNSEL,(0x12,0x1A,0x1F),align="center")
    return im,view

def audit(im,name):
    px=im.convert("RGB"); w,h=px.size
    small=px.resize((64,36)); cols=small.getcolors(64*36)
    distinct=len(cols)
    # 覆盖率(非背景主色)
    flat=list(px.getdata()); base=max(set(flat),key=flat.count)
    nonbg=sum(1 for p in flat if p!=base)/len(flat)
    return {"distinct_colors":distinct,"nonmain_ratio":round(nonbg,3)}

def main():
    jobs=[("system_view",render_system),("basic_view",render_basic),("detailed_view",render_detailed),("menu_view",render_menu),("splash_view",render_splash)]
    summary={}; images=[]
    for name,fn in jobs:
        CHECKS.clear(); im,view=fn()
        im.save(os.path.join(OUT,name+".png")); images.append((name,im))
        probs=[c for c in CHECKS if c["flags"]]
        summary[name]={"problems":probs,"texts":len(CHECKS),"audit":audit(im,name)}
    # 缺字
    zf=F("cjk",24); missing=[ch for ch in sorted(ALLCJK) if zf.getbbox(ch) is None]
    # 拼图 2x3
    cols=2; rows=3; tw,thh=W//2,H//2
    sheet=Image.new("RGB",(tw*cols+30,thh*rows+40),(30,30,34))
    for idx,(name,im) in enumerate(images):
        t=im.resize((tw-10,thh-10)); cx=(idx%cols)*tw+10; cy=(idx//cols)*thh+10
        sheet.paste(t,(cx,cy))
    sheet.save(os.path.join(OUT,"_all.png"))
    summary["_global"]={"cjk_checked":len(ALLCJK),"cjk_missing":missing,"images":len(images)}
    print(json.dumps(summary,ensure_ascii=False,indent=1))

main()
