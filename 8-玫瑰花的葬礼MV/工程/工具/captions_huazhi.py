"""Local only. Lyric captions and the title for 花枝, as transparent pictures plus an ffmpeg filter graph.
python captions_huazhi.py OUTDIR END_SECONDS   -> prints nothing, writes *.png and graph.txt, inputs.txt"""
import re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);end=float(sys.argv[2])
F=str(P/'素材'/'serif.ttf')          # one family for the whole film: Song type, thin for the title, firmer for the lyrics
def face(size,weight):
    f=ImageFont.truetype(F,size);f.set_variation_by_axes([weight]);return f
def art(text,size,space,rgb,name,glow=0):
    f=face(size,560);w=sum(f.getlength(c)+space for c in text)-space;W,H=int(w)+120,int(size*1.5)+80
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m);x=60
    for c in text:d.text((x,40),c,font=f,fill=255);x+=f.getlength(c)+space
    sh=m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(min(255,v*1.15)*.72))
    im=Image.new('RGBA',(W,H),(4,8,16,0));im.putalpha(sh)
    if glow:
        g=Image.new('RGBA',(W,H),(*glow,0));g.putalpha(m.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.55)));im=Image.alpha_composite(im,g)
    t=Image.new('RGBA',(W,H),(*rgb,0));t.putalpha(m);im=Image.alpha_composite(im,t);im.save(out/name);return W,H
L=[]
for l in (P/'素材'/'song.lrc').read_text(encoding='utf8').splitlines():
    for m,s in re.findall(r'\[(\d+):([\d.]+)\]',l):
        t=int(m)*60+float(s);x=l.split(']')[-1].strip()
        if t>26 and x:L.append((t,x))
L.sort();items=[]
for i,(t,x) in enumerate(L):
    if t>=end:break
    nx=L[i+1][0] if i+1<len(L) else t+5;stop=min(nx-.06,t+max(2.6,.42*len(x)+1.6),end)
    w,h=art(x,43,9,(246,243,236),f'l{i:03d}.png');items.append((f'l{i:03d}.png',t-.08,stop,(1920-w)//2,1080-h-34,.28))
def plate(name,W,H,rows):
    """Several centred lines on one picture. rows: text, size, spacing, colour, glow, y"""
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    for k,(text,size,space,rgb,glow,y) in enumerate(rows):
        w,h=art(text,size,space,rgb,f'_{k}.png',glow);im.alpha_composite(Image.open(out/f'_{k}.png'),((W-w)//2,y))
    im.save(out/name)
# The title is written downwards in the empty half of its shot. One line, still, nothing beside it.
def upright(name,rows,rgb):
    """rows: character, size, step taken down the page"""
    W,H=240,sum(q[2] for q in rows)+60;m=Image.new('L',(W,H));d=ImageDraw.Draw(m);y=30
    for c,size,step in rows:d.text((W/2,y+step/2),c,font=face(size,330),fill=255,anchor='mm');y+=step
    t=Image.new('RGBA',(W,H),(*rgb,0));t.putalpha(m);t.save(out/name);return W,H
# The title: clean Song type standing in the empty sky, one character after another. The picture below it is the house in the lake.
def glyph_(name,c,size,weight,rgb):
    f=face(size,weight);W=H=size+90;m=Image.new('L',(W,H));ImageDraw.Draw(m).text((W/2,H/2),c,font=f,fill=255,anchor='mm');g=m.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.30))
    im=Image.new('RGBA',(W,H),(150,185,255,0));im.putalpha(g);t=Image.new('RGBA',(W,H),(*rgb,0));t.putalpha(m);im=Image.alpha_composite(im,t);im.save(out/name);return W
for k,(c,x) in enumerate(zip('玫瑰花的葬礼',[-455,-279,-103,33,169,345])):
    size=72 if c=='的' else 118;w=glyph_(f't{k}.png',c,size,360,(252,247,240));items.append((f't{k}.png',24.05+.11*k,26.70,960+x+55-w//2,(236 if c!='的' else 255)-w//2,.42))
CREDIT=(1180,120)
plate('credit.png',560,420,[('玫瑰花的葬礼',50,10,(255,246,236),(214,60,86),0),('演唱　许嵩',30,8,(240,232,222),0,110),('作词　许嵩　李毅杰',30,8,(240,232,222),0,170),('作曲　编曲　李毅杰',30,8,(240,232,222),0,230)])
items.append(('credit.png',255.05,258.75,*CREDIT,.6))
items=[q for q in items if q[1]<end]
g=[];last='[v0]'
for k,(n,a,b,x,y,f) in enumerate(items):
    d=b-a;g.append(f"[{k+1}:v]format=rgba,fade=t=in:st=0:d={f}:alpha=1,fade=t=out:st={max(0,d-f):.3f}:d={f}:alpha=1,setpts=PTS+{a:.3f}/TB[c{k}]");g.append(f"{last}[c{k}]overlay={x}:{y}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[w{k}]");last=f'[w{k}]'
(out/'graph.txt').write_text(';\n'.join(g)+f';\n{last}format=yuv420p[vout]',encoding='utf8')
(out/'inputs.txt').write_text('\n'.join(f"{n}|{b-a:.3f}" for n,a,b,*_ in items),encoding='utf8')
print(len(items),'captions')
