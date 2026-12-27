"""do any dancers come or go inside a shot? counts and identities per frame"""
import sys, os; sys.path.insert(0, '.'); import numpy as np, engine, human, meshes, shots
D='.'; E=engine.Engine(320,180,'egl'); hu=human.Human('human.npz'); hu.outfits(E); meshes.library(E,np.load('glyphs.npz')); meshes.props(E,np.load('props.npz'),np.load('glyphs.npz'))
for n,a,b in (('s13',79.02,85.58),('s14',85.62,93.3),('s23',143.3,150.9),('s24',151.02,157.28),('s25',157.33,165.18),('s26',165.22,169.29),('s27',169.33,171.6),('s28',171.66,179.6),('s29d',197.46,200.9),('s31',204.6,215.1),('s34',221.8,229.4)):
    C=set(); J=0.; prev=None
    for t in np.arange(a,b,1/6.):
        S=shots.scene(E,hu,float(t)); X=[x for x in S['inst'] if (x[0].startswith('they') or x[0] in ('fox','porter','beret')) and x[2] not in (10,11)]; C.add(len(X)); P=np.array([np.asarray(x[1])[:3,3] for x in X]) if X else np.zeros((0,3))
        if prev is not None and prev.shape==P.shape and len(P): J=max(J,float(np.linalg.norm((P-prev),axis=1).max()))
        prev=P
    print(n,'people',sorted(C),'largest step in 1/6 s',round(J,2),flush=True)
