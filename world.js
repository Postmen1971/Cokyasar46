// Baut das Dorf auf: Gelände, Straßen, Häuser, Bäume, Menschen.
// Weltachsen: x = Osten, z = Süden, y = Höhe. Alles in Metern.
'use strict';
const T3=THREE;
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a,b)=>v<a?a:v>b?b:v, smooth=(a,b,v)=>{v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)};
let _s=1971; const rnd=()=>{_s=(_s*16807)%2147483647;return _s/2147483647}, rr=(a,b)=>a+(b-a)*rnd(), pick=a=>a[Math.floor(rnd()*a.length)];
const noise2=(()=>{const h=(x,y)=>{let n=Math.sin(x*127.1+y*311.7)*43758.5453;return n-Math.floor(n)};
  return(x,y)=>{const i=Math.floor(x),j=Math.floor(y),u=smooth(0,1,x-i),v=smooth(0,1,y-j);return lerp(lerp(h(i,j),h(i+1,j),u),lerp(h(i,j+1),h(i+1,j+1),u),v)}})();

/* ---------- Höhen ---------- */
const BASE=640;
function grid(a,u,v){ // glatte Fläche aus 10 x 10 Messpunkten
  u=clamp(u,0,9);v=clamp(v,0,9);const i=Math.floor(u),j=Math.floor(v),fu=u-i,fv=v-j;
  const w=t=>[(1-t)**3/6,(3*t**3-6*t*t+4)/6,(-3*t**3+3*t*t+3*t+1)/6,t**3/6],wu=w(fu),wv=w(fv);let s=0;
  for(let q=0;q<4;q++)for(let p=0;p<4;p++)s+=a[clamp(j+q-1,0,9)*10+clamp(i+p-1,0,9)]*wu[p]*wv[q];return s}
function H(x,z){const y=-z,e=Math.min(x+706,795-x,y+732,766-y),w=smooth(0,240,e);
  let h=0;if(w>0)h+=w*grid(MAP.near,(x+706.6)/166.8,(y+732.5)/166.5);
  if(w<1)h+=(1-w)*grid(MAP.far,(x+6094)/1334.7,(y+5671.6)/1331.9);return h-BASE}

/* ---------- Straßen ---------- */
function chaikin(p,n){for(;n--;){const q=[p[0]];for(let i=0;i<p.length-1;i++){const a=p[i],b=p[i+1];
  const t=Math.min(.25,5/(Math.hypot(b[0]-a[0],b[1]-a[1])||1)); // Kurven runden, aber nie mehr als 5 m neben der echten Kreuzung
  if(i)q.push([lerp(a[0],b[0],t),lerp(a[1],b[1],t)]);if(i<p.length-2)q.push([lerp(a[0],b[0],1-t),lerp(a[1],b[1],1-t)])}q.push(p[p.length-1]);p=q}return p}
function resample(p,d){const o=[[p[0][0],p[0][1]]];let rest=d;for(let i=1;i<p.length;i++){let [ax,ay]=p[i-1];const [bx,by]=p[i];let L=Math.hypot(bx-ax,by-ay);
  while(L>=rest){const t=rest/L;ax=lerp(ax,bx,t);ay=lerp(ay,by,t);o.push([ax,ay]);L-=rest;rest=d}rest-=L}
  const e=p[p.length-1],l=o[o.length-1];if(Math.hypot(e[0]-l[0],e[1]-l[1])>.4)o.push([e[0],e[1]]);return o}
const RAW={};MAP.roads.forEach(r=>RAW[r[0]]=r[3].map(p=>[p[0],-p[1]]));
const ROADS=MAP.roads.map(([id,w,t])=>({id,w,t,p:resample(chaikin(RAW[id],2),2)}));
class Hash{constructor(s){this.s=s;this.m=new Map()}k(x,z){return Math.floor(x/this.s)*100003+Math.floor(z/this.s)}
  add(x,z,o){const k=this.k(x,z);let a=this.m.get(k);a||this.m.set(k,a=[]);a.push(o)}
  near(x,z,r,f){const s=this.s;for(let i=Math.floor((x-r)/s);i<=Math.floor((x+r)/s);i++)for(let j=Math.floor((z-r)/s);j<=Math.floor((z+r)/s);j++){const a=this.m.get(i*100003+j);if(a)for(const o of a)f(o)}}}
const roadHash=new Hash(12);
ROADS.forEach(r=>r.p.forEach((p,i)=>{const a=r.p[Math.max(0,i-1)],b=r.p[Math.min(r.p.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1;
  roadHash.add(p[0],p[1],{x:p[0],z:p[1],dx:(b[0]-a[0])/l,dz:(b[1]-a[1])/l,r,i})}));
function nearRoad(x,z,R=14,skip){let best=null,bd=1e9;roadHash.near(x,z,R,o=>{if(o.r===skip)return;const d=Math.hypot(o.x-x,o.z-z)-o.r.w/2;if(d<bd){bd=d;best=o}});return best&&bd<R?{o:best,d:bd}:null}
const forestBits=Uint8Array.from(atob(MAP.forest),c=>c.charCodeAt(0));
function forest(x,z){const i=Math.floor((x+700)/10),j=Math.floor((560+z)/10);if(i<0||j<0||i>159||j>125)return (z>560||x>840)&&noise2(x/160,z/160)>.35?1:0;const n=j*160+i;return forestBits[n>>3]>>(7-n%8)&1}

/* ---------- Hindernisse zum Anstoßen ---------- */
const solids=new Hash(16);
const addCirc=(x,z,r,k)=>solids.add(x,z,{x,z,r,k});
function addBox(x,z,a,w,d,k){const o={x,z,c:Math.cos(a),s:Math.sin(a),w:w/2,d:d/2,k},n=Math.ceil(Math.max(w,d)/10);
  if(n<2)solids.add(x,z,o);else{const seen=new Set();for(let i=0;i<=n;i++)for(let j=0;j<=n;j++){const u=(i/n-.5)*w,v=(j/n-.5)*d,px=x+u*o.c+v*o.s,pz=z-u*o.s+v*o.c,q=solids.k(px,pz);if(!seen.has(q)){seen.add(q);solids.add(px,pz,o)}}}}

/* ---------- Bilder für Oberflächen ---------- */
function tex(w,h,f,rx=1,ry=1){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new T3.CanvasTexture(c);t.wrapS=t.wrapT=T3.RepeatWrapping;t.repeat.set(rx,ry);t.colorSpace=T3.SRGBColorSpace;t.anisotropy=4;return t}
function speck(g,w,h,n,cols,a,s=2){for(let i=0;i<n;i++){g.globalAlpha=a*rnd();g.fillStyle=pick(cols);const q=.6+rnd()*s;g.fillRect(rnd()*w,rnd()*h,q,q)}g.globalAlpha=1}
function windowTile(frame,kind){return tex(256,256,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);speck(g,w,h,5200,['#ddd6c8','#fff','#d2c9b9'],.4,2);
  for(let i=0;i<9;i++){g.globalAlpha=.07;g.fillStyle='#6b5f4c';const x=rnd()*w;g.fillRect(x,rnd()*120,2+rnd()*5,40+rnd()*110)}g.globalAlpha=1;
  const x=72,y=62,W=112,HH=112;g.fillStyle='rgba(60,50,40,.35)';g.fillRect(x-6,y-4,W+14,HH+14);g.fillStyle=frame;g.fillRect(x-8,y-8,W+16,HH+16);
  const q=g.createLinearGradient(x,y,x+W,y+HH);q.addColorStop(0,'#43586a');q.addColorStop(.5,'#7f9bb0');q.addColorStop(.52,'#3a4c5b');q.addColorStop(1,'#2c3a46');g.fillStyle=q;g.fillRect(x,y,W,HH);
  g.globalAlpha=.5;g.fillStyle='#fff';g.fillRect(x,y,26,HH);g.fillRect(x+W-26,y,26,HH);g.globalAlpha=1;
  g.fillStyle=frame;g.fillRect(x+W/2-4,y,8,HH);g.fillRect(x,y+30,W,5);
  if(kind){g.strokeStyle='#3c3a36';g.lineWidth=3;for(let i=0;i<7;i++){g.beginPath();g.moveTo(x+8+i*16,y);g.lineTo(x+8+i*16,y+HH);g.stroke()}g.beginPath();g.moveTo(x,y+HH/2);g.lineTo(x+W,y+HH/2);g.stroke()}
  g.fillStyle='#d9d2c4';g.fillRect(x-14,y+HH+8,W+28,8);g.fillStyle='rgba(50,40,30,.25)';g.fillRect(x-14,y+HH+16,W+28,5);g.fillRect(0,h-3,w,3)})}
const TX={
  win:[windowTile('#f4f1ea',0),windowTile('#7a5334',0),windowTile('#efece4',1)],
  plain:tex(256,256,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);speck(g,w,h,6000,['#ddd6c8','#fff','#cdc4b2'],.4,2)}),
  roof:tex(128,128,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);for(let y=0;y<4;y++)for(let x=0;x<8;x++){const X=x*16,Y=y*32,q=g.createLinearGradient(X,0,X+16,0),k=200+rnd()*50|0;q.addColorStop(0,`rgb(${k-80},${k-80},${k-80})`);q.addColorStop(.45,`rgb(${k},${k},${k})`);q.addColorStop(1,`rgb(${k-95},${k-95},${k-95})`);g.fillStyle=q;g.fillRect(X,Y,16,32);g.fillStyle='rgba(0,0,0,.35)';g.fillRect(X,Y+28,16,4)}}),
  metal:tex(128,64,(g,w,h)=>{for(let x=0;x<8;x++){g.fillStyle='#fff';g.fillRect(x*16,0,16,h);g.fillStyle='rgba(0,0,0,.28)';g.fillRect(x*16+11,0,4,h)}speck(g,w,h,500,['#888'],.3)}),
  stone:tex(256,128,(g,w,h)=>{g.fillStyle='#8f8676';g.fillRect(0,0,w,h);for(let y=0;y<4;y++)for(let x=-1;x<6;x++){const k=165+rnd()*60|0;g.fillStyle=`rgb(${k},${k-6},${k-20})`;g.fillRect(x*46+(y%2)*22+2+rnd()*3,y*32+2,41+rnd()*2,28)}speck(g,w,h,1500,['#6d6455','#fff'],.35)}),
  block:tex(256,128,(g,w,h)=>{g.fillStyle='#a9a498';g.fillRect(0,0,w,h);for(let y=0;y<4;y++)for(let x=-1;x<4;x++){const k=178+rnd()*26|0;g.fillStyle=`rgb(${k},${k-3},${k-10})`;g.fillRect(x*64+(y%2)*32+2,y*32+2,60,28)}speck(g,w,h,2000,['#807b70','#e8e4d8'],.3)}),
  asphalt:tex(256,512,(g,w,h)=>{g.fillStyle='#86837d';g.fillRect(0,0,w,h);speck(g,w,h,16000,['#5f5d59','#a9a59c','#77746e'],.6,2.4);
    for(let i=0;i<7;i++){g.globalAlpha=.3;g.fillStyle='#5c5a56';g.beginPath();g.ellipse(rnd()*w,60+rnd()*(h-120),14+rnd()*34,10+rnd()*26,rnd()*3,0,7);g.fill()}g.globalAlpha=.55;g.strokeStyle='#4a4844';for(let i=0;i<9;i++){let x=rnd()*w,y=rnd()*h;g.beginPath();g.moveTo(x,y);for(let k=0;k<8;k++)g.lineTo(x+=rnd()*30-15,y+=rnd()*26);g.stroke()}
    g.globalAlpha=.35;g.fillStyle='#9c8d6f';g.fillRect(0,0,12,h);g.fillRect(w-12,0,12,h);g.globalAlpha=1}),
  main:tex(256,512,(g,w,h)=>{g.fillStyle='#77756f';g.fillRect(0,0,w,h);speck(g,w,h,16000,['#55534f','#99958c','#6a6862'],.6,2.4);g.globalAlpha=.8;g.fillStyle='#e9e5da';g.fillRect(13,0,6,h);g.fillRect(w-19,0,6,h);g.fillRect(w/2-3,40,6,190);g.fillRect(w/2-3,296,6,190);g.globalAlpha=1;speck(g,w,h,5000,['#77756f'],.9,3)}),
  dirt:tex(256,512,(g,w,h)=>{g.fillStyle='#c0a67e';g.fillRect(0,0,w,h);speck(g,w,h,15000,['#a0855d','#d9c39c','#8d744f','#e5d5b4'],.6,3.2);for(const x of[62,194]){const q=g.createLinearGradient(x-28,0,x+28,0);q.addColorStop(0,'rgba(120,95,62,0)');q.addColorStop(.5,'rgba(120,95,62,.5)');q.addColorStop(1,'rgba(120,95,62,0)');g.fillStyle=q;g.fillRect(x-28,0,56,h)}
    g.globalAlpha=.5;for(let i=0;i<220;i++){g.fillStyle=pick(['#7e8a4c','#93994f','#6e7d42']);g.fillRect(w/2-20+rnd()*40,rnd()*h,2,5+rnd()*6)}for(let i=0;i<50;i++){g.fillStyle='#e9dfc8';g.beginPath();g.arc(rnd()*w,rnd()*h,1+rnd()*3,0,7);g.fill()}g.globalAlpha=1}),
  ground:tex(256,256,(g,w,h)=>{g.fillStyle='#e8e8e8';g.fillRect(0,0,w,h);speck(g,w,h,14000,['#fff','#9a9a8c','#bdbdac','#77776a'],.5,3.4)},1,1),
  pave:tex(128,128,(g,w,h)=>{g.fillStyle='#8d8a84';g.fillRect(0,0,w,h);for(let y=0;y<8;y++)for(let x=-1;x<8;x++){const k=170+rnd()*32|0;g.fillStyle=(x+y*3)%11?`rgb(${k},${k-2},${k-6})`:'#c39b86';g.fillRect(x*20+(y%2)*10+1,y*16+1,18,14)}}),
  leaf:tex(128,128,(g,w,h)=>{g.fillStyle='#d8d8d8';g.fillRect(0,0,w,h);speck(g,w,h,2600,['#fff','#8a8a8a','#666'],.7,7)}),
};
const lam=(o)=>new T3.MeshLambertMaterial(o);

/* ---------- Sammler für viele kleine Flächen ---------- */
class Batch{constructor(){this.p=[];this.n=[];this.u=[];this.c=[];this.ix=[]}
  quad(a,b,c,d,col,uv){const k=this.p.length/3,ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2];
    let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;const l=Math.hypot(nx,ny,nz)||1;nx/=l;ny/=l;nz/=l;uv=uv||[0,0,1,0,1,1,0,1];
    for(const q of[a,b,c,d]){this.p.push(q[0],q[1],q[2]);this.n.push(nx,ny,nz);this.c.push(col.r,col.g,col.b)}this.u.push(...uv);this.ix.push(k,k+1,k+2,k,k+2,k+3)}
  mesh(mat,sh=true){const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new T3.Float32BufferAttribute(this.n,3));g.setAttribute('uv',new T3.Float32BufferAttribute(this.u,2));g.setAttribute('color',new T3.Float32BufferAttribute(this.c,3));g.setIndex(this.ix);
    const m=new T3.Mesh(g,mat);m.castShadow=m.receiveShadow=sh;return m}}
// örtliches Achsenkreuz: a = Drehung wie in der Karte (x-Achse der Kiste zeigt nach (cos a, sin a) in x,z)
const frame=(x,y,z,a)=>{const c=Math.cos(a),s=Math.sin(a);return(u,v,w)=>[x+u*c-w*s,y+v,z+u*s+w*c]};
function box(B,F,u0,u1,v0,v1,w0,w1,col,su=1,sv=1){const U=(u1-u0)*su,V=(v1-v0)*sv,W=(w1-w0)*su,q=(a,b)=>[0,0,a,0,a,b,0,b];
  B.quad(F(u0,v0,w1),F(u1,v0,w1),F(u1,v1,w1),F(u0,v1,w1),col,q(U,V));B.quad(F(u1,v0,w0),F(u0,v0,w0),F(u0,v1,w0),F(u1,v1,w0),col,q(U,V));
  B.quad(F(u1,v0,w1),F(u1,v0,w0),F(u1,v1,w0),F(u1,v1,w1),col,q(W,V));B.quad(F(u0,v0,w0),F(u0,v0,w1),F(u0,v1,w1),F(u0,v1,w0),col,q(W,V));
  B.quad(F(u0,v1,w1),F(u1,v1,w1),F(u1,v1,w0),F(u0,v1,w0),col,q(U,W))}
const C=h=>new T3.Color(h);

function sign(text,w,h,bg,fg,font='900 72px Rubik,system-ui,sans-serif',edge){const c=document.createElement('canvas');c.width=1024;c.height=Math.round(1024*h/w);const g=c.getContext('2d');g.fillStyle=bg;g.fillRect(0,0,c.width,c.height);if(edge){g.strokeStyle=edge;g.lineWidth=20;g.strokeRect(14,14,c.width-28,c.height-28)}
  const L=text.split('\n');let s=c.height/L.length*.62;g.textAlign='center';g.textBaseline='middle';g.fillStyle=fg;do{g.font=font.replace(/\d+px/,Math.floor(s)+'px');s*=.94}while(L.some(t=>g.measureText(t).width>c.width*.88));
  L.forEach((t,i)=>g.fillText(t,c.width/2,c.height*(i+.5)/L.length+4));const t=new T3.CanvasTexture(c);t.colorSpace=T3.SRGBColorSpace;t.anisotropy=8;return new T3.Mesh(new T3.PlaneGeometry(w,h),new T3.MeshBasicMaterial({color:'#e8e6e0',map:t,side:T3.DoubleSide}))}

/* ---------- Bauen ---------- */
const W={people:[],sheep:[],hens:[],far:[]};
const PLACE={kahve:[-7.6,25.6],pink:[-14,13],shed:[1.6,38.2],cem:null,kahveRot:47*Math.PI/180};
function buildWorld(scene){
  /* Himmel */
  const sky=new T3.Mesh(new T3.SphereGeometry(15000,32,16),new T3.ShaderMaterial({side:T3.BackSide,depthWrite:false,fog:false,
    vertexShader:'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec3 v;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p*=2.03;a*=.5;}return s;}
    void main(){vec3 d=normalize(v);float y=max(d.y,0.);vec3 c=mix(vec3(.80,.87,.90),vec3(.22,.47,.78),pow(y,.55));vec3 s=normalize(vec3(-.55,.62,.45));float k=max(dot(d,s),0.);c+=vec3(1.,.85,.6)*(pow(k,350.)*2.+pow(k,8.)*.16);
    if(d.y>.02){vec2 p=d.xz/(d.y+.12)*1.25;float q=smoothstep(.52,.82,fb(p+3.7));c=mix(c,vec3(1.,.985,.96),q*.85*smoothstep(.02,.2,d.y));}gl_FragColor=vec4(c,1.);
    #include <colorspace_fragment>
    }`}));sky.renderOrder=-1;scene.add(sky);W.sky=sky;

  /* Gelände */
  const cG=C('#7f9a4e'),cG2=C('#93a558'),cDry=C('#c3ad74'),cSoil=C('#a98660'),cLime=C('#d8ccb0'),cFor=C('#6f7f47'),cWheat=C('#d6b968'),cDark=C('#6d8a46'),cRock=C('#a9a08e');
  const parcels=[cWheat,cSoil,cDark,cG2,cWheat,cDry];
  function ground(x,z,out){const n=noise2(x/38+9,z/38),m=noise2(x/9,z/9+40);
    const vill=1-smooth(300,420,Math.hypot((x-100)*.9,(z+20)*1.25));
    if(forest(x,z)){out.copy(cFor).lerp(cDry,n*.75).lerp(cLime,smooth(.72,.95,m)*.6)}
    else{const a=.72,u=x*Math.cos(a)+z*Math.sin(a),v=-x*Math.sin(a)+z*Math.cos(a),pu=Math.floor(u/95+noise2(v/200,3)*1.2),pv=Math.floor(v/70),k=Math.abs(Math.sin(pu*12.9+pv*78.2)*4375.5)%1;
      out.copy(parcels[Math.floor(k*6)]);out.offsetHSL(0,0,(m-.5)*.05);
      const g=C(0).copy(cG).lerp(cG2,n).lerp(cDry,smooth(.55,.9,m)*.45);out.lerp(g,Math.max(vill,smooth(16,5,(nearRoad(x,z,18)||{d:99}).d)))}
    return out}
  const col=new T3.Color(),gm=lam({map:TX.ground,vertexColors:true});
  const X0=-712,Z0=-772,S=1512,N=6,Q=34,cell=S/N/Q; // nahes Gelände in 36 Kacheln
  for(let a=0;a<N;a++)for(let b=0;b<N;b++){const p=[],c=[],u=[],ix=[],nn=[];
    for(let j=0;j<=Q;j++)for(let i=0;i<=Q;i++){const x=X0+(a*Q+i)*cell,z=Z0+(b*Q+j)*cell,r=nearRoad(x,z,14);let h=H(x,z);if(r)h-=.24*smooth(9,5.5,r.d);p.push(x,h,z);ground(x,z,col);c.push(col.r,col.g,col.b);u.push(x/7,z/7);
      const e=3,nx=H(x-e,z)-H(x+e,z),nz=H(x,z-e)-H(x,z+e),l=Math.hypot(nx,2*e,nz);nn.push(nx/l,2*e/l,nz/l);if(i<Q&&j<Q){const k=j*(Q+1)+i;ix.push(k,k+Q+1,k+1,k+1,k+Q+1,k+Q+2)}}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('color',new T3.Float32BufferAttribute(c,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));g.setAttribute('normal',new T3.Float32BufferAttribute(nn,3));g.setIndex(ix);const m=new T3.Mesh(g,gm);m.receiveShadow=true;scene.add(m)}
  {const n=96,R=11000,p=[],c=[],ix=[],bl=C('#8fa6a0');for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const f=t=>Math.sign(t)*Math.pow(Math.abs(t),1.7)*R,x=f(i/n*2-1),z=f(j/n*2-1);const ins=x>X0+30&&x<X0+S-30&&z>Z0+30&&z<Z0+S-30;let h=H(x,z)+(noise2(x/260,z/260)-.5)*46*smooth(900,2600,Math.hypot(x,z))+(noise2(x/900+5,z/900)-.3)*170*smooth(2600,5200,Math.hypot(x,z))+smooth(-5200,-9800,z)*(780+520*noise2(x/1500+2,z/1900)+160*noise2(x/420,z/420))+smooth(5500,9500,x)*(420+260*noise2(z/1300,4));p.push(x,ins?h-60:h-1.2,z);
      const k=noise2(x/330,z/330+7);if(ins||Math.hypot(x,z)<1500)ground(x,z,col);else col.copy(k>.52?cFor:pick([cWheat,cDry,cG2,cSoil])).lerp(cFor,smooth(120,420,h)*.8);col.lerp(bl,smooth(800,9000,Math.hypot(x,z))*.6);c.push(col.r,col.g,col.b);if(i<n&&j<n){const q=j*(n+1)+i;ix.push(q,q+n+1,q+1,q+1,q+n+1,q+n+2)}}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('color',new T3.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();scene.add(new T3.Mesh(g,lam({vertexColors:true})))}

  /* Straßen als Bänder */
  ROADS.forEach((r,n)=>{const p=[],u=[],ix=[],lift=.05+n*.0035+(r.t===0?.09:r.t===1?.02:0);let L=0;
    r.p.forEach((q,i)=>{const a=r.p[Math.max(0,i-1)],b=r.p[Math.min(r.p.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/l,nz=(b[0]-a[0])/l;if(i)L+=Math.hypot(q[0]-a[0],q[1]-a[1]);
      [[-r.w/2-.7,-.34],[-r.w/2,0],[0,.02],[r.w/2,0],[r.w/2+.7,-.34]].forEach(([o,d],k)=>{const x=q[0]+nx*o,z=q[1]+nz*o;p.push(x,H(x,z)+lift+d,z);u.push([0,.04,.5,.96,1][k],L/(r.w*2))});
      if(i){const k=(i-1)*5;for(let e=0;e<4;e++)ix.push(k+e,k+e+5,k+e+1,k+e+1,k+e+5,k+e+6)}});
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));g.setIndex(ix);g.computeVertexNormals();
    if(g.attributes.normal.getY(2)<0){for(let i=0;i<ix.length;i+=3)[ix[i],ix[i+1]]=[ix[i+1],ix[i]];g.setIndex(ix);g.computeVertexNormals()}
    const m=new T3.Mesh(g,lam({map:[TX.main,TX.asphalt,TX.dirt][r.t]}));m.receiveShadow=true;scene.add(m)});

  /* Häuser */
  const bw=[0,1,2].map(()=>new Batch),bp=new Batch,br=new Batch,bm=new Batch,bs=new Batch,bk=new Batch;
  const walls=['#f4ecd9','#efe2c4','#f7f3ea','#e9d3ad','#f0dcc6','#e8e2d4','#dcc9a4','#f1d3b8','#d7ddd2','#eac9b4'].map(C),reds=['#b5432f','#a63c2b','#c24d35','#9c3a2c','#b84a38'].map(C),greys=['#9aa0a3','#8a8f92','#b3b0a8'].map(C),conc=C('#b9b3a6'),white=C('#f5f3ee'),dark=C('#4a3526'),steel=C('#c9ced1');
  function hip(B,F,w,d,y,h,o,col){w+=o*2;d+=o*2;const long=w>=d,r=Math.abs(w-d)/2,a=w/2,b=d/2,P=[F(-a,y,-b),F(a,y,-b),F(a,y,b),F(-a,y,b)],R=long?[F(-r,y+h,0),F(r,y+h,0)]:[F(0,y+h,-r),F(0,y+h,r)],s=Math.hypot(h,Math.min(a,b))/2.2,q=l=>l/2.2;
    if(long){B.quad(P[3],P[2],R[1],R[0],col,[0,0,q(w),0,q(w/2+r),s,q(w/2-r),s]);B.quad(P[1],P[0],R[0],R[1],col,[0,0,q(w),0,q(w/2+r),s,q(w/2-r),s]);B.quad(P[2],P[1],R[1],R[1],col,[0,0,q(d),0,q(d/2),s,q(d/2),s]);B.quad(P[0],P[3],R[0],R[0],col,[0,0,q(d),0,q(d/2),s,q(d/2),s])}
    else{B.quad(P[2],P[1],R[0],R[1],col,[0,0,q(d),0,q(d/2+r),s,q(d/2-r),s]);B.quad(P[0],P[3],R[1],R[0],col,[0,0,q(d),0,q(d/2+r),s,q(d/2-r),s]);B.quad(P[3],P[2],R[1],R[1],col,[0,0,q(w),0,q(w/2),s,q(w/2),s]);B.quad(P[1],P[0],R[0],R[0],col,[0,0,q(w),0,q(w/2),s,q(w/2),s])}
    box(bp,F,-a,a,y-.16,y-.01,-b,b,white,.3,.3)}
  function part(F,w,d,y0,fl,style,col,red,main){const h=fl*3,f=[[1,-w/2,d/2,w],[-1,w/2,-d/2,w]];
    const B=bw[style],nu=l=>Math.max(1,Math.round(l/3.3)),V=fl;
    const wa=(a,b,l)=>B.quad(a(0),b(0),b(h),a(h),col,[0,0,nu(l),0,nu(l),V,0,V]);
    wa(y=>F(-w/2,y,d/2),y=>F(w/2,y,d/2),w);wa(y=>F(w/2,y,-d/2),y=>F(-w/2,y,-d/2),w);wa(y=>F(w/2,y,d/2),y=>F(w/2,y,-d/2),d);wa(y=>F(-w/2,y,-d/2),y=>F(-w/2,y,d/2),d);
    box(bk,F,-w/2-.12,w/2+.12,-4,.12,-d/2-.12,d/2+.12,conc,.5,1);
    const m=Math.min(w,d);
    if(red)hip(br,F,w,d,h+.12,m*.2+.35,.65,pick(reds));else if(m>7&&rnd()<.45)hip(bm,F,w,d,h+.12,m*.13+.3,.5,pick(greys));
    else{box(bp,F,-w/2-.35,w/2+.35,h,h+.22,-d/2-.35,d/2+.35,conc,.3,.3);if(main&&m>6)for(const u of[-1,1])for(const v of[-1,1])box(bp,F,u*(w/2-.4)-.14,u*(w/2-.4)+.14,h,h+1.1,v*(d/2-.4)-.14,v*(d/2-.4)+.14,conc)}
    return h}
  function dress(F,w,d,h,fl,sd,ax,red){ // Tür, Balkon, Kamin, Warmwasser auf der Straßenseite
    const L=ax?d:w,D=(ax?w:d)/2*sd,G=ax?(u,v,o)=>F(D+o*sd,v,u):(u,v,o)=>F(u,v,D+o*sd);const bx=(B,u0,u1,v0,v1,o0,o1,c)=>{const g=(u,v,o)=>G(u,v,o);const flip=ax?sd<0?1:-1:sd;flip>0?box(B,g,u0,u1,v0,v1,o0,o1,c,.4,.4):box(B,(u,v,o)=>g(-u,v,o),-u1,-u0,v0,v1,o0,o1,c,.4,.4)};
    const du=rr(-.25,.25)*L;bx(bp,du-.62,du+.62,.1,2.3,-.02,.1,C(pick(['#5a3a25','#28486b','#6d2f26','#4b4b48','#7b5a38'])));bx(bp,du-1,du+1,2.45,2.6,0,1.1,conc);bx(bk,du-.9,du+.9,-2,.12,0,1.3,conc);
    if(fl>1&&L>6){const u=L*.32,c=pick(walls);bx(bp,-u,u,3,3.18,0,1.6,conc);for(let i=0;i<=u*2/.45;i++)bx(bp,-u+i*.45-.03,-u+i*.45+.03,3.18,4,1.5,1.56,white);bx(bp,-u,u,4,4.08,1.46,1.6,white);bx(bp,-u,-u+.2,0,3,1.35,1.55,c);bx(bp,u-.2,u,0,3,1.35,1.55,c)}
    const k=red?1.1:0;box(bp,F,w*.25-.3,w*.25+.3,h,h+k+1.5,-.3,.3,C('#a58d78'));
    if(rnd()<.62){const x=-w*.2,y=h+k*.9;box(bp,F,x-.7,x+.7,y+1,y+1.55,-.3,.3,white);bs.quad(F(x-1,y+.1,1.7),F(x+1,y+.1,1.7),F(x+1,y+1,.3),F(x-1,y+1,.3),C('#27384d'));box(bp,F,x-.06,x+.06,h,y+1,-.05,.05,steel)}}
  const near=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
  MAP.houses.forEach(([deg,red,...ps],n)=>{const a=deg*Math.PI/180,big=ps[0],cx=big[0],cz=-big[1];
    if(near([cx,cz],[-5.5,28.4])<3)return; // hier steht das Kaffeehaus
    let gy=-1e9;const F0=frame(cx,0,cz,a);for(const u of[-.5,0,.5])for(const v of[-.5,0,.5]){const q=F0(u*big[2],0,v*big[3]);gy=Math.max(gy,H(q[0],q[2]))}gy=gy*.6+H(cx,cz)*.4+.25;
    const pink=near([cx,cz],[-13.3,12.8])<4,area=big[2]*big[3],hut=area<32,fl=pink?2:hut?1:area>95?rnd()<.55?2:rnd()<.8?1:3:rnd()<.35?2:1,st=pink?0:Math.floor(rnd()*3),col=pink?C('#e8889a'):hut?pick([C('#cfc6b4'),C('#e6dcc6')]):pick(walls);
    ps.forEach(([x,y,w,d],i)=>{const F=frame(x,gy,-y,a),f=i?pink?2:Math.max(1,fl-1):fl;let h=2.4;
      if(hut&&!i){box(bp,F,-w/2,w/2,-3,2.4,-d/2,d/2,col,.3,.3);red?hip(br,F,w,d,2.45,.9,.4,pick(reds)):box(bm,F,-w/2-.3,w/2+.3,2.4,2.52,-d/2-.3,d/2+.3,pick(greys),.4,.4)}
      else h=part(F,w,d,0,f,st,pink&&i?C('#f0ddb6'):col,red,!i);
      addBox(x,-y,-a,w,d,'house');
      if(!i&&!hut){const r=nearRoad(x,-y,40);let ax=0,sd=1;if(r){const dx=r.o.x-x,dz=r.o.z+y,u=dx*Math.cos(a)+dz*Math.sin(a),v=-dx*Math.sin(a)+dz*Math.cos(a);ax=Math.abs(u)/w>Math.abs(v)/d?1:0;sd=(ax?u:v)<0?-1:1}dress(F,w,d,h,f,sd,ax,red)}})});

  /* Kaffeehaus, wieder aufgebaut */
  {const [x,z]=PLACE.kahve,a=PLACE.kahveRot,gy=H(x,z)+.2,F=frame(x,gy,z,a),w=11,d=6;
    const wood=C('#7a4f2e'),cr=C('#f3e6c8');box(bp,F,-w/2,w/2,-3,3.1,-d/2,d/2,cr,.3,.3);box(bk,F,-w/2-.05,w/2+.05,-3,.75,-d/2-.05,d/2+.05,C('#d5c7a9'),.5,1);hip(br,F,w,d,3.2,1.5,.7,C('#b5432f'));
    for(const u of[-3.9,-1.6,1.8,4]){box(bp,F,u-.85,u+.85,.95,2.45,d/2,d/2+.08,C('#2f6b4f'));box(bs,F,u-.72,u+.72,1.06,2.34,d/2+.08,d/2+.1,C('#6f8ea0'));box(bp,F,u-.04,u+.04,1.06,2.34,d/2+.1,d/2+.13,C('#2f6b4f'))}
    box(bp,F,-.45,.65,.05,2.3,d/2,d/2+.1,C('#2f6b4f'));
    // Terrasse unter Weinlaub, davor Pflaster bis zur Straße
    box(bk,F,-w/2-.6,w/2+.6,-2.5,.1,d/2,d/2+4.6,C('#cfc9bd'),.5,.5);
    for(const u of[-5.4,-1.8,1.8,5.4])box(bp,F,u-.07,u+.07,.1,2.75,d/2+4.1,d/2+4.24,wood);
    for(let i=0;i<=12;i++)box(bp,F,-5.6+i*.93-.04,-5.6+i*.93+.04,2.75,2.84,d/2,d/2+4.5,wood);box(bp,F,-5.8,5.8,2.66,2.78,d/2+4.1,d/2+4.24,wood);
    const s=sign('KAHVEHANE',5,.8,'#2b4b3a','#ffe9b0','900 72px Rubik,sans-serif','#ffe9b0');s.position.set(...F(0,3.4,d/2+4.45));s.rotation.y=-a;scene.add(s);
    addBox(x,z,-a,w,d,'house');addBox(...(q=>[q[0],q[2]])(F(0,0,d/2+2.2)),-a,w-.4,4,'wall');W.kahve={F,d,a};
    const g=[];for(let i=0;i<70;i++)g.push([...F(rr(-5.7,5.7),2.95+rnd()*.25,d/2+rr(.2,4.5)),rr(.45,.8)]);W.vine=g}
  /* Hütte mit blauer Tür */
  {const [x,z]=PLACE.shed,a=PLACE.kahveRot,F=frame(x,H(x,z)+.15,z,a);box(bm,F,-4,-.4,-2,2.6,-2,2,C('#8e2430'),.45,.4);box(bp,F,-.4,4,-2,2.6,-2,2,C('#a5a29c'),.3,.3);box(bp,F,-.4,4,1.9,2.62,2,2.03,C('#c9782f'));box(bm,F,-4.3,4.3,2.6,2.75,-2.3,2.4,C('#7f5648'),.4,.4);
    box(bp,F,1.1,2.1,.05,2.1,2,2.08,C('#1f4fa8'));for(const u of[-2.2,.3,3]){box(bp,F,u-.6,u+.6,.95,2.05,2,2.06,white);box(bs,F,u-.5,u+.5,1.05,1.95,2.06,2.08,C('#5f7686'))}addBox(x,z,-a,8,4,'house')}
  /* Friedhof: Mauer, Gräber, Zypressen, still und ohne Hindernisse */
  const trees=[],graves=[];
  {const ax=-143.8,az=-108.9,dx=-.712,dz=-.702,nx=.702,nz=-.712,at=(s,o)=>[ax+dx*s+nx*o,az+dz*s+nz*o],a=Math.atan2(dz,dx);
    const run=(s0,o0,s1,o1)=>{const L=Math.hypot(s1-s0,o1-o0),n=Math.round(L/3);for(let i=0;i<n;i++){const t=(i+.5)/n,[x,z]=at(lerp(s0,s1,t),lerp(o0,o1,t)),b=o0===o1?a:a+Math.PI/2,F=frame(x,H(x,z),z,b);box(bk,F,-1.52,1.52,-1.6,.85,-.13,.13,C('#c9c4b8'),.33,1);addBox(x,z,-b,3.1,.4,'wall')}};
    run(24,5.6,172,5.6);run(24,5.6,24,38);run(24,38,172,40);run(172,5.6,172,40);
    for(let s=30;s<168;s+=7.5+rnd()*3){const q=at(s,8);trees.push([q[0],q[1],'cyp',rr(.9,1.35)]);if(rnd()<.75){const e=at(s+3,37);trees.push([e[0],e[1],rnd()<.6?'cyp':'pine',rr(.8,1.2)])}}
    for(let s=33;s<166;s+=4.6)for(let o=12;o<35;o+=5.4){if(rnd()<.28)continue;const [x,z]=at(s+rr(-.5,.5),o+rr(-.5,.5));if(near([x,z],[-166.7,-148.6])<8)continue;graves.push([x,z,a+Math.PI/2+rr(-.06,.06)]);}
    const m=C('#ece9e2'),m2=C('#d5cfc4'),gk=C('#6f9150');for(const[x,z,r]of graves){const F=frame(x,H(x,z),z,r),c=rnd()<.8?m:m2,dk=rnd()<.08?C('#33363a'):c;box(bp,F,-1.05,1.05,-.6,.42,-.5,.5,c,.3,.3);box(bp,F,-.85,.85,.42,.46,-.32,.32,gk);box(bp,F,-1.05,-.92,.4,1.25,-.36,.36,dk);if(rnd()<.5)box(bp,F,.94,1.05,.4,.85,-.3,.3,dk)}
    W.quiet=(x,z)=>{const s=(x-ax)*dx+(z-az)*dz,o=(x-ax)*nx+(z-az)*nz;return s>8&&s<190&&o>-14&&o<44}}

  /* Mauern und Zäune an den Gassen */
  ROADS.forEach(r=>{if(r.id.startsWith('hwy')||r.t===2)return;for(const sd of[-1,1]){let on=false,left=0;for(let i=2;i<r.p.length-2;i++){if(left--<=0){on=rnd()<.5;left=5+rnd()*13|0}if(!on)continue;
    const p=r.p[i],q=r.p[i+1],l=Math.hypot(q[0]-p[0],q[1]-p[1])||1,dx=(q[0]-p[0])/l,dz=(q[1]-p[1])/l,o=sd*(r.w/2+1.35),x=(p[0]+q[0])/2-dz*o,z=(p[1]+q[1])/2+dx*o;
    if(r.id==='main'&&(W.quiet(x,z)||Math.hypot(x,z-40)<48||x<-190))continue;const nr=nearRoad(x,z,8,r);if(nr&&nr.d<2.2)continue;const own=nearRoad(x,z,8);if(own&&own.d<1.1)continue;let hit=false;solids.near(x,z,14,b=>{if(b.k==='house'){const u=(x-b.x)*b.c-(z-b.z)*b.s,v=(x-b.x)*b.s+(z-b.z)*b.c;if(Math.abs(u)<b.w+.9&&Math.abs(v)<b.d+.9)hit=true}});if(hit)continue;
    const a=Math.atan2(dz,dx),F=frame(x,H(x,z),z,a);box(sd>0&&i%40>14?bk:bs2,F,-1.06,1.06,-1.3,.78+noise2(x/6,z/6)*.3,-.19,.19,sd>0?conc:C('#e2d8c4'),.4,.8);addBox(x,z,-a,2.2,.5,'wall')}}});

  /* Strommasten */
  const wires=[];{const R=ROADS.find(r=>r.id==='main');let prev=null;for(let i=30;i<R.p.length-20;i+=22){const p=R.p[i],q=R.p[i+1],l=Math.hypot(q[0]-p[0],q[1]-p[1]),dx=(q[0]-p[0])/l,dz=(q[1]-p[1])/l,o=R.w/2+2.1,x=p[0]-dz*o,z=p[1]+dx*o;const nr=nearRoad(x,z,8,R);if(nr&&nr.d<1)continue;let bad=false;solids.near(x,z,14,b=>{if(b.k==='house'){const u=(x-b.x)*b.c-(z-b.z)*b.s,v=(x-b.x)*b.s+(z-b.z)*b.c;if(Math.abs(u)<b.w+.4&&Math.abs(v)<b.d+.4)bad=true}});if(bad)continue;
      const F=frame(x,H(x,z),z,Math.atan2(dz,dx)),g=C('#a9adab');for(const u of[-1,1])for(const v of[-1,1]){const n=6;for(let k=0;k<n;k++){const y0=k*1.5,s0=.42*(1-k/n*.65),s1=.42*(1-(k+1)/n*.65);bp.quad(F(u*s0-.04,y0,v*s0),F(u*s0+.04,y0,v*s0),F(u*s1+.04,y0+1.5,v*s1),F(u*s1-.04,y0+1.5,v*s1),g);bp.quad(F(-u*s0,y0,v*s0),F(-u*s0+.06,y0,v*s0),F(u*s1+.06,y0+1.5,v*s1),F(u*s1,y0+1.5,v*s1),g);bp.quad(F(u*s0,y0,-v*s0),F(u*s0,y0,-v*s0+.06),F(u*s1,y0+1.5,v*s1+.06),F(u*s1,y0+1.5,v*s1),g)}}
      box(bp,F,-.07,.07,8.7,8.85,-1.5,1.5,g);box(bp,F,-.07,.07,7.6,7.72,-1.1,1.1,g);addCirc(x,z,.45,'pole');const top=[-1.4,-.5,.5,1.4].map(v=>F(0,8.95,v));if(prev&&Math.hypot(prev[0][0]-top[0][0],prev[0][2]-top[0][2])<100)top.forEach((t,k)=>{const s=prev[k];for(let n=0;n<8;n++)for(const e of[n,n+1]){const f=e/8;wires.push(lerp(s[0],t[0],f),lerp(s[1],t[1],f)-Math.sin(f*Math.PI)*1.1,lerp(s[2],t[2],f))}});prev=top}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(wires,3));scene.add(new T3.LineSegments(g,new T3.LineBasicMaterial({color:'#3c3f41'})))}

  /* Bushäuschen und Müllcontainer am Platz, wie im Dorf */
  {const x=19.5,z=69.8,F=frame(x,H(x,z)+.05,z,.35),g=C('#1f5a3c');box(bp,F,-1.7,1.7,0,2.2,-.65,-.58,g);box(bp,F,-1.7,-1.62,0,2.2,-.65,.5,g);box(bp,F,1.62,1.7,0,2.2,-.65,.5,g);box(bm,F,-2,2,2.2,2.3,-.9,1,C('#2f6b4c'),.4,.4);box(bp,F,-1.4,1.4,.4,.5,-.5,-.1,C('#7a5a38'));addBox(x,z,-.35,3.4,1.3,'wall')}
  function bin(x,z,a){const F=frame(x,H(x,z)+.02,z,a);box(bp,F,-.7,.7,.2,1.15,-.45,.45,C(rnd()<.6?'#3f938f':'#8b9696'));box(bp,F,-.74,.74,1.15,1.24,-.48,.48,C('#357d7a'));for(const u of[-.55,.55])for(const v of[-.35,.35])box(bp,F,u-.06,u+.06,0,.2,v-.06,v+.06,dark);addBox(x,z,-a,1.4,.9,'bin')}
  bin(24.3,69.6,.5);bin(26,70.2,.4);
  /* Traktor vor einem Hof */
  const tract=(x,z,a)=>{const F=frame(x,H(x,z),z,a),r=C('#b83227');box(bp,F,-.2,1.6,.7,1.35,-.35,.35,r);box(bp,F,-1.1,-.2,.7,1.15,-.5,.5,r);box(bp,F,-1.1,-.1,2.1,2.2,-.6,.6,r);for(const v of[-.5,.5])for(const u of[-1,-.2])box(bp,F,u-.03,u+.03,1.1,2.1,v-.03,v+.03,dark);
    for(const[u,s,R]of[[-.75,1,.72],[-.75,-1,.72],[1.2,1,.42],[1.2,-1,.42]]){const m=new T3.Mesh(new T3.CylinderGeometry(R,R,.34,16),lam({color:'#2a2826'}));m.position.set(...F(u,R,s*.68));m.rotation.set(Math.PI/2,0,-a,'YXZ');m.rotation.set(0,-a,0);m.rotateX(Math.PI/2);m.castShadow=true;scene.add(m)}addBox(x,z,-a,3,1.6,'wall')};
  tract(56,-104.5,-.35);tract(296,-38,1.2);

  scene.add(...bw.map((b,i)=>b.mesh(lam({map:TX.win[i],vertexColors:true}))),bp.mesh(lam({map:TX.plain,vertexColors:true})),br.mesh(lam({map:TX.roof,vertexColors:true,side:T3.DoubleSide})),bm.mesh(lam({map:TX.metal,vertexColors:true,side:T3.DoubleSide})),bs.mesh(lam({vertexColors:true,side:T3.DoubleSide})),bk.mesh(lam({map:TX.block,vertexColors:true})),bs2.mesh(lam({map:TX.stone,vertexColors:true})));

  /* Pflasterstreifen vor dem Kaffeehaus */
  {const R=ROADS.find(r=>r.id==='main'),p=[],u=[],ix=[];let n=0;R.p.forEach((q,i)=>{if(q[0]<-52||q[0]>-2)return;const e=R.p[i+1],l=Math.hypot(e[0]-q[0],e[1]-q[1]),nx=(e[1]-q[1])/l,nz=-(e[0]-q[0])/l;[R.w/2+.05,R.w/2+2.6].forEach(o=>{const x=q[0]+nx*o,z=q[1]+nz*o;p.push(x,H(x,z)+.13,z);u.push(o/2.2,i*2/2.2)});if(n){const k=n*2-2;ix.push(k,k+2,k+1,k+1,k+2,k+3)}n++});
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));g.setIndex(ix);g.computeVertexNormals();const m=new T3.Mesh(g,lam({map:TX.pave,side:T3.DoubleSide}));m.receiveShadow=true;scene.add(m)}

  /* Ortsschild */
  {const R=ROADS.find(r=>r.id==='main'),q=R.p[24],e=R.p[25],l=Math.hypot(e[0]-q[0],e[1]-q[1]),dx=(e[0]-q[0])/l,dz=(e[1]-q[1])/l,x=q[0]-dz*5.4,z=q[1]+dx*5.4,y=H(x,z);const s=sign('ÇOKYAŞAR\nKöyü',3,1.5,'#fbfaf6','#1c1c1c','900 72px Rubik,sans-serif','#1c1c1c');s.position.set(x,y+2.3,z);s.rotation.y=Math.atan2(-dx,-dz);scene.add(s);for(const k of[-1.1,1.1]){const m=new T3.Mesh(new T3.CylinderGeometry(.05,.05,3,6),lam({color:'#9aa0a3'}));m.position.set(x-dz*k,y+1.4,z+dx*k);scene.add(m)}}

  /* Bäume */
  const free=(x,z,m)=>{const r=nearRoad(x,z,m+3);if(r&&r.d<m)return false;let ok=true;solids.near(x,z,16,b=>{if(b.k==='house'||b.k==='wall'){const u=(x-b.x)*b.c-(z-b.z)*b.s,v=(x-b.x)*b.s+(z-b.z)*b.c;if(Math.abs(u)<b.w+m*.6&&Math.abs(v)<b.d+m*.6)ok=false}});return ok&&Math.hypot(x+7,z-26)>13};
  for(let i=0;i<5200&&trees.length<3400;i++){const x=rr(-690,850),z=rr(-560,740);if(!forest(x,z)||!free(x,z,2.6))continue;const nr=nearRoad(x,z,45);if(!nr&&rnd()<.35)continue;trees.push([x,z,rnd()<.62?'pine':rnd()<.5?'oak':'bush',rr(.7,1.25)])}
  for(let i=0;i<1500;i++){const x=rr(-200,520),z=rr(-420,160);if(forest(x,z)||W.quiet(x,z)||!free(x,z,2.7))continue;const d=Math.hypot(x-100,z+20);if(d>330&&rnd()<.8)continue;trees.push([x,z,rnd()<.52?'fruit':rnd()<.5?'oak':rnd()<.35?'cyp':rnd()<.5?'poplar':'bush',rr(.7,1.2)])}
  for(const[cx,cz,a,n,m]of[[395,-310,.2,9,7],[470,-250,.15,7,6],[250,-300,.6,7,5],[-60,-190,.5,7,5],[300,-10,.3,7,5],[420,70,.1,8,7],[530,20,.4,8,8],[-60,45,.75,5,5],[590,-120,.2,8,6],[-300,-200,.72,9,4]])for(let i=0;i<n;i++)for(let j=0;j<m;j++){const u=(i-n/2)*7,v=(j-m/2)*7,x=cx+u*Math.cos(a)-v*Math.sin(a),z=cz+u*Math.sin(a)+v*Math.cos(a);if(free(x,z,2.6)&&!W.quiet(x,z))trees.push([x,z,'olive',rr(.8,1.1)])}
  // Baumformen
  function blob(list){const g=[];for(const[r,x,y,z,sy,c,det]of list){let q=new T3.IcosahedronGeometry(r,det??1);const p=q.attributes.position;for(let i=0;i<p.count;i++){const k=1+(noise2(p.getX(i)*2.1+x+9,p.getY(i)*2.3+p.getZ(i)*1.7+z)-.5)*.5;p.setXYZ(i,p.getX(i)*k+x,p.getY(i)*k*sy+y,p.getZ(i)*k+z)}q.computeVertexNormals();g.push([q,c])}return g}
  function cone(r,h,y,c,n=8){const q=new T3.ConeGeometry(r,h,n,1);q.translate(0,y,0);const p=q.attributes.position;for(let i=0;i<p.count;i++)if(p.getY(i)<y)p.setY(i,p.getY(i)+(i%2?.25:-.2));q.computeVertexNormals();return[q.toNonIndexed(),c]}
  function trunk(r,h,c){const q=new T3.CylinderGeometry(r*.6,r,h,6);q.translate(0,h/2-.3,0);return[q.toNonIndexed(),c]}
  function merge(list){const p=[],n=[],c=[],u=[];for(let[g,h]of list){if(g.index)g=g.toNonIndexed();const P=g.attributes.position,N=g.attributes.normal,U=g.attributes.uv,k=C(h);let lo=1e9,hi=-1e9;for(let i=0;i<P.count;i++){lo=Math.min(lo,P.getY(i));hi=Math.max(hi,P.getY(i))}for(let i=0;i<P.count;i++){p.push(P.getX(i),P.getY(i),P.getZ(i));n.push(N.getX(i),N.getY(i),N.getZ(i));const s=.72+.38*(P.getY(i)-lo)/(hi-lo||1);c.push(k.r*s,k.g*s,k.b*s);u.push(U?U.getX(i)*2:0,U?U.getY(i)*2:0)}}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('normal',new T3.Float32BufferAttribute(n,3));g.setAttribute('color',new T3.Float32BufferAttribute(c,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));return g}
  W.merge=merge;
  const TG={pine:[merge([trunk(.22,3,'#6b4f38'),cone(2,3.6,3.4,'#3d6138'),cone(1.55,3,5.2,'#456b3d'),cone(1,2.4,6.9,'#517845')]),.35],
    oak:[merge([trunk(.26,3,'#6b523b'),...blob([[1.7,0,3.9,0,.85,'#5c7a3a'],[1.2,1.1,3.3,.4,.8,'#547035'],[1.15,-.9,3.4,-.6,.85,'#67863f']])]),.4],
    fruit:[merge([trunk(.17,2.2,'#74563c'),...blob([[1.35,0,2.9,0,.85,'#8fae49'],[.95,.8,2.5,.5,.8,'#7f9f43'],[.9,-.7,2.6,-.3,.8,'#9bb954']])]),.3],
    olive:[merge([trunk(.16,1.7,'#7d6a55'),...blob([[1.2,0,2.2,0,.8,'#8a9a6c'],[.8,.6,1.9,.4,.8,'#7c8d61']])]),.3],
    cyp:[merge([trunk(.2,2,'#5f4a36'),...blob([[1.1,0,4.5,0,3.2,'#4a6f45',2]])]),.4],
    poplar:[merge([trunk(.2,3,'#8a7a63'),...blob([[1.2,0,6,0,3.4,'#7fa04a',2]])]),.35],
    bush:[merge(blob([[.9,0,.5,0,.75,'#66803f'],[.65,.7,.4,.2,.7,'#5b7539']])),.0]};
  const tm=lam({map:TX.leaf,vertexColors:true}),M4=new T3.Matrix4,Qn=new T3.Quaternion,UP=new T3.Vector3(0,1,0);
  W.scatter=function(items,geo,mat,sh,far,size=240){const cells=new Map();for(const t of items){const k=Math.floor(t[0]/size)+','+Math.floor(t[1]/size);(cells.get(k)||cells.set(k,[]).get(k)).push(t)}
    for(const a of cells.values()){const m=new T3.InstancedMesh(geo,mat,a.length);let cx=0,cz=0;a.forEach((t,i)=>{Qn.setFromAxisAngle(UP,t[3]??rnd()*6.3);const s=t[2]||1;M4.compose(new T3.Vector3(t[0],H(t[0],t[1])+(t[4]||0),t[1]),Qn,new T3.Vector3(s,s*(.9+rnd()*.25),s));m.setMatrixAt(i,M4);cx+=t[0];cz+=t[1];if(t[5])m.setColorAt(i,t[5])});m.castShadow=!!sh;m.receiveShadow=false;m.computeBoundingSphere();scene.add(m);if(far)W.far.push({m,x:cx/a.length,z:cz/a.length,d:far+size*.6})}};
  for(const k in TG)W.scatter(trees.filter(t=>t[2]===k).map(t=>[t[0],t[1],t[3]]),TG[k][0],tm,true,k==='bush'?320:0);
  trees.forEach(t=>{const r=TG[t[2]][1];if(r)addCirc(t[0],t[1],r*t[3]+.05,'tree')});
  {const g=merge(blob([[.5,0,0,0,.6,'#7f9f45',1]])),m=new T3.InstancedMesh(g,tm,W.vine.length);W.vine.forEach((v,i)=>{M4.compose(new T3.Vector3(v[0],v[1],v[2]),Qn.setFromAxisAngle(UP,i),new T3.Vector3(v[3]*1.5,v[3],v[3]*1.5));m.setMatrixAt(i,M4)});m.castShadow=true;scene.add(m)}

  /* Gras, Mohn und Steine am Wegrand */
  const gr=[],po=[],st=[];ROADS.forEach(r=>{if(r.id.startsWith('hwy'))return;r.p.forEach((p,i)=>{for(let k=0;k<4;k++){const a=rnd()*6.3,o=r.w/2+.8+rnd()*rnd()*9,x=p[0]+Math.cos(a)*o,z=p[1]+Math.sin(a)*o,n=nearRoad(x,z,12);if(!n||n.d<.7)continue;const q=noise2(x/14,z/14);(q>.6&&rnd()<.5?po:rnd()<.06?st:gr).push([x,z,rr(.6,1.3)])}})});
  const blade=(h,w,c,n)=>{const p=[],cc=[],nn=[];for(let i=0;i<n;i++){const a=i*2.4,r=.05+.03*i,x=Math.cos(a)*r,z=Math.sin(a)*r,dx=-Math.sin(a)*w,dz=Math.cos(a)*w,hh=h*(.7+(i%3)*.2),lx=Math.cos(a)*.13,lz=Math.sin(a)*.13,k=C(c);p.push(x-dx,-.05,z-dz,x+dx,-.05,z+dz,x+lx,hh,z+lz);for(let q=0;q<3;q++){const s=q<2?.6:1.15;cc.push(k.r*s,k.g*s,k.b*s);nn.push(0,1,0)}}return[p,cc,nn]};
  const mk=l=>{const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(l.flatMap(a=>a[0]),3));g.setAttribute('color',new T3.Float32BufferAttribute(l.flatMap(a=>a[1]),3));g.setAttribute('normal',new T3.Float32BufferAttribute(l.flatMap(a=>a[2]),3));return g};
  const gmt=lam({vertexColors:true,side:T3.DoubleSide});W.scatter(gr,mk([blade(.42,.05,'#8aa64a',9)]),gmt,false,75,60);
  const petal=[];{const k=C('#d8301f');const p=[],c=[],n=[];for(let i=0;i<5;i++){const a=i*1.257,b=a+.9;p.push(0,.4,0,Math.cos(a)*.12,.46,Math.sin(a)*.12,Math.cos(b)*.12,.46,Math.sin(b)*.12);for(let q=0;q<3;q++){c.push(k.r,k.g,k.b);n.push(0,1,0)}}petal.push([p,c,n])}
  W.scatter(po,mk([blade(.4,.02,'#7e9a48',4),...petal]),gmt,false,75,60);
  W.scatter(st,merge(blob([[.28,0,.05,0,.6,'#d9d2c2',0]])),tm,true,120,120);
  return trees}
const bs2=new Batch;

/* ---------- Menschen ---------- */
const G={};
function person(o={}){ // einfache Figur, Gelenke an Hüfte und Schulter
  const m=c=>lam({color:c}),skin=m(o.skin||pick(['#d9a37c','#c98f68','#e3b48f'])),shirt=m(o.shirt||pick(['#5f7488','#8a5a3c','#d8d2c4','#6d7b4c','#7d3b36','#3f4d5e','#b98d4b'])),pants=m(o.pants||pick(['#3a3a3c','#4a4436','#2f3b4c','#5b5145']));
  G.torso=G.torso||new T3.CapsuleGeometry(.2,.36,3,8);G.head=G.head||new T3.SphereGeometry(.135,10,8);G.leg=G.leg||new T3.CapsuleGeometry(.075,.62,2,6).translate(0,-.38,0);G.arm=G.arm||new T3.CapsuleGeometry(.055,.44,2,6).translate(0,-.26,0);
  G.cap=G.cap||new T3.CylinderGeometry(.13,.155,.09,10);G.skirt=G.skirt||new T3.CylinderGeometry(.2,.36,.78,10);G.scarf=G.scarf||new T3.SphereGeometry(.17,10,8,0,6.3,0,2.1);
  const g=new T3.Group(),b=new T3.Group();g.add(b);const add=(geo,mat,y,x=0,z=0,p=b)=>{const q=new T3.Mesh(geo,mat);q.position.set(x,y,z);q.castShadow=true;p.add(q);return q};
  const w=o.woman,seat=o.sit;const hip=seat?.5:.84;b.position.y=0;
  const t=add(G.torso,shirt,hip+.34);t.scale.set(1.05,1,.78);add(G.head,skin,hip+.79);
  const lL=add(G.leg,pants,hip,-.1),lR=add(G.leg,pants,hip,.1),aL=add(G.arm,shirt,hip+.55,-.26),aR=add(G.arm,shirt,hip+.55,.26);
  if(w){const c=m(pick(['#b0405a','#e8e2d2','#6d7fae','#c99a3e','#7a9a6a']));add(G.scarf,c,hip+.8,0,-.02);const s=add(G.skirt,m(pick(['#6d3b4c','#3f5573','#5b6b3f','#8a5a32'])),hip-.33);s.visible=!seat}
  else{const c=m(pick(['#5a4a3a','#3b3b3d','#7a6a52']));const k=add(G.cap,c,hip+.9,0,.02);k.rotation.x=.12;if(rnd()<.7)add(G.head,m(pick(['#3a3028','#8c8c8a','#5b4a3c'])),hip+.735,0,.075).scale.set(.55,.28,.5)}
  if(seat){lL.rotation.x=lR.rotation.x=-1.45;lL.scale.y=lR.scale.y=.62;for(const x of[-.1,.1]){const s=add(G.leg,pants,hip-.02,x,.42);s.scale.y=.6}aL.rotation.x=aR.rotation.x=-.95}
  g.userData={lL,lR,aL,aR,b};return g}
function bubble(text){const c=document.createElement('canvas');c.width=512;c.height=150;const g=c.getContext('2d');g.font='700 52px Rubik,system-ui,sans-serif';const w=Math.min(490,g.measureText(text).width+56),x=(512-w)/2;g.fillStyle='#fffdf4';g.beginPath();g.roundRect?g.roundRect(x,6,w,98,36):g.rect(x,6,w,98);g.fill();g.beginPath();g.moveTo(236,100);g.lineTo(276,100);g.lineTo(250,142);g.fill();g.fillStyle='#26231d';g.textAlign='center';g.textBaseline='middle';g.fillText(text,256,57,w-30);
  const t=new T3.CanvasTexture(c);t.colorSpace=T3.SRGBColorSpace;const s=new T3.Sprite(new T3.SpriteMaterial({map:t,depthTest:false,fog:false}));s.scale.set(2.5,.73,1);s.position.y=2.35;s.renderOrder=5;s.visible=false;return s}
const HELLO=['Merhaba!','Hoş geldin!','Kolay gelsin!','Nasılsın?','Maşallah!','Çay içer misin?','Haydi, bas!','Yavaş, yavaş!','Selam!','Güle güle!'];
function buildPeople(scene){
  /* Kaffeehaus: Karten und Okey */
  const {F,d,a}=W.kahve,wood=lam({color:'#8a5c36'}),felt=lam({color:'#2f6b4f'}),wh=lam({color:'#fbf8ef'}),tea=lam({color:'#b4481c'}),gl=lam({color:'#e8d8c0'});
  const cards=document.createElement('canvas');cards.width=64;cards.height=96;{const g=cards.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,64,96);g.fillStyle='#c22';g.font='40px serif';g.textAlign='center';g.fillText('♥',32,60);g.font='700 20px serif';g.fillText('A',12,20)}
  const ct=new T3.CanvasTexture(cards);ct.colorSpace=T3.SRGBColorSpace;const cm=lam({map:ct,side:T3.DoubleSide}),cb=lam({color:'#a3262e',side:T3.DoubleSide}),cg=new T3.PlaneGeometry(.09,.13),tile=new T3.BoxGeometry(.05,.075,.022),top=new T3.BoxGeometry(.95,.05,.95),leg=new T3.CylinderGeometry(.04,.05,.7,6),glass=new T3.CylinderGeometry(.035,.028,.09,8),sg=new T3.BoxGeometry(.38,.05,.38),sl=new T3.CylinderGeometry(.13,.17,.42,6);
  const E=(geo,m,p,x,y,z,ry=0,rx=0)=>{const q=new T3.Mesh(geo,m);q.position.set(x,y,z);q.rotation.set(rx,ry,0);p.add(q);return q};
  [[-3.9,1.7,'karten'],[-.4,2.6,'okey'],[3.4,1.6,'karten']].forEach(([u,o,kind],n)=>{const g=new T3.Group();g.position.set(...F(u,.1,d/2+o));g.rotation.y=-a+(n-1)*.25;scene.add(g);E(top,kind==='okey'?wood:felt,g,0,.72,0).castShadow=true;E(leg,wood,g,0,.36,0);
    for(let k=0;k<4;k++){const an=k*Math.PI/2,x=Math.sin(an),z=Math.cos(an);const p=person({sit:1});p.position.set(x*.82,-.03,z*.82);p.rotation.y=an+Math.PI;g.add(p);E(sg,wood,g,x*.84,.42,z*.84,an);E(sl,wood,g,x*.84,.21,z*.84);p.userData.card=1;p.userData.ph=rnd()*9;W.people.push({g:p,sit:1,ph:rnd()*9});
      E(glass,tea,g,x*.36+z*.2,.79,z*.36-x*.2);E(glass,gl,g,x*.36+z*.2,.75,z*.36-x*.2).scale.set(1.5,.2,1.5);
      if(kind==='karten'){for(let i=0;i<5;i++){const c=E(cg,cb,g,x*.43+z*(i-2)*.035,.93+.01*(2-Math.abs(i-2)),z*.43-x*(i-2)*.035,an,-.25);c.rotation.z=(2-i)*.14;const f=E(cg,cm,g,c.position.x+x*.004,c.position.y,c.position.z+z*.004,an,-.25);f.rotation.z=c.rotation.z}}
      else{E(new T3.BoxGeometry(.62,.07,.1),wood,g,x*.36,.77,z*.36,an);for(let i=0;i<9;i++)E(tile,wh,g,x*.36+z*(i-4)*.062,.83,z*.36-x*(i-4)*.062,an)}}
    for(let i=0;i<8;i++)kind==='karten'?E(cg,i%2?cm:cb,g,rr(-.12,.12),.75+i*.002,rr(-.12,.12),rnd()*6,-Math.PI/2):E(tile,wh,g,rr(-.13,.13),.765,rr(-.13,.13),rnd()*6,Math.PI/2)});
  {const w=person({shirt:'#f4f1e8',pants:'#2b2b2d'});w.position.set(...F(1.5,.1,d/2+3.6));w.rotation.y=-a-.5;w.userData.aR.rotation.x=-1.3;const t=new T3.Mesh(new T3.CylinderGeometry(.2,.2,.02,14),lam({color:'#d5dade'}));t.position.set(.26,1.18,.52);w.add(t);for(let i=0;i<4;i++){const q=new T3.Mesh(glass,tea);q.position.set(.26+Math.cos(i*1.57)*.1,1.24,.52+Math.sin(i*1.57)*.1);w.add(q)}const b=bubble('Çay hazır!');w.add(b);scene.add(w);W.people.push({g:w,stand:1,b,ph:0})}
  /* Leute, die durchs Dorf laufen */
  const rs=ROADS.filter(r=>r.t===1&&r.p.length>18);let n=0;
  const walk=(r,s,side)=>{const p=person({woman:rnd()<.5}),b=bubble(HELLO[n++%HELLO.length]);p.add(b);scene.add(p);W.people.push({g:p,b,r,s,dir:rnd()<.5?1:-1,v:rr(.8,1.35),o:side*(r.w/2-.35),ph:rnd()*9})};
  rs.forEach(r=>{const k=Math.max(1,Math.round(r.p.length/55));for(let i=0;i<k;i++)walk(r,rnd()*(r.p.length-2),rnd()<.5?1:-1)});
  const M=ROADS.find(r=>r.id==='main');for(const s of[150,185,215,232,250])walk(M,Math.min(s,M.p.length-3),rnd()<.5?1:-1);
  /* Leute, die zusammenstehen */
  for(const[x,z]of[[27,81.5],[62,-97.5],[186,-39],[258,-186],[90,97],[345,-45]]){const r=nearRoad(x,z,14);if(!r)continue;const o=r.o,w=o.r.w/2+.45,sx=-o.dz,sz=o.dx;for(let k=0;k<3;k++){const p=person({woman:rnd()<.45}),px=o.x+sx*(w+[0,.9,.5][k])+o.dx*[-.6,-.1,.75][k],pz=o.z+sz*(w+[0,.9,.5][k])+o.dz*[-.6,-.1,.75][k];p.position.set(px,H(px,pz),pz);p.rotation.y=Math.atan2(o.x+sx*(w+.45)-px,o.z+sz*(w+.45)-pz);let b=null;if(!k){b=bubble(HELLO[n++%HELLO.length]);p.add(b)}scene.add(p);W.people.push({g:p,stand:1,b,ph:rnd()*9})}}
  /* Schafe am Feldweg, Hühner im Dorf */
  const mg=W.merge,ico=(r,x,y,z,s=1)=>{const g=new T3.IcosahedronGeometry(r,1);g.scale(1,s,1.25);g.translate(x,y,z);return g},bx=(w,h,d,x,y,z)=>new T3.BoxGeometry(w,h,d).translate(x,y,z);
  const sheep=mg([[ico(.36,0,.66,0,.85),'#efe8d8'],[ico(.15,0,.86,.52),'#3b332c'],...[-.14,.14].flatMap(x=>[-.24,.24].map(z=>[bx(.07,.45,.07,x,.22,z),'#3b332c']))]),hen=mg([[ico(.13,0,.24,0,.9),'#b5602f'],[ico(.06,0,.4,.13),'#b5602f'],[bx(.03,.05,.05,0,.47,.13),'#d22'],[bx(.02,.02,.05,0,.39,.2),'#e8a020'],[bx(.02,.15,.02,.04,.07,0),'#e8a020'],[bx(.02,.15,.02,-.04,.07,0),'#e8a020']]),vm=lam({vertexColors:true});
  const herd=(geo,cx,cz,k,R,arr)=>{for(let i=0;i<k;i++){const m=new T3.Mesh(geo,vm);m.castShadow=true;const x=cx+rr(-R,R),z=cz+rr(-R,R);m.position.set(x,H(x,z),z);m.rotation.y=rnd()*6;scene.add(m);arr.push({m,x,z,hx:x,hz:z,a:m.rotation.y,t:rnd()*5,R})}};
  herd(sheep,372,101,13,8,W.sheep);herd(sheep,505,170,9,7,W.sheep);
  for(const[x,z]of[[112,62],[205,-60],[-28,-20],[300,-160],[60,-58],[180,20]])herd(hen,x,z,4,3,W.hens);
}
function movePeople(dt,t,px,pz){for(const p of W.people){const g=p.g;
    if(p.r){const n=p.r.p.length;p.s+=p.dir*p.v*dt/2;if(p.s>n-2.1||p.s<1.1){p.dir*=-1;p.s=clamp(p.s,1.1,n-2.1);p.o*=-1}const i=Math.floor(p.s),f=p.s-i,a=p.r.p[i],b=p.r.p[i+1],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,dx=(b[0]-a[0])/l,dz=(b[1]-a[1])/l,x=lerp(a[0],b[0],f)-dz*p.o,z=lerp(a[1],b[1],f)+dx*p.o;g.position.set(x,H(x,z)+.08,z);g.rotation.y=Math.atan2(dx*p.dir,dz*p.dir)}
    const wx=p.sit?1e9:g.position.x-px,wz=p.sit?0:g.position.z-pz,d=Math.hypot(wx,wz);if(!p.sit)g.visible=d<190;if(!p.sit&&!g.visible)continue;const u=g.userData,hi=d<13;
    if(p.r){const s=Math.sin(t*5.2*p.v+p.ph)*.55;u.lL.rotation.x=s;u.lR.rotation.x=-s;u.aL.rotation.x=-s*.7;if(!hi)u.aR.rotation.x=s*.7}
    if(p.sit){u.aR.rotation.x=-.95-Math.max(0,Math.sin(t*.9+p.ph))*.35;u.b.rotation.z=Math.sin(t*.6+p.ph)*.03}
    else if(p.b){p.b.visible=hi;if(hi){u.aR.rotation.x=-2.7;u.aR.rotation.z=.25+Math.sin(t*9)*.3}else{u.aR.rotation.z=0;if(p.stand&&p.ph)u.aR.rotation.x=0}}
    else if(p.stand)u.aR.rotation.x=-.5-Math.max(0,Math.sin(t*2+p.ph))*.5}
  for(const L of[W.sheep,W.hens])for(const s of L){const d=Math.hypot(s.x-px,s.z-pz);s.m.visible=d<170;if(d>170)continue;s.t-=dt;let v=0;if(d<5){s.a=Math.atan2(s.x-px,s.z-pz);v=L===W.hens?3.2:2.6;s.go=1}else if(Math.hypot(s.x-s.hx,s.z-s.hz)>3){s.a=Math.atan2(s.hx-s.x,s.hz-s.z);v=.6}else if(s.t<0){s.t=rr(2,6);s.a+=rr(-1.5,1.5);s.w=rnd()<.4}else if(s.w)v=.35;
    s.x+=Math.sin(s.a)*v*dt;s.z+=Math.cos(s.a)*v*dt;s.m.position.set(s.x,H(s.x,s.z)+(v>1?Math.abs(Math.sin(t*14))*.12:0)+.03,s.z);s.m.rotation.set(v?0:Math.max(0,Math.sin(t*1.3+s.hx))*.25,s.a,0)}}
