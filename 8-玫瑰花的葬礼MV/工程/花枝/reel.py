"""The whole film: which file owns which seconds, and every cut."""
import overture,verse,grasp,ripple,staff,wedding,clear,letgo,flood,steadycam
PARTS=[(0.,overture),(26.783,verse),(49.28,grasp),(73.616,ripple),(97.031,staff),(119.40,wedding),(149.72,clear),(189.76,letgo)]
END=259.
CUTS=sorted({0.,END}|{a for a,_ in PARTS}|{round(float(c),4) for i,(a,m) in enumerate(PARTS) for c in getattr(m,'CUTS',()) if a-1e-3<=c<=(PARTS[i+1][0] if i+1<len(PARTS) else END)+1e-3})
CUTS=sorted(set(CUTS)|{x for a,b,_ in flood.OVER for x in (a,min(b,259.))}|{37.76})
TAKES=[(0.,23.856)]+[(x,min(y,259.)) for x,y,_ in flood.OVER if y-x>2.95]          # one uncut take each
CUTS=[c for c in CUTS if not any(x+.02<c<y-.02 for x,y in TAKES)]
CUTS=[c for i,c in enumerate(CUTS) if i==0 or c-CUTS[i-1]>.02]
steady=True
def scene(t):
    q=flood.shot(t)
    if q is None:
        m=PARTS[0][1]
        for a,r in PARTS:
            if t>=a:m=r
        q=m.scene(t)
    return steadycam.apply(flood.dress(q,t),t) if steady else flood.dress(q,t)
