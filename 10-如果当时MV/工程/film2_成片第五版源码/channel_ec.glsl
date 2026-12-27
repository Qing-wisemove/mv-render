// Raking light in the channel between the step and the gunwale.
// All distances are on the water plane. Sample the same wave field as the
// scene mirror, down to the capillary ripples around the last petal.
uniform int closeEC;
uniform vec3 pointEC;

vec3 channelEC(vec3 mirror, vec2 p, vec2 slope, float flecks) {
    float age = max(0., T-pointEC.z);
    vec2 offset = p-pointEC.xy;
    float radius = max(length(offset),.0001);
    float train = radius-.192*age;
    float grain = vn(19.*p+vec2(.10,-.21)*T)-.5;
    float phase = train+.0065*grain;
    float impulse = smoothstep(.0,.062,age)*exp(-1.24*age);
    float curl = sin(184.*phase)*bell((phase+.008)*41.)*impulse;
    vec2 normal = .69*slope+.077*curl*offset/radius;
    float small = vn(p*vec2(36.,58.)+vec2(.29,-.52)*T)-.5;
    vec2 v = p+normal*vec2(2.4,3.24)+vec2(.018,.016)*small;
    // The far edges of the reflected papers peel apart in the wake.
    bool detail = closeEC==2;
    float mid = detail ? pointEC.y : .5*(-7.98+boat.y-.66);
    float dist = detail ? .128 : .23+.30*(boat.y+6.75);
    float scale = detail ? .195 : .72;
    vec2 h = (v-vec2(detail ? pointEC.x : lp.x+.98,mid))/scale;
    float sep = dist/scale;
    float edge = abs(h.y)-sep-.15*h.x-.18*h.x*h.x;
    float light = smoothstep(-.43,.13,edge)*(1.-smoothstep(.49,1.67,edge));
    float ribs = atan(h.x,abs(h.y)-sep-.68);
    float rib = pow(.5+.5*cos(32.*ribs),9.);
    float shine = light*(1.-.48*rib)*(.80+.39*grain+.32*small);
    vec3 ink = vec3(.004,.009,.018)+min(mirror,vec3(.81))*(.15+.16*grain);
    vec3 paper = mix(vec3(1.17,.021,.015),vec3(.91,.94,1.15),step(0.,h.y));
    float strand = h.y+.102*h.x+.121*grain;
    float lit = bell(strand*11.)*bell(h.x*1.05)*(.05+1.68*flecks);
    float hot = bell(strand*25.)*bell(h.x*1.54);
    vec3 amber = vec3(2.45,.98,.142)*(lit+.77*hot);
    vec3 surface = ink + paper*shine*(detail ? .82 : .66) + amber*(detail ? .091 : .64);
    // A passing wave catches the sky on one face and the lamp on the other.
    surface *= 1.-.62*smoothstep(.01,.38,-curl);
    surface += vec3(1.7,1.27,.93)*pow(max(0.,curl),2.)*(.76+.65*offset.y/radius);
    float opening = smoothstep(207.16,207.97,T);
    return mix(ink*.57,surface,.16+.84*opening);
}
