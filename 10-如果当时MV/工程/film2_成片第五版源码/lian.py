"""lian.py : the couplet pasted up beside the round gate: black ink on two narrow strips of red paper, put up new each spring. The words never change,
the paper does: fresh in spring, sunned in summer, wet in the autumn rain, faded in winter with one corner come loose. No heading, no seal.
孙光宪 菩萨蛮: 极浦几回头，烟波无限愁, word for word. The first line is on the right, the second on the left"""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); X0, W, Y0, H, ZW = 1.70, .42, 1.42, 2.12, -13.2
K = dict(spring=0, pear=0, summer=1, autumn=2, winter=3); LIFT = (.005, .011, .020, .042)      # how far the loose corner stands off the wall
OLD = dict(zip('极几头烟无', '極幾頭煙無'))
LINE = ('极浦几回头', '烟波无限愁'); SIZE = ((.74, .70, .75, .62, .74), (.75, .69, .73, .70, .76)); LOAD = (.99, .94, .89, .98, .93); MID = (.135, .315, .497, .675, .865)
def _noise(r, h, w, y, x):
    import cv2
    return cv2.resize(r.random((max(int(y), 2), max(int(x), 2))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC)
def brush(ch, size, r, load):
    """one written character: soft edge, hairs of the brush showing where a stroke runs dry, ink that gathers where it stops"""
    import cv2, words; from PIL import Image, ImageDraw, ImageFont
    m = 900; f = ImageFont.truetype(os.path.join(words.D, 'font', 'YujiSyuku-Regular.ttf'), int(m*.82)); im = Image.new('L', (m, m), 0); ImageDraw.Draw(im).text((m/2, m/2), ch, font=f, fill=255, anchor='mm')
    a = np.asarray(im, 'f4')/255; ys, xs = np.nonzero(a > .4); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); k = size/max(y1-y0, x1-x0); cy, cx = (y0+y1)/2, (x0+x1)/2
    Y, X = np.mgrid[0:m, 0:m].astype('f4'); a = cv2.remap(a, X+3.2*(_noise(r, m, m, 60, 60)-.5)+1.6*(_noise(r, m, m, 220, 220)-.5), Y+3.2*(_noise(r, m, m, 60, 60)-.5)+1.6*(_noise(r, m, m, 220, 220)-.5), cv2.INTER_LINEAR)
    s = cv2.GaussianBlur(a, (0, 0), 7); gx, gy = cv2.Sobel(s, cv2.CV_32F, 1, 0), cv2.Sobel(s, cv2.CV_32F, 0, 1); J = [cv2.GaussianBlur(q, (0, 0), 15) for q in (gx*gx, gy*gy, gx*gy)]; th = .5*np.arctan2(2*J[2], J[0]-J[1])+np.pi/2      # along the stroke
    A = 12; H_ = np.zeros((m, m), 'f4'); wsum = np.zeros((m, m), 'f4'); base = _noise(r, 2*m, 2*m, 360, 22)*.65+_noise(r, 2*m, 2*m, 700, 60)*.35
    for i in range(A):
        t = np.pi*i/A; R = cv2.getRotationMatrix2D((m, m), -np.degrees(t), 1.); h = cv2.warpAffine(base, R, (2*m, 2*m))[m//2:m//2+m, m//2:m//2+m]; d = np.abs((th-t+np.pi/2) % np.pi-np.pi/2); w = np.clip(1-d/(np.pi/A), 0, 1); H_ += h*w; wsum += w
    H_ /= np.maximum(wsum, 1e-3); depth = cv2.distanceTransform((a > .5).astype('u1'), cv2.DIST_L2, 5)
    dry = np.clip((_noise(r, m, m, 6, 6)*.55+.45*(X*.45+Y*.55)/m-(.62*load-.10))*5.0, 0, 1); hair = np.clip((.54-H_)*6., 0, 1); a = a*(1-.92*dry*hair)
    tone = .90+.10*np.clip(depth/26, 0, 1)-.10*(_noise(r, m, m, 9, 9)-.5); a = a*np.clip(tone*(.93+.07*load), 0, 1)
    n = int(np.ceil(m*k)); return cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA), cy*k, cx*k
def sheet(w=768):
    import cv2
    h = int(w*H/W); out = np.zeros((h, 2*w), 'f4')
    for s, t in enumerate(LINE):
        r = np.random.default_rng(91+s); col = np.zeros((h, w), 'f4')
        for j, ch in enumerate(t):
            g, cy, cx = brush(OLD.get(ch, ch), SIZE[s][j]*w, r, LOAD[j]); y = int(MID[j]*h-cy+r.normal(0, w*.006)); x = int(w*.5-cx+r.normal(0, w*.010)); a, b, c, d = max(y, 0), min(y+g.shape[0], h), max(x, 0), min(x+g.shape[1], w); col[a:b, c:d] = np.maximum(col[a:b, c:d], g[a-y:b-y, c-x:d-x])
        halo = np.maximum(cv2.GaussianBlur(col, (0, 0), 3.2)-col, 0)*(.6+.9*_noise(r, h, w, h/5, w/5)); out[:, s*w:(s+1)*w] = np.clip(col+.42*halo, 0, 1)
    return np.uint8(out*255)
def tex(c):
    import moderngl as mg, hashlib
    f = os.path.join(HERE, '..', 'st', 'lian_'+hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:10]+'.npy')
    if os.path.exists(f): a = np.load(f)
    else:
        a = sheet()
        if os.path.isdir(os.path.dirname(f)): np.save(f+f'.{os.getpid()}.npy', a); os.replace(f+f'.{os.getpid()}.npy', f)
    t = c.texture((a.shape[1], a.shape[0]), 1, a.copy().tobytes(), alignment=1); t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.repeat_x = t.repeat_y = False; t.anisotropy = 16.; return t
GL = ''' else if(mat==60){float sd=step(0.,w.x),ux=(abs(w.x)-%.3f)/%.3f;vec2 q=vec2(sd>.5?ux:1.-ux,(w.y-%.3f)/%.3f);vec2 pm=vec2(q.x*%.3f,q.y*%.3f)+sd*3.7;float sea=clamp(lian,0.,3.),win=step(2.5,sea),aut=step(1.5,sea)*(1.-win);
  float px_=max(length(dFdx(pm)),length(dFdy(pm))),fine=1.-smoothstep(.0009,.0035,px_);
  vec2 out_=vec2(1.-ux,q.y)*vec2(%.3f,%.3f);if(win>.5&&out_.y<.006*smoothstep(.020,.006,abs(out_.x-.052))+.0015*vn(vec2(out_.x*400.,1.)))discard;
  float sm_=mix(sd,1.-sd,mirr),qm_=mix(q.x,1.-q.x,mirr);float m=texture(CPL,vec2((1.-sm_+qm_)*.5,1.-q.y)).r;
  m=mix(smoothstep(.10,.52,m),m,fine);
  float cloud=fbm(pm*vec2(11.,8.))-.5,fib=(vn(mat2(.96,.28,-.28,.96)*pm*vec2(1900.,230.))-.5)*fine,pul=(vn(pm*620.)-.5)*fine;
  // the dye goes where sun and rain reach it: from the foot upwards, in clouds, down the runs of old water; the strip under the eave keeps its red
  float ag=sea<.5?.32:sea<1.5?.53:sea<2.5?.74:1.;
  float big=fbm(pm*vec2(3.1,1.9)+7.3*sd+1.7),mid_=fbm(pm*vec2(13.,8.)+3.1*sd),run=fbm(vec2(pm.x*19.+2.*sd,pm.y*.85+1.3))*.68+vn(vec2(pm.x*58.,pm.y*1.7))*.32;
  float expo_=smoothstep(1.05,.05,q.y)*.55+.30*smoothstep(.0,1.,ux);
  float bl=clamp(ag*(.42+.62*expo_)+(.55+.45*ag)*((big-.5)*1.05+(mid_-.5)*.55)+.30*ag*smoothstep(.50,.72,run)*smoothstep(1.,.75,q.y),0.,1.);
  vec3 r0=vec3(.262,.0330,.0235),r1=vec3(.372,.1010,.0720),r2=vec3(.500,.2580,.2000),r3=vec3(.585,.4150,.3400);
  vec3 pa=bl<.34?mix(r0,r1,bl/.34):bl<.70?mix(r1,r2,(bl-.34)/.36):mix(r2,r3,(bl-.70)/.30);
  al=pa*(1.+.16*cloud+.12*fib+.09*pul);
  float tl=fbm(vec2(pm.x*6.+1.,pm.y*1.6+4.+sd)),ring_=smoothstep(.016,.0,abs(tl-.545))*(.25+.75*ag);al*=1.-.20*ring_;     // edges of dried water
  float wetm=aut*smoothstep(.46,.60,fbm(vec2(pm.x*7.,pm.y*1.15)+5.)+.14*smoothstep(.55,1.,q.y));
  al*=mix(vec3(1.),vec3(.66,.56,.54),wetm);
  float ed=min(min(q.x,1.-q.x)*%.3f,min(q.y,1.-q.y)*%.3f);al=mix(al,pa*1.18+vec3(.040,.032,.024),smoothstep(.0045,.0004,ed+.002*vn(pm*300.))*.75);
  float inkf=clamp(.10+.55*ag*(.4+.6*bl)+.35*(mid_-.5),0.,.55);
  vec3 ik=mix(vec3(.0090,.0078,.0075),vec3(.0520,.0400,.0370),inkf);al=mix(al,ik,clamp(m*(1.+.12*fib),0.,1.)*(.985-.10*ag));
  // paper: long bast fibres, the plaster showing through, blisters and creases left by the paste brush
  vec2 fw=pm+.012*vec2(fbm(pm*19.),fbm(pm*19.+8.));float bast=smoothstep(.90,.985,ridg(fw*vec2(64.,21.)))*.6+smoothstep(.91,.99,ridg(mat2(.45,.89,-.89,.45)*fw*vec2(83.,26.)+4.))*.4;
  float blis=fbm(pm*vec2(9.,6.)+2.*sd),wrk=smoothstep(.80,.97,ridg(mat2(.86,.50,-.50,.86)*pm*vec2(5.2,1.9)+.35*vec2(fbm(pm*6.),fbm(pm*6.+5.))+3.*sd)),wrk2=smoothstep(.86,.98,ridg(mat2(.60,-.80,.80,.60)*pm*vec2(9.,2.6)+.3*fbm(pm*8.)+1.+sd));
  al*=1.+(.34*bast*fine)*(1.-.7*m)-.17*wrk*(.55+.45*ag)-.07*wrk2+.16*(blis-.5)+.10*(vn(pm*vec2(47.,29.))-.5)*fine;al=mix(al,al*1.22+.012,wrk*wrk*ag*.5*(1.-m));       // the crest of a crease rubs pale
  n=bump(n,fbm(w.xy*46.)*.62*fine+blis*3.6+wrk*(1.25+.4*ag)+wrk2*.8+fib*.16+bast*.10*fine,.0052);
  gl=.010+.075*wetm+.012*m;ro=.62-.22*wetm;wr=.06;tr=vec3(0);}
''' % (X0, W, Y0, H, W, H, W, H, W, H)
def boards(lift):
    """two strips lying on the plaster; the lower outer corner of the right one stands off a little, the left one less (material 60)"""
    from lux import grid
    F = []
    for k in (-1, 1):
        x = X0 if k > 0 else -X0-W
        def f(u, v):
            un = 1-(1-u)**1.0; o = (1-un if k > 0 else un)*W; b = v*H; d = np.hypot(o, b*.8); q = np.clip(1-d/.115, 0, 1); top = np.clip(1-np.hypot((un if k > 0 else 1-un)*W, (1-v)*H)/.07, 0, 1)
            return np.stack([x+W*un, Y0+H*v, ZW+.0030+lift*(1. if k > 0 else .55)*q**1.6+lift*.35*top**1.6+lift*.16*np.clip((np.abs(2*un-1)-.80)/.20, 0, 1)**1.5*(.5+.5*np.sin(9*v+2.3*k+1.7*np.sin(4*v)))+.0009*np.sin(23*v+9*u+k)], -1)
        V = np.concatenate([np.linspace(0, .10, 22), np.linspace(.10, 1, 40)[1:]])
        G = grid(lambda u, v: f(u, np.interp(v, np.linspace(0, 1, len(V)), V)), 43, len(V)); G[:, 3:6] *= np.where(G[:, 5:6] < 0, -1, 1); F.append(G)
    return np.concatenate(F)
def hang(s, season):
    """things for the stage. s keeps one mesh for each season"""
    k = K.get(season, 0) if isinstance(season, str) else int(season)
    if not hasattr(s, 'lian_'): s.lian_ = {}
    if k not in s.lian_: s.lian_[k] = s.mesh(np.asarray(boards(LIFT[k]), 'f4'))
    import zhen
    return [(s.lian_[k], 60, np.eye(4), True, dict(lian=float(k)))]+zhen.things(s, k)
# on the plaster (material 5): the soft shade that gathers along the edge of the paper
WALL = 'if(w.z>-13.25&&w.z<-13.15){vec2 dd_=abs(vec2(abs(w.x)-%.3f-.003,w.y-%.3f+.008))-vec2(%.3f,%.3f)*.5;float ds_=length(max(dd_,0.))+min(max(dd_.x,dd_.y),0.);al*=1.-.46*smoothstep(.030,.0,ds_)*smoothstep(.030,.004,ds_);}' % (X0+W/2, Y0+H/2, W, H)
