// Zeitliche Kantenglättung mit Hochrechnung: das Bild wird kleiner gerechnet, über mehrere Bilder versetzt abgetastet
// und in der vollen Schärfe des Bildschirms zusammengesetzt. Dazu Sonnenstrahlen.
import * as T from 'three';
const FV='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const voll=(f,un)=>{const m=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:un,vertexShader:FV,fragmentShader:'varying vec2 u;\n'+f}),S=new T.Scene;S.add(new T.Mesh(new T.PlaneGeometry(2,2),m));return{m,S,u:un}};
const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
export class Zeit{
  constructor(R,pc){this.R=R;this.pc=pc;this.n=0;this.k=0;this.neu=1;this.vp=new T.Matrix4;this.alt=new T.Matrix4;this.fov=0;this.pos=new T.Vector3;this.iv=new T.Matrix4;this.gw=new T.Matrix4;this.wo=null;
    this.z=voll(`uniform sampler2D c,h,D,O;uniform vec2 gi,go,j;uniform mat4 rp,rw;uniform float neu,nz,ak,fl;
vec3 N(vec3 v){v=(v.r>=0.&&v.r<1e5&&v.g>=0.&&v.g<1e5&&v.b>=0.&&v.b<1e5)?v:vec3(.3);return v/(1.+dot(v,vec3(.3,.6,.1)));}
vec3 Y(vec3 c){return vec3(dot(c,vec3(.25,.5,.25)),dot(c,vec3(.5,0.,-.5)),dot(c,vec3(-.25,.5,-.25)));}
vec3 Z(vec3 c){float t=c.x-c.z;return vec3(t+c.y,c.x+c.z,t-c.y);}
// Vergangenheit scharf lesen (Catmull-Rom mit fünf Abtastungen)
vec3 H(vec2 q){vec2 p=q*go,t=floor(p-.5)+.5,f=p-t,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),wb=w1+w2,a=(t-1.)/go,b=(t+w2/wb)/go,c_=(t+2.)/go;
vec3 s=texture2D(h,vec2(b.x,b.y)).rgb*wb.x*wb.y+texture2D(h,vec2(b.x,a.y)).rgb*wb.x*w0.y+texture2D(h,vec2(a.x,b.y)).rgb*w0.x*wb.y+texture2D(h,vec2(c_.x,b.y)).rgb*w3.x*wb.y+texture2D(h,vec2(b.x,c_.y)).rgb*wb.x*w3.y;return max(s/(wb.x*wb.y+wb.x*w0.y+w0.x*wb.y+w3.x*wb.y+wb.x*w3.y),0.);}
void main(){vec2 p=u*gi-j,m0=floor(p)+.5;vec3 s=vec3(0.),m1=s,m2=s,lo=vec3(9.),hi=vec3(-9.);float w=0.,best=0.,zn=1.;
for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 o=vec2(float(x),float(y)),q=(m0+o)/gi;vec3 v=Y(N(texture2D(c,q).rgb));vec2 d=m0+o-p;float g=exp(-dot(d,d)*2.3);s+=v*g;w+=g;best=max(best,g);m1+=v;m2+=v*v;if(x*y==0){lo=min(lo,v);hi=max(hi,v);}zn=min(zn,texture2D(D,q).r);}
s/=w;m1/=9.;m2=sqrt(max(m2/9.-m1*m1,0.));
float A=1.;if(ak>0.){vec2 e=1./gi;A=(texture2D(O,u+e*vec2(-1.5,-.5)).r+texture2D(O,u+e*vec2(.5,-1.5)).r+texture2D(O,u+e*vec2(1.5,.5)).r+texture2D(O,u+e*vec2(-.5,1.5)).r)*.25;A=mix(1.,.34+.66*A,(1.-smoothstep(.9999,1.,zn))*ak);s*=A;m1*=A;m2*=A;lo*=A;hi*=A;}
float wa=zn>nz?0.:1.;vec4 wq=vec4(u*2.-1.,zn*2.-1.,1.);wq=zn>nz?rp*wq:rw*wq;vec2 a=wq.xy/wq.w*.5+.5;
float weg=length((a-u)*go);vec3 r=s;
if(neu<.5&&a.x>0.&&a.x<1.&&a.y>0.&&a.y<1.){vec3 v=Y(H(a));float k=mix(1.5,1.05,clamp(weg*.06,0.,1.));vec3 l=max(m1-m2*k,lo-.02),t=min(m1+m2*k,hi+.02),mi=.5*(l+t),e=.5*(t-l)+1e-4,d=v-mi,q=abs(d/e);float f=max(q.x,max(q.y,q.z));if(f>1.)v=mi+d/f;
float al=mix(.035,.13,best)*(1.+min(weg*.03,.9));if(abs(texture2D(h,a).a-wa)>.3)al=max(al,.5);al=max(al,fl);r=mix(v,s,clamp(al,.03,1.));}
gl_FragColor=vec4(max(Z(r),0.),wa);}`,{c:{value:null},h:{value:null},D:{value:null},O:{value:null},gi:{value:new T.Vector2},go:{value:new T.Vector2},j:{value:new T.Vector2},rp:{value:new T.Matrix4},rw:{value:new T.Matrix4},neu:{value:1},nz:{value:0},ak:{value:0},fl:{value:0}});
    // Sonnenstrahlen: heller Himmel wird von der Sonne aus nach außen gezogen
    this.st=voll(`uniform sampler2D D,t;uniform vec2 so;uniform float f,a;void main(){vec2 d=(so-u)/22.;float j=fract(52.9829*fract(dot(gl_FragCoord.xy+f*5.588,vec2(.0671,.00584)))),s=0.,w=1.;vec2 p=u+d*j;for(int i=0;i<22;i++){if(p.x>0.&&p.x<1.&&p.y>0.&&p.y<1.)s+=step(.99995,texture2D(D,p).r)*w;w*=.955;p+=d;}vec2 q=(u-so)*vec2(a,1.);gl_FragColor=vec4(vec3(s/14.*exp(-dot(q,q)*1.15)),1.);}`,{D:{value:null},t:{value:null},so:{value:new T.Vector2},f:{value:0},a:{value:1}})}
  // wi,hi = gerechnete Größe, wo,ho = Größe auf dem Bildschirm
  gross(wi,hi,wo,ho,D){this.a?.dispose();this.b?.dispose();this.s?.dispose();const n=(w,h)=>new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false});this.a=n(wo,ho);this.b=n(wo,ho);this.s=n(Math.max(2,wo>>2),Math.max(2,ho>>2));this.wi=wi;this.hi=hi;this.z.u.gi.value.set(wi,hi);this.z.u.go.value.set(wo,ho);this.z.u.D.value=this.st.u.D.value=D;this.st.u.a.value=wo/ho;this.neu=1;this.ph=Math.max(8,Math.min(32,Math.round(8*(wo/wi)**2)))}
  get bild(){return this.a.texture}
  // Kamera um Bruchteile eines Bildpunkts verschieben
  vor(cam){this.n=(this.n+1)%this.ph;const x=halton(this.n+1,2)-.5,y=halton(this.n+1,3)-.5,e=cam.projectionMatrix.elements;this.vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);this.e8=e[8];this.e9=e[9];e[8]-=x*2/this.wi;e[9]-=y*2/this.hi;this.z.u.j.value.set(-x,-y)}
  nach(cam){const e=cam.projectionMatrix.elements;e[8]=this.e8;e[9]=this.e9}
  setze(cam,t,o={}){const u=this.z.u,R=this.R;if(cam.position.distanceToSquared(this.pos)>25||Math.abs(cam.fov-this.fov)>14)this.neu=1;this.pos.copy(cam.position);this.fov=cam.fov;const iv=this.iv.copy(this.vp).invert();u.rp.value.multiplyMatrices(this.alt,iv);if(o.waffe){const W=o.waffe.matrixWorld,g=this.gw;if(this.wo!==o.waffe){this.wo=o.waffe;g.copy(W)}u.rw.value.copy(W).invert().multiply(iv).premultiply(g).premultiply(this.alt);g.copy(W)}else{this.wo=null;u.rw.value.identity()}u.neu.value=this.neu;this.neu=0;u.c.value=t;u.h.value=this.a.texture;u.O.value=o.ao||null;u.ak.value=o.ak||0;u.fl.value=o.fl||0;
    const n=cam.near,f=cam.far,d=o.nah||0;u.nz.value=d?(f/(f-n))*(1-n/d):-1;[this.a,this.b]=[this.b,this.a];R.setRenderTarget(this.a);R.render(this.z.S,this.pc);this.alt.copy(this.vp)}
  strahl(so,k){const u=this.st.u;u.so.value.copy(so);u.f.value=(u.f.value+1)%64;this.R.setRenderTarget(this.s);this.R.render(this.st.S,this.pc)}
}
