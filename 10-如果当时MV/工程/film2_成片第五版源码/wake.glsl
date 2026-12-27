// World metres, +x forward. Return surface slope only. Evaluate fwidth in
// the caller, outside divergent control flow. Routes: 0 straight, 1 storm,
// 2 departure (clock = seconds from first motion), 3 short autumn crossing.
vec2 scull(vec2 p, vec2 hull, float speed, float clockS, int route,
           float rain, vec2 footprint){
    vec2 q=p-hull;
    float aft=-q.x-3.12;
    float px=max(footprint.x,footprint.y);
    if(speed<=.001 || aft>=10. || q.x>=3.48 || abs(q.y)>6.5 || px>=.29)
        return vec2(0.);
    float fine=1.-smoothstep(.027,.116,px);
    float broad=1.-smoothstep(.068,.29,px);
    float drive=min(1.,speed/1.2);
    float wet=clamp(rain,0.,1.);
    float chop=vn(p*vec2(3.6,5.1)+vec2(-.52,.23)*clockS);
    // A small pressure wave around the stem. Nothing along the gunwales.
    if(q.x>2.22){
        float arc=q.x-3.14+1.62*q.y*q.y+.073*(chop-.5);
        float cap=smoothstep(2.22,2.86,q.x)*(1.-smoothstep(3.22,3.48,q.x));
        return .031*drive*fine*cap*(.26+.74*chop)*exp(-24.*arc*arc)
             *sin(14.*arc)*normalize(vec2(1.,3.24*q.y));
    }
    if(aft<=-.32) return vec2(0.);
    float a=max(0.,aft);
    float age=a/max(.01,speed);
    float z=hull.y;
    float launch=1.;
    if(route==1){
        float passTime=clockS-age;
        z=-4.55+.35*smoothstep(173.,176.,passTime)-.61*smoothstep(182.,185.,passTime);
    }else if(route==2 || route==3){
        // Recover passage time at this x from the integral used in
        // depart()/outbound() or stream(). No wake before leaving the berth.
        float run=max(0.,p.x+3.12-1.2);
        float h=run/1.2+.75;
        if(run<.9){
            if(route==3) h=sqrt(2.5*run);
            else{
                float u=pow(run/1.8,1./3.);
                for(int i=0;i<3;i++)
                    u=clamp(u-(u*u*u*(1.-.5*u)-run/1.8)/max(.0001,u*u*(3.-2.*u)),0.,1.);
                h=1.5*u;
            }
        }
        age=max(0.,clockS-h);
        z=-6.75+2.2*(route==3?smoothstep(0.,2.97,h+1.9):smoothstep(0.,3.9,h));
        launch=route==3?min(h/1.5,1.):smoothstep(0.,1.5,h);
    }
    float y=p.y-z, side=y<0.?-1.:1.;
    float fade=drive*launch*smoothstep(-.32,.31,aft)*exp(-.205*age)
              *(1.-smoothstep(4.7,10.,a))*(1.-smoothstep(5.,9.,age));
    float arm=.20+.23*a+.15*(1.-exp(-1.35*a))+.009*a*a;
    float width=.14+.035*a;
    float radius=abs(y);
    float gate=smoothstep(.09,.44,radius);
    float drift=a-.58*(route>=2?1.2:speed)*clockS;
    float gust=vn(vec2(.91*drift+.31*y,1.6*y+.19*clockS));
    float broken=mix(.11,1.,smoothstep(.19,.72,.66*gust+.34*chop));
    broken*=mix(1.,.14+.86*smoothstep(.26,.76,chop),wet);
    // Two overlapping trains of curled, finite feathers. The window and
    // its derivative go to zero before each local phase wraps.
    vec2 slope=vec2(0.);
    for(int j=0;j<2;j++){
        float k=float(j);
        float u=fract(drift*(.74+.13*k)+.48*k+.18*side+.19*gust)-.5;
        float env=1.-smoothstep(.12,.5,abs(u));
        float r=(radius-arm+.11*(chop-.5))/width+2.7*u*u+.94*k-.38*gust;
        float ridge=sin(3.15*r+.6*gust)*exp(-.64*r*r);
        slope+=vec2(.27+.02*a-.48*u,side)*ridge*env*(1.-.36*k);
    }
    float inner=1.-smoothstep(.33*arm,arm+.19,radius);
    float crossWave=sin(6.7*drift+1.9*y*y+.72*gust)*inner;
    return fade*(.047*fine*gate*broken*slope
           +.013*broad*(.38+.62*gust)*(1.-.54*wet)*crossWave*vec2(1.,-.35*y));
}
