"""Local subtitle helpers from 赤阑桥/字幕.py. Set paths before loading cues."""
import re
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS=24
SONG0=0.
CUES=[]
SONG=[]
def e(a,b,t):x=np.clip((t-a)/(b-a),0,1);return x*x*(3-2*x)
def song():
    # words and times come from the owner's own lrc file
    L=[]
    for l in open(LRC,encoding='utf-8-sig').read().splitlines():
        m=re.match(r'\[(\d+):([\d.]+)\](.*)',l)
        if m and int(m[1])*60+float(m[2])>20:L.append((int(m[1])*60+float(m[2])-SONG0,m[3].strip()))
    if not L:return []
    return [(a,min(b,a+5.2),s) for (a,s),(b,_) in zip(L,L[1:]+[(L[-1][0]+5,'')]) if s]
def under(out,t,W,H):
    for a,b,s in SONG:
        k=float(e(a-.12,a+.30,t)*(1-e(b-.30,b-.02,t)))
        if k<=0:continue
        px=int(H*.043);f=ImageFont.truetype(KAI,px);L=Image.new('L',(W,H),0);d=ImageDraw.Draw(L);gap=px*.12;ws=[d.textlength(c,font=f) if c!=' ' else px*.55 for c in s];x=(W-sum(ws)-gap*(len(s)-1))/2
        for c,w in zip(s,ws):d.text((x,H*.925),c,font=f,fill=255,anchor='ls');x+=w+gap
        m=np.asarray(L,float)/255;h=np.asarray(L.filter(ImageFilter.GaussianBlur(px*.55)),float)/255;out=out*(1-.80*k*np.clip(h*2.8,0,1)[...,None])+np.array((.05,.10,.13))*.80*k*np.clip(h*2.8,0,1)[...,None];out=out*(1-m[...,None]*k)+np.array((.95,.96,.93))*m[...,None]*k
    return out
