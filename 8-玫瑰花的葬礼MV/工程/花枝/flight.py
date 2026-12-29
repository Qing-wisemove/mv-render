"""From a bright open bay to the flooded glass house, then a memory of the north."""
from wind import *
import winged, fault,overpass
from track import hearts,signed,ride,path

def bay(s,storm=0.,aurora=0.):
    s.horizon=mix(V(.975,.53,.383),V(.033,.047,.079),storm)
    s.sky=mix(V(.056,.25,.528),V(.004,.011,.032),storm)
    s.key=mix(V(.99,.88,.834),V(.65,.848,1.),storm)
    s.cold=.38+.39*storm;s.ex=.87+.072*storm;s.city=.0;s.metro=.0
    s.sun=V(.243,.154+.056*storm,-1.)
    s.night=.17+.83*storm;s.moon=.46-.38*storm
    s.vista=1.;s.squall=storm;s.latitude=aurora
    s.eclipse=.0;s.galaxy=.55*aurora
    return s
def make(t,old):
    if t<15.075:
        s=winged.opening(Shot(t),t)
        s.dust=.085
        return bay(s,S(12.63,18.36,t))
    if t<26.783 or 167.279<=t<178.987:
        s=hearts(fault.twin(Shot(t),t))
        a=t if t<26.783 else t-167.279+15.075
        s.trails=[]
        bay(s,S(12.63,18.36,a),.61*S(17.7,24.5,a))
        s.dof*=1.41
        if t>167.:
            s.sun=V(.44,.164,.97)
        return s
    from relic import reel
    return reel(Shot(t),t,old)

