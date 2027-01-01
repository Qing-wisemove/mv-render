"""The iris closes under the lintel. Resolve the light inside the actual rip.
Only the transmission from the current exposure is carried into the ink.
No c47 plate. Its next exposure is 7, hence the target at 6.
"""
def into_ink(plate,f):
    if f<=170:return plate
    h,w=plate.shape[:2]
    tint=np.array([.235,.661,.104],'f')
    y=(np.arange(h,dtype='f')[:,None]+.5)/h
    x=(np.arange(w,dtype='f')[None,:]+.5)/w
    # Measure the transmitted light. Ignore the coin lower down and the desk.
    Y0=plate@tint
    gate=(np.abs(x-.5)<.128)&(y<.715)
    strength=ss(.414,.649,Y0)*gate
    mass=float(strength.sum())
    if mass<3:raise RuntimeError('Check c46 backlight at '+str(f))
    ax=float((x*strength).sum())/mass
    ay=float((y*strength).sum())/mass
    r0=(mass/np.pi)**.5/w
    # The final optical centre drifts a fraction of a percent to the right,
    # already at the dolly-out speed of c47 on the last two exposures.
    fall=ss(170.,183.6,float(f))
    pull=e5(176.,183.,float(f))
    finish=ss(178.,183.,float(f))
    dx=.5068+.00055*(f-184.)
    dy=.511+.00135*(f-184.)
    rd=.06410-.000715*(f-184.)
    # As focus goes through the fibres, an iris limits the transmitted light.
    # Normalised convolution retains the texture in the light itself, even
    # along the fibres. The silk and hole are not redrawn.
    rad=(1.-finish)*r0+finish*rd
    cx=ax+(dx-ax)*pull
    cy=ay+(dy-ay)*pull
    r=np.hypot(x-cx,(y-cy)*(h/w))
    edge=.00325
    iris=ss(rad+edge,rad-edge,r)
    b=max(1,int(w*.0064+.5))
    blur=soften(strength,b)
    beam=soften(plate*strength[...,None],b)/np.maximum(blur[...,None],.005)
    centre=np.sum(plate*strength[...,None],axis=(0,1),dtype=np.float64)/mass
    ink=np.array([.008,.023,.039],'f')
    # C47's reflected disc is slightly cooler and dimmer than the source.
    target=np.array([.592,.610,.619],'f')
    beam=beam+((1.-ss(.05,.90,blur))[...,None])*(centre.astype('f')-beam)
    beam=beam+(target-centre.astype('f'))*fall
    # In the very last frames the ink is not a flat black. Let a little
    # light catch the edge of the unseen, out-of-focus stone.
    outer=ss(.343,.61,r)*ss(.12,.86,x)
    air=ink+outer[...,None]*np.array([.015,.020,.022],'f')
    bg=plate+(air-plate)*fall
    resolved=strength
    if f>176:
        # Integrate transmitted coverage along each spoke of the real
        # opening. Focus leaves a single edge. Cross-fading a disc over
        # the ragged outline instead would show two rims at 179..181.
        if f<183:
            spokes=max(256,int(w*r0*10))
            theta=np.arange(spokes,dtype='f')[:,None]*(2*np.pi/spokes)
            ro=r0*(.55+.90*(np.arange(96,dtype='f')[None,:]+.5)/96.)
            st=sample(strength,ax*w-.5+w*ro*np.cos(theta),ay*h-.5+w*ro*np.sin(theta))
            radii=r0*(.55+.90*st.mean(axis=1))
            phase=(np.arctan2((y-cy)*(h/w),x-cx)*(spokes/(2*np.pi)))%spokes
            ind=phase.astype('i');frac=phase-ind.astype('f')
            rim=radii[ind%spokes]*(1.-frac)+radii[(ind+1)%spokes]*frac
            opening=rim+(rad-rim)*pull
            feather=.0026+.00065*pull+.0015*np.sin(np.pi*pull)
            iris=ss(opening+feather,opening-feather,r)
        resolved=strength+(iris-strength)*e(176.,178.,f)
        inner=ss(1.58*r0,.94*r0,np.hypot(x-ax,(y-ay)*(h/w)))
        bg=bg+(air-bg)*(inner*e(176.,179.,f))[...,None]
    final=bg+(beam-bg)*resolved[...,None]
    return plate+(final-plate)*ss(170.,179.,float(f))

