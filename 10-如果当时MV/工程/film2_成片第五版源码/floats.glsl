#version 430
// Static instance rows, in metres and scene seconds. No image-space mask.
uniform mat4 VP;
uniform float sceneTime;
in vec4 rest,source,eventData,pigment;
out vec3 w,N;
out vec2 uv;
out vec4 E;

void main(){
    float t=sceneTime;
    float phase=6.283185*pigment.x;
    float rate=pigment.y;
    float hit=rest.z;
    float age=max(0.,t-hit);
    float after=t-eventData.z;
    float gain=eventData.w;
    float u=clamp(after/(eventData.z>=206.5?17.:9.6),0.,1.);
    float arc=sin(3.14159265*u);
    arc*=arc;
    float wake=gain*exp(-.67*abs(after));
    if(eventData.z>=206.5) wake*=smoothstep(0.,.24,after);
    vec2 p=rest.xy;
    p.x+=age*(.057+.008*sin(.26*rest.y+.8));
    p.x+=gain*(.16*smoothstep(0.,1.,u)+.006*arc*sin(6.283185*u));
    p.y+=eventData.y*smoothstep(0.,1.5,t-eventData.x)
         +.009*gain*arc*sin(6.283185*u+phase);
    float bob=sin(2.3*age+phase);
    vec3 centre=vec3(p.x,.005+(.001+.0016*wake)*bob,p.y);
    float spin=phase+(.047+.082*rate)*age+.16*gain*arc;
    float pitch=(.028+.046*wake)*bob;
    if(t<hit){
        // Attached to a real flower until release. A shared gust carries
        // a group, then individual tips spiral, stall and rotate into contact.
        float span=hit-source.w;
        float flight=clamp(t-source.w,0.,span);
        float f=flight/span;
        float sweep=f*f*(3.-2.*f);
        float env=4.*f*(1.-f);
        float swing=phase+flight*(2.3+2.4*rate);
        float tumble=phase*2.3+flight*(3.7+3.7*pigment.z);
        float wind=.48*sin(.61*rest.x+.29*rest.y+.83*(t-206.5));
        vec3 shift=vec3(wind+(.21+.25*rate)*sin(swing)+.15*cos(tumble),
                        .19*sin(swing+.6)+.095*cos(tumble)+.66*(1.-f),
                        (.21+.24*pigment.w)*cos(swing)+.16*sin(tumble));
        centre=mix(source.xyz,centre,sweep)+shift*env;
        // End the last downward stroke tangentially without dipping under.
        centre.y=max(centre.y,.005+.001*bob+.03*env);
        float loose=smoothstep(0.,.43,hit-t);
        spin+=loose*((flight-span)*(1.3+2.7*rate)+.88*sin(swing)+.44*sin(tumble));
        pitch+=loose*((flight-span)*(1.4+2.9*pigment.w)+1.16*sin(tumble));
    }
    E=pigment;
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    vec3 X=vec3(cos(spin),0.,sin(spin));
    vec3 Z=vec3(-X.z,0.,X.x)*cos(pitch)+vec3(0.,sin(pitch),0.);
    N=cross(Z,X);
    w=centre+rest.w*(X*.76*uv.x+Z*uv.y);
    gl_Position=VP*vec4(w,1.);
    gl_ClipDistance[0]=w.y;
}
