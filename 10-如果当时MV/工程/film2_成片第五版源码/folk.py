"""folk.py : the two of them and the passers-by, as brush gestures. Units: one head = 1, feet at 0, y up; f(x, y) puts a point on the sheet"""
import numpy as np, sys, cv2; sys.path.insert(0, 'film2'); from brush import *
class At:
    def __init__(s, o, h, flip=1, rot=0.): s.o, s.h, s.k, s.c, s.n = np.asarray(o, float), h, flip, np.cos(rot), np.sin(rot)
    def __call__(s, L):
        L = np.asarray(L, float); x, y = L[:, 0]*s.k, L[:, 1]; q = np.stack([s.o[0]+s.h*(x*s.c-y*s.n), s.o[1]-s.h*(x*s.n+y*s.c)], 1); return np.concatenate([q, L[:, 2:3]*s.h], 1) if L.shape[1] > 2 else q
def hand(S, f, p, a, L=.52, seed=1):
    """p the wrist, a the direction it opens to; four fingers held together, the thumb a little apart"""
    c, n = np.cos(a), np.sin(a); T = lambda Q: f([[p[0]+x*c-y*n, p[1]+x*n+y*c, *r] for x, y, *r in Q]); k = L/.52
    S.pour(T([(0, .075*k), (.16*k, .10*k), (.34*k, .075*k), (.52*k, .02*k), (.50*k, -.02*k), (.30*k, -.055*k), (.14*k, -.085*k), (0, -.065*k)]), ink=.16, pale=.03, dirv=(0, 1), torn=.006, unit=f.h, clouds=.2, rim=.30, wet=0, seed=seed)
    S.stroke(T([(.08*k, .08*k, .022*k), (.20*k, .16*k, .024*k), (.31*k, .19*k, .010*k)]), ink=.26, dry=(0, .2), press=(.8, 1, .4), rough=.05, rim=.12, seed=seed+1)
    S.stroke(T([(.26*k, .015*k, .007), (.46*k, .005*k, .006)]), ink=.40, dry=(0, .4), press=(.3, 1, .2), rough=.05, rim=0, seed=seed+2)
def head(S, f, p, tilt=0., who='he', ink=1., seed=5, gaze=0):
    """profile turned to +x. p = the chin, tilt back is positive"""
    c, n = np.cos(tilt), np.sin(tilt); T = lambda L: f([[p[0]+x*c-y*n, p[1]+x*n+y*c, *r] for x, y, *r in L]); st = lambda L, **k: S.stroke(T(L), seed=seed+len(L), **k); h = f.h
    fem = who != 'he'
    if fem:
        st([(.315, .70, .007), (.325, .59, .008), (.302, .505, .007), (.340, .415, .009), (.342, .390, .008), (.303, .350, .006), (.318, .295, .007), (.300, .245, .005), (.298, .185, .008), (.235, .095, .010), (.11, .055, .010), (-.03, .14, .006)], ink=.34*ink, dry=(0, .35), press=(.3, .9, .6, 1, .6, .7, 1, .2), rough=.05, rim=0)
        st([(.272, .478, .010), (.215, .512, .017), (.135, .490, .013), (.095, .470, .005)], ink=.66*ink, dry=(0, .3), press=(.4, 1, .8, .3), rough=.05, rim=0); st([(.305, .268, .007), (.255, .262, .008), (.205, .292, .004)], ink=.50*ink, dry=(0, .3), press=(.7, 1, .3), rough=.05, rim=0)
        S.pour(T([(.10, .36), (.17, .40), (.22, .36), (.17, .31)]), ink=.07, pale=.03, torn=.004, unit=h, clouds=.2, rim=0, wet=.3, seed=seed+77, col=None)
    else:
        st([(.315, .70, .008), (.335, .58, .009), (.318, .505, .008), (.362, .405, .010), (.366, .376, .009), (.325, .335, .007), (.340, .275, .008), (.322, .225, .006), (.322, .15, .009), (.27, .055, .011), (.13, .01, .011), (-.03, .10, .007)], ink=.40*ink, dry=(0, .35), press=(.3, .9, .7, 1, .6, .8, 1, .2), rough=.05, rim=0)
        st([(.285, .505, .012), (.215, .508, .016), (.14, .466, .009)], ink=.60*ink, dry=(0, .3), press=(.5, 1, .3), rough=.05, rim=0)
    if who == 'he':
        S.pour(T([(.33, .70), (.35, .86), (.24, 1.05), (0, 1.14), (-.28, 1.08), (-.46, .86), (-.47, .56), (-.38, .30), (-.27, .20), (-.20, .36), (-.13, .52), (-.02, .44), (.02, .62), (.16, .74), (.25, .66)]), ink=1.1*ink, pale=.75*ink, dirv=(-.4, .8), torn=.035, unit=h, clouds=.5, rim=.1, wet=.1, seed=seed)
        for L in ([(-.05, 1.08, .05), (.22, .98, .06), (.36, .78, .045), (.37, .58, .012)], [(-.1, 1.0, .05), (.12, .86, .05), (.24, .66, .015)], [(-.3, .8, .05), (-.42, .45, .05), (-.36, .12, .012)], [(-.2, 1.10, .03), (-.42, 1.16, .02), (-.56, 1.10, .006)]): st(L, ink=1.1*ink, dry=(0, .55), press=(.6, 1, .8, .25), rough=.12)
    else:
        S.pour(T([(.33, .72), (.35, .88), (.22, 1.06), (-.04, 1.13), (-.32, 1.05), (-.47, .80), (-.44, .55), (-.30, .40), (-.16, .34), (-.08, .50), (.05, .64), (.20, .70)]), ink=1.1*ink, pale=.78*ink, dirv=(-.4, .8), torn=.03, unit=h, clouds=.5, rim=.1, wet=.1, seed=seed)
        for L in ([(0, 1.05, .05), (.26, .95, .05), (.36, .76, .035), (.355, .62, .010)], [(-.02, .70, .045), (-.05, .42, .045), (-.06, .08, .028), (.02, -.28, .008)], [(-.22, .60, .05), (-.20, .25, .045), (-.26, -.15, .02)]): st(L, ink=1.1*ink, dry=(0, .5), press=(.6, 1, .8, .25), rough=.12)
    return T
def he_stand(S, o, h, flip=1, seed=3, arm=0.):
    """alone on the boards, one sleeve held out to nobody"""
    f = At(o, h, flip); st = lambda L, **k: S.stroke(f(L), **k)
    S.pour(f([(-.18, 6.30), (-.62, 5.85), (-.86, 4.9), (-.95, 3.6), (-1.15, 2.0), (-1.45, .45), (-.75, .16), (.1, .30), (.95, .12), (.80, 1.6), (.62, 3.2), (.60, 4.5), (.55, 5.6), (.28, 6.25)]), ink=.55, pale=.06, dirv=(-.7, .9), torn=.05, unit=h, clouds=.55, rim=.16, wet=.4, seed=seed)
    st([(-.10, 6.28, .20), (-.52, 5.7, .34), (-.66, 4.4, .36), (-.82, 2.8, .44), (-1.12, 1.2, .50), (-1.45, .12, .40)], ink=1.15, pale=.35, side=1, dry=(0, .52), press=(.5, 1, 1, 1.05, 1, .75), rough=.12, seed=seed+1)
    st([(.30, 6.1, .10), (.42, 5.2, .16), (.40, 3.9, .15), (.60, 2.2, .20), (.92, .25, .24)], ink=.75, pale=.12, side=-1, dry=(.05, .75), press=(.4, 1, .8, 1, .6), rough=.14, seed=seed+2)
    st([(-.35, 3.4, .16), (-.22, 2.2, .20), (-.32, .5, .22)], ink=.60, pale=.15, dry=(.25, .85), press=(.3, 1, .7), rough=.15, seed=seed+3)
    S.pour(f([(-1.0, 1.7), (-1.55, .9), (-2.15, .35), (-1.75, -.05), (-.9, -.05), (-.1, .12), (.35, .55), (-.2, 1.1), (-.55, 1.8)]), ink=1.0, pale=.30, dirv=(-.8, .5), torn=.16, unit=h, clouds=.7, rim=.25, wet=.8, seed=seed+40); S.spray(f([(-1.6, .5)])[0], (-1*flip, -.35), n=46, reach=1.5*h, size=.04*h, spread=.7, seed=seed+41)
    # the sleeve
    S.pour(f([(.02, 5.95), (.75, 5.72), (1.55, 5.62), (2.25, 5.72), (2.42, 5.30), (2.30, 4.35), (2.05, 3.30), (1.78, 3.55), (1.45, 4.30), (.85, 4.80), (.20, 5.05)]), ink=.90, pale=.10, dirv=(.45, .9), torn=.05, unit=h, clouds=.6, rim=.2, wet=.45, seed=seed+4)
    st([(-.10, 5.95, .16), (.70, 5.62, .20), (1.55, 5.50, .18), (2.32, 5.66, .12)], ink=1.1, pale=.4, side=-1, dry=(0, .35), press=(.5, 1, .9, .5), rough=.10, seed=seed+5)
    st([(2.36, 5.45, .10), (2.38, 4.5, .17), (2.10, 3.35, .15), (1.95, 2.85, .06)], ink=1.05, pale=.35, side=1, dry=(0, .7), press=(.6, 1, .9, .3), rough=.14, seed=seed+6)
    # hand: palm and a few fingers, turned up
    hand(S, f, (2.38, 5.52), .16, .60, seed+7)
    st([(-.62, 4.28, .10), (0, 4.12, .13), (.60, 4.22, .10)], ink=1.2, dry=(0, .3), press=(.7, 1, .8), rough=.10, seed=seed+8)
    st([(-.16, 6.38, .07), (.12, 6.10, .085), (.30, 5.55, .05)], ink=1.1, dry=(0, .4), press=(.5, 1, .4), seed=seed+9)
    st([(-.02, 6.42, .10), (-.05, 6.20, .12)], ink=.10, dry=(0, .1), press=(1, 1), rim=.05, seed=seed+10)
    head(S, f, (.03, 6.33), tilt=.08, who='he', seed=seed+11)
    for x in (-.35, .45): st([(x-.1, .14, .07), (x+.18, .08, .09), (x+.46, .06, .05)], ink=1.15, dry=(0, .3), press=(.7, 1, .4), seed=seed+20)
def he_run(S, o, h, flip=1, seed=8):
    """flat out against the stream: everything loose is still where he was"""
    f = At(o, h, flip); st = lambda L, **k: S.stroke(f(L), **k)
    # skirts of the robe, torn backwards
    S.pour(f([(.35, 4.35), (.55, 3.6), (.10, 3.0), (-.7, 2.75), (-1.7, 2.75), (-2.9, 3.05), (-4.0, 2.9), (-3.1, 3.55), (-2.0, 3.75), (-1.0, 4.0), (-.25, 4.45)]), ink=.80, pale=.12, dirv=(-1, .3), torn=.09, unit=h, clouds=.6, rim=.2, wet=.6, seed=seed)
    st([(.10, 4.2, .22), (-.9, 3.75, .32), (-2.1, 3.55, .30), (-3.4, 3.75, .22), (-4.6, 3.55, .10)], ink=1.1, pale=.3, side=1, dry=(0, .85), press=(.6, 1, 1, .9, .6), rough=.13, seed=seed+1)
    st([(.30, 3.8, .18), (-.6, 3.05, .28), (-1.8, 2.70, .26), (-3.3, 2.45, .20), (-4.3, 2.05, .08)], ink=1.0, pale=.25, side=-1, dry=(.05, .95), press=(.6, 1, 1, .9, .6), rough=.14, seed=seed+2)
    # legs: back one kicked up, front one reaching
    st([(.10, 3.7, .24), (-.18, 2.95, .25), (-.42, 2.28, .20), (-.62, 1.98, .17), (-.95, 1.92, .16), (-1.65, 2.12, .13), (-2.20, 2.30, .085)], ink=1.15, pale=.8, dry=(0, .35), press=(.8, 1, 1, 1, .8), rough=.08, seed=seed+3)
    st([(-2.20, 2.24, .07), (-2.46, 2.34, .10), (-2.62, 2.66, .055)], ink=1.2, dry=(0, .3), press=(.8, 1, .5), seed=seed+4)
    st([(.30, 3.75, .26), (.90, 3.36, .25), (1.38, 3.02, .20), (1.56, 2.72, .17), (1.52, 2.05, .15), (1.60, 1.20, .10)], ink=1.15, pale=.75, side=-1, dry=(0, .35), press=(.8, 1, 1, 1, .8), rough=.08, seed=seed+5)
    st([(1.56, 1.16, .07), (1.80, 1.02, .10), (2.12, 1.16, .045)], ink=1.2, dry=(0, .3), press=(.8, 1, .5), seed=seed+6)
    # trunk, leaning in
    S.pour(f([(.72, 6.10), (.35, 5.75), (-.02, 4.95), (-.22, 4.10), (.25, 3.75), (.66, 3.95), (.92, 4.7), (1.18, 5.5), (1.12, 6.0)]), ink=.7, pale=.10, dirv=(-.8, .5), torn=.045, unit=h, clouds=.5, rim=.2, wet=.3, seed=seed+7)
    st([(.80, 6.05, .13), (.32, 5.45, .24), (.05, 4.65, .24), (-.02, 3.9, .18)], ink=1.15, pale=.35, side=1, dry=(0, .4), press=(.5, 1, 1, .7), rough=.10, seed=seed+8)
    # far arm forward, near arm thrown back with its sleeve
    st([(1.02, 5.65, .16), (1.55, 5.02, .20), (2.05, 5.05, .17), (2.42, 5.42, .10)], ink=.85, pale=.25, side=1, dry=(0, .5), press=(.6, 1, .9, .6), rough=.10, seed=seed+9)
    hand(S, f, (2.42, 5.36), .95, .50, seed+10)
    st([(.62, 5.65, .18), (-.10, 5.15, .25), (-.72, 4.95, .24), (-1.7, 5.25, .22), (-2.9, 5.10, .10)], ink=1.15, pale=.3, side=1, dry=(0, .9), press=(.6, 1, 1, .95, .6), rough=.13, seed=seed+11)
    st([(-.60, 4.75, .14), (-1.4, 4.72, .20), (-2.3, 4.45, .08)], ink=.7, pale=.2, side=-1, dry=(.1, .95), press=(.5, 1, .5), rough=.15, seed=seed+12)
    st([(-.12, 4.18, .09), (.35, 4.10, .12), (.80, 4.32, .08)], ink=1.2, dry=(0, .3), press=(.7, 1, .7), seed=seed+13)
    st([(-.05, 4.2, .05), (-.9, 4.45, .05), (-1.9, 4.25, .03)], ink=1.1, dry=(0, .7), press=(.8, 1, .4), seed=seed+14)
    st([(1.0, 6.18, .10), (.94, 5.95, .12)], ink=.10, dry=(0, .1), press=(1, 1), rim=.05, seed=seed+15)
    st([(.74, 6.12, .07), (1.00, 5.82, .08), (1.02, 5.35, .04)], ink=1.1, dry=(0, .4), press=(.5, 1, .4), seed=seed+30)
    head(S, f, (1.10, 6.05), tilt=-.12, who='he', seed=seed+16)
    S.pour(f([(-1.6, 3.3), (-2.4, 3.75), (-3.3, 3.45), (-3.9, 2.9), (-3.2, 2.45), (-2.2, 2.55)]), ink=1.0, pale=.25, dirv=(-.6, .6), torn=.20, unit=h, clouds=.7, rim=.25, wet=.9, seed=seed+40)
    S.spray(f([(-2.2, 2.9)])[0], (-1*flip, -.12), n=90, reach=3.0*h, size=.045*h, spread=.35, seed=seed+17); S.spray(f([(-2.0, .2)])[0], (-1*flip, -.6), n=40, reach=1.6*h, size=.04*h, spread=.6, seed=seed+18)
def she_lean(S, o, h, flip=1, seed=12):
    """leaning out on one foot, head on one side, the ribbon a beat behind"""
    f = At(o, h, flip); st = lambda L, **k: S.stroke(f(L), **k)
    S.pour(f([(-.35, 3.95), (-.75, 2.9), (-1.35, 1.5), (-1.95, .35), (-1.1, .12), (-.2, .28), (.6, .10), (.62, 1.5), (.60, 2.9), (.62, 3.95)]), ink=.75, pale=.10, dirv=(-.8, .8), torn=.05, unit=h, clouds=.55, rim=.18, wet=.4, seed=seed)
    st([(-.22, 3.95, .14), (-.62, 2.9, .26), (-1.10, 1.7, .36), (-1.75, .30, .34)], ink=1.1, pale=.25, side=1, dry=(0, .7), press=(.5, 1, 1.05, .8), rough=.12, seed=seed+1)
    st([(.42, 3.9, .12), (.42, 2.6, .18), (.36, 1.3, .22), (.42, .15, .20)], ink=.65, pale=.12, side=-1, dry=(.05, .85), press=(.5, 1, 1, .6), rough=.14, seed=seed+2)
    st([(.05, 3.8, .10), (-.15, 2.3, .13), (-.45, .6, .12)], ink=.45, pale=.12, dry=(.2, .9), press=(.4, 1, .6), rough=.15, seed=seed+3)
    S.pour(f([(-1.0, 1.9), (-1.75, 1.0), (-2.3, .35), (-1.6, -.05), (-.7, .05), (-.35, .8)]), ink=.85, pale=.15, dirv=(-.8, .6), torn=.16, unit=h, clouds=.7, rim=.25, wet=.8, seed=seed+40)
    # jacket: pale, almost paper
    S.pour(f([(.50, 6.02), (.05, 5.80), (-.22, 5.0), (-.32, 4.1), (.15, 3.82), (.62, 3.95), (.88, 4.9), (1.10, 5.65), (.92, 6.00)]), ink=.26, pale=.03, dirv=(-.7, .7), torn=.035, unit=h, clouds=.5, rim=.22, wet=.2, seed=seed+4)
    st([(.62, 6.05, .055), (.62, 5.4, .06), (.28, 4.7, .06), (.10, 4.2, .04)], ink=1.05, dry=(0, .4), press=(.6, 1, 1, .4), seed=seed+5)
    st([(.90, 5.95, .05), (.72, 5.35, .05), (.55, 5.10, .02)], ink=.9, dry=(0, .4), press=(.6, 1, .4), seed=seed+6)
    st([(-.34, 4.02, .11), (.15, 3.86, .14), (.66, 3.98, .10)], ink=1.2, dry=(0, .3), press=(.8, 1, .8), seed=seed+7)
    st([(.50, 3.95, .05), (.62, 3.1, .055), (.50, 2.2, .045), (.60, 1.5, .02)], ink=1.0, dry=(0, .6), press=(.7, 1, .9, .3), seed=seed+8)
    # near arm behind her back, sleeve falling; far arm reaching out for the pole
    S.pour(f([(.12, 5.80), (-.40, 5.35), (-.82, 4.6), (-1.05, 3.6), (-1.25, 2.75), (-.75, 2.65), (-.42, 3.3), (-.18, 4.1), (.15, 4.9)]), ink=.55, pale=.04, dirv=(-.3, 1), torn=.045, unit=h, clouds=.55, rim=.22, wet=.35, seed=seed+9)
    st([(.05, 5.72, .06), (-.52, 5.1, .09), (-.90, 4.1, .10), (-1.18, 2.95, .08)], ink=1.0, pale=.4, dry=(0, .6), press=(.6, 1, 1, .5), rough=.12, seed=seed+10)
    S.pour(f([(.95, 5.75), (1.55, 5.60), (2.15, 5.75), (2.28, 5.45), (2.05, 4.6), (1.80, 3.95), (1.55, 4.4), (1.20, 4.95), (.92, 5.10)]), ink=.45, pale=.03, dirv=(.4, 1), torn=.045, unit=h, clouds=.55, rim=.24, wet=.35, seed=seed+11)
    st([(2.24, 5.62, .05), (2.18, 4.9, .08), (1.88, 4.05, .06)], ink=.95, dry=(0, .6), press=(.6, 1, .5), rough=.12, seed=seed+12)
    hand(S, f, (2.22, 5.60), .42, .48, seed+13)
    st([(.86, 6.20, .080), (.78, 5.98, .09)], ink=.08, dry=(0, .1), press=(1, 1), rim=.05, seed=seed+14)
    T = head(S, f, (.99, 6.05), tilt=-.34, who='she', seed=seed+15)
    # pony tail and ribbon still flying where her head was
    hs = lambda L, **k: S.stroke(T(L), **k)
    hs([(-.36, .92, .10), (-.72, 1.02, .16), (-1.25, .72, .17), (-1.75, .15, .13), (-2.05, -.55, .04)], ink=1.15, pale=.7, dry=(0, .7), press=(.6, 1, 1, .9, .4), rough=.12, seed=seed+16)
    hs([(-.42, .85, .06), (-.85, .75, .10), (-1.30, .30, .10), (-1.55, -.35, .03)], ink=1.1, pale=.6, dry=(0, .85), press=(.6, 1, .9, .3), rough=.14, seed=seed+17)
    for L in ([(-.42, .95, .045), (-.80, 1.32, .055), (-1.45, 1.30, .060), (-2.10, .95, .050), (-2.75, 1.10, .025)], [(-.42, .92, .040), (-.95, .98, .050), (-1.65, .82, .050), (-2.35, .35, .020)], [(-.40, .95, .05), (-.50, 1.18, .055), (-.34, 1.24, .04), (-.38, .98, .03)]): hs(L, ink=1.1, dry=(0, .45), press=(.7, 1, 1, .8, .4), rough=.10, rim=.1, col=RED, seed=seed+18)
    for x in (-.25, .30): st([(x-.1, .13, .06), (x+.15, .08, .08), (x+.38, .06, .04)], ink=1.15, dry=(0, .3), press=(.7, 1, .4), seed=seed+20)
def passer(S, o, h, flip=1, ink=.35, seed=1, lamp=False):
    """someone in the street, walking: robe in two pulls, a sleeve, feet, a straw hat pulled down over the head"""
    r = np.random.default_rng(seed); f = At(o, h, flip); st = lambda L, **k: S.stroke(f(L), **k); b, w, sw = r.uniform(-.05, .22), r.uniform(.88, 1.18), r.uniform(.2, .55); X = lambda L: [(x*w+b*(y-3)/3, y, *q) for x, y, *q in L]
    for x, t in ((-.42-sw*.5, .22), (.36+sw*.5, .0)): st(X([(x-.10, .52+t, .11), (x, .16+t*.7, .11), (x+.36, .09+t*.4, .07)]), ink=ink*1.5, dry=(0, .2), press=(.8, 1, .5), rough=.06, seed=seed+9)
    S.pour(f(X([(-.10, 6.05), (-.55, 5.6), (-.72, 4.3), (-.80, 2.6), (-1.05-sw*.6, .55), (-.3, .34), (.55, .42), (1.0+sw*.4, .50), (.80, 2.4), (.66, 4.2), (.58, 5.5), (.22, 6.05)])), ink=ink, pale=ink*.38, dirv=(-.7, .7), torn=.03, unit=h, clouds=.45, rim=.14, wet=.2, seed=seed)
    st(X([(-.16, 5.95, .14), (-.50, 5.0, .22), (-.62, 3.2, .24), (-.95-sw*.5, .60, .26)]), ink=ink*1.25, pale=ink*.4, dry=(0, .55), press=(.5, 1, 1, .8), rough=.10, seed=seed+1)
    st(X([(.18, 5.5, .16), (.52, 4.7, .24), (.80, 4.05, .22), (1.05, 3.35, .16)]), ink=ink*1.3, pale=ink*.45, side=-1, dry=(0, .5), press=(.5, 1, 1, .7), rough=.10, seed=seed+2)
    st(X([(-.62, 3.95, .06), (0, 3.86, .08), (.66, 3.98, .06)]), ink=ink*1.6, dry=(0, .3), press=(.7, 1, .7), seed=seed+5)
    S.pour(f(X([(-.20, 6.55), (-.26, 6.20), (-.06, 5.98), (.20, 6.0), (.34, 6.28), (.32, 6.55)])), ink=ink*1.5, pale=ink*1.1, torn=.01, unit=h, clouds=.3, rim=.05, wet=0, seed=seed+3)
    S.pour(f(X([(-1.02, 6.40), (-.50, 6.86), (.04, 7.22), (.56, 6.86), (1.12, 6.44), (.62, 6.36), (.05, 6.42), (-.52, 6.34)])), ink=ink*1.15, pale=ink*.75, dirv=(-.6, .8), torn=.014, unit=h, clouds=.4, rim=.22, wet=.1, seed=seed+4)
if __name__ == '__main__':
    import time; t = time.time(); S = Sheet(1600, 620, 2); he_stand(S, (260, 585), 74); he_run(S, (860, 590), 74); she_lean(S, (1330, 585), 74); passer(S, (560, 330), 30, 1, .35, 3); passer(S, (1110, 330), 30, -1, .35, 9); cv2.imwrite(sys.argv[1], S.image((.930, .865, .735))[..., ::-1], [1, 93]); print(round(time.time()-t, 1), 's')
