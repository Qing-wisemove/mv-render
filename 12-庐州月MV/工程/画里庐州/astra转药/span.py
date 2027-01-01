"""The night side of the 赤阑桥 set. Same world-space curve, pier stations,
paired uprights, lacquered fretwork and lamps as the reflected bridge."""
def span():
    def at(x,y=0.,h=0.):
        return np.array([x,15.+1.6*sin((x+15.)*.095)+y,
                         1.15+1.75*max(0.,sin(pi*max(0.,min(1.,(x+15.)/39.))))**1.25+h])-ORIGIN
    wood_fog = (FOG,.016,1.75,.92)
    railmat=wood('朱阑',(.072,.012,.006),(.318,.047,.021),0,14.,.56,.23,fog=wood_fog)
    piles=wood('浸水桥桩',(.008,.006,.005),(.079,.048,.030),2,8.,.58,.25,fog=wood_fog)
    boards=wood('桥面',(.016,.010,.008),(.105,.067,.043),1,9.,.60,.35,fog=wood_fog)
    beam,posts,rail,lamps=Bag(),Bag(),Bag(),Bag()
    q = np.random.default_rng(463)
    xs=np.arange(-15.,24.,.24)
    for x in xs:
        beam.box(at(x,0,q.normal(0,.006)),(.217,2.30+q.uniform(-.045,.045),.075))
    for x in np.arange(-13.8,24.,3.05):
        for side in (-1,1):
            p = at(x,1.02*side,-.30)
            posts.tube([(p[0]+.035,p[1]+.18*side,-1.4),(p[0]+.018,p[1]+.10*side,.20),p],[.172,.158,.134],10)
            if p[2]>.94:
                for dir in (-1,1):
                    posts.tube([p-[0.,0.,.85],at(x+.80*dir,side,-.21)],.087,7)
        posts.box(at(x,0,-.365),(.28,2.80,.22))
    for side in (-1.,1.):
        y=1.08*side
        for height,r in [(.925,.053),(.625,.036),(.085,.048)]:
            rail.tube([at(x,y,height) for x in np.linspace(-15.,24.,100)],r,8)
        posts.tube([at(x,.95*side,-.17) for x in np.linspace(-15.,24.,100)],.138,9)
        for j,x in enumerate(np.arange(-15.,24.1,1.525)):
            rail.box(at(x,y,.5),(.138,.138,1.06))
            rail.lathe([(0,0),(.078,.015),(.05,.046),(.080,.09),(.052,.138),(0,.164)],at(x,y,1.035),10)
            for dx in (.4025,1.1225):
                rail.tube([at(x+dx,y,.10),at(x+dx,y,.89)],.027,6)
            for dx,ex in [(0.,.4025),(1.1225,1.525)]:
                for h in (.27,.44):
                    rail.tube([at(x+dx,y,h),at(x+ex,y,h)],.019,5)
            rail.tube([at(x+.4025,y,.355),at(x+1.1225,y,.355)],.019,5)
            if side<0 and j%2==0:
                p=at(x,-1.29,.74)
                rail.box(at(x,-1.18,.945),(.043,.31,.043))
                rail.tube([p+[0,0,.21],p+[0,0,.119]],.009,5)
                for h in (-.148,.148):
                    rail.lathe([(0,-.014),(.081,-.014),(.081,.013),(0,.013)],p+[0,0,h],10)
                lamps.lathe([(.073,-.139),(.106,-.103),(.125,-.043),(.125,.036),(.107,.096),(.073,.137)],p,14)
                light('POINT',p+[0.,-.105,.026],None,q.uniform(5.,9.),(1.,.38,.109),.135,'桥灯').visible_glossy=False
    beam.done(boards)
    posts.done(piles)
    rail.done(railmat)
    lamps.done(glowm('纱灯',(1.,.282,.059),3.0),True)
span()

