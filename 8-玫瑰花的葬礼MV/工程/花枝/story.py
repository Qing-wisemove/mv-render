from wind import Shot
import act1,corolla,vow,returning,canopy
from track import hearts
import fault
import tide
import overpass
import coda
Shot.rose=corolla.flower
CUTS=[0,3.367,6.294,9.221,12.148,15.075,20.929,26.783,32.637,38.491,41.418,44.345,47.272,49.18,55.,58.98,62.19,73.615,
79.469,85.323,91.177,97.031,99.958,102.885,105.812,119.4,123.374,126.301,130.691,132.155,133.618,135.081,143.863,
149.717,155.571,161.425,167.279,178.987,184.841,189.65,196.549,
219.965,224.75,227.61,230.69,236.73,243.381,249.235,259.]
def film(t):
    s=Shot(t)
    if 3.367<=t<15.075:return vow.approach(s,t)
    if 15.075<=t<26.783:return vow.rescue(s,t)
    if 49.18<=t<55.:return returning.assemble(s,t)
    if 62.19<=t<73.615:return returning.promise(s,t)
    if 119.4<=t<143.863:return canopy.reveal(s,t)
    if 167.279<=t<178.987:return vow.rescue(s,t,True)
    if 178.987<=t<196.549:return returning.storm(s,t)
    if t>=249.235:return returning.field(s,t)
    if t<49.18:return act1.search(s,t)
    if t<97.031:return act1.refrain(s,t)
    if t<167.279:
        import act2
        return act2.story(s,t)
    import act3
    return act3.story(s,t)

def legacy(t):
    if t<3.367:return fault.coldopen(Shot(t),t)
    if t<9.221:return fault.meeting(Shot(t),t)
    if t<26.783 or 167.279<=t<178.987:return hearts(fault.twin(Shot(t),t))
    if t<97.031:return hearts(tide.drift(Shot(t),t))
    if t<167.279:
        s=overpass.act(Shot(t),t)
        if t<119.4:s.shield=.93;s.ceiling=2.8
        return hearts(s)
    return hearts(coda.final(Shot(t),t))

CUTS=sorted(set([v for v in CUTS if v not in (99.958,102.885,20.929,76.54)]+[17.429,22.051,169.633,129.44]))
def shot(t):
    import passage
    if 17.429<=t<22.051 or 169.633<=t<178.987:return passage.breakwater(t)
    if 73.615<=t<79.469:return passage.beneath(t)
    if 97.031<=t<105.812:return passage.steps(t)
    import residue
    return residue.take(t,legacy)
