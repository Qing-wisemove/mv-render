"""The painter's two-bay room. +Y leads from the pierced paper
to the working veranda. All measurements here use his floor as z = 0.
"""
def studio():
    old=set(S.objects)
    # A single pierced paper, in exactly the c19 fibre field.
    source=ns['src']
    env=dict(LJ,HX=.045,HZ=1.36)
    code=source[source.index('# ---- paper'):source.index('# ---- the room')]
    exec(code.replace('BsdfGlossy','BsdfAnisotropic'),env)
    for ob in list(S.objects):
        if ob not in old:ob.parent=HIS
    for key in ('WET','WET2','WET3','WET4'):V_(env['PAPER'],key).default_value=.030
    for key in ('HOLE','HOLE2'):V_(env['PAPER'],key).default_value=.0165
    roof=Parts(508)
    tiled(roof,2.50,1.44,2.60,1.028,.523,.311,True,True)
    for o in roof.make(HIS,'study_roof'):o.location.x=-1.19
    b=Parts(425);box=b.box
    x0,x1=-3.69,1.31
    box('mortar',-1.19,1.45,-.50,5.09,2.95,.87)
    for j in range(3):
        for i in range(8):
            box('rock',x0+.306+.637*i,2.926,-.16-.23*j,.626,.26,.234,.011)
        for i in range(6):
            box('rock',1.36,.24+.493*i,-.16-.23*j,.287,.48,.23,.01)
    for j in range(17):box('old',-1.19,.086+.197*j,-.034,5.235,.194,.067,.004)
    # The opening braces the lane wall. The gable facing the main
    # water has a high open bay for the afternoon's drying.
    for x in (x0,-1.29,x1):
        for y in (.055,2.851):
            box('post',x,y,1.36,.166,.164,2.74,.012)
            box('beam',x,y,2.481,.474,.214,.11,.005)
            box('end',x,y,2.59,.146,.814,.115,.007)
        box('end',x,1.44,2.556,.174,3.35,.164,.008)
        box('post',x,1.44,2.985,.158,.162,.785,.006)
        for sg in (-1,1):
            b.beam('beam',(x,1.44,3.46),(x,1.44+sg*1.432,2.726),.108,.127)
    for y in (.061,2.845):
        box('beam',-1.19,y,2.521,5.43,.23,.181,.009)
        box('old',-1.19,y,.127,5.27,.149,.152,.007)
    for x in (x0,x1):
        b['lime'].add([(x,.047,2.615),(x,1.44,3.48),(x,2.822,2.615)],[(0,1,2)])
    box('lime',x0,1.45,1.42,.128,2.757,2.49)
    box('lime',-2.445,.06,1.401,2.56,.139,2.484)
    box('lime',-1.107,.064,1.4,.157,.127,2.495)
    box('lime',1.146,.064,1.4,.23,.127,2.495)
    box('lime',0,.061,.464,2.113,.128,.747)
    box('lime',0,.061,2.294,2.12,.13,.485)
    for x in (-1.054,1.054):box('post',x,.111,1.42,.12,.21,1.567,.007)
    box('beam',0.,0.,.792,2.39,.345,.091,.006)
    box('beam',0.,0.,2.124,2.35,.33,.118,.008)
    for x in np.linspace(-.99,.99,23):
        w=.064 if abs(x)<.01 or abs(x)>.98 else .016
        box('post',x,.011,1.44,w,.016,1.17)
    for z in (.822,.93,1.03,1.301,1.425,1.70,1.80,1.95,2.052):
        box('beam',0,.013,z,2.046,.017,.016 if .9<z<2 else .063)
    for x,w in ((-2.485,2.27),(-.411,1.587)):
        box('lime',x,2.85,1.556,w,.104,1.913,.003)
        for i in range(12):
            box('board',x-w*.5+w*(i+.5)/12,2.88,.375,w/12-.006,.09,.51,.003)
        box('beam',x,2.922,.634,w+.08,.129,.091,.007)
    box('post',.381,2.858,1.34,.122,.157,2.38,.005)
    for j in range(4):box('rock',1.592+.252*j,2.172,-.096-j*.172,.26,1.24,.192,.013)
    jar(b,.737,2.46,.01,1.18,'jade')
    box('beam',1.34,1.431,.57,.097,2.81,.083,.004)
    b.make(HIS,'studio')
    scholar_mats()
    craft()
    finishing()
    return [o for o in S.objects if o not in old]

def craft():
    # Locking wedges, a paper rack on the working deck and an old crock.
    b=Parts(4482);q=b.box;r=b.r
    for x in (-3.68,-1.245,1.31):
        for y in (.045,2.868):
            q('post',x,y,.164,.191,.187,.337,.008)
            q('beam',x,y,2.409,.353,.239,.108,.004)
            q('old',x,y+.092,2.62,.14,.593,.104,.006)
            for s in (-1,1):
                if y>2 and -3.7<x+s*.393<.50:
                    b.beam('beam',(x,y+.045,2.022),(x+s*.39,y+.045,2.491),.07,.084)
    # Face of the back bay. Lime sits inside its framing; one fixed
    # ventilation light has a side tilt, with a sliver of paper in shadow.
    q('beam',-1.636,2.942,2.28,4.10,.135,.113,.006)
    q('old',-1.635,2.961,.697,4.19,.135,.057,.006)
    q('post',-2.972,2.932,1.446,.106,.124,1.765,.008)
    q('paper',-2.242,2.919,1.647,.904,.027,.868,.004)
    for x in np.linspace(-2.728,-1.756,8):
        q('post',x,2.96,1.647,.034,.054,.91,.002)
    for z in (1.184,1.469,1.866,2.112):
        q('beam',-2.242,2.984,z,1.081,.086,.066,.004)
    q('old',-2.242,3.006,1.135,1.219,.302,.082,.004)
    for x in (-2.76,-1.71):
        q('beam',x,2.96,1.652,.086,.122,.982,.006)
    # Partial lower board lining at the sides of the walk-through bay.
    for j in range(13):
        q('board',1.307,.151+j*.214,.288,.077,.209,.443,.003)
    for z in (.111,.549):q('end',1.323,1.429,z,.131,2.983,.087,.005)
    q('end',1.341,1.44,2.702,.158,3.203,.12,.009)
    for y in (.695,1.44,2.18):
        q('post',1.33,y,2.845 if y!=1.44 else 3.018,.118,.108,.344 if y!=1.44 else .85,.007)
    # A short porch on hardwood piles. The deck follows the shore
    # around to the kitchen door but never crosses the facing water.
    for i in range(7):
        q('old',-1.246,3.389+i*.168,-.06,5.31,.167,.081,.005)
    for x in (-3.76,-2.411,-1.248,.075,1.293):
        b.rod('post',(x,4.372,-.89),(x,4.372,.124),.087,11)
        q('end',x,3.686,-.149,.15,1.54,.122,.008)
        b.beam('post',(x,4.31,-.52),(x,3.614,-.143),.106)
    for y in (3.25,4.329):q('beam',-1.232,y,-.193,5.421,.111,.173,.006)
    # The end on the bank stands on a small landing and is not floating.
    for j in range(4):q('rock',-3.85-.244*j,3.16,-.109+j*.062,.262,1.594,.21,.009)
    jar(b,.83,3.89,-.019,1.485,'pot')
    jar(b,.191,3.971,-.02,.821,'jade')
    jar(b,-3.393,3.27,-.018,1.08,'pot')
    # A band in the mouth of the water jar reflects the sky.
    b['jade'].lathe([(.175,.621),(.205,.65),(.189,.667),(.102,.678),(.0,.678)],(.83,3.89,-.021),23)
    # The painter clips two different lengths of thin unpainted silk
    # to a bamboo stretcher, curled round over its top edge.
    for x in (-2.897,-.258):
        for s in (-1,1):
            b.rod('blind',(x,3.921+s*.314,-.021),(x,3.921-s*.038,1.917),.034,9)
        for j in range(5):
            b['rope'].lathe([(.034,.0),(.049,.004),(.049,.015),(.034,.02)],(x,3.921,1.704+.016*j),9)
        q('beam',x,3.92,.131,.077,.557,.074)
    b.rod('blind',(-3.115,3.925,1.806),(-.032,3.925,1.827),.032,9)
    for j,(x,width,length) in enumerate(((-2.321,.707,1.246),(-1.314,.811,1.087))):
        for u in (-.37,.37):q('old',x+u*width,3.963,1.838,.064,.071,.146,.004)
        s,t=np.meshgrid(np.linspace(-.5,.5,19),np.linspace(0.,1.,25),indexing='ij')
        u0=x+s*width
        v=3.965+.015*np.cos(5*s+3.1*t+j)+(.029*np.sin(12.*s+2.26*t)+.095+.061*j)*t*t
        z=1.811+(u0+3.115)*.0068-length*t+.038*np.sin(7*s+j)*t**4
        b['silk'].grid(np.stack([u0,v,z],-1))
        b['silk'].grid(np.stack([np.stack([u0[:,0],v[:,0],z[:,0]],1),
                     np.stack([u0[:,0],v[:,0]-.052,z[:,0]+.034],1),
                     np.stack([u0[:,0],v[:,0]-.087,z[:,0]-.186],1)],1))
    # A roll and two paper weights beside the glazed jar.
    b.rod('silk',(-.021,3.566,.063),(.747,3.478,.063),.061,10)
    for x in (.269,.46):q('rock',x,3.776,.016,.122,.085,.053,.008)
    b.make(HIS,'painter')
    grove()
    
def grove():
    b=Parts(712);r=b.r
    # Planted in soil on the back bank, on the other side of the landing.
    for j in range(16):
        x=-4.89+r.normal(0,.325)
        y=3.35+r.normal(0,.525)
        z0=.219
        h=r.uniform(2.31,4.586)
        dx=r.uniform(-.89,.67);dy=r.uniform(-.97,1.34)
        u=np.linspace(0,1,15)
        curve=np.stack([x+dx*u**1.48,y+dy*u**1.23,z0+h*u],1)
        b['culm'].tube(curve,np.linspace(.036,.009,len(u)),7,True)
        for i in range(2,14):
            rad=.043-i*.00184
            b['culm'].lathe([(rad*.8,-.02),(rad,-.005),(rad,.012),(rad*.8,.022)],curve[i],8)
            if i<5+j%3:continue
            a=r.uniform(-.8,.8)+i*2.4
            d=np.array([cos(a),sin(a),r.uniform(.055,.44)])
            length=r.uniform(.51,1.048)*(1-(i-6)*.055)
            end=curve[i]+d*length
            b.rod('culm',curve[i],end,.008,5)
            for k in range(7):
                v=curve[i]+d*length*(.3+.115*k)
                ang=a+r.uniform(.22,1.32)*(-1 if k%2 else 1)
                e=np.array([cos(ang),sin(ang),r.uniform(.38,.92)])
                tip=v+e*r.uniform(.167,.306)
                b.rod('culm',v,tip,.004,4)
                for f in range(6):
                    g=ang+r.uniform(-1.41,1.41)
                    p=v+(tip-v)*(.2+f*.15)
                    delta=r.uniform(.186,.347)*np.array([cos(g),sin(g),r.uniform(-1.33,.287)])
                    wd=np.array([-sin(g),cos(g),.32])*r.uniform(.017,.034)
                    mid=p+delta*.464+[0,0,.046]
                    b['leaf'].add([p,mid+wd,p+delta,mid-wd,mid+[0,0,.011]],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
    b.make(HIS,'bamboo')
def scholar_mats():
    MAT['silk']=leafy('scholar_silk',(.403,.354,.251),(.765,.693,.555),12.,.27,.82)
    MAT['leaf']=leafy('scholar_leaf',(.033,.071,.032),(.268,.339,.091),7.,.42,.61)
    MAT['culm']=plain('scholar_node',(.048,.068,.021),(.174,.211,.071),6.,.7,.46,.004)

def finishing():
    b=Parts(193);q=b.box
    # A low, rubbed sill and a pair of morticed knees make the open gable
    # legible from the west. Only a short bank of boards survives below.
    for y0,sg in ((.08,1.),(2.846,-1.)):
        b.beam('post',(1.348,y0,1.978),(1.348,y0+.406*sg,2.498),.079,.092)
        q('old',1.339,y0+.088*sg,2.406,.163,.398,.088,.008)
        q('old',1.39,y0,2.278,.19,.202,.106,.006)
        b.rod('post',(1.449,y0,.552),(1.449,y0,1.95),.027,8)
    for j in range(14):
        x=-.998+1.99*j/13.
        q('board',x,.141,.433,.144,.043,.608,.003)
    # Closely fitted inner paper strips, in register with the thin outer bars.
    for x in (-.98,-.45,.0,.45,.98):
        q('post',x,.029,1.441,.047 if abs(x)<.55 else .079,.033,1.17,.003)
    for h in (1.031,1.424,1.805):
        q('beam',0.,.036,h,1.986,.031,.026,.003)
    q('beam',-.449,2.941,2.209,1.62,.141,.066,.004)
    q('board',-.367,2.922,1.45,.069,.05,1.49,.004)
    # Brick peeps through the lime by the drying bay. Small ragged edges,
    # rather than a flat decal, catch the light at the exposed corner.
    for cx_,ch,wid in ((-.866,.754,.321),(-3.511,2.184,.268),(-.05,1.995,.198)):
        for j in range(3):
            scale=wid*(1-.29*j)
            p=np.linspace(cx_-scale*.5,cx_+scale*.5,4)
            for l,r in zip(p,p[1:]):
                q('brick',(l+r)/2+b.r.uniform(-.021,.018),2.909,ch+.065*j,
                    r-l-.008,.014,.057,.002)
    # Low, uneven growth at the lee of the verge and on three tile ends.
    for i in range(39):
        x=b.r.uniform(-3.72,1.09)
        y=b.r.choice([2.94,3.12,3.27,3.30,1.601])+b.r.uniform(-.055,.059)
        f=1.-abs(y-1.44)/1.963
        z=2.60+1.028*(.52*f+.48*f*f)+.071*((x+1.19)/2.811)**2+.027
        for k in range(3):
            b['moss'].lathe([(0,-.019),(.072,-.006),(.058,.033),(.022,.042),(0,.036)],
                (x+.083*k,y,z),7,(.891,.705))
    # Narrow gaps between stepped stones. The bank touching the water
    # uses the same tide shader as the houses and the jetty.
    for j in range(4):
        a=1.60+.254*j
        q('rock',a,2.18,-.214-j*.15,.237,1.26,.324,.007)
    for x in (.455,1.27):
        b.rod('post',(x,4.36,-.873),(x,4.36,.627),.061,10)
        for j in range(3):b['rope'].lathe([(.064,0),(.086,.012),(.068,.029)],(x,4.36,.357+j*.03),10)
    # Against the plaster, a short split-bamboo shade gathered up
    # over the small return screen.
    for j in range(9):
        b.rod('blind',(-2.814,3.006,2.085+.019*j),(-1.684,3.006,2.087+.019*j),.013,7)
    for x in (-2.67,-1.833):q('rope',x,3.02,2.16,.018,.017,.195)
    b.make(HIS,'garden')
