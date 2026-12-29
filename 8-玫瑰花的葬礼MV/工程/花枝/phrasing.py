"""Hands in the close-up. Spatial blocking and finger weight, not a transcription."""
from bench import *
from nocturne import TOP,DIP,W,xkey,smooth
# Anchor the palm during held strokes. Between them the leader turns first
# and the knuckles and fingers each catch up at a different rate.
# seconds, centre in white-key widths, lift cm, inclination, rotation, reach
LOW=np.array([
 [124.07,17.,12.,.8,-.24,.68],[124.59,11.3,8.,.68,-.31,.93],
 [124.84,10.44,0.,.43,-.23,1.32],[125.03,11.5,.5,-.2,-.09,1.33],
 [125.23,13.4,1.,-.68,.12,1.14],[125.38,15.,5.2,-.36,.16,.85],
 [125.57,17.1,.01,.41,.15,1.06],[125.83,16.8,1.,-.61,-.23,1.04],
 [126.07,12.1,7.14,.35,-.27,1.09],[126.304,9.1,.0,.47,-.023,1.45],
 [126.59,10.08,.06,-.36,.13,1.32],[126.85,13.4,4.5,-.55,.17,.88],
 [127.05,15.9,-.34,.51,.19,1.19],[127.33,16.7,.39,-.63,.052,1.15],
 [127.55,19.3,3.64,.35,.1,.88],[127.765,20.1,.0,-.69,.18,1.17],
 [128.03,18.8,.697,.56,-.12,.98],[128.25,14.82,5.2,.62,-.3,1.04],
 [128.5,11.2,-.3,.52,.11,1.39],[128.77,12.1,.93,-.58,.21,1.27],
 [129.07,8.64,3.75,.42,-.23,1.06],[129.235,7.68,-.47,.52,-.08,1.31],
 [129.53,9.25,.26,-.68,.17,1.23],[129.79,13.61,5.72,-.25,.38,1.08],
 [129.972,16.24,-.34,.37,.019,1.09],[130.23,16.9,.3,-.68,.21,1.14],
 [130.519,19.7,3.08,.15,.19,.92],[130.71,20.8,-.28,-.43,.146,1.23],
 [130.978,18.684,1.66,.41,-.31,.95],[131.278,12.79,4.1,.53,-.34,1.124],
 [131.435,12.1,-.32,.12,.11,1.35],[131.7,12.74,.07,-.74,.26,1.18],[132.1,9.,5.,.6,.11,.83]])
HIGH=np.array([
 [124.05,31.0,11.,.29,.14,1.11],[124.91,41.78,6.5,.76,.33,.68],
 [125.21,40.7,.37,.74,.06,1.14],[125.4,38.1,1.72,-.68,-.195,1.19],
 [125.64,34.58,.43,.37,-.11,1.3],[125.96,32.33,.62,-.21,-.08,1.143],
 [126.311,30.,.0,-.58,-.27,1.2],[126.591,29.1,.47,.52,-.12,.913],
 [126.94,28.23,.22,-.17,.04,.92],[127.16,28.84,.13,-.39,.12,1.09],
 [127.43,30.26,1.24,.638,.213,1.06],[127.68,32.13,2.24,.67,.41,.842],
 [127.821,34.12,.48,-.791,.12,.95],[128.184,37.32,.0,-.13,.24,1.13],
 [128.535,41.66,.1,.87,.11,1.31],[128.742,41.11,1.26,.27,.06,1.21],
 [129.236,38.77,.23,-.68,-.34,1.14],[129.46,36.14,2.76,-.16,-.34,.94],
 [129.734,33.11,.18,.7,-.12,1.12],[129.984,30.4,.42,-.41,-.14,1.17],
 [130.262,30.82,.38,-.21,.176,.981],[130.5,32.11,1.27,.638,.26,.965],
 [130.774,34.42,.35,-.793,.26,1.131],[131.091,38.71,.13,.316,.167,1.096],
 [131.246,40.74,1.074,.65,.24,1.21],[131.438,42.6,.0,.57,.138,1.34],
 [131.705,42.06,.51,-.27,.082,1.107],[132.04,41.,2.,-.64,-.19,1.11]])
# Motion contacts indexed by spatial key slot. The low hand rolls an open
# span across three separate fingers; the treble hand passes its thumb below
# the moving palm. The last finger remains on a key as its successor lands.
anchors=[(124.837,10,1,.32),(125.57,17,0,.268),(126.308,9,1,.417),
         (127.039,16,0,.361),(127.768,20,0,.32),(128.501,11,1,.331),
         (129.237,8,1,.343),(129.96,16,0,.322),(130.696,21,0,.343),(131.429,12,1,.193)]
@lru_cache(None)
def cues(left):
    a=[]
    if left:
        for j,(t,b,open_,hold) in enumerate(anchors):
            delay=(.0,.022,.0,.042,.021,.0,.023,.0,.042,.0)[j]
            finger=4 if open_ else 3
            a.extend([(t,finger,b-(3 if open_ else 2),hold,.97),
                      (t+delay,2,b,hold*.88,.75),
                      (t+delay*1.79,0,b+(4 if open_ else 3),hold*.794,.913)])
        a.extend([(125.206,1,14,.088,.78),(127.445,1,18,.108,.719),(129.603,1,12,.07,.74)])
    else:
        a=[(125.206,4,43,.102,.99),(125.369,2,38,.059,.654),(125.57,0,32,.175,.97),
           (125.57,4,38,.248,.86),(125.94,1,33,.164,.81),
           (126.309,0,27,.251,.97),(126.309,4,33,.255,.91),
           (126.695,3,30,.226,.61),(126.88,1,28,.18,.61),(127.039,0,26,.237,.932),
           (127.246,1,28,.22,.76),(127.446,2,30,.192,.75),(127.593,3,32,.131,.8),
           (127.768,0,33,.249,.99),(127.987,1,35,.21,.684),(128.142,2,37,.115,.962),
           (128.329,3,41,.193,.781),(128.5,4,45,.264,1.),(128.5,0,38,.181,.887),
           (128.879,3,42,.214,.732),(129.063,1,38,.195,.65),(129.236,0,36,.117,.989),
           (129.603,4,36,.088,.88),(129.797,1,30,.083,.684),(129.96,0,28,.17,.978),
           (130.17,1,30,.145,.71),(130.339,2,32,.148,.791),(130.515,3,34,.107,.78),
           (130.697,4,37,.118,.943),(130.879,1,36,.133,.729),(131.073,2,39,.211,.936),
           (131.282,3,42,.193,.695),(131.429,4,46,.206,.99),(131.429,0,39,.204,.926),
           (125.206,1,37,.059,.84),(125.57,1,34,.159,.769),
           (126.309,2,30,.214,.88),(127.039,3,30,.162,.8),
           (128.5,2,40,.202,.882),(129.236,3,40,.118,.832),
           (129.603,0,30,.057,.801),(129.96,2,31,.119,.826),(129.96,4,33,.16,.87),
           (131.429,2,41,.18,.88)]
    return [(round(t*48.)/48.,int(i),int(x),d,w) for t,i,x,d,w in a]

def at(q,t):
    j=int(np.clip(np.searchsorted(q[:,0],t)-1,0,len(q)-2))
    l,a,b,r=q[max(j-1,0)],q[j],q[j+1],q[min(len(q)-1,j+2)]
    d=b[0]-a[0]
    f=np.clip((t-a[0])/d,0,1)
    return (lerp(a,b,f*f*(3.-2.*f))+f*(1-f)*d*((1-f)*(b-l)/(b[0]-l[0])-f*(r-a)/(r[0]-a[0])))[1:]

def crossing(t,left):
    if left:return 0.
    return S(127.435,127.696,t)*S(128.017,127.795,t)

@lru_cache(None)
def landing_paths(left):
    # Fit the five streams together, pinning only keys under pressure. The
    # elastic projection keeps neighbours in order even during a wide leap.
    sign=-1 if left else 1
    grid=124.+np.arange(8*192+1)/192.
    q=np.array([at(LOW if left else HIGH,t-.024) for t in grid])
    bank=q[:,2]
    gate=np.array([crossing(t,left) for t in grid])
    home=sign*q[:,0,None]+np.array([-2.38,-.91,.083,1.17,2.24])*q[:,4,None]+bank[:,None]*.369
    home[:,0]+=gate*1.734
    x=home.copy()
    pinned=np.zeros_like(x,dtype=bool)
    for tick,i,k,d,v in cues(left):
        sel=(grid>=tick-.044)&(grid<=tick+d+.047)
        assert not pinned[sel,i].any()
        pinned[sel,i]=True
        x[sel,i]=sign*k
    pin=x.copy()
    # On a thumb pass the thumb can move laterally under the other four.
    gap=np.ones_like(x[:,:4])*.798
    gap[:,0]=.65-4.52*gate
    for n in range(99):
        y=x.copy()
        for d in (3,6,10):
            y[d:-d]+=((x[2*d:]+x[:-2*d])*.5-x[d:-d])*.325
        x=np.where(pinned,pin,lerp(y,home,.032))
        for j in (0,2,1,3,2,0):
            v=np.maximum(0.,gap[:,j]-x[:,j+1]+x[:,j])
            x[:,j]-=v*(~pinned[:,j])*np.where(pinned[:,j+1],1.,.5)
            x[:,j+1]+=v*(~pinned[:,j+1])*np.where(pinned[:,j],1.,.5)
    x*=sign
    return x

def positions(left,t):
    v=landing_paths(bool(left))
    t=np.clip((t-124.)*192,0,len(v)-1.00001)
    k=int(t)
    return lerp(v[k],v[k+1],t-k)

def solo(t,left=False):
    sh=LOW if left else HIGH
    sign=-1. if left else 1.
    center,h,bank,yaw,spread=at(sh,t)
    leader=at(sh,t+.061)[0]
    spots=positions(left,t)
    flex=np.zeros(5);touch=np.zeros(5);pre=np.zeros(5);release=np.zeros(5)
    extra=.0
    for tick,i,k,d,v in cues(left):
        u=t-tick
        if u<-.234 or u>d+.31:continue
        pre[i]=max(pre[i],S(-.216,-.114,u)*S(-.032,-.114,u))
        release[i]=max(release[i],S(d-.013,d+.105,u)*S(d+.297,d+.105,u))
        flex[i]=max(flex[i],v*S(-.038,0.,u)*S(d+.042,d,u))
        touch[i]=max(touch[i],S(-.086,-.037,u)*S(d+.121,d+.042,u))
        extra+=v*S(-.1,.001,u)*S(d+.221,.004,u)
    # A rebound follows the pressure through the palm. A finger may still be
    # planted while the wrist is already carrying the other four to the next shape.
    lift=0.
    for k,(pulse,_,_,_) in enumerate(anchors):
        u=t-pulse
        reach=.014 if left else (.019 if k in (1,2,5,7,9) else .009)
        lift+=reach*S(-.211,-.105,u)*S(-.001,-.114,u)
        lift+=reach*.84*S(.024,.138,u)*S(.334,.136,u)
    h=h*.0107+lift
    base=TOP+.054+h-.0041*min(1.9,extra)
    # While a far finger is held the hand pivots around its pad.
    if np.sum(touch)>.001:
        point=spots-sign*np.array([-2.38,-.91,.083,1.17,2.24])*spread
        pivot=np.sum(point*touch)/np.sum(touch)
        center+=.563*np.clip(pivot-center,-3.,3.)*max(touch)
    K=V(xkey(center),base,.205+.014*h+.006*cos(5.87*t+sign))
    W0=V(xkey(center+.402*(leader-center))+.014*sign+.053*yaw,
         TOP+.044+h*1.38+.011*abs(bank)-.006*min(1.,extra),.272+.264*h+.013*cos(4.3*t))
    gate=crossing(t,left)
    paths=[]
    for i in range(5):
        d=i-2.21
        arm=sign*d
        r=(.00935,.00824,.00814,.00789,.00706)[i]
        z=(.154,.121,.108,.119,.134)[i]+.0036*cos(t*5.38+i)+.003*gate*(i==0)
        curl=.0175*pre[i]+.0234*release[i]
        quiet=.0097+.003*cos(i*3.4+t*7.)+.005*abs(bank)
        if i==0:curl*=1.-.82*gate
        y=TOP+(quiet+.86*h+curl+.0039*bank*d)*(1.-touch[i])-DIP*flex[i]*(z+.063)/.2255
        tip=V(xkey(spots[i]),y+r,z)
        compact=S(129.18,129.564,t)*S(131.633,131.16,t)
        shoulder=K.copy()
        shoulder[2]-=.012*compact
        z=lerp(z,(.151,.127,.117,.124,.144)[i],compact)
        tip[2]=z
        if i==0:
            A=shoulder+V(-.025*sign,-.01+.002*bank-.008*gate,.032)
            B=lerp(A,tip,.63)+V(-.009*sign*(1.-gate),.003+.011*(1.-touch[i])-.015*gate,.003+.011*gate)
            C=lerp(B,tip,.578)+V(-.0016*sign,.0024,.0)
        else:
            A=shoulder+V(.0202*arm,.0082*bank*d+.003*cos(i),-.013+.012*(i==4)+.005*d*d+.017*yaw*arm)
            chord=tip-A
            reach=min(1.,np.linalg.norm(chord)/.114)
            B=A+chord*.477+V(-sign*.0037*bank,.033-.017*reach+.017*(1.-touch[i])+.43*curl,-.019+.009*reach)
            C=lerp(B,tip,.569)+V(.0013*arm,.0041+.007*touch[i],-.0049-.0066*touch[i])
        # Do not turn a relocation into a stretched finger. Curl spare
        # fingers toward the moving knuckle while keeping planted tips fixed.
        A[0]=lerp(A[0],tip[0],compact*(.18 if i else .29))
        if i==0:
            B=lerp(A,tip,.63)+V(-.009*sign*(1.-gate),.003+.011*(1.-touch[i])-.015*gate,.003+.011*gate)
            C=lerp(B,tip,.578)+V(-.0016*sign,.0024,.0)
        end=tip-unit(C-tip)*r
        paths.append(smooth(8,6)@np.array([A,lerp(A,B,.61),B,lerp(B,C,.46),C,tip,lerp(tip,end,.649),end]))
    return np.array(paths),W0,flex,touch,spots,sign

