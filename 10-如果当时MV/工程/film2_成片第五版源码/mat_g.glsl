 else if(mat==50||mat==51){
    // Figures stay suggestions: one wash of ink-blue for him, one of faded rose for her,
    // darkest at the head and running out towards the hem. No face, no collar, no hands.
    bool she=mat==51;
    float y=clamp(L.y>1.70?1.:L.y/1.70,0.,1.);
    float run=fbm(vec2(L.x*7.+L.z*5.,L.y*2.6))*.6+vn(vec2(atan(L.z,L.x)*3.,L.y*1.1))*.4;
    vec3 thin=she?vec3(.470,.330,.335):vec3(.150,.190,.235);
    vec3 full=she?vec3(.190,.085,.105):vec3(.030,.044,.070);
    al=mix(thin,full,smoothstep(.02,.78,y+.34*(run-.5)));
    al=mix(al,she?vec3(.050,.028,.036):vec3(.018,.022,.032),smoothstep(1.36,1.47,L.y));
    al*=.90+.20*run;
    al*=1.+.35*pow(1.-abs(dot(n,v)),3.);
    tr=al*.12;
    wr=.30;
 }
 else if(mat==52){
    // Silk over a bound bamboo cage. Uneven paper, very hot centre.
    vec3 a=L-vec3(-2.60,1.12,.32);
    float ang=atan(a.z,a.x)*.159155;
    vec2 uv=vec2(ang,a.y);
    float fibre=vn(uv*vec2(470.,1110.))*.32+vn(uv*vec2(1380.,317.))*.26+fbm(uv*25.)*.42;
    float cage=1.-smoothstep(.012,.076,abs(fract(ang*12.+.5)-.5));
    float rib=1.-smoothstep(.05,.19,abs(fract(a.y*79.)-.5));
    float endcap=smoothstep(.131,.191,abs(a.y));
    float k=1.-.56*cage-.20*rib;
    float hot=exp(-33.*a.y*a.y)*(.40+.60*abs(dot(n,v)));
    float flicker=.97+.04*sin(8.*T)+.015*sin(17.*T+.6);
    vec3 lit=mix(vec3(.47,.082,.013),vec3(2.83,1.12,.236),hot)*flicker;
    lit*=max(0.,burn)*k*(.54+.94*fibre)*(1.-.7*endcap);
    lit+=vec3(.16,.091,.054)*(.42+.4*abs(dot(n,v)));
    o=vec4(air(lit,w,eye),1.);return;
 }
 else if(mat==48){
    // The curtain at the cabin door: indigo cloth with a white resist print, washed many times; the light in the cabin comes through the weave.
    float hem=smoothstep(.47,.40,L.y),fine=1.-smoothstep(.0012,.006,length(vec2(length(dFdx(L)),length(dFdy(L)))));
    vec2 uv=vec2(L.z+.03*sin(L.z*21.),L.y),g=uv*vec2(6.2,5.6);g.x+=.5*mod(floor(g.y),2.);
    vec2 c=fract(g)-.5;float ang=atan(c.y,c.x),d=length(c),id=hs(floor(g));
    float pet=smoothstep(.030,-.012,d-(.155+.055*cos(5.*ang+6.*id)))*smoothstep(.030,.052,d);
    float leaf=smoothstep(.028,.0,abs(d-.335)-.018)*step(.25,fract(ang*1.2732+id));
    vec2 k=fract(g*3.)-.5;float seed=smoothstep(.17,.09,length(k))*step(.43,d);
    float pr=clamp(pet+.75*leaf+.5*seed,0.,1.)*(1.-hem);pr=max(pr,.85*smoothstep(.006,.002,abs(L.y-.425))+.85*smoothstep(.006,.002,abs(L.y-.455)));
    float weave=.5+.25*sin(L.z*5200.)*fine+.25*sin(L.y*5200.)*fine,wash=fbm(uv*vec2(5.,3.)+2.);
    al=mix(vec3(.040,.072,.140),vec3(.085,.132,.215),wash);al=mix(al,vec3(.58,.61,.62)*(.80+.3*wash),pr*.88);al*=.86+.28*weave;
    al*=mix(1.,.62,smoothstep(.62,.34,L.y));                    // damp at the hem
    float through=(.30+.70*exp(-3.2*dot(L.yz-vec2(.86,0.),L.yz-vec2(.86,0.))))*(.55+.45*abs(dot(n,vec3(1.,0.,0.))));
    al/=max(burn,.08);glow_=vec3(1.02,.47,.13)*through*(.30+.85*pr)*(.85+.3*weave);tr=al*.25;wr=.25;ro=.9;gl=.006;
 }
 else if(mat==53||mat==54){
    // Oil paper seen from either bank. Penumbra widens behind the screen.
    vec2 uv=L.xy-vec2(-1.47,.82);
    vec2 q=uv*vec2(1.,1.37);
    float grain=.38*vn(q*vec2(1060.,271.))+.34*vn(q*vec2(720.,890.))+.28*fbm(q*62.);
    float old=fbm(q*vec2(8.,3.)+grain*.011);
    float edge=smoothstep(.30,.53,max(abs(q.x),abs(q.y)));
    float reach=dot(uv+vec2(.28,.03),uv+vec2(.28,.03));
    float bright=(.47+.52*exp(-reach*3.))*(.78+.24*old+.06*sin(6.1*T+.6));
    float occlusion=0.;
    for(int i=0;i<(mat==54?2:1);i++){
        bool girl=i==0;
        float side=girl?-1.:1.;
        vec2 h=uv-vec2(mat==53?-.108:girl?.178:-.197,girl?.112:.164);
        h*=vec2(side,1.)*(girl?1.05:.99);
        h.x+=.009*sin(1.17*T+float(i))+.085*h.y;
        h.y+=.004*cos(1.42*T+float(i));
        h.x-=.012*sin(T*.9+float(i))*smoothstep(-.12,.02,h.y);
        // The brow and chin turn together as the sitter inclines.
        vec2 profile=h-vec2(.013,.0);
        profile.x+=.14*profile.y;
        profile.x-=.010*exp(-pow(abs(profile.y+.018)*75.,2.));
        float dd=length(profile*vec2(1.19,1.))-.082;
        dd=min(dd,length((h-vec2(-.024,.020))*vec2(1.03,1.))-.075);
        dd=min(dd,length((h-vec2(.046,-.043))*vec2(1.28,1.))-.038);
        dd=min(dd,length((h-vec2(-.011,-.093))*vec2(1.,.37))-.036);
        if(girl){
            dd=min(dd,length((h-vec2(-.074,.090))*vec2(1.08,1.))-.041);
            dd=min(dd,length((h-vec2(-.019,.108))*vec2(1.,1.1))-.037);
            dd=min(dd,length((h-vec2(-.082,-.012))*vec2(1.,.66))-.054);
            dd=min(dd,length((h-vec2(-.126,-.19))*vec2(1.,.207))-.037);
            dd=min(dd,max(abs(h.y-.070+.25*h.x)-.004,abs(h.x+.078)-.096));
        }else{
            dd=min(dd,length((h-vec2(-.026,.106))*vec2(1.,1.12))-.044);
            dd=min(dd,max(abs(h.y-.104-.14*h.x)-.004,abs(h.x+.022)-.088));
        }
        float shoulder=-.093-abs(h.x+.011)*.43;
        vec2 sd=vec2(abs(h.x+.017)-mix(.078,.116,smoothstep(.11,.44,-h.y)),h.y-shoulder+.026);
        dd=min(dd,min(max(sd.x,sd.y),0.)+length(max(sd,0.))-.040);
        dd=min(dd,length((h-vec2(-.087,-.24))*vec2(1.,.57))-.061);
        vec2 sleeve=h-vec2(.088,-.344);
        sleeve.x+=.19*sleeve.y;
        dd=min(dd,length(sleeve*vec2(1.,.48))-.098);
        dd=min(dd,length((h-vec2(.162,-.374))*vec2(1.,.64))-.056);
        float pen=(girl?.009:.012)+.023*max(-h.y,0.)+.0016*sin(T*5.3);
        occlusion=max(occlusion,.80*(1.-smoothstep(-pen,pen,dd))+.20*(1.-smoothstep(-.06,.072,dd)));
    }
    // clp is restored by the stage. A zero normal carries opacity in w.
    // The far pane seen through the open bow is its inboard face.
    // Illuminate that lining softly, without duplicating the sitter.
    float outside=smoothstep(.598,.602,abs(L.z));
    float a=clamp(clp.w,0.,1.)*occlusion*outside;
    float shadow=1.-.926*a;
    vec3 lit=mix(vec3(.39,.134,.032),vec3(1.02,.554,.198),bright)*burn;
    vec3 day=vec3(.22,.162,.089)*(.38+.72*abs(dot(n,v)))*(.4+.6*shade(w,g0,.01));
    vec3 c=(lit*.64+day)*shadow*(.63+.5*grain+.21*old)*(1.-edge*.54);
    c*=mix(vec3(.153,.121,.107),vec3(1.),outside);
    o=vec4(air(c,w,eye),1.);return;
 }
 else if(mat==55){
    // Old cedar strakes under many coats of tung oil and pitch: worn pale on
    // the rubbing edges, silted and green towards the water, wet below it.
    float up=smoothstep(.62,.90,abs(N.y));
    vec2 a=vec2(L.x,mix(L.y*1.35+abs(L.z)*.55,L.z,up));
    float grain=vn(a*vec2(5.,130.))*.45+vn(a*vec2(23.,420.))*.30+fbm(a*vec2(2.3,17.))*.40;
    float st=a.y*7.2;
    float seam=smoothstep(.055,.012,abs(fract(st)-.5));
    float plank=hs(vec2(floor(st+.5),floor(a.x*.42+hs(vec2(floor(st+.5),7.))*3.)));
    float butt=smoothstep(.012,.003,abs(fract(a.x*.42+hs(vec2(floor(st+.5),7.))*3.)-.02));
    float nail=smoothstep(.0065,.004,length((fract(vec2(a.x*4.2,st+.18))-.5)*vec2(.238,.139)));
    float worn=smoothstep(.55,.85,fbm(L.xz*vec2(3.1,2.)+L.y*5.)+.28*smoothstep(.09,.24,L.y));
    n=bump(n,grain*.6-1.1*seam-.8*butt-.4*nail,.0030);
    al=mix(vec3(.020,.015,.012),vec3(.105,.070,.045),grain*(.55+.75*plank));
    al=mix(al,vec3(.205,.160,.118)*(.55+.7*grain),worn*.55*(.5+.5*plank));
    al*=1.-.78*max(seam,butt)-.5*nail;
    float hgt=w.y+.012*sin(w.x*3.+T)+.02*(fbm(L.xz*9.)-.5);
    float silt=smoothstep(.150,.045,hgt);
    al=mix(al,vec3(.062,.070,.040)*(.6+.8*grain),silt*.72);
    al*=1.-.55*smoothstep(.055,.022,hgt);
    al+=vec3(.104,.044,.012)*burn*.8*exp(-3.4*distance(L,vec3(-2.6,.56,.32)));
    gl=.045+.12*smoothstep(.06,.02,hgt); ro=.36;
 }
 else if(mat==95){
    // Deck boards, silvered by weather, dark where feet and wet rope have been.
    float id=floor(L.x*7.1);
    float g=vn(vec2(L.x*150.+id*7.,L.z*5.))*.5+vn(vec2(L.x*460.,L.z*16.+id))*.3+fbm(vec2(L.x*22.,L.z*2.2+id))*.4;
    float tone=hs(vec2(id,3.));
    float knot=smoothstep(.72,.80,vn(vec2(L.x*9.,L.z*3.3)+id));
    float foot=smoothstep(.62,.30,abs(L.z)+.18*(fbm(L.xz*3.)-.5));
    n=bump(n,g,.0026);
    al=mix(vec3(.070,.056,.044),vec3(.265,.225,.180),g*(.62+.5*tone));
    al=mix(al,vec3(.055,.038,.027),knot*.6);
    al*=1.-.30*foot*(.6+.6*fbm(L.xz*7.));
    al=mix(al,vec3(.075,.085,.050),smoothstep(.55,.72,abs(L.z)+.25*fbm(L.xz*6.))*.4);
    al+=vec3(.16,.066,.016)*burn*exp(-3.1*distance(L,vec3(-2.6,.42,.32)));
    al*=1.-.35*wet*smoothstep(.45,.75,fbm(L.xz*2.1+8.));
    gl=.05;ro=.42;
 }
 else if(mat==96){
    // Bamboo and hemp: honey-brown, darker at the nodes.
    float q=L.x*3.1+L.z*2.3+L.y*2.7;
    float g=vn(vec2(q*5.,(L.y+L.z)*210.))*.6+vn(vec2(q*33.,(L.y-L.z)*90.))*.4;
    float node=smoothstep(.06,.0,abs(fract(q*1.7)-.5));
    al=mix(vec3(.095,.062,.030),vec3(.310,.215,.108),g)*(1.-.55*node);
    al=mix(al,vec3(.120,.115,.085)*(.6+.6*g),smoothstep(.5,.75,fbm(vec2(q*2.,g))) *.5);
    n=bump(n,g*.5+node,.0012);gl=.06;ro=.34;
 }
 else if(mat==56){al=vec3(.009,.011,.014);}
 else if(mat==57){
    if(L.z>3.){ // black tiles: cover rows over channel rows, each course lapping the next
        vec2 uv=L.xy;
        bool rib=L.z>4.5;
        float c=fract(uv.x*4.255)-.5;
        float course=fract(uv.y*5.6+.13*hs(vec2(floor(uv.x*4.255),2.)));
        float id=hs(vec2(floor(uv.x*4.255)+(rib?.5:0.),floor(uv.y*5.6)));
        float fine=1.-smoothstep(.25,1.1,max(fwidth(uv.x*4.255),fwidth(uv.y*5.6)));
        float ch=rib?.7:mix(.45,1.-.8*abs(c)*2.,fine);
        float lapd=mix(.75,smoothstep(.0,.16,course)*(1.-.25*course),fine);
        float g1=fbm(uv*vec2(3.1,1.7)+w.z*.3),g2=vn(uv*41.);
        n=bump(n,(ch*.6+course*.45*fine+.10*g2)*mix(.3,1.,fine),.018);
        al=mix(vec3(.020,.022,.026),vec3(.105,.110,.122),.30*id+.40*g1+.22*g2);
        al*=.52+.60*lapd;al*=rib?1.12:.55+.45*ch;
        al=mix(al,vec3(.120,.112,.092)*(.6+.6*g2),smoothstep(.60,.78,g1+.16*id)*.55);
        al=mix(al,vec3(.045,.066,.030)*(.6+.8*g2),smoothstep(.50,.72,fbm(uv*vec2(1.3,.9)+7.)+.18*(1.-ch))*.62*moss);
        float cap=snowy*smoothstep(.24,.62,abs(N.y)+.16*g1-.10*id);
        al=mix(al,vec3(.60,.64,.70)*(.84+.14*g1+.10*ch),cap*.94);
        gl=.050+.05*wet*(1.-cap);ro=.46;
    }else if(L.z<-.5){
        float f=.58*fbm(w.xy*1.6+w.z)+.42*vn(w.xz*9.);
        vec3 leaves=mix(vec3(.014,.035,.026),vec3(.074,.091,.054),f);
        leaves=mix(leaves,vec3(.20,.207,.22),snowy*smoothstep(.34,.83,f+.27*N.y));
        al=leaves; wr=.45;
    }else{
        // Hills as an ink wash over real relief. L.x share of the ridge's height, L.y which ridge.
        float y=w.y,rel=L.x,lay=L.y;
        vec3 vd=(w-eye)/d;
        vec2 a=vec2(w.x*.83+w.z*.56,w.x*-.56+w.z*.83);
        float run=fbm(a*.09+y*.04+lay*7.);
        float fall=fbm(vec2((a.x+a.y*.4)*.62+run*3.,y*.10+lay*3.));         // long strokes down the slope
        float fall2=ridg(vec2((a.y-a.x*.3)*1.05+run*4.,y*.17));
        float dabs=vn(vec2(a.x*1.9+a.y,y*2.2))*.6+vn(vec2(a.y*4.1,y*4.7))*.4;
        vec3 l=normalize(vec3(sun.x,.62,sun.z));
        float lit=clamp(dot(n,l)*.62+.38,0.,1.);
        float rim=pow(1.-clamp(abs(dot(n,vd)),0.,1.),3.);
        float inkd=.10+.50*smoothstep(.10,.85,rel)+.42*(1.-lit)+.55*(fall-.48)+.22*(fall2-.52)+.18*rim;
        inkd+=.16*smoothstep(.60,.80,dabs)*(1.-lit*.6)*smoothstep(.2,.6,rel);
        inkd=clamp(inkd,0.,1.);
        vec3 deep=pow(hA,vec3(3.4))*.070+vec3(.004,.005,.008);
        vec3 mid=hA*hA*.40;
        vec3 c=mix(mid,deep,smoothstep(.10,.92,inkd));
        float ochre=smoothstep(.50,.80,fbm(a*.05+4.+lay*5.)+.30*lit-.25*rel);  // rose or ochre laid over the ink
        c=mix(c,hB*hB*(.40-.28*inkd),ochre*.42);
        c=mix(c,c*vec3(.72,1.18,.98),moss*(1.-ochre)*.40);
        if(snowy>.001){float sn=smoothstep(.40,.74,n.y*.72+.46*(1.-inkd)+.30*(run-.5)+.10);c=mix(c,mix(vec3(.50,.57,.68),vec3(.80,.80,.82),lit),snowy*sn*.82);}
        vec3 pap=sky(normalize(vec3(vd.x,.055,vd.z)))*mix(fogM,1.,.55)*mix(vec3(1),hB,.22);
        float veil=fbm(a*vec2(.030,.045)+vec2(.012*T,2.+lay*3.));
        float foot=smoothstep(.62,.02,rel-.42*(veil-.5));      // mist lies at the foot of every ridge
        float farm=.10+.52*lay+.25*(1.-exp(-pow(d*max(fogK,.0045)*.7,1.7)));
        float k=1.-(1.-.95*foot)*(1.-clamp(farm,0.,.82));
        o=vec4(mix(c,pap,clamp(k,0.,.985)),1.);return;
    }
 }
 else if(mat==58){
    // Paper behind a carved lattice; some rooms are lit, the others hold a little sky.
    vec2 q=L.xy+.5;
    float hh=hs(vec2(L.z*1.7,3.)),st=hs(vec2(L.z*2.3,9.));
    vec2 k;float bar;
    if(st<.36){k=abs(fract(q*vec2(4.,5.))-.5);bar=max(k.x,k.y);vec2 z=abs(fract(q*vec2(4.,5.)+.5)-.5);bar=max(bar,.5-min(z.x,z.y)*step(.26,min(z.x,z.y))*0.-.02);bar=max(k.x,k.y);}
    else if(st<.70){vec2 a=mat2(.7071,.7071,-.7071,.7071)*(q-.5)*vec2(5.2,6.8);k=abs(fract(a)-.5);bar=max(k.x,k.y);}
    else{vec2 a=abs(q-.5)*2.;float f=max(a.x,a.y);bar=.5-abs(fract(f*3.2)-.5)*1.;k=abs(fract(q*vec2(2.,3.)+.5)-.5);bar=max(1.-bar-.5,0.)+0.;bar=max(max(bar*.99,.5-min(k.x,k.y)),0.);}
    float aw=max(fwidth(q.x*5.),fwidth(q.y*6.));
    float wood=mix(smoothstep(.405,.440,bar),.30,smoothstep(.18,.7,aw));
    wood=max(wood,smoothstep(.475,.49,max(abs(L.x),abs(L.y))));
    float paper=.80+.16*vn(q*vec2(40.,55.))+.10*fbm(q*6.+hh*9.);
    float on=burn*smoothstep(.26,.62,hh);
    float glow=exp(-2.1*dot(vec2(L.x*.9,L.y+.12),vec2(L.x*.9,L.y+.12)));
    vec3 lit=mix(vec3(1.05,.40,.105),vec3(1.62,.86,.34),glow)*glow*(.90+.05*sin(3.*T+61.*hh));
    vec3 R=reflect(-v,n);
    vec3 dim=upC*.085*paper+sky(vec3(R.x,abs(R.y),R.z))*.035;
    vec3 c=dim+lit*on*paper*.80;
    c=mix(c,vec3(.030,.021,.016)*(.6+dot(upC,vec3(.33)))+lit*on*.05,wood);
    o=vec4(air(c,w,eye),1.);return;
 }
 else if(mat==98){
    // Silk lantern by the water.
    float rb=abs(fract(atan(N.x,N.z)*1.9099)-.5),k=smoothstep(.44,.49,rb);
    vec3 c=mix(vec3(.62,.13,.02),vec3(1.9,.80,.20),pow(abs(dot(n,v)),1.3))*(1.-.55*k)*(.93+.05*sin(T*5.+w.x*3.));
    o=vec4(air(c*max(burn,.55),w,eye),1.);return;
 }
 else if(mat==97){
    // Lime wash over brick: rain below the eaves, damp from the ground, bare patches.
    vec2 q=L.xy;float H=L.z;
    float st=fbm(vec2(q.x*1.7,q.y*.42))*.6+fbm(vec2(q.x*8.5,q.y*.8+3.))*.4;
    float hi=smoothstep(1.5,.0,H-q.y),lo=smoothstep(1.25,.10,q.y);
    float run=smoothstep(.50,.92,st*.72+.34*hi+.30*lo);
    float a=fbm(q*1.1+31.),fi=fbm(q*19.)*.6+vn(q*83.)*.4;
    float pe=smoothstep(.655,.690,a+.20*lo+.05*hi+.04*(fi-.5));
    vec2 b=q*vec2(3.9,13.5);b.x+=.5*mod(floor(b.y),2.);vec2 e=abs(fract(b)-.5);
    float lodk=1.-smoothstep(.3,1.2,fwidth(q.y*13.5));
    float mort=smoothstep(.40,.47,max(e.x*.72+.115,e.y))*lodk;
    n=bump(n,fi*.22-pe*(.5+.3*mort)+a*.3,.012);
    al=mix(vec3(.74,.735,.725),vec3(.30,.305,.30),run*.74)*(.92+.14*fi);
    al=mix(al,mix(vec3(.205,.200,.200),vec3(.42,.41,.39),mort)*(.7+.5*hs(floor(b))),pe*.86);
    al=mix(al,vec3(.105,.135,.075)*(.6+.8*fi),smoothstep(.52,.80,lo*.72+fbm(q*2.7)*.45)*.60*(.35+.65*moss));
    float under=smoothstep(.0,.55,H-q.y);al*=.58+.42*under;
    gl=.012;
 }
 else if(mat==99){
    // Dressed granite: staggered blocks with worn arrises, lichen, moss in the beds, a tide line.
    vec3 an=abs(N);
    vec2 q=an.y>.72?w.xz:(an.x>an.z?vec2(w.z,w.y):vec2(w.x,mix(w.y,w.z,step(.5,an.y))));
    float row=floor(q.y/.345);
    float ln=.78+.42*hs(vec2(row,1.7));
    vec2 p=vec2(fract(q.x/ln+.5*row+.37*hs(vec2(row,8.))),fract(q.y/.345));
    vec2 id=vec2(floor(q.x/ln+.5*row+.37*hs(vec2(row,8.))),row);
    vec2 h=min(p,1.-p)*vec2(ln,.345);
    float g=fbm(q*4.3+w.x),f=n3(w,33.),s=n3(w,150.);
    float jd=min(h.x,h.y)+.006*(f-.5);
    float joint=1.-smoothstep(.004,.014,jd),worn=1.-smoothstep(.01,.055,jd);
    float pit=smoothstep(.60,.80,f*.6+s*.4);
    // Two hundred years of weather. vt: upright faces, sx: along the face.
    float vt=1.-step(.72,an.y),sx=an.x>an.z?w.z:w.x;
    float A=fbm(vec2(sx*.47+3.1,w.y*.62)+.13*w.xz),B=fbm(q*1.7+vec2(17.,5.));
    float chip=worn*smoothstep(.52,.66,fbm(q*5.3+id*3.7)+.12*(f-.5));
    float crk=smoothstep(.905,.955,ridg(q*1.15+vec2(5.,2.)+.22*vec2(f,s)))*smoothstep(.46,.60,fbm(q*.63+8.));
    n=bump(n,.42*g+.16*f+.05*s-.55*worn*worn-joint-.14*pit-1.15*chip-.9*crk+.55*(B-.5)+.8*(hs(id+31.)-.5),.017);
    al=mix(vec3(.075,.076,.080),vec3(.275,.262,.240),.45*g+.28*f+.22*s)*(.74+.46*hs(id));
    al=mix(al*vec3(.90,.97,1.06),al*vec3(1.05,1.0,.90),hs(id+7.));
    float odd=hs(id+17.);al*=odd>.90?1.42:odd<.09?.60:1.;                      // a block put in later, one gone dark
    al*=mix(.58,1.34,smoothstep(.27,.73,A))*(.86+.30*B);
    al=mix(al,al*vec3(1.42,1.06,.66),smoothstep(.52,.72,fbm(q*.83+47.))*.62);     // iron in the stone
    al=mix(al,vec3(.30,.285,.255)*(.7+.6*s),chip*.50);
    al*=1.-(.26+.44*smoothstep(.35,.62,B))*joint-.20*pit-.62*crk;
    float drip=smoothstep(.52,.86,fbm(vec2(q.x*4.6,q.y*.38+2.))+.10*g);
    al*=1.-.30*drip*vt;
    float so=fbm(vec2(sx*2.3+9.,w.y*.15+1.))*.58+fbm(vec2(sx*8.7,w.y*.33+5.))*.42,soot=smoothstep(.485,.66,so)*vt;
    al=mix(al,vec3(.030,.032,.034)*(.8+.6*f),soot*.66);                                // black runs where the water comes down
    float li=smoothstep(.56,.72,fbm(vec2(sx*3.9+31.,w.y*.52+2.)))*smoothstep(.50,.64,fbm(vec2(sx*.9+11.,w.y*.9)))*vt;
    al=mix(al,vec3(.46,.45,.42)*(.75+.5*f),li*.55);                                     // lime that has sweated out of the joints
    al=mix(al,vec3(.058,.070,.042)*(.7+.7*f),smoothstep(1.25,.18,w.y+.9*(A-.5))*vt*.62);  // green film above the water
    al=mix(al,vec3(.36,.36,.31)*(.7+.5*s),smoothstep(.70,.80,fbm(q*7.7+13.)+.10*(f-.5))*.55);
    float ms=smoothstep(.52,.74,fbm(q*1.9+21.)+.24*smoothstep(1.1,.05,w.y)+.22*worn+.12*step(.72,an.y));
    al=mix(al,vec3(.060,.092,.034)*(.55+.9*s),ms*.72*(.25+.75*moss));
    float tide=.10+.05*vn(vec2(q.x*2.7,1.))+.03*(f-.5);
    al=mix(al,vec3(.040,.050,.032),smoothstep(tide+.20,tide,w.y)*.7);
    al*=.46+.54*smoothstep(tide-.05,tide+.03,w.y);
    if(snowy>.5){float sn=smoothstep(.62,.86,N.y+.18*(g-.5));al=mix(al,vec3(.66,.69,.74),sn*.92);}
    float wv=vn(vec2(w.z*3.1+T*.75,w.y*6.2+T*2.))+vn(vec2(w.z*2.-T*.68+w.x,w.y*4.+T*.89));
    al+=vec3(.07,.09,.10)*smoothstep(1.18,1.62,wv)*exp(-1.1*max(w.y,0.))*(1.-snowy*.5);
    gl=.045+.16*smoothstep(tide+.02,tide-.05,w.y);ro=.40;
 }
 else if(mat==59){
    // Hood: split bamboo in a herringbone weave, one mat over oak leaves, tarred
    // black, rubbed brown on the crown and along the lashings.
    float ar=atan(abs(L.z)*.70,max(L.y-.62,.001));
    vec2 a=vec2(L.x,mix(ar*.86,1.35-L.y*.92,smoothstep(1.02,.90,L.y))*sign(L.z));
    vec2 st=a*vec2(52.,60.);
    vec2 c=floor(st),f=fract(st);
    float k=mod(c.x+c.y,4.);
    bool over=k<2.;
    vec2 q=over?f:f.yx;
    float strip=1.-pow(abs(q.y*2.-1.),6.);
    float dome=1.-.55*pow(abs((over?fract((st.x+c.y)*.5):fract((st.y+c.x)*.5))*2.-1.),3.);
    float fib=vn(over?st*vec2(1.2,17.):st*vec2(17.,1.2));
    float loom=strip*dome*(.72+.42*fib)*(.70+.5*hs(c+(over?0.:31.)));
    float fine=1.-smoothstep(.30,1.4,max(fwidth(st.x),fwidth(st.y)));
    loom=mix(.50,loom,fine);
    float age=fbm(a*vec2(5.,3.))+.22*vn(a*vec2(11.,70.));
    float crown=smoothstep(1.20,1.46,L.y);
    float rub=smoothstep(.46,.80,age+.22*crown);
    n=bump(n,loom+.3*age,.0030);
    al=mix(vec3(.008,.008,.009),vec3(.050,.043,.036),loom)*(.45+.95*age);
    al=mix(al,vec3(.190,.138,.082)*(.25+.95*loom),rub*.24);
    float drip=smoothstep(.55,.85,vn(vec2(L.x*19.,L.y*1.5)))*smoothstep(1.15,.45,L.y);
    al*=1.-.45*drip;
    al=mix(al,vec3(.070,.082,.040)*(.4+loom),smoothstep(.62,.80,age+.3*smoothstep(.75,.35,L.y))*.45);
    if(snowy>.5){float sn=smoothstep(.55,.82,N.y*.8+.35*age);al=mix(al,vec3(.66,.69,.75),sn*.85);}
    tr=vec3(.19,.103,.044)*(.40-.36*loom);
    gl=.040;ro=.38;
 }
