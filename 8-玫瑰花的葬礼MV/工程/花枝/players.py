"""The music as it really sounds: a piano, a guitar and a drum kit, each played by one pair of hands (band.py), in the house of that day.
37.76-44.345 the piano alone; 119.40-143.863 the three together, seen in one walk between them."""
from wind import *
from functools import lru_cache
import flood,verse,bed,flora,acting,piano2,ensemble,kit,wedding,corolla
from flora import unit
from piano2 import X,Y,Z
def _S(a,b,t):return float(S(a,b,t))
def Ry(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
END=143.14
PIANO=(Ry(.0),V(-.62,0.,-2.20));GUITAR=(Ry(.46)@ensemble.TILT,V(-2.72,.50,.10));KIT=(Ry(-1.02),V(2.46,0.,-.86));LEAD=(Ry(pi),V(.86,2.10,1.95))
def band():
    import band as b
    return b
def world(h,F):return acting.move(h,F[1],F[0],about=V(0,0,0))
def put(g,F):
    g[:,:3]=g[:,:3]@F[0].T+F[1]
    if not np.allclose(F[0],np.eye(3)):piano2.rotate(g,F[0])
    return g
def grand(t,F,p,angle):
    """The piano with its keys, hammers and strings driven by the player."""
    tab,tag,lines=piano2.grand();g=(piano2.opened() if angle==.80 else piano2.hinged(angle) if angle else tab).copy();K=p['keys'];ring=p.get('strikes',{});w=np.zeros(88)
    for k,v in K.items():w[int(k)]=v
    m=(tag>=300)&(w[np.clip(tag-300,0,87)]>.002)
    if m.any():piano2.hinge_x(g,m,-piano2.KEY_TRAVEL*w[tag[m]-300],1.12,1.06)
    h=np.zeros(52)
    for k,a in ring.items():
        if int(k)<52 and -.05<a<.25:h[int(k)]=_S(-.05,.0,a)*_S(.12,0.,a)
    m=(tag>=100)&(tag<152)&(h[np.clip(tag-100,0,51)]>.002)
    if m.any():piano2.hinge_x(g,m,.25*h[tag[m]-100],1.038,.98)
    out=[]
    for path,wd,l,j in lines:
        if j==1:path=piano2.lid(path,angle)
        if j>=200:
            a=min([ring[k] for k in ring if abs(int(k)-(j-200))<1 and ring[k]>=0] or [9.]);f=np.exp(-a/.45);path=path.copy();path[1,1]+=.012*f*sin(86*a);l=l+1.6*f;wd=wd*(1+.4*f)
        out.append((path@F[0].T+F[1],wd,l))
    if angle>.10:out.append((np.array([[1.43,1.39,.26],piano2.lid(V(.92,1.48,.55),angle)])@F[0].T+F[1],.022,_S(.1,.5,angle)))
    return put(g,F),out
def six(t,F,p):
    tab,tag,lines=ensemble.guitar();g=put(tab.copy(),F);out=[];ag=p['strings']
    for path,w,l,j in lines:
        if j>=20:
            a=ag.get(j-20,9.);f=np.exp(-max(a,0.)/.40) if a>=0 else 0.;path=path.copy();path[1,0]+=.007*f*sin(92*a);path[1,2]-=.010*f*cos(75*a);l=l+1.9*f;w=w*(1+.5*f)
        out.append((path@F[0].T+F[1],w,l))
    return g,out
def drums(t,F,p):
    g,l=kit.play(p['ages']);return put(g,F),[(a@F[0].T+F[1],w,b) for a,w,b in l]
def stick(s,a,b,key):
    """A drumstick: rose wood, with the bead at its tip."""
    a,b=np.asarray(a,float),np.asarray(b,float);d=unit(b-a)[0];flora.stalk(s,(a,mix(a,b,.33),mix(a,b,.67),b-d*.02),.0125,1.,30,key,4.,1.05);s.hero(b,4.,.021,(0.,0.,0.),1.2,key+3,metal=.2)
def draw(s,t,h,F,k,g,flash=0.,numb=0.):
    acting.draw(s,world(h,F),t,(2000,2100)[g],k,wind=V((-.4,.4)[g],.25,.5),bright=(h['bright']/1.05)*(1.+.12*flash))
def kicked(s,g,ages,key,k=1.,n=170,up=1.):
    """Every stroke throws petals off the roses of the instrument: they jump, turn over and come down again."""
    R=g[(g[:,7]==1.)&(g[:,3]>.03)]
    if not len(R):return
    for q,a in enumerate(ages):
        if not 0<=a<1.25:continue
        (A,b,c,d,e,f,*_),(X,Y_,Z_,_)=seeds(n,key+7*q);P=R[(A*len(R)).astype(int),:3];v=.9+1.6*b;y=v*a*up-1.55*a*a;S_=np.stack([.55*X*a,np.where(P[:,1]+y>.02,y,0.02-P[:,1]),(.25+.45*np.abs(Z_))*a],1);s.petals(P+S_,1,k*(.022+.026*d)*S(0.,.06,a)*S(1.25,.85,a),key+3+7*q,rpy=(tau*c+3*a*Y_,4*a*(e-.5)+tau*e,tau*f+3*a),bright=1.05,spread=.06,metal=.25,close=True)
def notes_(s,p,F,key,k=1.):
    """Each key that is struck sends its own few petals up out of the strings."""
    A=[(int(i),a) for i,a in p.get('strikes',{}).items() if 0<=a<2.2]
    for i,a in A:
        x=piano2.PITCH[i];n=9;(b,c,d,e,f,*_),(X,Y_,Z_,_)=seeds(n,key+i);q=1-np.exp(-1.7*a);P=np.stack([x+.22*X*q+.10*np.sin(3*a+tau*b),1.20+(1.15+.9*c)*q+.10*a,.55-1.3*d-.25*q+.2*Z_*q],1)@F[0].T+F[1];s.petals(P,np.where(e<.30,8.,1.),k*np.where(e<.30,.010,.026)*(.8+.5*f)*S(0.,.08,a)*S(2.2,1.4,a),key+100+i,spin=2.5,bright=np.where(e<.30,3.2,1.15),metal=.3,close=True)
def storm(s,t,k,key=8950,n=900):
    """The air of the room turns with the music."""
    if k<=.01:return
    (a,b,c,d,e,f,*_),(X,Y_,Z_,_)=seeds(n,key);r_=1.0+3.0*b**.7;ph=tau*a+(1.1+.9*c)*(t-119.)*(.75+.35*k);y=.25+4.1*((d+.09*t*(.6+e))%1.);P=np.stack([r_*np.cos(ph)*1.1,y+.15*np.sin(2*t+tau*f),-.6+r_*np.sin(ph)*.95],1);near=S(.8,2.2,np.linalg.norm(P-s.eye,axis=1));s.petals(P,np.where(f<.30,0.,1.),k*(.020+.026*e)*near*S(.25,.7,y)*S(4.3,3.7,y),key+1,spin=2.8,bright=1.05,metal=.3,close=True)
def scatter(g,t,t0,key,push=(0.,0.,0.),rate=1.):
    """Every petal leaves its place: outwards, up, and then down."""
    n=len(g);(a,b,c,d,e,f,*_),(A,B,C,_)=seeds(n,key);w=np.maximum(0.,t-t0-.10*a);k=(1-np.exp(-4.*w*rate));g=g.copy();P=g[:,:3]-V(0,1.1,-1.);g[:,:3]+=P*(.35+.9*b)[:,None]*k[:,None]+np.stack([.5*A*k,(.5+.9*c)*k-1.1*w*w+.3*B*k,.5*C*k],1)+np.asarray(push)*k[:,None]
    free=k>.02;g[free,10]=.7;g[free,11]=.2;big=g[:,3]>.05;g[:,3]=np.where(free,np.minimum(g[:,3],.030+.030*d),g[:,3]);g[:,4]+=w*(3*b-1.5);g[:,5]+=w*(3*c-1.5);g[:,6]+=w*2*(d-.5);g[:,1]=np.maximum(g[:,1],.03);return g
def room(t,warm=1.,core=(0.,5.35,-6.),reach=40.):
    s=verse.base(t,1.-.87*warm);s.sprays=[];s.house=reach*warm;s.core=core;s.moonI=.6;s.dust=.095;s.city=.09;s.eclipse=0.;s.moon=0.;s.galaxy=.20;s.gilt=.10*warm;s.velvet=.70;s.murk=(8.5,21.,.55);s.light=V(-.50,.64,.58);return s
# ------------------------------------------------------------------------------------------ 37.76 - 44.345   the piano of that day
PAST=(Ry(0.),V(-.34,.02,-1.26))
def duet(t):
    """He plays, and on the music desk lies the rose. Then the light goes, the piano is petals, and the hands are left in the air."""
    cold=_S(43.05,44.25,t);s=room(t,1.,(0.,1.5,.4),2.+34.*_S(37.70,39.6,t));s.house*=1-cold;bed.grow(s,verse.reached(s));s.chill=cold;s.key=tuple(mix((1.,.72,.46),(.62,.82,1.),cold));s.ex*=1.05*(1-.86*_S(43.35,44.2,t));s.mood=(*mix(flood.WINE,flood.BLUE,cold),.88)
    p=band().pianist(t);g,l=grand(t,PAST,p,.80);off=43.05;ag=sorted(a for a in p.get('strikes',{}).values() if a>=0);hot=np.exp(-(ag[0] if ag else 9.)/.22);s.power=1.02+.30*hot*(1-cold);s.gilt=.12+.25*hot*(1-cold);notes_(s,p,PAST,9000,1-cold);storm(s,t,.75*_S(38.2,40.5,t)*(1-cold),8960,520)
    if t>off:g=scatter(g,t,off,8901,rate=.8);g[:,3]*=_S(44.33,43.8,t)
    s.groups[0].append(g)
    for a,w,b in l:s.trails.append((a,2,w,b*(1-_S(off,off+.35,t))))
    D=PAST[1]+V(.02,1.46,.86)
    q=_S(off,off+1.,t);s.rose(D+V(0,-.02,.0)+V(.0,-.9*q*q,.25*q),1,.215*(1-_S(43.8,44.3,t)),unit(V(.05,.42,.90))[0],turn=.4,key=81,n=340,openness=.92,bright=1.05)
    if t<43.1:kicked(s,g,ag[:3],9300,.9,90,.9)
    for i,h in enumerate(p['hands']):
        draw(s,t,h,PAST,1.,i)
        if t<39.8:acting.weave(s,t,9400+40*i,born=(37.95,39.15,('wind',(-1.,1.)[i])),quick=.75)
    if t>37.9:s.fw=3;s.ft=1.55+(t-37.9)
    n=240;(a,b,c,d,e,f,*_),(A_,B_,C_,_)=seeds(n,8905);y=5.5*((c-t*(.05+.03*d))%1.);s.petals(np.stack([(a-.5)*7.+.3*np.sin(t+tau*e),y,3.-9.*b],1),1,(.026+.028*f)*S(0.,.4,y)*S(5.5,4.9,y)*(1-cold),8906,spin=1.2,bright=.95,metal=.25,close=True)
    acting.film(s,t,((37.76,D[0]+.02,D[1]+.10,D[2]+.34,D[0],D[1]+.01,D[2],38.),(38.8,-.05,1.92,1.10,D[0],1.34,-.40,43.),(40.0,-1.55,1.85,1.55,-.45,1.24,.10,46.),(41.3,-.30,2.65,1.75,-.34,1.18,-.05,47.),(42.6,1.15,1.85,2.50,-.30,1.18,.05,45.),(44.345,1.85,1.22,3.85,-.32,1.10,.10,45.)),dof=.0022,lens=.002);return s
# ------------------------------------------------------------------------------------------ 119.40 - 143.863   the three
def leader(t):
    """The conductor. The baked hands stand on the wrong sides of him: put each on its own side, and keep the baton in the same grip of a true right hand."""
    import band as B
    c=B.conductor(t);X=np.diag([-1.,1.,1.]);out=[];bt=c['baton']
    for i,h in enumerate(c['hands']):
        M=h['M'];W=np.asarray(h['W'],float);L=X@M@X@np.linalg.inv(M);g=dict(h);f=lambda p,L=L,W=W:X@W+(np.asarray(p,float)-W)@L.T
        g['J'],g['T'],g['W'],g['M'],g['A']=f(h['J']),f(h['T']),X@W,X@M@X,X@h['A']
        if i==1:                                                            # the forearm comes straight from him, the baton points at the players
            bt=tuple(f(q) for q in bt);R=Ry(-1.05);o=X@W;turn=lambda p,R=R,o=o:o+(np.asarray(p,float)-o)@R.T;g=acting.move(g,(0,0,0),R);g['A']=Ry(-.75)@(X@h['A']);bt=tuple(turn(q) for q in bt)
        out.append(g)
    return dict(c,hands=out,baton=bt)
_FROM={}
def dawning(s,t,a=119.40,b=120.35):
    """The petals hang where they hung over the lake; the lit house comes up round them only while they wait for the first chord."""
    if t>=b:return
    import funeral
    if not _FROM:_FROM['q']=funeral.crossing(a-.002)
    q=_FROM['q'];k=_S(a,b,t);s.ghost=k
    for n in ('light','key','power','mood','murk','murkC','sky','horizon','ex','galaxy','velvet','dust','gilt','eclipse','aurora','aurA','aurB','city','chill','moonI','rain'):
        if hasattr(q,n) and hasattr(s,n) and getattr(q,n) is not None and getattr(s,n) is not None:
            x,y=np.asarray(getattr(q,n),float),np.asarray(getattr(s,n),float)
            if x.shape==y.shape:v=mix(x,y,k);setattr(s,n,float(v) if v.ndim==0 else tuple(v))
        elif hasattr(q,n) and not hasattr(s,n) and n in('aurora','aurA','aurB'):v=np.asarray(getattr(q,n),float);setattr(s,n,float(v)*(1-k) if v.ndim==0 else tuple(v))
def concert(t):
    s=room(t,1.);s.house=10.2;s.fog=[];out=_S(END,END+.45,t);wedding.chamber(s,min(t,140.9));s.ex*=1.06*(1-.75*_S(END+.25,143.86,t));s.mood=(*flood.WINE,.88);B=band();F=PIANO
    if t<120.35:
        for g in s.groups[0]:g[:,3]*=_S(119.40,120.35,t)
        dawning(s,t)
    # the rose which lay on the water bursts on the first chord, and is a piano, a guitar and a drum kit
    if t<121.4:
        import funeral;P0=V(0,1.42+.006*sin(1.1*t),0);h=funeral.unfold(t,P0,V(.16,.72,.66),.120,.88,1.15);w=corolla.rows(h);x=np.maximum(0.,t-120.30-.05*(1-w));k=1-np.exp(-4.5*x);D_=h[:,:3]-P0;h[:,:3]+=D_/(np.linalg.norm(D_,axis=1)[:,None]+.05)*(1.5*k)[:,None];h[:,3]*=S(.60,.08,x);s.groups[0].append(h)
    ages=[]
    for i,(name,fn) in enumerate((('pianist',grand),('guitarist',six),('drummer',drums))):
        p=getattr(B,name)(t);Fi=(PIANO,GUITAR,KIT)[i];r=fn(t,Fi,p,.80*_S(121.6,124.6,t)) if i==0 else fn(t,Fi,p);g,l=r
        if t<120.30:continue
        if t<122.9:g=g.copy();wedding.assemble(s,t,g,(0,2,1)[i])
        if t>END:g=scatter(g,t,END,8910+i)
        s.groups[0].append(g[g[:,3]>1e-4])
        for a,wd,b in l:
            k=_S(121.6+.25*i+.12*float(a[:,1].mean()),122.4+.25*i+.12*float(a[:,1].mean()),t)*(1-out)
            if k>0:s.trails.append((a,2,wd,b*k))
        if i==2 and t>121.2 and out<1:
            for j,(a,b) in enumerate(p['sticks']):
                a,b=a@Fi[0].T+Fi[1],b@Fi[0].T+Fi[1]
                if t<END+.02:stick(s,a,b,8920+10*j)
            ages=p['ages']
        if t<END:
            on=[a for a in ([p['strikes'][k] for k in p['strikes']] if i==0 else list(p['strings'].values()) if i==1 else list(p['ages'].values())) if a>=0];on=sorted(set(np.round(on,2)))[:3];kicked(s,g,on,9500+60*i,_S(121.9,123.,t),(110,90,150)[i],(1.,.9,1.25)[i])
        if i==0:notes_(s,p,Fi,9800,_S(121.8,122.8,t)*(1-out))
        for j,h in enumerate(p['hands']):
            draw(s,t,h,Fi,1.,j);acting.weave(s,t,9400+100*i+40*j,born=(120.95+.12*i,122.15+.12*i,('wind',(-1.,1.)[j])),dies=(END,END+.62,('up',V((-.9,.9)[j],1.1,1.0))),quick=.85,n=420)
    c=leader(t)
    for j,h in enumerate(c['hands']):draw(s,t,h,LEAD,1.,j);acting.weave(s,t,9720+40*j,born=(121.95,123.0,('wind',(-1.,1.)[j])),dies=(END+.05,END+.66,('up',V((-.9,.9)[j],1.0,1.1))),quick=.5,n=460)
    if t>121.3 and out<1:
        a,b=[np.asarray(q,float)@LEAD[0].T+LEAD[1] for q in c['baton']];k=_S(122.75,123.2,t)*(1-out);d=unit(b-a)[0];flora.stalk(s,(a,mix(a,b,.33),mix(a,b,.67),b),.0085*k,1.,26,9790,4.,1.1);s.fog.append(np.array([[*b,.085,2.,.85*k],[*b,.26,2.,.25*k]])) if getattr(s,'fog',None) is not None else None
        q=np.linspace(0,.42,22);tr=[np.asarray(leader(max(122.9,t-u))['baton'][1],float)@LEAD[0].T+LEAD[1] for u in q];s.trails.append((np.array(tr),2,.016,1.25*k))          # the line he draws in the air
        hb=c.get('beat',9.);s.bang=getattr(s,'bang',0.)
    storm(s,t,_S(121.8,124.,t)*(.55+.45*_S(134.,142.,t))*(1-out),8950,700)
    beat=min([a for a in ages.values() if a>=0] or [9.]) if ages else 9.;s.bang=.55*np.exp(-beat/.12)+(1.6*np.exp(-(t-END)/.10) if t>END else 0.)
    if 123.37<=t<END+.7:s.fw=3;s.ft=1.55+(t-123.374 if t<132.16 else t-132.16)
    if t>END:
        for d in (0.,.12,.34):s.ring(0.,.3,t-END-d,1.4)
    acting.film(s,t,((119.40,0.,2.02,.78,0.,1.42,0.,41.),(119.95,0.,2.03,.80,0.,1.42,0.,41.),(120.45,.0,2.16,1.45,.0,1.40,-.05,42.),(121.8,-.05,2.85,4.75,-.05,1.80,-.5,48.),(123.2,.45,2.80,4.05,.85,1.75,-.7,47.),(124.9,2.80,2.82,.95,3.22,1.86,-.95,45.),(126.9,-.10,2.45,1.35,-.75,1.18,-1.05,45.),(129.0,-1.15,2.00,2.70,-2.35,1.74,.18,43.),(131.0,-1.80,1.90,2.25,-2.70,1.70,.14,42.),(133.0,-.35,2.75,4.75,.05,1.78,-.5,48.),(134.2,.75,1.12,3.05,1.65,1.78,-.80,49.),(135.5,1.55,.88,1.45,2.70,1.98,-1.05,50.),(136.6,1.10,1.60,3.35,.80,1.62,-.7,48.),(137.6,-.10,2.75,3.35,-.35,1.55,-.7,47.),(139.3,-.95,3.10,.42,-.58,1.16,-1.12,45.),(141.4,-.10,2.75,4.55,-.05,1.80,-.5,48.),(143.863,-.05,2.60,6.00,-.05,1.75,-.6,48.)),dof=.0014,lens=.002);return s
def scene(t):return duet(t) if t<60. else concert(t)
