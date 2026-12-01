
# -*- coding: utf-8 -*-
import os, numpy as np
from PIL import Image
ROOT=os.getcwd(); D=os.path.join(ROOT,"docs","preview_all")
ART=Image.open(os.path.join(ROOT,"_inc","images","pixel","miku-art.png")).convert("RGBA")
a=np.array(ART)[...,3]
print("art",ART.size,"opaque%",round(100*(a>128).mean(),1),"semi%",round(100*((a>8)&(a<=128)).mean(),2),"corner alpha",[int(a[0,0]),int(a[0,-1]),int(a[-1,0]),int(a[-1,-1])])
aw,ah=ART.size
boxes={
 "system_view":(1126,576,int(720*0.16), (0x0A,0x0E,0x12)),
 "menu_view":(1113,518,int(720*0.22), (0x08,0x10,0x12)),
 "detailed_view":(1082,int(50+177),330,(0x1A,0x23,0x2B)),
}
for name,(cx,cy,h,bg) in boxes.items():
    tw=int(aw*h/ah); x0,y0=cx-tw//2,cy-h//2
    im=Image.open(os.path.join(D,name+".png")).convert("RGB")
    c=np.array(im.crop((x0,y0,x0+tw,y0+h))).astype(int)
    d=np.abs(c-np.array(bg)).max(axis=2)
    print(name,"box",(x0,y0,x0+tw,y0+h),"art px%",round(100*(d>18).mean(),1),"distinct",len(set(map(tuple,c.reshape(-1,3)[::7]))))
im=Image.open(os.path.join(D,"splash_view.png")).convert("RGB")
c=np.array(im.crop((674,50,1240,670))).astype(int)
print("splash_view art px%",round(100*(np.abs(c-np.array((0x08,0x0C,0x10))).max(axis=2)>18).mean(),1))
# 棋盘格预览
S=2 if max(ART.size)<400 else 1
w,h=ART.size
cb=Image.new("RGB",(w+40,h+40),(240,240,240)); px=cb.load()
for y in range(h+40):
    for x in range(w+40):
        if ((x//16)+(y//16))%2==0: px[x,y]=(205,205,205)
cb.paste(ART,(20,20),ART)
cb.save(os.path.join(D,"miku_cutout_checker.png"))
# 深色底预览
db=Image.new("RGB",(w+40,h+40),(0x0A,0x0E,0x12)); db.paste(ART,(20,20),ART); db.save(os.path.join(D,"miku_cutout_dark.png"))
print("checker saved",os.path.getsize(os.path.join(D,"miku_cutout_checker.png")))
