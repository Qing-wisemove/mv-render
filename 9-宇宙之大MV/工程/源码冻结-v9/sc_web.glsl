// Cosmic web; near the end the threads gather into a six-fold crystal. A=(travel, gather 0..1, bright, scale of flake on screen)
uniform sampler2D flk;
void main(){vec2 p=scr(); float g=A.y; vec3 ro=vec3(.3,.2,A.x),rd=normalize(vec3(p,1.7)); rd.xy=rot(T*.02)*rd.xy; vec3 c=vec3(0); float dt=.062,t=.30+dt*dith(); 
 for(int i=0;i<84;i++){vec3 q=(ro+rd*t)*1.75; vec3 w=q+.35*vec3(n3(q*1.3+3.),n3(q*1.3+17.),n3(q*1.3+31.)); float a=n3(w*1.15)+.35*n3(w*2.7+5.)-.675,b=n3(w*1.15+40.)+.35*n3(w*2.7+25.)-.675; float d2=a*a+b*b; float f=exp(-d2*620.)*(.35+1.7*n3(q*8.))+.045*exp(-d2*60.); float nd=exp(-d2*1500.)*smoothstep(.60,.78,n3(q*1.9+8.)); float fa=exp(-t*.42)*smoothstep(.2,.7,t);
  c+=(mix(vec3(.22,.36,.85),vec3(.62,.80,1.),f)*f*.9+vec3(1.,.86,.66)*nd*12.)*fa*dt*1.7; t+=dt;}
 c*=2.1*A.z; vec3 gal=skystars(normalize(vec3(p*.5,1.)),2./R.y*.5); c+=gal*.35*(1.-g);
 float m=texture(flk,rot(PI/6.*0.)*p/A.w*.5+.5).r; float in_=mix(1.,smoothstep(.05,.45,m),g); c*=in_*(1.+g*1.2); o=vec4(c,1);}
