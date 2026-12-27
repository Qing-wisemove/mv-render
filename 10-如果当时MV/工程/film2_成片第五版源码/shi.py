"""shi.py : the poem that covers the umbrella. Twenty-eight lines of seven characters from 工程/伞面诗句.txt, one to a panel, read from the hub outwards.
One running hand for the whole umbrella, the same as on the poem wall (film3_b)"""
import os, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); C = 128
_F = {}
def char(ch, m, size=1.0):
    """one character as float 0..1 in a square of m: 志莽行书 (OFL), the simplified running hand the owner chose. The one hand of the poem wall and of the whole umbrella"""
    from PIL import Image, ImageDraw, ImageFont; import words
    k = (m, round(size, 3))
    if k not in _F: _F[k] = ImageFont.truetype(os.path.join(words.D, 'font', 'ZhiMangXing-Regular.ttf'), int(size*m))
    g = Image.new('L', (m, m), 0); ImageDraw.Draw(g).text((m/2, m/2), ch, font=_F[k], fill=255, anchor='mm'); a = np.asarray(g, 'f4')/255
    if (a > .5).sum() < m*m*.004: raise SystemExit('no such character in the running hand: '+ch)
    return a
def lines():
    for p in (os.path.join(HERE, '..', '伞面诗句.txt'), os.path.join(HERE, 'shi.txt')):
        if os.path.exists(p): L = [x.strip() for x in open(p, encoding='utf8').read().split() if x.strip()]; return (L*28)[:28]
def sheet():
    from PIL import Image, ImageFilter
    L = lines(); r = np.random.default_rng(28); im = Image.new('L', (28*C, 7*C), 0)
    for i, l in enumerate(L):
        for j, ch in enumerate(l[:7]): g = Image.fromarray(np.uint8(char(ch, 4*C, 1.04)*255)).resize((C, C), Image.LANCZOS); im.paste(g.rotate(r.uniform(-2.2, 2.2), Image.BICUBIC), (i*C, int(j*C*(6/(min(len(l), 7)-1)))))
    return np.uint8(np.asarray(im.filter(ImageFilter.GaussianBlur(.5)), 'f4'))
def tex(c):
    import moderngl as mg
    a = sheet(); t = c.texture((a.shape[1], a.shape[0]), 1, a.copy().tobytes()); t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.repeat_x = True; t.repeat_y = False; t.anisotropy = 8.; return t
GL = '''uniform sampler2D VSS;uniform float mirr;      // 1 while the lens stands in the mirrored world: writing is turned back to be read
// old writing on the paper at h (metres from the hub): 28 panels, seven characters down each
float verses(vec2 h){float r=length(h)/.92,a=atan(h.y,h.x)*4.4563384;float y=(r-.335)/.082;if(y<0.||y>=7.)return 0.;float w=(fract(a)-.5)*r*.2065/.0765;if(abs(w)>.5)return 0.;
 vec2 uv=vec2((floor(a)+.5-w*.985*(1.-2.*mirr))/28.,y/7.);vec2 gx=vec2(length(dFdx(h)),length(dFdy(h)))/.0765;float lod=log2(max(max(gx.x,gx.y)*128.,1.));float m=textureLod(VSS,uv,min(lod*.92,5.)).r;
 return m*(.80+.20*vn(h*46.))*(1.-.30*smoothstep(.52,.80,fbm(h*7.+3.)));}
'''
