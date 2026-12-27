"""scene4.py : people as ink itself. He is one heavy dark pull of the brush, she is one light wet one with a red thread. No limbs, no faces."""
import sys, numpy as np, cv2; sys.path.insert(0, 'film2'); from scene3 import setting, show, NIGHT, GOLD; from brush import *
def drop(S, x, y, r, ang=0., ink=1.15, seed=1, dry=.35):
    """the head: the tip of the brush set down once and lifted, a little off centre"""
    c, n = np.cos(ang), np.sin(ang); q = lambda L: [(x+r*(a*c-b*n), y+r*(a*n+b*c), w*r) for a, b, w in L]
    S.stroke(q([(.30, -.95, .34), (.02, -.35, .74), (-.10, .25, .76), (.12, .95, .40)]), ink=ink, pale=ink*.62, side=1, dry=(0, dry), press=(.8, 1, 1, .7), rough=.16, rim=.12, seed=seed); S.stroke(q([(-.30, -.90, .20), (-.80, -.30, .26), (-.86, .50, .10)]), ink=ink*.9, dry=(0, .7), press=(.7, 1, .4), rough=.16, seed=seed+1)
def he_still(S, x, y, k, seed=3):
    """he stands: one pull straight down, and what is left on the brush goes off into the painted mountains"""
    p = lambda L: [(x+a*k, y+b*k, w*k) for a, b, w in L]
    S.stroke(p([(10, -372, 9), (84, -338, 21), (166, -326, 24), (238, -372, 19), (300, -452, 12), (352, -520, 4)]), ink=.52, pale=.06, side=-1, dry=(.05, .92), press=(.6, 1, 1, .9, .7, .4), rough=.14, rim=.08, seed=seed+2)
    S.pour([(x+a*k, y+b*k) for a, b in ((-30, -50), (-110, -34), (-250, -4), (-170, 12), (-20, 12), (120, 14), (330, 0), (190, -10), (50, -36))], ink=.80, pale=.06, dirv=(-1, .3), torn=.20, unit=80*k, clouds=.8, rim=.22, wet=1.2, seed=seed)
    S.stroke(p([(22, -416, 11), (2, -376, 30), (-8, -300, 41), (-14, -190, 47), (-26, -80, 58), (-52, 8, 66)]), ink=1.25, pale=.10, side=1, dry=(0, .70), press=(.7, 1, 1, 1, 1), rough=.12, seed=seed+1)
    S.stroke(p([(34, -330, 6), (36, -210, 11), (44, -90, 13), (62, 4, 10)]), ink=.75, pale=.2, dry=(.2, .92), press=(.4, 1, 1, .6), rough=.18, seed=seed+7)
    S.pour([(x+a*k, y+b*k) for a, b in ((-62, -120), (-10, -130), (16, -70), (6, -14), (-50, 6), (-120, 4), (-104, -60))], ink=1.1, pale=.2, dirv=(-.6, 1), torn=.24, unit=70*k, clouds=.9, rim=.2, wet=1., seed=seed+3)
    drop(S, x+30*k, y-446*k, 24*k, .32, seed=seed+4); S.spray((x-90*k, y-20*k), (-1, -.35), n=90, reach=170*k, size=4*k, spread=.6, seed=seed+5)
def he_go(S, x, y, k, seed=8):
    """he runs: the very mark that stood on the stage, blown over forward, its foot dragged out along the street"""
    p = lambda L: [(x+a*k, y+b*k, w*k) for a, b, w in L]
    S.stroke(p([(18, -300, 7), (-80, -276, 15), (-220, -286, 15), (-380, -250, 12), (-540, -266, 3)]), ink=.55, pale=.05, side=1, dry=(.05, 1.0), press=(.6, 1, 1, .8, .4), rough=.14, rim=.06, seed=seed+7)
    S.stroke(p([(-30, -200, 12), (-140, -160, 23), (-300, -160, 22), (-480, -122, 16), (-640, -136, 4)]), ink=.95, pale=.08, side=1, dry=(.02, 1.0), press=(.5, 1, 1, .8, .4), rough=.13, rim=.08, seed=seed+1)
    S.stroke(p([(66, -376, 10), (48, -338, 27), (20, -262, 36), (-16, -176, 38), (-66, -90, 42), (-150, -26, 40), (-290, 2, 27), (-440, 2, 9)]), ink=1.25, pale=.12, side=1, dry=(0, .98), press=(.7, 1, 1, 1, 1, 1, .8, .5), rough=.12, seed=seed)
    S.stroke(p([(62, -300, 6), (50, -200, 11), (22, -100, 14), (12, -12, 7)]), ink=.85, pale=.2, side=-1, dry=(.1, .92), press=(.4, 1, 1, .5), rough=.18, seed=seed+2)
    S.pour([(x+a*k, y+b*k) for a, b in ((-60, -110), (-130, -96), (-230, -40), (-250, 6), (-150, 12), (-50, 0), (-20, -50))], ink=1.05, pale=.12, dirv=(-1, .5), torn=.26, unit=70*k, clouds=.9, rim=.2, wet=1.1, seed=seed+3)
    drop(S, x+86*k, y-404*k, 23*k, .62, seed=seed+4); S.spray((x-210*k, y-60*k), (-1, -.10), n=150, reach=300*k, size=3.8*k, spread=.28, seed=seed+5); S.spray((x-90*k, y+4*k), (-1, -.45), n=50, reach=150*k, size=3.4*k, spread=.6, seed=seed+6)
def she(S, x, y, k, seed=12, tail=True):
    """leaning: a wet crescent that is almost water, one dark flick for the hair, the red thread late by a beat"""
    p = lambda L: [(x+a*k, y+b*k, w*k) for a, b, w in L]; q = lambda L: [(x+a*k, y+b*k) for a, b in L]
    S.pour(q([(92, -262), (40, -232), (-20, -150), (-62, -40), (-96, 90), (-20, 120), (60, 104), (56, 0), (70, -90), (112, -180), (128, -240)]), ink=.42, pale=.05, dirv=(-.6, .9), torn=.10, unit=80*k, clouds=.8, rim=.34, wet=.9, seed=seed)
    S.stroke(p([(96, -258, 7), (28, -196, 20), (-22, -98, 26), (-58, 30, 30), (-90, 120, 26)]), ink=.95, pale=.10, side=1, dry=(0, .85), press=(.5, 1, 1, .9, .6), rough=.12, seed=seed+1)
    S.stroke(p([(118, -226, 6), (170, -196, 17), (212, -146, 14), (226, -96, 4)]), ink=.38, pale=.05, side=-1, dry=(0, .9), press=(.5, 1, .8, .3), rough=.12, seed=seed+2)
    drop(S, x+122*k, y-292*k, 21*k, .60, ink=1.1, seed=seed+3)
    S.stroke(p([(124, -314, 12), (62, -346, 25), (-22, -334, 25), (-92, -276, 15), (-128, -206, 4)]), ink=1.2, pale=.55, side=-1, dry=(0, .92), press=(.6, 1, 1, .8, .3), rough=.13, seed=seed+4)
    S.stroke(p([(112, -320, 3.2), (30, -396, 5.2), (-110, -402, 6.0), (-240, -346, 5.0), (-372, -384, 4.4), (-470, -340, 1.6)]), ink=1.15, dry=(0, .55), press=(.6, 1, .8, 1, .7, .3), rough=.12, rim=.1, col=RED, seed=seed+5)
    S.spray((x-60*k, y+60*k), (-1, .1), n=40, reach=130*k, size=3.2*k, spread=.8, ink=.5, seed=seed+6)
def crowd(S, L, seed=20):
    """the street: one touch for a body, one for a head, no two alike"""
    r = np.random.default_rng(seed)
    for i, (x, y, h, d) in enumerate(L):
        b, w = r.normal(0, .07)*h, r.uniform(.8, 1.25); S.stroke([(x, y-.80*h, .045*h*w), (x+b*.3, y-.62*h, .115*h*w), (x+b*.7, y-.32*h, .125*h*w), (x+b*1.2, y, .15*h*w)], ink=d, pale=d*.22, side=r.choice([-1, 1]), dry=(0, .72), press=(.8, 1, 1, .9), rough=.14, rim=.06, seed=seed+i*3); u = .052*h; S.stroke([(x+u*.4, y-.95*h, u*.7), (x-u*.2, y-.89*h, u*1.1), (x+u*.2, y-.845*h, u*.7)], ink=d*1.35, dry=(0, .3), press=(.8, 1, .7), rough=.16, rim=.05, seed=seed+i*3+1)
import scene3; scene3.THR = .10
if __name__ == "__main__":
    w = sys.argv[1]; S = Sheet(1280, 720, 4)
    if w == 'stage':
        z, A, pig = setting('stage', True, clear=((470, 420, 230, 330, .7), (1150, 300, 160, 420, .8), (30, 300, 60, 400, .75))); he_still(S, 480, 662, 1.); show('x_stage.jpg', S, NIGHT, A*1.5, pig*0)
    if w == 'run':
        z, A, pig = setting('run', False, clear=((560, 470, 460, 250, .75),)); r = np.random.default_rng(5); L = sorted([(x, 566+78*q**1.5+r.normal(0, 5), 120+150*q**1.4, .13+.30*q) for x, q in zip(np.r_[np.linspace(15, 470, 12), np.linspace(850, 1275, 11)]+r.normal(0, 15, 23), r.random(23)**1.3)], key=lambda q: q[1]); crowd(S, L); he_go(S, 730, 640, .92); show('x_run.jpg', S, GOLD, A, pig)
    if w == 'bridge':
        z, A, pig = setting('bridge', False, clear=((700, 330, 260, 240, .5),)); fm = (np.abs(z['bg_z']-z['nof_z']) > .05).astype(np.uint8); d = z['bg_z']; near = (fm > 0) & (d < np.median(d[540:580, 740:800])+.35); front = np.clip(cv2.resize(G(near.astype(np.float32), 1.0), (2560, 1440))*1.3-.1, 0, 1); she(S, 690, 500, 1.); S.D[1010:] = 0; show('x_bridge.jpg', S, GOLD, A, pig, front)
