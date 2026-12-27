/* 前程似锦 · 着色器层：天空与云（可以变成丝线绣的云锦）、积水广场的倒影、起伏的织锦。
 * 每个着色器都只由传进来的时间决定。画完以后 drawImage 到 2D 画布上，人物和道具再画在上面。 */
(() => {
'use strict';
const M = MV.M, W = 1920, H = 1080;
const QC = window.QC = window.QC || {};
let gl, cv; const PR = {};
const VS = 'attribute vec2 p; varying vec2 uv; void main(){ uv = p*.5+.5; gl_Position = vec4(p,0.,1.); }';
const COMMON = `precision highp float; varying vec2 uv; uniform vec2 res; uniform float t;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
const mat2 R2 = mat2(.8,.6,-.6,.8);
float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<6;i++){ s+=a*vn(p); p=R2*p*2.03+17.1; a*=.5; } return s; }
float fbm3(vec2 p){ float a=.5, s=0.; for(int i=0;i<3;i++){ s+=a*vn(p); p=R2*p*2.03+17.1; a*=.5; } return s; }
`;
const FS = {
  // 天空。坐标：px = 1920×1080 画面坐标（y 向下）
  sky: COMMON + `
uniform float hor, cover, cscale, wind, silk, starA, haze, weave, sunR, seed, soft; uniform vec2 sun;
uniform vec3 cTop, cMid, cHor, cSun, cLit, cShade, cEdge;
float dens(vec2 q){ vec2 w = vec2(fbm3(q*.9+seed), fbm3(q*.9+seed+9.7)); return fbm(q*vec2(.62,1.)+w*1.25+seed*3.1); }
void main(){
  vec2 px = vec2(uv.x*1920., (1.-uv.y)*1080.);
  float up = (hor-px.y)/1080.;                       // 地平线以上的高度
  float k = clamp(up/ max(.2,(hor/1080.)),0.,1.);
  vec3 col = mix(cHor, cMid, smoothstep(0.,.42,k)); col = mix(col, cTop, smoothstep(.34,1.,k));
  float ds = length((px-sun)*vec2(1.,1.15))/1080.;
  col += cSun*(.55*exp(-ds*5.5)+.30*exp(-ds*2.0));
  if(starA>0.){ vec2 g=floor(px/5.), f=fract(px/5.)-.5; float r=h21(g+seed); if(r>.9905){ float tw=.6+.4*sin(t*(1.+3.*h21(g+3.))+r*90.); col+=vec3(.85,.92,1.)*starA*tw*smoothstep(.45,.0,length(f))*(.35+.65*h21(g+7.))*smoothstep(.02,.35,k); } }
  if(sunR>0.){ float d=length(px-sun); col=mix(col, cSun*1.0+vec3(.12), smoothstep(sunR+1.5,sunR-1.5,d)); }
  if(up>0. && cover>0.){
    float z = 1./(up+.085);
    vec2 q = vec2((px.x-960.)/1080.*z*.55, z*.95)*cscale + vec2(wind*t, wind*t*.22);
    float d = dens(q);
    float th = 1.-cover;
    float a = smoothstep(th-.02, th+soft, d);
    // 受光：往太阳方向挪一点看密度差
    vec2 toSun = normalize(vec2((sun.x-px.x)/1080.*z*.55, -.55)+1e-4);
    float d2 = dens(q+toSun*.10);
    float lit = clamp((d-d2)*4.2+.42,0.,1.);
    float thin = 1.-smoothstep(th, th+soft*1.7, d);
    float near = exp(-ds*2.4);
    vec3 cc = mix(cShade, cLit, smoothstep(.25,.95,lit)*(.45+.55*near)+.18*near);
    cc += cEdge*thin*(.25+1.2*near)*.8;
    if(silk>0.){
      // 绣出来的云：线顺着云的走势排，颜色按层换线
      float e=.02; vec2 gr = vec2(dens(q+vec2(e,0.))-d, dens(q+vec2(0.,e))-d); vec2 dir = normalize(vec2(-gr.y,gr.x)+1e-5);
      float layer = floor(d*26.); float fl = fract(d*26.);
      float sx = dot(px, vec2(.978,.208)); float ro = dot(px, vec2(-.208,.978))+sin(sx*.012+layer)*2.;
      float strand = .5+.5*sin(ro*2.4+h21(vec2(floor(sx/38.+h21(vec2(floor(ro/2.6),layer))*2.),floor(ro/2.6)))*5.);
      float stitch = h21(vec2(floor(sx/34.+h21(vec2(floor(ro/2.6),1.))*3.), floor(ro/2.6)));
      float m = mod(layer,5.);
      vec3 s1 = m<1.? mix(cLit,cHor,.6) : m<2.? cLit : m<3.? mix(cLit,cShade,.38) : m<4.? mix(cLit,cShade,.70) : mix(cShade,cTop,.35);
      s1 = mix(s1, cc, .42);
      vec3 sc = s1*(.62+.42*strand+.26*stitch);
      sc = mix(sc, cEdge*(.75+.45*strand), .85*smoothstep(.10,.02,abs(fl-.07)));           // 每一层边上一圈金线
      sc += vec3(1.,.93,.78)*pow(max(0.,sin(sx*.006-ro*.004-t*.55+layer*.7)),14.)*.16*strand;   // 丝光慢慢扫过去
      float rv = smoothstep(-.22,.22, weave*1.75-.30-length((px-sun)*vec2(1.,1.25))/1500.-(vn(px*.006)-.5)*.30);
      float tip = 0.;
      cc = mix(cc, sc, silk*rv); cc += cEdge*tip*silk*.8;
      a = mix(a, smoothstep(th-.01, th+.02, d), silk*rv);
    }
    float fade = smoothstep(0.,.05+haze*.12,up);
    col = mix(col, cc, a*fade*.96);
  }
  col = mix(col, cHor+cSun*.35*exp(-ds*3.), haze*exp(-abs(up)*16.));
  col += (h21(px+fract(t)*61.)-.5)/255.*2.;
  gl_FragColor = vec4(col,1.);
}`,
  // 积水的广场：tex = 已经画好的上半幅画面，按地平线镜像下来；地砖有缝、有深浅、有的积水有的干
  plaza: COMMON + `
uniform sampler2D tex; uniform float hor, tile, wet, ripple, vx, zoom, gridA, bloomK, bloomR; uniform vec2 bloomC; uniform vec3 cNear, cFar, cLine, cGlow;
vec3 S(vec2 p){ return texture2D(tex, vec2(clamp(p.x/1920.,0.002,.998), 1.-clamp(p.y/1080.,.002,.998))).rgb; }
void main(){
  vec2 px = vec2(uv.x*1920., (1.-uv.y)*1080.);
  float dy = px.y-hor; if(dy<0.){ gl_FragColor=vec4(0.); return; }
  float z = 1./(dy/1080.+.0035);
  vec2 g = vec2((px.x-960.)/1080.*z, z)*tile*zoom + vec2(vx, 0.);
  vec2 id = floor(g), f = fract(g);
  vec2 aw = vec2(z*tile*zoom/1080.*1.3, z*z*tile*zoom/1080.*1.2);
  vec2 ln = smoothstep(aw*1.6+.012, aw*.4+.004, min(f,1.-f));
  float line = max(ln.x,ln.y)*(1.-smoothstep(.2,.8,max(aw.x,aw.y)));
  float r1 = h21(id), r2 = h21(id+31.);
  float pud = smoothstep(.40,.62, fbm(g*.33+5.)+.18*wet+ (r1-.5)*.10);
  float w = clamp(pud*wet+wet*.30,0.,1.);
  float far = exp(-dy/260.);
  vec2 off = (vec2(vn(vec2(px.x*.03, dy*.12*(1.+3.*far))-t*.5), vn(vec2(px.x*.022+40., dy*.16*(1.+3.*far))+t*.6))-.5)*ripple*(1.+dy*.03);
  off += (vec2(r1,r2)-.5)*vec2(9.,16.)*(1.-pud)*(dy/500.);
  vec3 rf = vec3(0.); float sp = mix(26.,3.5,pud)*(.25+dy/420.);
  for(int i=0;i<9;i++){ float o=(float(i)-4.)/4.; rf += S(vec2(px.x+off.x+ (h21(px+float(i))-.5)*sp*.9, hor-dy*.94+off.y+o*sp)); }
  rf/=9.;
  float fr = mix(.30,1.,exp(-dy/ 420.));
  vec3 base = mix(cFar, cNear, smoothstep(0.,640.,dy))*(.90+.17*r1);
  vec3 col = mix(base, rf*(.92+.08*r2)+base*.10, w*fr);
  col = mix(col, cLine, line*gridA*(1.-.45*pud));
  // 从一点开始，砖缝里亮起来（花 / 光）
  if(bloomK>0.){ float d=length((px-bloomC)*vec2(1.,2.6)); col += cGlow*max(ln.x,ln.y)*bloomK*smoothstep(bloomR,bloomR*.5,d); }
  col += (h21(px+fract(t)*37.)-.5)/255.*2.;
  gl_FragColor = vec4(col,1.);
}`,
  // 起伏的织锦：tex = 纹样；reveal = 从下往上织到哪
  cloth: COMMON + `
uniform sampler2D tex; uniform float wave, scale, reveal, sheen, vig; uniform vec2 pan; uniform vec3 cLight, cEmpty;
float hgt(vec2 p){ return fbm3(p*1.6+vec2(t*.10,-t*.07))*.9+.35*sin(p.x*2.1+p.y*1.2+t*.5+2.*vn(p*.8)); }
void main(){
  vec2 p = (uv-.5)*vec2(1.7778,1.); float e=.012; float h=hgt(p);
  vec2 g = vec2(hgt(p+vec2(e,0.))-h, hgt(p+vec2(0.,e))-h)/e*wave;
  vec2 q = p*scale+g*.05*scale+pan;
  vec3 c = texture2D(tex, fract(q)).rgb;
  vec2 th = q*vec2(300.,300.); float ov = step(.5,fract((floor(th.x)+floor(th.y))*.5));
  float yarn = mix(.5+.5*cos((fract(th.x)-.5)*6.28), .5+.5*cos((fract(th.y)-.5)*6.28), ov);
  c *= .72+.36*yarn;
  vec3 n = normalize(vec3(-g*.8,1.)); vec3 l = normalize(vec3(.45,.55,.62));
  float df = max(0.,dot(n,l)); float sp = pow(max(0.,dot(reflect(-l,n),vec3(0.,0.,1.))),18.);
  c = c*(.30+.95*df)+cLight*sp*sheen*(.5+.5*yarn);
  float edge = reveal*1.1-.05 - uv.y; float on = smoothstep(-.002,.002,edge);
  float warp = pow(.5+.5*cos(uv.x*1920.*.42),3.)*(.35+.4*df);
  c = mix(cEmpty+cLight*warp*.30, c, on); c += cLight*exp(-abs(edge)*180.)*1.4*step(reveal,.999);
  c *= 1.-vig*dot(p,p);
  gl_FragColor = vec4(c,1.);
}` };
const init = () => {
  if (gl) return;
  cv = document.createElement('canvas'); const main = document.getElementById('c'); const sc = Math.max(.25, Math.min(1, +(new URLSearchParams(location.search).get('scale') || 1)));
  cv.width = Math.round(W * sc); cv.height = Math.round(H * sc);
  gl = cv.getContext('webgl', { preserveDrawingBuffer: true, antialias: false, alpha: true, premultipliedAlpha: false });
  if (!gl) throw new Error('WebGL 打不开');
  const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.viewport(0, 0, cv.width, cv.height);
};
const prog = (name) => {
  if (PR[name]) return PR[name];
  const mk = (ty, src) => { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(name + '：' + gl.getShaderInfoLog(s)); return s; };
  const p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, FS[name])); gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = { loc: gl.getUniformLocation(p, a.name), type: a.type }; }
  return (PR[name] = { p, u });
};
const TEX = new Map(); let live;
const upload = (src, dynamic) => {
  let tx = dynamic ? live : TEX.get(src); if (tx && !dynamic) { gl.bindTexture(gl.TEXTURE_2D, tx); return; }
  if (!tx) { tx = gl.createTexture(); if (dynamic) live = tx; else TEX.set(src, tx); }
  gl.bindTexture(gl.TEXTURE_2D, tx); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
  for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
};
const C3 = {}; const c3 = (c) => Array.isArray(c) ? c : (C3[c] || (C3[c] = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16) / 255)));
// 画一个着色器到 ctx。o 里颜色写 '#rrggbb'；o.tex = canvas；o.live = 每帧都要重新上传
QC.shade = (ctx, name, o = {}) => {
  init(); const { p, u } = prog(name); gl.useProgram(p); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  if (o.tex) upload(o.tex, o.live);
  for (const k in u) {
    if (k === 'res') { gl.uniform2f(u[k].loc, cv.width, cv.height); continue; }
    if (k === 'tex') { gl.uniform1i(u[k].loc, 0); continue; }
    const v = k === 't' ? (o.t ?? M.t) : o[k], ty = u[k].type; if (v === undefined) throw new Error(`${name} 缺参数 ${k}`);
    if (ty === gl.FLOAT) gl.uniform1f(u[k].loc, v); else if (ty === gl.FLOAT_VEC2) gl.uniform2f(u[k].loc, v[0], v[1]); else { const c = c3(v); gl.uniform3f(u[k].loc, c[0], c[1], c[2]); }
  }
  gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.flush();
  ctx.drawImage(cv, 0, 0, W, H);
};

// ---------------- 天色 ----------------
const mixC = (a, b, k) => { const A = c3(a), B = c3(b); return [0, 1, 2].map(i => A[i] + (B[i] - A[i]) * k); };
const base = { hor: 640, cover: .5, cscale: 1, wind: .018, silk: 0, starA: 0, haze: .5, weave: 1, sunR: 0, seed: 1, soft: .22, sun: [1250, 640] };
const SKY = QC.SKY = {
  // 夜里
  night: { ...base, cTop: '#060a14', cMid: '#0c1626', cHor: '#1d2c40', cSun: '#0a1018', cLit: '#24344a', cShade: '#0b131f', cEdge: '#1a2838', starA: .9, cover: .44 },
  // 天色将亮未亮：一线冷光
  blue: { ...base, cTop: '#0a1422', cMid: '#1b3046', cHor: '#5f7d8f', cSun: '#2a3338', cLit: '#5d7688', cShade: '#152334', cEdge: '#33424a', starA: .35, cover: .52 },
  // 你要走的那个早晨：地平线上一条暖的，头顶还是冷的
  dawn: { ...base, cTop: '#22374d', cMid: '#5c7a8c', cHor: '#e0ab86', cSun: '#a4552f', cLit: '#f2a98a', cShade: '#3f566b', cEdge: '#7a4a34', cover: .54 },
  rise: { ...base, cTop: '#38556e', cMid: '#8ba3ac', cHor: '#eebf90', cSun: '#8f5228', cLit: '#ffc3a0', cShade: '#5c7488', cEdge: '#8f5a38', cover: .50, soft: .26 },
  // 你走了以后：阴白的天
  grey: { ...base, cTop: '#56666f', cMid: '#7f8d93', cHor: '#b5bcbb', cSun: '#1a1a18', cLit: '#aab4b6', cShade: '#66757d', cEdge: '#141414', cover: .58, soft: .3 },
  // 旧日：褪了色的照片
  memory: { ...base, cTop: '#5d6a70', cMid: '#9c9689', cHor: '#dabf9c', cSun: '#4a2f1a', cLit: '#ead0b2', cShade: '#7e7f80', cEdge: '#5a4020', cover: .48, soft: .3 },
  memnight: { ...base, cTop: '#10181f', cMid: '#232d33', cHor: '#544a40', cSun: '#1a1008', cLit: '#4c4a44', cShade: '#161d22', cEdge: '#241c0c', starA: .7, cover: .42 },
  // 高空
  high: { ...base, cTop: '#071426', cMid: '#1f4568', cHor: '#9cc0cf', cSun: '#a86a3c', cLit: '#ffe0c0', cShade: '#6f8fa6', cEdge: '#7a5030', starA: .3, cover: .55, soft: .3 },
  // 好看云霞
  glow: { ...base, cTop: '#2b3a5c', cMid: '#a8708a', cHor: '#f0a988', cSun: '#7e3a1e', cLit: '#ec9088', cShade: '#6b5c80', cEdge: '#f0b45c', cover: .60, soft: .2, cscale: 1.7 },
};
// QC.sky(ctx, 'dawn', {...}) 或 QC.sky(ctx, ['blue','dawn',k], {...})
QC.sky = (ctx, key, o = {}) => {
  let s; if (Array.isArray(key)) { const A = SKY[key[0]], B = SKY[key[1]], k = M.clamp(key[2]); s = {}; for (const q in A) s[q] = q[0] === 'c' && q[1] <= 'Z' ? mixC(A[q], B[q], k) : Array.isArray(A[q]) ? A[q].map((v, i) => v + (B[q][i] - v) * k) : A[q] + (B[q] - A[q]) * k; } else s = SKY[key];
  QC.shade(ctx, 'sky', { ...s, ...o });
};
// 把 hor 以上已经画好的画面倒映到积水的广场上
let flat; const unwarp = (ctx) => { const m = ctx.getTransform(), c = ctx.canvas, S = c.width / W; if (Math.abs(m.a - S) < 1e-4 && Math.abs(m.b) < 1e-4 && Math.abs(m.e) < .01 && Math.abs(m.f) < .01) return c; if (!flat) { flat = document.createElement('canvas'); flat.width = c.width; flat.height = c.height; } const g = flat.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'copy'; g.drawImage(c, 0, 0); g.globalCompositeOperation = 'source-over'; const i = m.inverse(); g.setTransform(S * i.a, S * i.b, S * i.c, S * i.d, S * i.e, S * i.f); g.drawImage(c, 0, 0); return flat; };
QC.plaza = (ctx, o = {}) => QC.shade(ctx, 'plaza', { tex: unwarp(ctx), live: true, hor: 640, tile: .55, wet: .8, ripple: 5, vx: 0, zoom: 1, gridA: .55, bloomK: 0, bloomR: 400, bloomC: [960, 900], cNear: '#1a2530', cFar: '#3b4c5a', cLine: '#0e161e', cGlow: '#e8b55e', ...o });
})();
