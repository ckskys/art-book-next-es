
# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=os.getcwd()
ART=os.path.join(ROOT,"_inc","images","pixel","miku-art.png")
OUT=os.path.join(ROOT,"_inc","images","pixel","miku-splash.png")
FDIR=os.path.join(ROOT,"resources","fonts")
art=Image.open(ART).convert("RGBA")
W,H=1280,720
BG=(0x0A,0x0E,0x12)
LOGO=(0x39,0xC5,0xBB); SEL=(0x7F,0xF7,0xE8); MET=(0xA8,0xFF,0xF3); BORDER=(0x25,0x33,0x2E)
page=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(page)
for gx in range(0,W,24):
    for gy in range(0,H,24):
        if (gx//24+gy//24)%2==0: d.point((gx,gy),fill=(0x14,0x1C,0x22))
th=620; scale=th/art.height; tw=int(art.width*scale)
band=Image.new("L",(W,H),0); bd=ImageDraw.Draw(band)
for y in range(360,620):
    t=1-abs((y-490)/130.0); bd.line((0,y,W,y),fill=int(150*max(0.0,t)))
page=Image.composite(Image.new("RGB",(W,H),(0x08,0x0C,0x10)),page,band.filter(ImageFilter.GaussianBlur(14)))
left=Image.new("L",(W,H),0); ld=ImageDraw.Draw(left)
for x in range(0,560): ld.line((x,0,x,H),fill=int(120*(1-x/560.0)**1.1))
page=Image.composite(Image.new("RGB",(W,H),(0x08,0x0C,0x10)),page,left.filter(ImageFilter.GaussianBlur(10)))
# 压暗完成后再贴立绘, 保持人物亮度
art2=art.resize((tw,th),Image.NEAREST)
ax=W-tw-40; ay=(H-th)//2
page.paste(art2,(ax,ay),art2)
d=ImageDraw.Draw(page)
def F(n,s): return ImageFont.truetype(os.path.join(FDIR,n),s)
f_logo=F("PressStart2P-Regular.ttf",74); f_b=F("Silkscreen-Bold.ttf",40); f_r=F("Silkscreen-Regular.ttf",20)
tx=96
d.text((tx,168),"MIKU",font=f_logo,fill=LOGO)
d.text((tx+4,286),"PIXEL EDITION",font=f_b,fill=SEL)
d.line((tx+4,344,tx+364,344),fill=BORDER,width=3)
d.text((tx+4,362),"16-BIT BOOK THEME",font=f_r,fill=MET)
d.rectangle((tx,150,tx+8,150+52),fill=LOGO)
page.save(OUT)
print("saved",OUT,os.path.getsize(OUT),page.size)
px=page.load()
def lum(p): return 0.299*p[0]+0.587*p[1]+0.114*p[2]
print("MIKU text bbox lum sample",[round(lum(px[x,y]),1) for x,y in [(120,200),(160,220),(300,200)]])
print("label center (640,432) lum",round(lum(px[640,432]),1))
print("art region sample",round(lum(px[800,150]),1))
