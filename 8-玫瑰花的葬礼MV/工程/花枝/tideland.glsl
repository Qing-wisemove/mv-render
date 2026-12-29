
// Water, cloud and stone. A line of distant, progressively shallower headlands.
// Each ridge is sampled at its world-space intersection, including the view from below.
uniform float vista, squall, latitude;
float mass(vec2 p){
    float f=0.;mat2 R=mat2(1.81,1.02,-1.02,1.81);
    for(int i=0;i<5;i++){
        f+=(abs(.46-n(p)))*exp2(-float(i));p=R*p+3.08;
    }
    return f;
}
vec3 lagoon(vec3 D, vec3 start){
    float altitude=D.y;
    vec2 ray=D.xz/max(.00005,length(D.xz));
    float da=length(D-sun);
    float after=exp(-6.4*da);
    float light=smoothstep(.0,.45,altitude);
    float wind=t*.071;
    vec2 p=D.xz/(max(.017,altitude)+.23)*2.77;
    float m=fb(p+vec2(wind,0.));
    float curl=mass(p*1.38+vec2(.52*wind,.0)+m*.27);
    float cloud=smoothstep(.31,.64,m*.68+curl*.32);
    vec3 c=mix(horizon,zenith,sqrt(light));
    vec3 edge=mix(vec3(1.13,.66,.47),vec3(.31,.66,.93),squall);
    c=mix(c,mix(horizon*.77,zenith*.54,light*.6)+edge*(.74+1.7*after)*max(.0,curl-.31),cloud*.87);
    c+=edge*(1.-squall*.77)*((1.-smoothstep(.045,.047,da))*2.51+after*.73+exp(-33.*da)*1.62);
    if(latitude>.001){
        vec3 night=vec3(.003,.009,.046)+vec3(.16,.069,.139)*exp(-max(.0,altitude)*9.);
        float az=atan(D.x,-D.z);
        // Folded curtains of light, much farther away than the three headlands.
        for(int i=0;i<4;i++){
            float j=float(i);
            float u=az*2.31+.055*t+.21*j;
            float b=.13+.064*j+.13*sin(u+.46*j)+.047*sin(3.2*u)+.028*sin(4.2*u+t*.16);
            float r=altitude-b;
            float flick=n(vec2((u+.18*altitude)*53.,6.74+j*44.+t*.09))*.33+.51;
            float veil=smoothstep(-.027,.009,r)*exp(-max(.0,r)*7.4)*flick;
            night+=mix(vec3(.008,.24,.21),vec3(.124,.045,.226),smoothstep(.0,.31,r+.11*j))*veil;
        }
        night+=.52*start;
        night+=vec3(.64,.79,1.)*(exp(-da*15.)*.32+1.1*(1.-smoothstep(.063,.0641,da)));
        c=mix(c,night,latitude);
    }
    if(altitude<.48){
        float H=altitude/max(.08,length(D.xz));
        for(int i=0;i<4;i++){
            float j=float(i);float dist=92.-j*23.;
            vec2 pt=(eye.xz+ray*dist)*(.051+.064*j);
            float detail=mass(pt*3.6+21.*j);
            float wall=fb(pt+23.*j+1.1*detail);
            float shoulder=pow(clamp(.09+.87*abs(ray.x)+.029*j,.0,1.),2.);
            float rim=(.027+.34*smoothstep(.18,.74,wall)+.096*detail)*(.35+.64*shoulder)*(.98-.142*j)-j*.015-eye.y/dist+.026;
            float mist=exp(-abs(H+.015)*14.);
            vec3 stone=mix(vec3(.068,.152,.186),vec3(.026,.094,.129),.3*j)*(.42+.44*detail+.23*wall);
            stone=mix(stone,vec3(.009,.012,.039),max(latitude,squall*.82));
            float below=rim-H;
            float traverse=mass(pt*9.+vec2(.11,-.24)*H*66.);
            float crag=clamp(.18+traverse,.0,1.)*exp(-abs(below)*19.);
            stone+=crag*edge*(.126+.19*after)*(.6+detail)*(1.-latitude*.97)*(1.-squall*.65);
            vec3 air=mix(horizon,edge,.161)*(.51-.064*j+.3*after);
            stone=mix(stone,air,clamp((3.-j)*.188+.51*mist,.0,.97));
            c=mix(c,stone,smoothstep(-.002,.0015,below));
        }
    }
    return c;
}

