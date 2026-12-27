"""One river for shots 14, 15 and the rewind. Append floats.draw to draw
immediately before water, in both passes. Do not also draw old wet seeds.
Use floats.impacts() for the 8 rings. q['departure_time'] is already mapped.
The steps and deck are separate dry geometry, never part of this population.
Public CPU check: seeds(), water_state(scene_time, rows) -> xyz, radius.
"""
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
import numpy as np

HITS = ((6.85,-3.97,215.28),(7.28,-4.99,215.97),(7.70,-4.01,216.38),
        (8.16,-5.04,216.85),(8.54,-4.14,217.34),(9.47,-5.08,217.75),
        (9.06,-4.08,218.13),(9.98,-4.14,218.52))


def impacts():
    return np.array(HITS, 'f4')


def _ease(u):
    u = np.clip(u, 0., 1.)
    return u*u*(3.-2.*u)


def surge(t):
    h = t-206.5
    return _ease(h/1.5)*(.024*np.sin(1.39*h)+.012*np.sin(2.83*h+.54))


def yaw(t):
    return .009*np.sin(1.12*t+.75)+.004*np.sin(2.03*t-.23)


def path(t):
    """Centreline of approach() and depart(), including the slowdown."""
    back = np.maximum(200.-t, 0.)
    h = np.maximum(t-206.5, 0.)
    u = np.minimum(h/1.5, 1.)
    x = 1.2-.94*np.where(back>1.64, back-.82, back*back/3.28)
    x += 1.2*(np.maximum(h-1.5, 0.)+1.5*(u**3-.5*u**4))
    x -= 2.54*_ease((h-10.4)/5.72)
    return x+surge(t), -6.75+2.2*(_ease(back/4.6)+_ease(h/3.9))


def _current(z):
    return .057+.008*np.sin(.26*z+.8)


def _noise(x, z, seed):
    """Smooth value noise in -1..1."""
    g = np.random.default_rng(seed).uniform(-1.,1.,(256,256))
    i,k = np.floor(x).astype(int),np.floor(z).astype(int)
    u,v = _ease(x-i),_ease(z-k)
    at = lambda a,b: g[a%256,b%256]
    return ((at(i,k)*(1-u)+at(i+1,k)*u)*(1-v)+(at(i,k+1)*(1-u)+at(i+1,k+1)*u)*v)


def _passage(x, z, hit):
    """Bake first contact and transom passage once, never reassign sides.

    Test the actual swept footprint at 48 Hz. The boat turns across the
    channel as it leaves the steps. A centreline offset evaluated just at
    the bow misses this sideways encounter. Reject seeds under the planks
    at authoring time, not by a run-time visibility or size mask.
    """
    speed = _current(z)
    start = np.full(len(x), 500.)
    stern = start.copy()
    closest = np.full(len(x), 30.)
    side = np.zeros(len(x))
    room = np.full(len(x), .36)
    valid = np.ones(len(x), bool)
    idx = np.flatnonzero((x > -12.) & (x < 20.) & (z < -2.7))
    X,Z,H,V = x[idx],z[idx],hit[idx],speed[idx]
    ts = np.arange(190.*48, 219.*48+1)/48.
    bx,bz = path(ts)
    # The still interval contains no new displacement. Keep testing
    # clearance there as the current continues under the stationary hull.
    for t,u,v in zip(ts,bx,bz):
        angle = yaw(t)
        a,b = X+(t-H)*V-u,Z-v
        dx = a*np.cos(angle)-b*np.sin(angle)
        dz = b*np.cos(angle)+a*np.sin(angle)
        near = (t>=H) & (np.abs(dx)<=3.12) & (np.abs(dz)<1.8)
        local = np.flatnonzero(near)
        j = idx[local]
        d = np.abs(dz[local])
        closest[j] = np.minimum(closest[j],d)
        if not 200. <= t < 206.5:
            first = start[j]>t
            start[j[first]] = t
            side[j[first]] = np.sign(dz[local[first]])
        # With no forward motion the current may carry a newly touched
        # petal back past the bow. Limit the one impulse by the smallest
        # available clearance up to its end, including this turn of tide.
        active = np.flatnonzero((start[idx]<t) & (start[idx]+1.5>=t))
        moving = idx[active]
        fraction = _ease((t-start[moving])/1.5)
        lateral = 1.8-side[moving]*dz[active]
        forward = (3.12-dx[active])/max(.001,abs(np.sin(angle)))
        room[moving] = np.minimum(room[moving],np.minimum(lateral,forward)/fraction)
        passed = idx[(dx < -3.12) & (t>=H)]
        passed = passed[(start[passed]<t) & (stern[passed]>t)]
        stern[passed] = t
    # Allow space for the entire impulse, including a turn away from a
    # bank. No further lateral force outside the 1.8 m footprint.
    room = np.minimum(room, np.where(side<0., z+7.77, 1.))
    # The last second of forward motion is shown again at twice the
    # speed. Reserve headroom for that screening as well as scene time.
    room = np.minimum(room, .36-.178*_ease((start-214.)/1.4))
    gain = _ease((1.8-closest)/1.15)
    push = side*np.maximum(room,0.)*gain
    push[stern-start<1.5] = 0.
    valid &= closest >= .78
    return valid, np.column_stack((start,push,stern,gain))


def _tips():
    # Pick only shoots actually drawn by the film's orchard.
    import film3_f as F
    _,flowers,ends,mask = F.grove_data(SimpleNamespace())
    ids = np.random.default_rng(7).permutation(len(flowers))[:len(ends)]
    return ends[mask[ids] & (ends[:,1]>2.45)]


def _launch(r, x, z, hit):
    """Flights in loose groups from actual crowns, not columns above hits."""
    tips = _tips()
    source = np.empty((len(x),4))
    bins = np.floor((x+r.normal(0.,1.35,len(x)))/2.)*2+(z>1.)
    for k in np.unique(bins):
        m = bins==k
        near = (tips[:,0]-k)**2+.55*(tips[:,2]-np.median(z[m]))**2
        source[m,:3] = tips[r.choice(np.argpartition(near,96)[:96],m.sum())]
    reach = np.hypot(x-source[:,0],z-source[:,2])
    duration = 2.1+.18*reach+r.uniform(.1,1.7,len(x))
    earliest = np.where(hit<204.,194.66, np.where(hit<210.,202.95,206.56))
    source[:,3] = np.maximum(earliest+r.uniform(0.,.42,len(x)),hit-duration)
    return source


@lru_cache(maxsize=1)
def seeds():
    """Immutable rows: landing x,z,time,radius | source xyz,time |
    first push, signed distance, stern time, strength | phase,rate,two dyes.
    Air and water use the very same row and the very same radius.
    """
    r = np.random.default_rng(306215)
    # Drifts drawn out by the current: many along the banks, few in the open
    # river, ragged and full of holes. The way of the boat has no edge, the
    # petals only get rarer towards it. Density is decided here, once.
    n = 1150000
    x = r.uniform(-16.,40.,n)
    z = r.uniform(-7.72,11.44,n)
    wx = x+1.1*_noise(x/2.9+7.,z/1.3,11)
    wz = z+.55*_noise(x/2.1,z/1.1+3.,12)
    raft = .80*_noise(wx/4.6,wz/1.15,13)+.50*_noise(wx/1.6,wz/.50,14)+.30*_noise(x/.60,z/.25,15)
    bank = np.exp(-np.maximum(z+7.72,0.)/1.15)+np.exp(-np.maximum(11.44-z,0.)/.95)
    near = _ease((z-.2)/3.)*_ease((10.6-z)/1.2)          # the water in front of the lens
    level = .17-.42*np.minimum(bank,1.)+.10*near
    body = _ease((raft-level)/.62)
    way = np.interp(x,[-14.,-9.,-4.,-1.,1.2,3.4,6.5,40.],[-4.55,-4.6,-5.2,-6.2,-6.75,-5.6,-4.55,-4.55])
    calm = _ease((np.abs(z-way)+.75*_noise(x/1.4,z/.8,16)-.85)/2.3)
    keep = r.random(n) < (.0060+.36*body**1.35*(.35+.65*r.random(n)))*(.05+.95*calm)
    x,z = x[keep],z[keep]
    # Most are already wet; some join after the gust and some much later.
    # The eight isolated impacts are retained at their original coordinates.
    hit = np.full(len(x),190.)
    cluster = .5+.5*np.sin(.73*x+.54*z)
    u = r.random(len(x))
    early = (u<.048) & ((z<-5.9)|(z>5.))
    late = (u>.990) & (x>-5.) & (x<22.)
    hit[early] = 197.25+1.43*cluster[early]+r.uniform(0.,1.9,early.sum())
    hit[late] = 215.6+3.1*cluster[late]+r.normal(0.,.68,late.sum())
    # A few stragglers at the steps. No new cohort at a camera cut.
    tail = (u<.0012) & (abs(x)<9.) & (z<0.)
    hit[tail] = r.uniform(206.15,210.42,tail.sum())
    # Wet positions refer to the initial epoch, flight positions to contact.
    x = np.r_[np.array(HITS)[:,0],x]
    z = np.r_[np.array(HITS)[:,1],z]
    hit = np.r_[np.array(HITS)[:,2],hit]
    valid,events = _passage(x,z,hit)
    assert valid[:len(HITS)].all()
    x,z,hit,events = x[valid],z[valid],hit[valid],events[valid]
    src = np.zeros((len(x),4))
    fly = hit>190.
    src[fly] = _launch(r,x[fly],z[fly],hit[fly])
    radius = r.uniform(.023,.045,len(x))
    radius[:len(HITS)] = .054
    rows = np.column_stack((x,z,hit,radius,src,events,r.random((len(x),4)))).astype('f4')
    rows.setflags(write=False)
    return rows


def water_state(t, rows=None):
    """CPU counterpart of the wet part of floats.glsl. Select t >= rows[:,2]."""
    a = (seeds() if rows is None else rows).astype(float,copy=False)
    x,z,hit,radius = a[:,:4].T
    start,push,stern,gain = a[:,8:12].T
    phase = 6.283185*a[:,12]
    age = np.maximum(t-hit,0.)
    # Spread the 16 cm entrainment over the long decay. Even during the
    # 2x rewind a fully entrained petal stays close to an untouched one.
    duration = np.where(stern>=206.5,17.,9.6)
    u = np.clip((t-stern)/duration,0.,1.)
    arc = np.sin(np.pi*u)**2
    pull = gain*(.16*_ease(u)+.006*arc*np.sin(6.283185*u))
    X = x+age*_current(z)+pull
    Z = z+push*_ease((t-start)/1.5)+.009*gain*arc*np.sin(6.283185*u+phase)
    wake = gain*np.exp(-.67*np.abs(t-stern))
    # The moored shot at 232 has no future departure to anticipate.
    wake *= np.where(stern>=206.5,_ease((t-stern)/.24),1.)
    Y = .005+(.001+.0016*wake)*np.sin(2.3*age+phase)
    return np.column_stack((X,Y,Z,radius))


def draw(s,cm,VP,eye,t,q):
    """Stage draw hook, identical for mirror and main, forward or reverse."""
    if not hasattr(s,'river_floats'):
        import film3_e as E
        vs = Path(__file__).with_name('floats.glsl').read_text(encoding='utf8')
        pr = s.c.program(vertex_shader=vs,fragment_shader=E.PETF)
        rows = seeds()
        buf = s.c.buffer(rows.tobytes())
        va = s.c.vertex_array(pr,[(buf,'4f 4f 4f 4f/i','rest','source','eventData','pigment')])
        s.river_floats = pr,va,len(rows)
    pr,va,count = s.river_floats
    s.put(pr,**cm,SM=3,sceneTime=float(q.get('departure_time',t)))
    import moderngl as mg
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=count)
