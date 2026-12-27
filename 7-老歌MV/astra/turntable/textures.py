"""Optional source for the bundled textures. Run with Python, Pillow and numpy."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import math, random
out = Path(__file__).resolve().parent
rng = np.random.default_rng(173)
random.seed(173)

def noise(size,w,h):
    return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype('f')).resize(size,Image.Resampling.BICUBIC))

def paper():
    # Artwork coordinates run 0..1000 across the 100 mm label.
    n=2048
    im=Image.new('RGB',(n,n),'#e6cca0')
    d=ImageDraw.Draw(im)
    ink='#362e2a'
    red='#a43a22'
    def q(a):return round(a*n/1000)
    def line(coords,c=ink,t=1):
        d.line([q(i) for i in coords],fill=c,width=q(t))
    def txt(x,y,s,f,z,c=ink):
        font=ImageFont.truetype('C:/Windows/Fonts/'+f,q(z))
        d.text((q(x),q(y)),s,font=font,fill=c,anchor='mm')
    def ring(x,y,r,c,t=1,fill=None):
        d.ellipse(tuple(q(v) for v in (x-r,y-r,x+r,y+r)),outline=c,width=q(t),fill=fill)
    ring(500,500,474,red,4)
    ring(500,500,464,red,1.4)
    ring(500,500,447,red,1)
    ring(500,500,115,'#bea079',2)
    ring(500,500,109,'#f4dcb2',2)
    # Setting sun, distant peaks and ripples
    ring(667,713,95,red,1,red)
    for i in range(9):
        line([569,680+i*11,766,680+i*11],'#e6cca0',1+i*.8)
    for j,c in enumerate(['#bc8657','#89604a','#513f35']):
        path=[]
        for x in range(0,1001,2):
            y=660+36*j+36*math.sin(x*.014+j)+9*math.sin(x*.05)+random.random()*6
            y+=35*math.sin(x*.023-1.2*j)+65*math.exp(-((x-644)/152)**2)
            path.append((q(x),q(y)))
        mask=Image.new('L',im.size)
        ImageDraw.Draw(mask).ellipse((q(58),q(58),q(942),q(942)),255)
        tmp=im.copy()
        ImageDraw.Draw(tmp).polygon(path+[(n,q(776+j*16)),(0,q(776+j*16))],c)
        im.paste(tmp,mask=mask)
    for i in range(50):
        x=random.uniform(260,725)
        line([x,811+i*.65,x+random.random()*48,811+i*.65],'#88654b',.65)
    for x,y,w in [(762,610,17),(807,592,11),(788,627,8)]:
        line([x-w,y-6,x-4,y-4,x,y,x+5,y-6,x+w,y-10],ink,2)
    txt(500,119,'S T E R E O','ARIALNB.TTF',27,red)
    for x,s in [(391,'老'),(600,'歌')]:txt(x,258,s,'STXINGKA.TTF',215,ink)
    for x1,x2 in [(99,330),(670,901)]:
        for y in [447,542]:line([x1,y,x2,y],red,2)
    txt(215,497,'SIDE A','arialbd.ttf',50)
    txt(787,497,'33 1/3 RPM','ARIALNB.TTF',39)
    txt(215,413,'01   —   05','times.ttf',24,red)
    txt(787,413,'L P    1 2 ″','times.ttf',24,red)
    d.rectangle((q(390),q(862),q(610),q(910)),fill='#eedab8',outline=red,width=q(1.6))
    a=np.array(im).astype('f')
    a+=(noise(im.size,24,27)*3+noise(im.size,932,1651)*5+rng.normal(0,5,im.size))[:,:,None]
    a+=np.maximum(noise(im.size,1230,1211)-1.32,0)[:,:,None]*46
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(out/'song.png')

def walnut():
    size=(3072,1024)
    y,x=np.mgrid[0:1024,0:3072].astype('f')
    t=y+noise(size,4,6)*14+noise(size,10,23)*2+noise(size,28,90)*.6
    for a,b in [(460,416),(2330,870),(1735,132)]:
        u=np.hypot((x-a)/205,(t-b)/45)
        t+=(t-b)*2.6*np.exp(-u*u)
    grain=noise(size,9,804)
    v=t*.55+np.sin(t*.054)*2+noise(size,6,60)*.6
    pores=np.maximum(noise(size,385,1010)-.76,0)
    l=1+noise(size,5,18)*.12+noise(size,8,189)*.058+grain*.045-.19*pores
    l+=.094*np.sin(v)-.092*np.cos(v*2)+noise(size,870,880)*.036
    a=np.stack([124*l,64*l**1.3,32*l**1.4],-1)
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(out/'veneer.png')

def handling():
    n=3072
    im=Image.new('L',(n,n),0)
    d=ImageDraw.Draw(im)
    for a in [.28,1.37,2.9,4.1,5.9]:
        y,x=np.mgrid[-150:150,-150:150]
        u=x*np.cos(a)+y*np.sin(a)
        v=-x*np.sin(a)+y*np.cos(a)
        r=np.hypot(u*.85,v+15*np.sin(u/44)+.002*u**2)
        z=(.6+.4*np.cos(r*1.34+noise((300,300),7,7)))*np.maximum(0,1-r/109)
        im.paste(Image.fromarray((z*150).astype('uint8')),(int(1386+1434*np.cos(a)),int(1386+1434*np.sin(a))))
    for i in range(1750):
        x,y=random.randrange(n),random.randrange(n)
        d.point((x,y),random.randrange(125,256))
        if i%25==0:d.arc((x,y,x+15,y+12),0,50,180,1)
    im.save(out/'handling.png')

if __name__=='__main__':
    paper()
    walnut()
    handling()
