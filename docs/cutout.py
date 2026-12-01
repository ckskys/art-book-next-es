
# -*- coding: utf-8 -*-
import os, numpy as np
from collections import deque
from PIL import Image
ROOT=os.getcwd()
P=os.path.join(ROOT,"_inc","images","pixel","miku-art.png")
SRC=os.path.join(ROOT,"_inc","images","pixel","miku-art-src.png")
im=Image.open(P)
print("mode",im.mode,"size",im.size)
if im.mode=="P":
    cols=im.convert("RGB").getcolors(1<<20)
    print("palette colors:",len(cols)); 
    for c,rgb in sorted(cols,reverse=True)[:14]: print("  ",rgb,c)
if not os.path.exists(SRC):
    im.save(SRC); print("backup ->",SRC)
rgba=np.array(im.convert("RGBA")).astype(np.uint8)
H,W=rgba.shape[:2]
rgb=rgba[...,:3].astype(np.int32)
bg=rgb[0,0].copy()
print("bg corner",bg.tolist(),[rgb[0,W-1].tolist(),rgb[H-1,0].tolist(),rgb[H-1,W-1].tolist()])
d=np.abs(rgb-bg).max(axis=2)
mask=d<=10
print("bg-like px",int(mask.sum()),"of",H*W, round(100*mask.sum()/(H*W),1),"%")
# 从边界BFS找外部背景
vis=np.zeros((H,W),bool); q=deque()
for x in range(W):
    for y in (0,H-1):
        if mask[y,x] and not vis[y,x]: vis[y,x]=True; q.append((y,x))
for y in range(H):
    for x in (0,W-1):
        if mask[y,x] and not vis[y,x]: vis[y,x]=True; q.append((y,x))
while q:
    y,x=q.popleft()
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny,nx=y+dy,x+dx
        if 0<=ny<H and 0<=nx<W and mask[ny,nx] and not vis[ny,nx]:
            vis[ny,nx]=True; q.append((ny,nx))
inner=mask&~vis
print("outer bg",int(vis.sum()),"inner holes",int(inner.sum()))
# alpha: 全背景类透明(含镂空)
alpha=np.where(mask,0,255).astype(np.uint8)
# 边缘过渡: 10<d<=45 且4邻域有透明 -> 半透明
near=np.zeros_like(mask)
near[1:,:]|=mask[:-1,:]; near[:-1,:]|=mask[1:,:]; near[:,1:]|=mask[:,:-1]; near[:,:-1]|=mask[:,1:]
soft=(~mask)&(d<=45)&near
alpha[soft]=np.clip(((d[soft]-10)/(45-10)*255),0,255).astype(np.uint8)
print("soft edge px",int(soft.sum()))
out=rgba.copy(); out[...,3]=alpha
# 裁 bbox
ys,xs=np.where(alpha>8)
x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
print("bbox",(x0,y0,x1,y1),"->",(x1-x0,y1-y0))
crop=Image.fromarray(out[y0:y1,x0:x1],"RGBA")
crop.save(P)
print("saved",P,os.path.getsize(P),"rgba",crop.size)
# 残留检查: 裁后透明比例、四角alpha
a=np.array(crop)[...,3]
print("alpha0 ratio",round(100*(a==0).sum()/a.size,1),"% corners",[int(a[0,0]),int(a[0,-1]),int(a[-1,0]),int(a[-1,-1])])
