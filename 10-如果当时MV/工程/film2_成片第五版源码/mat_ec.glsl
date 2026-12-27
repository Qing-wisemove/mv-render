// Shot-local capillary waves. Their coordinates are metres on the river.
// Keep the open water behind the transom reflective, even over a blank wall.
vec2 waterEC(vec2 p, vec2 hull, float t, vec2 footprint){
    float pix=max(footprint.x,footprint.y);
    float band=1.-smoothstep(.034,.14,pix);
    float grain=1.-smoothstep(.012,.049,pix);
    vec2 ripple=calm(p*1.62+vec2(.08,-.046)*t)*.74*band;
    float a=vn(p*vec2(3.4,9.7)+vec2(-.49,.38)*t);
    float b=vn(p*vec2(5.1,16.4)+vec2(.71,-.43)*t);
    ripple+=vec2(.008*(a-.5),.018*(b-.5))*grain;
    // The two sides shed successive arcs, slightly out of phase as the
    // gunwales rise and fall. Each train dies before the next arrives.
    for(int i=0;i<2;i++){
        float side=i==0?-1.:1.;
        float age=mod(t+.73*side,1.94);
        vec2 r=p-hull-vec2(-.94-.53*side,.61*side);
        r.x*=.71;
        float d=length(r);
        float front=d-.49*age;
        float strength=smoothstep(0.,.19,age)*(1.-smoothstep(.7,1.91,age));
        float wave=sin(34.*front+.95*a)*exp(-42.*front*front);
        ripple+=.017*band*strength*wave*(.31+.69*a)*r/max(d,.025);
    }
    return ripple;
}

vec2 mirrorEC(vec2 uv, vec2 slope, vec2 footprint){
    // The wall-plane estimate collapses beside its own z plane. Retain
    // the angular deflection of the reflected ray at short intersections.
    float k=1.-smoothstep(.032,.17,max(footprint.x,footprint.y));
    vec2 d=clamp(slope,vec2(-.045),vec2(.045))*vec2(.16,.36);
    return clamp(uv+d*k,.001,.999);
}

vec3 glintsEC(vec3 col,vec2 p,vec2 sw,vec2 slope,float rnd,float fine){
    float breakup=smoothstep(.38,.78,.61*rnd+.39*fine);
    float fleck=smoothstep(.002,.019,abs(sw.y)+.24*abs(sw.x))*breakup;
    vec3 light=upC*.40+vec3(1.,.42,.09)*exp(-.72*length(lp.xz-p));
    float sky=smoothstep(.005,.024,abs(slope.y+.18*slope.x));
    return mix(col,upC*.65,.14*sky*(.43+.57*rnd))+light*(.41*fleck);
}
