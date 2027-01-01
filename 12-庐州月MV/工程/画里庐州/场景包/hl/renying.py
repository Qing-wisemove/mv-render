"""the bare place in the shape of a woman seen from behind, a little to the right: low knot of hair, sloping shoulders, one sleeve hanging, the skirt drawn to one side. Height 1, feet at 0. The same shape in every shot."""
def renying():
    import numpy as np
    def sm(P,n=8):
        P=np.array(P,float);m=len(P);o=[]
        for i in range(m):
            a,b,c,d=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
            for f in np.linspace(0,1,n,endpoint=False):o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
        return np.array(o)
    body=[(.024,.872),(.052,.838),(.094,.800),(.112,.735),(.120,.660),(.112,.600),(.088,.560),(.092,.480),(.108,.340),(.130,.190),(.158,.060),(.176,.004),(.060,-.004),(-.060,.0),(-.106,.010),(-.104,.120),(-.098,.260),(-.098,.380),(-.122,.400),(-.142,.440),(-.138,.560),(-.126,.680),(-.112,.765),(-.084,.812),(-.050,.838),(-.034,.872)]
    head=[(.010,.992),(.040,.980),(.056,.945),(.052,.900),(.030,.866),(.004,.852),(-.022,.862),(-.042,.890),(-.050,.930),(-.036,.970)]
    knot=[(-.040,.962),(-.064,.952),(-.078,.924),(-.070,.894),(-.046,.884),(-.026,.904),(-.022,.940)]
    return [sm(body),sm(head),sm(knot)]
