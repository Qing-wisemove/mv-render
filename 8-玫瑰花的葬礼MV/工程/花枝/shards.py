"""A cracked mirror above the lake. All the facets use the stock silk pass."""
from functools import lru_cache
import numpy as np
from wind import V, S, seeds, tau
import flora

HEIGHT = 16.
ORIGIN = V(-1.60, HEIGHT, .576)
UP = V(0, 1, 0)


def _faces(s, a, b, c, light, alpha):
    # One paper-thin triangle per strip. End the strip on the base line.
    side = flora.unit(c-b)
    mid = .5*(b+c)
    h = mid-a
    h -= side*np.sum(h*side, axis=1)[:, None]
    end = a+h*1.0001
    P = np.stack((a, mid, end), 1)
    W = np.full((len(a), 3, 2), .00018)
    W[:, 1, 0] = .5*np.linalg.norm(c-b, axis=1)
    A = np.repeat(side[:, None, :], 3, axis=1)
    al = alpha[:, None]*np.array([.93, 1., .93])
    lu = light[:, None]*np.array([.76, 1., .9])
    s.silk.extend(zip(P, W, A, al, lu))


def _glints(s, A, B, normal, gain, t):
    # Only portions of a bevel catch the sky. Each highlight has a blue skirt
    # and a much shorter pearl core, with a tapered end at both sides.
    a,b,c,d,e = seeds(len(A),5137)[0][:5]
    edge = B-A
    tangent = flora.unit(edge)
    view = flora.unit(s.eye-.5*(A+B))
    along = np.sum(view*tangent,axis=1)
    spec = np.exp(-19.*(along+.31*np.sin(t*.78+tau*d))**2)
    k = gain*(.14+.86*spec)
    centre = A+(.19+.62*a+.055*np.sin(t+tau*e))[:,None]*edge
    width = np.minimum(.24,np.linalg.norm(edge,axis=1)*(.07+.14*c))
    # Budget the silk mesh for two hands plus all 338 face triangles.
    pick = np.flatnonzero(b<.46)[:198]
    length = tangent[pick]*width[pick,None]
    P = centre[pick,None,:]+length[:,None,:]*np.array([-1.,0.,1.])[None,:,None]
    W = np.full((len(pick),3,2),.00012)
    W[:,1,:] = (.002+.004*c[pick,None])*np.array([1.,.67])
    across = np.repeat(np.cross(tangent[pick],normal[pick])[:,None,:],3,axis=1)
    alpha = k[pick,None]*np.array([0.,.82,0.])
    light = np.broadcast_to(1.75+.58*a[pick,None],alpha.shape)
    s.silk.extend(zip(P,W,across,alpha,light))
    hot = S(.19,.86,k)*width*.43
    g = flora.lay(s,centre,normal,tangent,2.,hot,5123,.52+.37*spec)
    g[:,10] = flora.code_(.022,.80)
    g[:,11] = 3.


@lru_cache(None)
def _pane():
    # Clip every polygon against its neighbours' perpendicular bisectors.
    i = np.arange(67)
    (a,b,*_), _ = seeds(len(i), 5121)
    phi = i*2.399963 + .46*b
    r = 1.44 + 9.8*(i/66)**1.17 + .51*a
    sites = np.stack((1.18*r*np.cos(phi), r*np.sin(phi)), 1)
    sites[0] = 0.
    cells = []
    for v in sites:
        poly = np.array([[-10.,-7.],[10.,-7.],[10.,7.],[-10.,7.]])
        for other in sites:
            d = (poly-.5*(v+other))@(v-other)
            if np.min(d) >= -1.e-9:continue
            new = []
            for j, x in enumerate(d):
                if (x<0) != (d[j-1]<0):
                    new.append(poly[j]+(poly[j-1]-poly[j])*(x/(x-d[j-1])))
                if x>=0:new.append(poly[j])
            if not new:break
            poly = np.array(new)
        else:
            if len(poly)>=3:cells.append(poly)
    centres, edges, ids, radii = [], [], [], []
    for i, poly in enumerate(cells):
        m = poly.mean(0) if i else np.zeros(2)
        p = poly-m
        q = np.roll(p, -1, axis=0)
        d = np.abs(p[:,0]*q[:,1]-p[:,1]*q[:,0])/np.linalg.norm(p-q,axis=1)
        centres.append(m)
        edges.extend(zip(p,q))
        ids.extend([i]*len(p))
        radii.append(d.min())
    return np.array(centres), np.array(edges), np.array(ids), np.array(radii)


_GLASS = _pane()


def _turn(p, ax, co, si):
    return p*co+np.cross(ax,p)*si+ax*np.sum(ax*p,axis=1)[:,None]*(1-co)


def _echoes(s, C, U, T, N, radius, k, reflection):
    # Paint just the curled lips of the reflected bloom. Slide the crop with
    # the reflected ray, keeping the entire drawing within the face's incircle.
    n = len(C)
    a,b,c = seeds(n,5140)[0][:3]
    q = (np.arange(32)+.5)/32.
    phase = tau*a[:,None]+2.399963*np.arange(32)
    co,si = np.cos(phase),np.sin(phase)
    size = .78+.87*b
    size[0] = .84
    off = .41+.42*c
    off[0] = .02
    ox = off*np.cos(tau*a)+.26*np.sum(reflection*U,axis=1)
    oy = off*np.sin(tau*a)+.26*np.sum(reflection*T,axis=1)
    x = ox[:,None]+size[:,None]*(q**1.24*co)
    y = oy[:,None]+size[:,None]*(q**1.24*si*.86)
    lip = np.minimum((.075+.27*q)*size[:,None],np.maximum(0.,.94-np.hypot(x,y)))
    d = (.001+.004*(1.-q))*radius[:,None]
    P = C[:,None]+radius[:,None,None]*(x[:,:,None]*U[:,None]+y[:,:,None]*T[:,None])
    P += d[:,:,None]*N[:,None]
    way = (co+.32*si)[:,:,None]*T[:,None]-(si-.32*co)[:,:,None]*U[:,None]
    norm = np.repeat(N,32,axis=0)
    bright = k[:,None]*(.21+.22*q)
    g = flora.lay(s,P.reshape(-1,3),norm,way.reshape(-1,3),1.,
                  (lip*radius[:,None]*S(.0,.24,k[:,None])).ravel(),5141,bright.ravel())
    g[:,10] = flora.code_(.26)
    g[:,11] = 3.


def breakwater(s, t):
    m, edges, ix, radius = _GLASS
    n = len(m)
    (a,b,c,d,e,f,*_), (X,Y,Z,_) = seeds(n,5122)
    rho = np.linalg.norm(m,axis=1)
    age = t-.046*rho
    crack = S(-.06,.07,age)
    v = np.maximum(0.,age-.065)
    # A radial impulse, followed by drag. The central shard falls away first.
    run = v-.23*(1.-np.exp(-v/.23))
    outward = flora.unit(np.stack([m[:,0],0*rho,m[:,1]],1))
    outward[0] = [-.89,0.,.456]
    drift = outward*((.43+.88*d)*run/(1+.46*run))[:,None]
    P = ORIGIN+np.stack([m[:,0],-run*(.25+1.02*e)-(.16+.31*f)*v*v,m[:,1]],1)+drift
    P[0,1] = HEIGHT-.25*run[0]-.52*v[0]**2
    axis = flora.unit(np.stack([X,.27*Y,Z],1))
    ang = ((.25+.64*a)*run+.063*np.sin(v*1.84)*crack)[:,None]
    U = _turn(V(1,0,0),axis,np.cos(ang),np.sin(ang))
    N = _turn(UP,axis,np.cos(ang),np.sin(ang))
    T = np.cross(U,N)
    view = flora.unit(s.eye-P)
    cosine = np.sum(view*N,axis=1)
    reflection = 2.*cosine[:,None]*N-view
    # Schlick reflectance of an air/glass interface, IOR 1.51.
    fresnel = .0413+.9587*(1.-np.minimum(1.,np.abs(cosine)))**5
    gleam = np.exp(-42.*(reflection[:,1]+.18*reflection[:,0]-.17)**2)
    close = S(.56,1.28,np.linalg.norm(s.eye-P,axis=1))
    near = S(.05,1.4,P[:,1])
    k = near*close
    pts = P[ix,None,:]+(edges[:,:,0,None]*U[ix,None,:]+edges[:,:,1,None]*T[ix,None,:])
    A,B = pts[:,0],pts[:,1]
    _faces(s,P[ix],A,B,(.33+.68*fresnel+.89*gleam)[ix],
           (k*np.minimum(.67,.011+fresnel*(.91+.74*gleam)))[ix])
    gain = k*crack*(.34+.41*gleam+.36*fresnel+.58*np.exp(-7.*v))
    _glints(s,A,B,N[ix],gain[ix],t)
    echo = k*S(.0,.41,age)*(.33+.27*b+.36*gleam)*S(.015,.31,np.abs(cosine))
    echo[0] = k[0]*(1.-.42*S(0.,1.,t))
    _echoes(s,P,U,T,N,radius,echo,reflection)
    # Three chips leave the first fracture ahead of the current and strike the lake.
    s.sprays = []
    for j in range(3):
        a,z = edges[j,0]
        start = ORIGIN+V(a,0.,z)
        end = V(.39*np.cos(j*2.4),0.,.39*np.sin(j*2.4))
        hit = 3.27+.38*j
        dt = t-hit
        v = np.clip((t-.09)/(hit-.09),0.,1.)
        p = (1.-v)*start+v*end+UP*HEIGHT*v*(1.-v)
        s.hero(p,2.,.036*S(.09,.26,t)*S(.0,-.016,dt),
               (j+5.*t,.54*t,t),.8,5150+j,cupping=.04,metal=0.)
        if dt>=0.:
            s.ring(end[0],end[2],dt,.59)
            s.sprays.append((end,.083,.74,dt,55.+j))


def buried(s):
    (a,b,c,d,e,*_), _ = seeds(7,5199)
    r = .56+2.6*a*a
    C = np.stack([r*np.cos(tau*b),-9.058+.011*d,r*np.sin(tau*b)],1)
    U = np.stack([np.cos(tau*c),0*c,np.sin(tau*c)],1)
    T = np.cross(U,UP)+(.07+.54*e[:,None])*UP
    w = (.033+.107*d*d)[:,None]
    A,B,D = C-w*U,C+.77*w*U,C+w*(T-.57*U)
    N = flora.unit(np.cross(T,U))
    f = 1.-np.abs(np.sum(N*flora.unit(s.eye-C),axis=1))
    _faces(s,A,B,D,.49+.35*e,.045+.37*f**5)
    _glints(s,D,B,N,.33+.36*c,s.t)
