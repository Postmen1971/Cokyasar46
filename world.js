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
for(const k of['near','mid','far']){const t=TERRAIN[k],b=Uint8Array.from(atob(t.d),c=>c.charCodeAt(0));t.v=new Float32Array(t.w*t.h);for(let i=0;i<t.v.length;i++)t.v[i]=(b[i*2]+b[i*2+1]*256)/10}
function spline(t,x,z){const u=clamp((x-t.x)/t.m,0,t.w-1.001),v=clamp((z-t.z)/t.m,0,t.h-1.001),i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,
  A=1-a,B=1-b,u0=A*A*A/6,u1=(3*a*a*a-6*a*a+4)/6,u3=a*a*a/6,u2=1-u0-u1-u3,v0=B*B*B/6,v1=(3*b*b*b-6*b*b+4)/6,v3=b*b*b/6,v2=1-v0-v1-v3,W1=t.w-1,H1=t.h-1,V=t.v;
  const row=q=>{q=clamp(q,0,H1)*t.w;return V[q+Math.max(0,i-1)]*u0+V[q+i]*u1+V[q+Math.min(W1,i+1)]*u2+V[q+Math.min(W1,i+2)]*u3};
  return row(j-1)*v0+row(j)*v1+row(j+1)*v2+row(j+2)*v3}
function H(x,z){const a=smooth(0,130,Math.min(x+700,900-x,z+905,900-z)),b=a<1?smooth(0,900,Math.min(x+4560,3080-x,z+6450,1190-z)):1;let h=0;
  if(a>0)h+=a*spline(TERRAIN.near,x,z);if(a<1){let q=0;if(b>0)q+=b*spline(TERRAIN.mid,x,z);if(b<1)q+=(1-b)*spline(TERRAIN.far,x,z);h+=(1-a)*q}return h-BASE}
/* Bodenfarben */
async function loadGround(){await Promise.all(['ground','groundMid','groundFar'].map(k=>new Promise((ok,no)=>{const t=TERRAIN[k],i=new Image();i.onload=()=>{const c=document.createElement('canvas');c.width=t.w=i.width;c.height=t.h=i.height;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0);t.px=g.getImageData(0,0,t.w,t.h).data;ok()};i.onerror=no;i.src=t.src})))}
const _ca=[0,0,0];function pix(t,x,z){const u=clamp((x-t.x)/t.m,0,t.w-1.001),v=clamp((z-t.z)/t.m,0,t.h-1.001),i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,p=t.px,k=(j*t.w+i)*4,n=t.w*4;for(let c=0;c<3;c++)_ca[c]=((p[k+c]*(1-a)+p[k+4+c]*a)*(1-b)+(p[k+n+c]*(1-a)+p[k+n+4+c]*a)*b)/255;return _ca}
function soil(x,z){const t=x>-735&&x<830&&z>-795&&z<780?TERRAIN.ground:x>-4500&&x<3000&&z>-6400&&z<1150?TERRAIN.groundMid:TERRAIN.groundFar;return pix(t,x,z)}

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
function forest(x,z){const i=Math.floor((x+700)/10),j=Math.floor((560+z)/10);if(i<0||j<0||i>159||j>125)return 0;const n=j*160+i;return forestBits[n>>3]>>(7-n%8)&1}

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
  main:tex(256,512,(g,w,h)=>{g.fillStyle='#8a8780';g.fillRect(0,0,w,h);speck(g,w,h,16000,['#696660','#a5a198','#7b7871'],.6,2.4);g.globalAlpha=.8;g.fillStyle='#e9e5da';g.fillRect(13,0,6,h);g.fillRect(w-19,0,6,h);g.globalAlpha=1;for(let i=0;i<26;i++){g.globalAlpha=.16;g.fillStyle=pick(['#5e5b55','#aaa69b','#6d675c']);g.beginPath();g.ellipse(rnd()*w,40+rnd()*(h-80),8+rnd()*40,20+rnd()*70,0,0,7);g.fill()}g.globalAlpha=1;speck(g,w,h,9000,['#8a8780'],.9,3)}),
  dirt:tex(256,512,(g,w,h)=>{g.fillStyle='#c0a67e';g.fillRect(0,0,w,h);speck(g,w,h,15000,['#a0855d','#d9c39c','#8d744f','#e5d5b4'],.6,3.2);for(const x of[62,194]){const q=g.createLinearGradient(x-28,0,x+28,0);q.addColorStop(0,'rgba(120,95,62,0)');q.addColorStop(.5,'rgba(120,95,62,.5)');q.addColorStop(1,'rgba(120,95,62,0)');g.fillStyle=q;g.fillRect(x-28,0,56,h)}
    g.globalAlpha=.5;for(let i=0;i<220;i++){g.fillStyle=pick(['#7e8a4c','#93994f','#6e7d42']);g.fillRect(w/2-20+rnd()*40,rnd()*h,2,5+rnd()*6)}for(let i=0;i<50;i++){g.fillStyle='#e9dfc8';g.beginPath();g.arc(rnd()*w,rnd()*h,1+rnd()*3,0,7);g.fill()}g.globalAlpha=1}),
  ground:tex(256,256,(g,w,h)=>{g.fillStyle='#e8e8e8';g.fillRect(0,0,w,h);speck(g,w,h,14000,['#fff','#9a9a8c','#bdbdac','#77776a'],.5,3.4)},1,1),
  pave:tex(128,128,(g,w,h)=>{g.fillStyle='#8d8a84';g.fillRect(0,0,w,h);for(let y=0;y<8;y++)for(let x=-1;x<8;x++){const k=170+rnd()*32|0;g.fillStyle=(x+y*3)%11?`rgb(${k},${k-2},${k-6})`:'#c39b86';g.fillRect(x*20+(y%2)*10+1,y*16+1,18,14)}}),
  leaf:tex(128,128,(g,w,h)=>{g.fillStyle='#d8d8d8';g.fillRect(0,0,w,h);speck(g,w,h,2600,['#fff','#8a8a8a','#666'],.7,7)}),
};
Object.assign(TX,{
  plaster:tex(512,512,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);for(let i=0;i<60;i++){const X=rnd()*w,Y=rnd()*h,r=30+rnd()*90,k=rnd()<.5?'120,105,85':'255,255,255';for(const dx of[-w,0,w])for(const dy of[-h,0,h]){const x=X+dx,y=Y+dy,q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${k},.09)`);q.addColorStop(1,`rgba(${k},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,r*2,r*2)}}speck(g,w,h,16000,['#e4ddd0','#fff','#cfc7b8'],.4,1.8);g.strokeStyle='rgba(90,75,60,.28)';for(let i=0;i<5;i++){let x=rnd()*w,y=rnd()*h;g.beginPath();g.moveTo(x,y);for(let k=0;k<9;k++)g.lineTo(x+=rnd()*22-9,y+=rnd()*20);g.stroke()}}),
  rough:tex(256,256,(g,w,h)=>{g.fillStyle='#e9e4da';g.fillRect(0,0,w,h);speck(g,w,h,22000,['#fff','#bdb5a6','#d2cabc','#a49b8b'],.5,2)}),
  relief:tex(128,128,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);for(let y=0;y<4;y++)for(let x=0;x<4;x++){const X=x*32,Y=y*32,t=[['#fffdf4',[0,0,32,0,16,16]],['#d8cfb8',[32,0,32,32,16,16]],['#b3a98f',[32,32,0,32,16,16]],['#efe7d2',[0,32,0,0,16,16]]];for(const[c,p]of t){g.fillStyle=c;g.beginPath();g.moveTo(X+p[0],Y+p[1]);g.lineTo(X+p[2],Y+p[3]);g.lineTo(X+p[4],Y+p[5]);g.fill()}g.strokeStyle='#a79d86';g.strokeRect(X,Y,32,32)}}),
  basalt:tex(512,256,(g,w,h)=>{g.fillStyle='#b5ab97';g.fillRect(0,0,w,h);for(let y=-1;y<8;y++)for(let x=-1;x<15;x++){const cx=x*36+(y%2)*18+rnd()*7,cy=y*34+17+rnd()*6,k=52+rnd()*46|0,br=rnd()<.12;g.fillStyle=br?`rgb(${k+95},${k+82},${k+58})`:`rgb(${k},${k-1},${k})`;g.beginPath();for(let q=0;q<7;q++){const a=q*.9,r=15+rnd()*5;g.lineTo(cx+Math.cos(a)*r*1.08,cy+Math.sin(a)*r*.98)}g.fill();g.fillStyle='rgba(255,255,255,.10)';g.beginPath();g.arc(cx-4,cy-5,6,0,7);g.fill()}speck(g,w,h,3000,['#fff','#222'],.18,2)}),
  tuff:tex(256,256,(g,w,h)=>{g.fillStyle='#6d5f50';g.fillRect(0,0,w,h);for(let y=0;y<8;y++)for(let x=-1;x<7;x++){const k=120+rnd()*60|0;g.fillStyle=`rgb(${k+14},${k-6},${k-32})`;g.fillRect(x*44+(y%2)*22+1.5,y*32+1.5,41,29)}speck(g,w,h,5000,['#4d4236','#d9c7aa'],.35,2.6)}),
  cobble:tex(512,512,(g,w,h)=>{g.fillStyle='#77736b';g.fillRect(0,0,w,h);for(let y=0;y<32;y++)for(let x=-1;x<16;x++){const k=150+rnd()*42|0,red=(x*7+y*3+(y>>2)*5)%29<2;g.fillStyle=red?`rgb(${k+6},${k-28},${k-42})`:`rgb(${k},${k-2},${k-8})`;const X=x*34+(y%2)*17,Y=y*16;g.beginPath();g.moveTo(X+3,Y+1);g.lineTo(X+15,Y+3);g.lineTo(X+31,Y+1);g.lineTo(X+32,Y+14);g.lineTo(X+17,Y+15.5);g.lineTo(X+2,Y+14);g.fill()}
    for(let i=0;i<34;i++){const x=rnd()*w,y=rnd()*h,r=12+rnd()*50,q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,'rgba(88,74,54,.5)');q.addColorStop(1,'rgba(88,74,54,0)');g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}g.globalAlpha=.7;for(let i=0;i<420;i++){g.fillStyle=pick(['#6f8a3e','#839a4a','#5c7534']);g.fillRect(rnd()*w,(rnd()*32|0)*16-1,2+rnd()*7,2+rnd()*3)}g.globalAlpha=1}),
  verge:tex(256,512,(g,w,h)=>{g.clearRect(0,0,w,h);for(let i=0;i<60000;i++){const x=rnd()*w,e=Math.min(x,w-x)/w;if(rnd()>Math.pow(e*3.4,1.6))continue;g.fillStyle=pick(['#857760','#776a55','#978a73','#6b5f4c','#a89c86','#8a7c64','#6f7f48']);const r=.7+rnd()*1.7;g.beginPath();g.arc(x,rnd()*h,r,0,7);g.fill()}for(let i=0;i<700;i++){const x=rnd()*w;g.fillStyle=pick(['#cfc6b4','#a9a091','#5e8636','#739a45']);const r=.8+rnd()*2.4;g.fillRect(x,rnd()*h,r,r)}}),
  curb:tex(256,32,(g,w,h)=>{for(let i=0;i<4;i++){g.fillStyle=i%2?'#a9665a':'#bdb6a8';g.fillRect(i*64,0,62,h);g.fillStyle='#5d574d';g.fillRect(i*64+62,0,2,h)}speck(g,w,h,900,['#fff','#6d6455'],.35)}),
  /* Fenster, Türen, Tore: 4 x 2 Felder */
  open:tex(1024,512,(g,w,h)=>{const cell=(n,f)=>{g.save();g.translate(n%4*256,(n>>2)*256);g.beginPath();g.rect(0,0,256,256);g.clip();f();g.restore()};
    const pane=(x,y,W,HH,c)=>{const q=g.createLinearGradient(x,y,x+W,y+HH);q.addColorStop(0,'#5d7182');q.addColorStop(.45,'#8fa4b2');q.addColorStop(.5,'#34434f');q.addColorStop(1,'#1f2930');g.fillStyle=q;g.fillRect(x,y,W,HH);g.fillStyle='rgba(255,255,255,.55)';g.fillRect(x,y,W*.22,HH);g.fillRect(x+W*.78,y,W*.22,HH);for(let i=0;i<5;i++){g.fillStyle='rgba(160,160,150,.35)';g.fillRect(x+W*(i*.045),y,2,HH);g.fillRect(x+W*(1-i*.045),y,2,HH)}g.strokeStyle=c;g.lineWidth=12;g.strokeRect(x,y,W,HH)};
    const pvc=()=>{g.fillStyle='#d9d5cb';g.fillRect(0,0,256,256);pane(18,18,106,220,'#f7f6f2');pane(132,18,106,220,'#f7f6f2')};
    cell(0,()=>{g.fillStyle='#efede7';g.fillRect(0,0,256,256);g.fillStyle='#fff';g.fillRect(8,6,240,30);for(let y=40;y<250;y+=9){g.fillStyle='#d5d3cd';g.fillRect(12,y,232,9);g.fillStyle='#aba89f';g.fillRect(12,y+7,232,2)}});
    cell(1,()=>{pvc();g.fillStyle='#fff';g.fillRect(6,2,244,28);for(let y=30;y<132;y+=9){g.fillStyle='#dcdad4';g.fillRect(10,y,236,9);g.fillStyle='#b3b0a7';g.fillRect(10,y+7,236,2)}});
    cell(2,()=>{pvc();g.strokeStyle='#2f2b28';g.lineWidth=6;for(let x=16;x<250;x+=28){g.beginPath();g.moveTo(x,0);g.lineTo(x,256);g.stroke()}for(const y of[6,86,170,250]){g.beginPath();g.moveTo(0,y);g.lineTo(256,y);g.stroke()}});
    cell(3,()=>{g.fillStyle='#4a2f20';g.fillRect(0,0,256,256);pane(14,16,68,224,'#5c3a27');pane(94,16,68,224,'#5c3a27');pane(174,16,68,224,'#5c3a27')});
    cell(4,()=>{g.fillStyle='#1d1c1b';g.fillRect(0,0,256,256);for(let y=0;y<3;y++)for(let x=0;x<4;x++){const X=x*64,Y=y*85;for(const[c,p]of[['#4a4743',[0,0,64,0,32,42]],['#2c2a28',[64,0,64,85,32,42]],['#161514',[64,85,0,85,32,42]],['#38352f',[0,85,0,0,32,42]]]){g.fillStyle=c;g.beginPath();g.moveTo(X+p[0],Y+p[1]);g.lineTo(X+p[2],Y+p[3]);g.lineTo(X+p[4],Y+p[5]);g.fill()}g.strokeStyle='#0c0b0b';g.lineWidth=4;g.strokeRect(X,Y,64,85)}speck(g,256,256,500,['#7a5a40'],.4,3)});
    cell(5,()=>{g.fillStyle='#e6e2d8';g.fillRect(0,0,256,256);g.fillStyle='#4a2d20';g.fillRect(14,10,228,246);g.fillStyle='#5f3a28';for(const[x,y,a,b]of[[34,30,84,90],[138,30,84,90],[34,140,84,100],[138,140,84,100]]){g.fillRect(x,y,a,b);g.strokeStyle='#2d1a12';g.lineWidth=5;g.strokeRect(x,y,a,b)}g.fillStyle='#d8b45a';g.fillRect(124,128,10,26)});
    cell(6,()=>{g.fillStyle='#22241f';g.fillRect(0,0,256,256);for(let x=0;x<4;x++)pane(6+x*62,8,58,240,'#c9cccb')});
    cell(7,()=>{for(let x=0;x<16;x++){g.fillStyle=x%2?'#c9ccca':'#e4e6e3';g.fillRect(x*16,0,16,256)}g.fillStyle='rgba(120,80,50,.18)';for(let i=0;i<20;i++)g.fillRect(rnd()*256,rnd()*200,4,30+rnd()*60)})}),
  /* Blätter, Nadeln, Rinde, Gras: 4 x 2 Felder mit durchsichtigem Rand */
  flora:tex(1024,512,(g,w,h)=>{g.clearRect(0,0,w,h);const cell=(n,f)=>{g.save();g.translate(n%4*256,(n>>2)*256);g.beginPath();g.rect(2,2,252,252);g.clip();f();g.restore()};
    const disc=()=>{const a=rnd()*6.3,r=Math.sqrt(rnd())*112;return[128+Math.cos(a)*r,128+Math.sin(a)*r]};
    const leaves=(n,cols,L,W,tw)=>{const hub=Array.from({length:22},disc);g.strokeStyle=tw;for(let i=0;i<9;i++){const[x,y]=disc();g.lineWidth=2;g.beginPath();g.moveTo(128,140);g.quadraticCurveTo(128+rnd()*40-20,128,x,y);g.stroke()}for(let i=0;i<n;i++){const o=hub[i%22],q=rnd()*rnd()*34,t=rnd()*6.3,x=o[0]+Math.cos(t)*q,y=o[1]+Math.sin(t)*q;g.save();g.translate(x,y);g.rotate(rnd()*6.3);g.fillStyle=pick(cols);g.beginPath();g.ellipse(0,0,L*(.6+rnd()*.6),W*(.6+rnd()*.6),0,0,7);g.fill();g.restore()}};
    cell(0,()=>leaves(640,['#94ab55','#7f9a48','#a9bb68','#6c873c','#9db15e'],6,3.4,'#5d4a36'));
    cell(1,()=>{for(let k=0;k<52;k++){const[x,y]=disc();for(let i=0;i<30;i++){const a=rnd()*6.3,l=6+rnd()*13;g.strokeStyle=pick(['#50694a','#5f7a52','#41583c','#728a60','#394d36']);g.lineWidth=1.5;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);g.stroke()}}});
    cell(2,()=>leaves(800,['#8d9c74','#74855c','#a5b28b','#64744e'],7,2,'#6b5a48'));
    cell(3,()=>{g.fillStyle='#8a7460';g.fillRect(0,0,256,256);for(let i=0;i<420;i++){g.fillStyle=pick(['#5f4c3c','#a58d75','#4b3b2f','#7b6552']);g.fillRect(rnd()*256,rnd()*256,3+rnd()*6,18+rnd()*46)}});
    cell(4,()=>{for(let k=0;k<420;k++){const y=10+rnd()*236,x=128+(rnd()-.5)*210*(.45+.55*Math.sin(Math.min(1,y/250)*2.6));g.fillStyle=pick(['#3d5a34','#4c6b3e','#2d4528','#5a7a46']);g.beginPath();g.ellipse(x,y,4+rnd()*4,9+rnd()*9,(x-128)*.006,0,7);g.fill()}});
    const tuft=(n,cols,hh)=>{for(let i=0;i<n;i++){const x=20+rnd()*216,L=hh*(.45+rnd()*.55),b=(x-128)*.35+rnd()*40-20;g.fillStyle=pick(cols);g.beginPath();g.moveTo(x-3.4,256);g.quadraticCurveTo(x+b*.3-2,256-L*.6,x+b,256-L);g.quadraticCurveTo(x+b*.3+3,256-L*.55,x+3.4,256);g.fill()}};
    cell(5,()=>tuft(150,['#7d9f42','#93b453','#658a35','#a9bf67','#577a30'],230));
    cell(6,()=>{tuft(70,['#7d9f42','#93b453','#658a35'],150);for(let i=0;i<13;i++){const x=30+rnd()*196,y=40+rnd()*110;g.strokeStyle='#6d8a3c';g.lineWidth=2.5;g.beginPath();g.moveTo(x,256);g.lineTo(x,y);g.stroke();g.fillStyle=pick(['#d63a24','#c42c1c','#e04a30','#f2e9c8','#f0d04a']);for(let p=0;p<5;p++){g.beginPath();g.arc(x+Math.cos(p*1.26)*7,y+Math.sin(p*1.26)*6,8,0,7);g.fill()}g.fillStyle='#2b221c';g.beginPath();g.arc(x,y,3.5,0,7);g.fill()}});
    cell(7,()=>leaves(1000,['#6e8344','#5b7038','#82954f','#4c5f30'],5,3,'#4d3f30'))})});
const lam=(o)=>new T3.MeshLambertMaterial(o);

/* ---------- Sammler für viele kleine Flächen ---------- */
class Batch{constructor(){this.p=[];this.n=[];this.u=[];this.c=[];this.ix=[]}
  quad(a,b,c,d,col,uv,top){const k=this.p.length/3,ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2];
    let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;const l=Math.hypot(nx,ny,nz)||1;nx/=l;ny/=l;nz/=l;uv=uv||[0,0,1,0,1,1,0,1];
    [a,b,c,d].forEach((q,i)=>{const k=top&&i>1?top:col;this.p.push(q[0],q[1],q[2]);this.n.push(nx,ny,nz);this.c.push(k.r,k.g,k.b)});this.u.push(...uv);this.ix.push(k,k+1,k+2,k,k+2,k+3)}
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
const PLACE={kahve:[-7.6,25.6],shed:[1.6,38.2],kahveRot:47*Math.PI/180};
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

  /* Dorfplatz: Achse entlang der Hauptstraße, a = Meter Richtung Dorf, o = Meter von der Straße weg */
  const PZ=(a,o)=>[-102+.66*a+.751*o,-59+.751*a-.66*o],inPlaza=(x,z)=>{const dx=x+102,dz=z+59,a=dx*.66+dz*.751,o=dx*.751-dz*.66;return a>28&&a<87&&o>7&&o<43};
  const near=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);

  /* Gelände */
  const col=new T3.Color(),cA=C('#7fa344'),cB=C('#97b055'),cS=C('#9c8a68'),cD=C('#b0a27e'),gm=lam({map:TX.ground,vertexColors:true});
  function ground(x,z,out){const c=soil(x,z),n=noise2(x/31+9,z/31),m=noise2(x/8,z/8+40);out.setRGB(c[0],c[1],c[2],T3.SRGBColorSpace);const l=(c[0]+c[1]+c[2])/3;
    const v=1-smooth(260,400,Math.hypot((x-100)*.9,(z+20)*1.2));if(v>0){const g=cA.clone().lerp(cB,n).lerp(cS,smooth(.62,.9,m)*.8).lerp(cD,smooth(.62,.75,l)*.45);out.lerp(g,v*.72);out.offsetHSL(0,-.06,0)}
    const r=nearRoad(x,z,14);if(r)out.lerp(g2.copy(cA).lerp(cS,.35+m*.4),smooth(11,3,r.d)*.7);out.offsetHSL(0,0,(m-.5)*.045);return out}
  const g2=new T3.Color(),X0=-712,Z0=-772,S=1512,N=6,Q=36,cell=S/N/Q;
  for(let a=0;a<N;a++)for(let b=0;b<N;b++){const p=[],c=[],u=[],ix=[],nn=[];
    for(let j=0;j<=Q;j++)for(let i=0;i<=Q;i++){const x=X0+(a*Q+i)*cell,z=Z0+(b*Q+j)*cell,r=nearRoad(x,z,14);let h=H(x,z);if(r)h-=.3*smooth(9.5,6,r.d);if(inPlaza(x,z))h=H(x,z)-.35;p.push(x,h,z);ground(x,z,col);c.push(col.r,col.g,col.b);u.push(x/6,z/6);
      const e=4,nx=H(x-e,z)-H(x+e,z),nz=H(x,z-e)-H(x,z+e),l=Math.hypot(nx,2*e,nz);nn.push(nx/l,2*e/l,nz/l);if(i<Q&&j<Q){const k=j*(Q+1)+i;ix.push(k,k+Q+1,k+1,k+1,k+Q+1,k+Q+2)}}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('color',new T3.Float32BufferAttribute(c,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));g.setAttribute('normal',new T3.Float32BufferAttribute(nn,3));g.setIndex(ix);const m=new T3.Mesh(g,gm);m.receiveShadow=true;scene.add(m)}
  {const n=150,p=[],c=[],ix=[],f=t=>Math.sign(t)*(Math.pow(Math.abs(t),2.3)*19200+Math.abs(t)*1800);for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const x=f(i/n*2-1),z=f(j/n*2-1),ins=x>X0+40&&x<X0+S-40&&z>Z0+40&&z<Z0+S-40;p.push(x,ins?H(x,z)-60:H(x,z)-1.4,z);const q=soil(x,z),hh=H(x,z),mt=Math.max(smooth(70,420,hh),smooth(3000,9000,Math.hypot(x,z))*.75);col.setRGB(q[0],q[1],q[2],T3.SRGBColorSpace);const lu=(q[0]+q[1]+q[2])/3;col.lerp(g2.setRGB(.50*(.62+lu*.8),.50*(.62+lu*.8),.40*(.62+lu*.8),T3.SRGBColorSpace),mt);c.push(col.r,col.g,col.b);if(i<n&&j<n){const k=j*(n+1)+i;ix.push(k,k+n+1,k+1,k+1,k+n+1,k+n+2)}}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('color',new T3.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();scene.add(new T3.Mesh(g,lam({vertexColors:true})))}

  /* Straßen: Randstreifen aus Erde und Kies, darüber Asphalt, Pflaster oder Feldweg */
  function ribbon(pts,prof,mat,lift,vs,shadow=true,order=0){const p=[],u=[],ix=[],K=prof.length;let L=0;
    pts.forEach((q,i)=>{const a=pts[Math.max(0,i-1)],b=pts[Math.min(pts.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/l,nz=(b[0]-a[0])/l;if(i)L+=Math.hypot(q[0]-a[0],q[1]-a[1]);
      prof.forEach(([o,d,t])=>{const x=q[0]+nx*o,z=q[1]+nz*o;p.push(x,H(x,z)+lift+d,z);u.push(t,L/vs)});if(i){const k=(i-1)*K;for(let e=0;e<K-1;e++)ix.push(k+e,k+e+1,k+e+K,k+e+1,k+e+K+1,k+e+K)}});
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));g.setIndex(ix);g.computeVertexNormals();if(g.attributes.normal.getY(1)<0){for(let i=0;i<ix.length;i+=3)[ix[i],ix[i+1]]=[ix[i+1],ix[i]];g.setIndex(ix);g.computeVertexNormals()}
    const m=new T3.Mesh(g,mat);m.receiveShadow=shadow;m.renderOrder=order;scene.add(m);return m}
  const mv=lam({map:TX.verge,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1}),mr=[TX.main,TX.asphalt,TX.dirt,TX.cobble].map(t=>lam({map:t}));
  const MP=ROADS.find(r=>r.id==='main').p;ROADS.forEach((r,n)=>{const w=r.w/2,e=w+(r.t===2?1.8:3);ribbon(r.p,[[-e,-.02,0],[-w,.02,.25],[w,.02,.75],[e,-.02,1]],mv,.03,7,true,1);
    const pr=[[-w-.7,-.36,0],[-w,0,.03],[0,.03,.5],[w,0,.97],[w+.7,-.36,1]],lift=.06+n*.0035+(r.t===0?.09:r.t===1?.02:0);
    if(r.id==='main'){const k=r.p.findIndex(q=>q[0]>47);ribbon(r.p.slice(0,k+1),pr,mr[0],lift,13);ribbon(r.p.slice(k),pr.map(([o,d,t])=>[o,d,t*1.6]),mr[3],lift+.004,4.2)}
    else ribbon(r.t===1?r.p.filter((q,i)=>i>3&&i<r.p.length-4||Math.min(...MP.map(m=>Math.hypot(m[0]-q[0],m[1]-q[1])))>2.1):r.p,r.t===1?pr.map(([o,d,t])=>[o,d,t*1.3]):pr,mr[r.t===1?3:r.t],lift,r.t===1?4.2:r.w*2)});
  {const M=ROADS.find(r=>r.id==='main'),a=M.p.findIndex(q=>q[0]>-100),b=M.p.findIndex(q=>q[0]>14),seg=M.p.slice(a,b),w=M.w/2,pm=lam({map:TX.cobble}),cm=lam({map:TX.curb,side:T3.DoubleSide});for(const s of[-1,1]){const o=[w+.12,w+2.1].map(v=>v*s);ribbon(seg,[[o[0],.1,0],[o[1],.08,.5]],pm,.12,4.2);ribbon(seg,[[s*(w+.02),.0,0],[s*(w+.05),.12,.4],[s*(w+.24),.12,1]],cm,.13,2.2)}}
  {const p=[],u=[],ix=[],n=14;for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const a=29+57*i/n,o=7.5+34.5*j/n,[x,z]=PZ(a,o);p.push(x,H(x,z)+.09,z);u.push(a/4.2,o/4.2);if(i<n&&j<n){const k=j*(n+1)+i;ix.push(k,k+1,k+n+1,k+1,k+n+2,k+n+1)}}const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));g.setIndex(ix);g.computeVertexNormals();const m=new T3.Mesh(g,lam({map:TX.cobble,side:T3.DoubleSide}));m.receiveShadow=true;scene.add(m)}

  /* Häuser */
  const B0=()=>new Batch,bp=B0(),brg=B0(),brl=B0(),btf=B0(),bba=B0(),br=B0(),bm=B0(),bs=B0(),bk=B0(),bo=B0();
  const conc=C('#b4aea2'),white=C('#f3f1ec'),dark=C('#3f3127'),steel=C('#b9bdbe'),wood=C('#a08a68'),greys=['#9aa0a3','#a9adab','#8d9396'].map(C),reds=['#a2453f','#ab4d43','#97403d','#b25548','#8c3d3b'].map(C);
  const sh=(c,k)=>new T3.Color(c.r*k,c.g*k,c.b*k);
  function hip(B,F,w,d,y,h,o,col,eave=wood){w+=o*2;d+=o*2;const long=w>=d,r=Math.abs(w-d)/2,a=w/2,b=d/2,P=[F(-a,y,-b),F(a,y,-b),F(a,y,b),F(-a,y,b)],R=long?[F(-r,y+h,0),F(r,y+h,0)]:[F(0,y+h,-r),F(0,y+h,r)],s=Math.hypot(h,Math.min(a,b))/2.2,q=l=>l/2.2,c2=sh(col,1.12);
    const Qd=(p,q2,r2,s2,l,m)=>B.quad(p,q2,r2,s2,col,[0,0,q(l),0,q(l/2+m),s,q(l/2-m),s],c2);
    if(long){Qd(P[3],P[2],R[1],R[0],w,r);Qd(P[1],P[0],R[0],R[1],w,r);Qd(P[2],P[1],R[1],R[1],d,0);Qd(P[0],P[3],R[0],R[0],d,0)}else{Qd(P[2],P[1],R[0],R[1],d,r);Qd(P[0],P[3],R[1],R[0],d,r);Qd(P[3],P[2],R[1],R[1],w,0);Qd(P[1],P[0],R[0],R[0],w,0)}
    bp.quad(F(-a,y-.2,-b),F(a,y-.2,-b),F(a,y-.2,b),F(-a,y-.2,b),sh(eave,.62));const e=C('#d8d6d0');for(const[A,Bq]of[[P[3],P[2]],[P[2],P[1]],[P[1],P[0]],[P[0],P[3]]])bp.quad([A[0],A[1]-.2,A[2]],[Bq[0],Bq[1]-.2,Bq[2]],Bq,A,e)}
  const WALL={plaster:[bp,4],rough:[brg,3],tile:[brl,1.6],tuff:[btf,2.4],block:[bk,1]};
  // eine Öffnung aus dem Bildbogen; G legt Punkte auf die Wand
  const hole=(G,u,v,w,h,n,c=white)=>{const x=(n%4)/4+.002,y=1-((n>>2)+1)/2+.004;bo.quad(G(u-w/2,v,.035),G(u+w/2,v,.035),G(u+w/2,v+h,.035),G(u-w/2,v+h,.035),c,[x,y,x+.246,y,x+.246,y+.492,x,y+.492]);if(n<4){bp.quad(G(u-w/2-.08,v-.08,.12),G(u+w/2+.08,v-.08,.12),G(u+w/2+.08,v,.12),G(u-w/2-.08,v,.12),conc);bp.quad(G(u-w/2-.08,v,.12),G(u+w/2+.08,v,.12),G(u+w/2+.08,v,0),G(u-w/2-.08,v,0),white)}};
  function sides(F,w,d){return[[w,(u,v,o)=>F(u,v,d/2+o)],[d,(u,v,o)=>F(w/2+o,v,-u)],[w,(u,v,o)=>F(-u,v,-d/2-o)],[d,(u,v,o)=>F(-w/2-o,v,u)]]}
  function house(F,w,d,o,front,main){ // o: fl Stockwerke, up/base Farben, bh Sockelhöhe, wall, wall0, roof, garage, balc, win
    const FH=2.95,h=o.fl*FH+.25,SS=sides(F,w,d),up=C(o.up),ba=C(o.base||o.up),bh=o.bh||.8;
    SS.forEach(([l,G],i)=>{const q=(y0,y1,kind,c0,c1)=>{const[B,s]=WALL[kind],v=kind==='block'?1/.9:1/s,uu=kind==='block'?l/1.8:l/s;B.quad(G(-l/2,y0,0),G(l/2,y0,0),G(l/2,y1,0),G(-l/2,y1,0),c0,[0,y0*v,uu,y0*v,uu,y1*v,0,y1*v],c1)};
      const k0=o.wall0||(o.wall==='tile'?'plaster':o.wall||'plaster'),k1=o.wall||'plaster';q(-4,0,'block',sh(conc,.8),sh(conc,.75));q(0,.5,k0,sh(ba,.66),ba);q(.5,bh,k0,ba,ba);const mid=o.wall==='tile'||o.wall0?FH+.1:bh;if(mid>bh)q(bh,mid,k0,o.wall0?ba:C(o.low||o.up),o.wall0?ba:C(o.low||o.up));q(mid,h-.9,k1,up,up);q(h-.9,h,k1,up,sh(up,.7));
      const fr=i===front,n=Math.max(1,Math.floor(l/3.5)),step=l/n;
      for(let f=0;f<o.fl;f++)for(let s=0;s<n;s++){const u=(s+.5-n/2)*step,y=f*FH;
        if(fr&&f===0&&main){if(o.garage&&s<o.garage){hole(G,u,.05,Math.min(3,step*.9),2.45,4);continue}if(s===(o.garage||n>>1)){hole(G,u,.12,1.15,2.15,5);bp.quad(G(u-.9,2.5,1),G(u+.9,2.5,1),G(u+.9,2.5,0),G(u-.9,2.5,0),conc);bp.quad(G(u-.9,2.36,1),G(u+.9,2.36,1),G(u+.9,2.5,1),G(u-.9,2.5,1),conc);bk.quad(G(u-.9,-1.6,.9),G(u+.9,-1.6,.9),G(u+.9,.1,.9),G(u-.9,.1,.9),conc);bk.quad(G(u-.9,.1,.9),G(u+.9,.1,.9),G(u+.9,.1,0),G(u-.9,.1,0),white);continue}}
        if(rnd()<(o.win===0?.75:fr?.12:.36))continue;const big=f>0||o.fl===1,sz=big?rr(1.15,1.6):rr(.7,1);hole(G,u+rr(-.3,.3),y+(big?1:1.25),sz,big?rr(1.15,1.35):.85,o.shut?(rnd()<.55?0:1):big?pick([0,1,1,2,2,3]):2)}
      if(i%2===0){const u=l/2-.12;bp.quad(G(u-.05,0,.09),G(u+.05,0,.09),G(u+.05,h,.09),G(u-.05,h,.09),white)}});
    /* Balkon mit geschlossener Brüstung */
    if(main&&o.fl>1&&o.balc!==0){const[l,G]=SS[front],n=o.balcAll?o.fl-1:1,W=o.balcAll?l*.92:l*rr(.42,.62),u0=o.balcAll?-W/2:(rnd()<.5?-l/2+.2:l/2-W-.2),u1=u0+W,D=1.5,bc=o.bal?C(o.bal):up;for(let f=1;f<=n+(o.balcAll&&o.fl>2?0:0);f++){const y=f*FH,Fq=(a,b,c,d2,cc)=>bp.quad(a,b,c,d2,cc);
        Fq(G(u0,y-.22,D),G(u1,y-.22,D),G(u1,y+.62,D),G(u0,y+.62,D),bc);Fq(G(u0,y-.22,0),G(u0,y-.22,D),G(u0,y+.62,D),G(u0,y+.62,0),sh(bc,.9));Fq(G(u1,y-.22,D),G(u1,y-.22,0),G(u1,y+.62,0),G(u1,y+.62,D),sh(bc,.9));Fq(G(u0,y-.22,0),G(u1,y-.22,0),G(u1,y-.22,D),G(u0,y-.22,D),sh(bc,.55));
        for(const v of[.8,.98])Fq(G(u0,y+v,D-.03),G(u1,y+v,D-.03),G(u1,y+v+.05,D-.03),G(u0,y+v+.05,D-.03),steel);for(let u=u0;u<=u1+.01;u+=W/6)Fq(G(u-.02,y+.6,D-.03),G(u+.02,y+.6,D-.03),G(u+.02,y+1,D-.03),G(u-.02,y+1,D-.03),steel);hole(G,(u0+u1)/2,y+.1,Math.min(3.4,W*.6),2.1,3)}
      for(const u of[u0+.15,u1-.15])for(const[a,b]of[[-.14,.14]]){const T=(o.balcAll?n+1:1)*FH-(o.balcAll?0:.2);bp.quad(G(u+a,-3,D),G(u+b,-3,D),G(u+b,T,D),G(u+a,T,D),bc);bp.quad(G(u+b,-3,D),G(u+b,-3,D-.28),G(u+b,T,D-.28),G(u+b,T,D),sh(bc,.85));bp.quad(G(u+a,-3,D-.28),G(u+a,-3,D),G(u+a,T,D),G(u+a,T,D-.28),sh(bc,.85))}}
    /* verglaste Veranda auf Stützen */
    if(o.veranda){const[l,G]=SS[front],D=3.6,y=FH;const u0=-l*.42,u1=l*.42,q=(a,b,c,e,k)=>bp.quad(a,b,c,e,k);q(G(u0,y-.25,D),G(u1,y-.25,D),G(u1,y+.95,D),G(u0,y+.95,D),conc);q(G(u0,y-.25,0),G(u0,y-.25,D),G(u0,y+.95,D),G(u0,y+.95,0),conc);q(G(u1,y-.25,D),G(u1,y-.25,0),G(u1,y+.95,0),G(u1,y+.95,D),conc);q(G(u0,y-.25,0),G(u1,y-.25,0),G(u1,y-.25,D),G(u0,y-.25,D),sh(conc,.5));const v=[.501,.004,.746,.004,.746,.496,.501,.496];bo.quad(G(u0,y+.95,D),G(u1,y+.95,D),G(u1,y+2.5,D),G(u0,y+2.5,D),white,v);bo.quad(G(u1,y+.95,D),G(u1,y+.95,0),G(u1,y+2.5,0),G(u1,y+2.5,D),white,v);bo.quad(G(u0,y+.95,0),G(u0,y+.95,D),G(u0,y+2.5,D),G(u0,y+2.5,0),white,v);q(G(u0-.5,y+2.5,D+.6),G(u1+.5,y+2.5,D+.6),G(u1+.5,y+2.75,D+.6),G(u0-.5,y+2.75,D+.6),white);q(G(u0-.5,y+2.75,D+.6),G(u1+.5,y+2.75,D+.6),G(u1+.5,y+3.1,0),G(u0-.5,y+3.1,0),greys[0]);q(G(u0-.5,y+2.5,0),G(u1+.5,y+2.5,0),G(u1+.5,y+2.5,D+.6),G(u0-.5,y+2.5,D+.6),sh(wood,.8));for(const u of[u0+.2,u1-.2])for(const s of[-.18,.18])q(G(u-.18,-2,D-.1),G(u+.18,-2,D-.1),G(u+.18,y,D-.1),G(u-.18,y,D-.1),conc)}
    /* Dach */
    const m=Math.min(w,d);let top=h;
    if(o.roof==='red'||o.roof==='grey'){hip(o.roof==='red'?br:bm,F,w,d,h+.2,m*.13+.25,o.eave||.85,pick(o.roof==='red'?reds:greys));top=h+.2+m*.1}
    else{box(bp,F,-w/2-.4,w/2+.4,h,h+.2,-d/2-.4,d/2+.4,conc,.3,.3);for(const[a,b,c,e]of[[-w/2-.4,w/2+.4,-d/2-.4,-d/2-.25],[-w/2-.4,w/2+.4,d/2+.25,d/2+.4],[-w/2-.4,-w/2-.25,-d/2,d/2],[w/2+.25,w/2+.4,-d/2,d/2]])box(bp,F,a,b,h+.2,h+.75,c,e,up,.3,.3);top=h+.2;
      if(o.roof==='canopy'){for(const u of[-1,0,1])for(const v of[-1,1])box(bs,F,u*(w/2-.2)-.05,u*(w/2-.2)+.05,h+.2,h+2.5,v*(d/2-.2)-.05,v*(d/2-.2)+.05,C('#6d3b34'));hip(rnd()<.75?br:bm,F,w,d,h+2.5,m*.1+.25,.7,pick(reds),C('#7d5a4d'))}
      else if(main&&m>6)for(const u of[-1,1])for(const v of[-1,1])box(bp,F,u*(w/2-.4)-.13,u*(w/2-.4)+.13,h,h+1,v*(d/2-.4)-.13,v*(d/2-.4)+.13,conc)}
    if(main&&m>5){box(bp,F,w*.24-.25,w*.24+.25,top-.4,top+1.1,-.25,.25,C('#9c8878'));box(bp,F,w*.24-.34,w*.24+.34,top+1.1,top+1.2,-.34,.34,conc);
      if(rnd()<.6&&o.roof!=='canopy'){const x=-w*.2,y=top;box(bs,F,x-.7,x+.7,y+.95,y+1.5,-.3,.3,white);bs.quad(F(x-1,y+.05,1.6),F(x+1,y+.05,1.6),F(x+1,y+.95,.3),F(x-1,y+.95,.3),C('#27384d'));box(bs,F,x-.05,x+.05,y-.3,y+1,-.05,.05,steel)}
      if(rnd()<.6){const x=w*.05,y=top+.7;for(let k=0;k<8;k++){const a=k*.785,b=a+.785;bs.quad(F(x,y,-d*.2),F(x+Math.cos(a)*.42,y+Math.sin(a)*.42,-d*.2+.16),F(x+Math.cos(b)*.42,y+Math.sin(b)*.42,-d*.2+.16),F(x,y,-d*.2),white)}box(bs,F,x-.03,x+.03,top-.3,y,-d*.2-.03,-d*.2+.03,steel)}}
    return h}
  // nach dem Vorbild an der Hauptstraße: [Ost, Nord, Aussehen]
  const REAL=[[-146.8,123.2,{fl:1,up:'#efede6',base:'#dedbd2',roof:'grey',win:0,eave:.5}],[-168.7,146.6,{fl:1,up:'#f2f0ea',base:'#e4e1d9',roof:'red',eave:.5}],[-140,77.5,{fl:1,up:'#dcd9d0',base:'#a9a69d',roof:'grey',win:0,eave:.5}],[-135.6,61.8,{fl:3,up:'#efede8',base:'#a3a3a0',roof:'grey',balcAll:1,bal:'#9b9b99',eave:1}],[-94,20,{fl:2,up:'#b79a80',base:'#a58268',wall:'rough',roof:'canopy',garage:1}],[-55.9,-9.9,{fl:2,up:'#dca684',base:'#a55c3b',bh:1.9,roof:'red'}],[-80.2,5.9,{fl:2,up:'#efe0b8',base:'#c78d83',bh:1.7,roof:'red',garage:1}],
    [-14.1,10,{fl:1,up:'#e7e2d4',base:'#cfc8b8',roof:'canopy'}],[32.1,4.6,{fl:2,up:'#e3a78f',base:'#b98d77',roof:'red'}],[-32.9,-34.7,{fl:2,up:'#edd79d',base:'#8f5644',bh:1.5,roof:'red',win:0,balc:0}],[-13.3,-12.8,{fl:2,up:'#eadfc4',low:'#e0a596',base:'#b9bcc0',wall:'tile',roof:'red',garage:2,eave:1.1}],
    [-16.9,-62.2,{fl:2,up:'#e8e6e0',base:'#d9d6ce',wall:'block',roof:'grey',win:0,balc:0}],[3.4,-91.6,{fl:1,up:'#a08d6c',base:'#94825f',wall:'rough',roof:'red',eave:1.5}],[24.5,-117.6,{fl:3,up:'#cdbb9c',base:'#a99c86',roof:'grey',veranda:1,balc:0}],[39.2,-103.9,{fl:2,up:'#e0946a',base:'#917d70',roof:'red'}],[42.2,-134.4,{fl:2,up:'#e4b066',base:'#5f5c57',bh:1.2,roof:'red'}],
    [67.1,-107.4,{fl:1,up:'#eee3b4',base:'#9c7269',bh:1,roof:'red',shut:1,eave:1.1}],[84.8,-111,{fl:2,up:'#dcdcd8',base:'#a9a9a6',roof:'canopy'}],[53.9,-79,{fl:1,up:'#d2b274',base:'#a98f5e',wall:'rough',roof:'red',win:0}],[73.2,-78.5,{fl:2,up:'#b3bcc5',base:'#8f959b',roof:'red'}],[119.9,-131,{fl:2,up:'#f3f2ee',base:'#fff',wall0:'tuff',roof:'grey',bal:'#8f9aa3',eave:1.2}],[98.9,-120,{fl:1,up:'#dcd7ca',base:'#b9b3a5',roof:'canopy'}]];
  const LOOK=[['#efe0b8','#8f5644'],['#dca684','#a55c3b'],['#edd79d','#9c7269'],['#f3f1ea','#a3a3a0'],['#e3a78f','#8d6a5a'],['#cdbb9c','#8d7d66'],['#e0946a','#7d6a5e'],['#f0e6cf','#b08f76'],['#e4b066','#6b655c'],['#dcdcd8','#8f8f8c'],['#c9cfb2','#7f7a63'],['#a08d6c','#8a7857'],['#e9c9b4','#a06a5a']];
  MAP.houses.forEach(([deg,red,...ps],n)=>{const a=deg*Math.PI/180,big=ps[0],cx=big[0],cz=-big[1];
    if(near([cx,cz],[-5.5,28.4])<3||near([cx,cz],[-74.7,-60.7])<5||near([cx,cz],[-45.7,-55])<4)return;
    let gy=-1e9;const F0=frame(cx,0,cz,a);for(const u of[-.5,0,.5])for(const v of[-.5,0,.5]){const q=F0(u*big[2],0,v*big[3]);gy=Math.max(gy,H(q[0],q[2]))}gy=gy*.55+H(cx,cz)*.45+.2;
    const R=REAL.find(q=>near([cx,-cz],q)<5),area=big[2]*big[3],lk=pick(LOOK),k=rnd();
    const o=R?R[2]:area<34?{fl:1,up:pick(['#b9b3a6','#cfc6b4','#a8a297']),base:'#8f897c',wall:k<.45?'block':'rough',roof:red?'red':'flat',win:0,eave:.4}:{fl:area>90?(k<.72?2:1):(k<.4?2:1),up:lk[0],base:lk[1],bh:k<.5?.9:1.6,wall:k>.9?'block':k>.72?'rough':'plaster',roof:red?(rnd()<.17?'canopy':'red'):(k<.5?'grey':k<.7?'canopy':'flat'),garage:area>90&&k<.5?1:0,shut:k<.3};
    ps.forEach(([x,y,w,d],i)=>{const F=frame(x,gy,-y,a),r=nearRoad(x,-y,45);let front=0;if(r){const dx=r.o.x-x,dz=r.o.z+y,u=dx*Math.cos(a)+dz*Math.sin(a),v=-dx*Math.sin(a)+dz*Math.cos(a);front=Math.abs(u)/w>Math.abs(v)/d?(u>0?1:3):(v>0?0:2)}
      house(F,w,d,i?{...o,fl:Math.max(1,o.fl-1),garage:0,balcAll:0,balc:0,veranda:0}:o,front,!i&&area>=34);addBox(x,-y,-a,w,d,'house')})});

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
    const run=(s0,o0,s1,o1)=>{const L=Math.hypot(s1-s0,o1-o0),n=Math.round(L/3);for(let i=0;i<n;i++){const t=(i+.5)/n,[x,z]=at(lerp(s0,s1,t),lerp(o0,o1,t)),b=o0===o1?a:a+Math.PI/2,F0=frame(x,0,z,b),F=(u,v,w)=>{const c=F0(u,0,0),q=F0(u,v,w);q[1]=H(c[0],c[2])+v;return q};box(bp,F,-1.52,1.52,-1.6,.95,-.13,.13,C('#bab5a9'),.25,.25);addBox(x,z,-b,3.1,.4,'wall')}};
    run(24,5.6,172,5.6);run(24,5.6,24,38);run(24,38,172,40);run(172,5.6,172,40);
    for(let s=30;s<168;s+=7.5+rnd()*3){const q=at(s,8);trees.push([q[0],q[1],'cyp',rr(.9,1.35)]);if(rnd()<.75){const e=at(s+3,37);trees.push([e[0],e[1],rnd()<.6?'cyp':'pine',rr(.8,1.2)])}}
    for(let s=33;s<166;s+=4.6)for(let o=12;o<35;o+=5.4){if(rnd()<.28)continue;const [x,z]=at(s+rr(-.5,.5),o+rr(-.5,.5));if(near([x,z],[-166.7,-148.6])<8)continue;graves.push([x,z,a+Math.PI/2+rr(-.06,.06)]);}
    const m=C('#ece9e2'),m2=C('#d5cfc4'),gk=C('#6f9150');for(const[x,z,r]of graves){const F=frame(x,H(x,z),z,r),c=rnd()<.8?m:m2,dk=rnd()<.08?C('#33363a'):c;box(bp,F,-1.05,1.05,-.6,.42,-.5,.5,c,.3,.3);box(bp,F,-.85,.85,.42,.46,-.32,.32,gk);box(bp,F,-1.05,-.92,.4,1.25,-.36,.36,dk);if(rnd()<.5)box(bp,F,.94,1.05,.4,.85,-.3,.3,dk)}
    W.quiet=(x,z)=>{const s=(x-ax)*dx+(z-az)*dz,o=(x-ax)*nx+(z-az)*nz;return s>8&&s<190&&o>-14&&o<44}}

  /* Mauern an den Gassen: Basalt, Betonstein oder Putz, dazwischen Tore */
  const wallAt=(x,z,a,l,k,h=1,s=1)=>{const F0=frame(x,0,z,a),F=(u,v,w)=>{const c=F0(u,0,0),q=F0(u,v,w);q[1]=H(c[0],c[2])+v;return q};if(k===0){box(bba,F,-l/2,l/2,-1.4,h,-.2,.2,white,.5,.9);box(bp,F,-l/2,l/2,h,h+.1,-.25,.25,conc,.3,.3)}else if(k===1)box(bk,F,-l/2,l/2,-1.4,h,-.13,.13,C('#d9d5ca'),.55,1.1);else{box(bp,F,-l/2,l/2,-1.4,h,-.13,.13,C('#c4bba8'),.25,.25)}addBox(x,z,-a,l+.1,.5,'wall')};
  const gate=(x,z,a,l)=>{const y=H(x,z),F=frame(x,y,z,a),G=(u,v,o)=>F(u,v,o);for(const s of[1,-1]){const Gs=(u,v,o)=>F(u*s,v,o*s);hole(Gs,0,.12,l,1.75,4)}for(const u of[-l/2,l/2])box(bp,F,u-.16,u+.16,-1,2.05,-.16,.16,C('#c9c2b2'),.4,.4);addBox(x,z,-a,l,.4,'wall')};
  W.walls=[];ROADS.forEach(r=>{if(r.id.startsWith('hwy')||r.t===2)return;for(const sd of[-1,1]){let on=false,left=0,k=0,hh=1,done=0;for(let i=2;i<r.p.length-2;i++){if(left--<=0){on=rnd()<.6;left=5+rnd()*14|0;k=rnd()<.34?0:rnd()<.62?1:2;hh=rr(.8,1.35);done=0}if(!on)continue;
    const p=r.p[i],q=r.p[i+1],l=Math.hypot(q[0]-p[0],q[1]-p[1])||1,dx=(q[0]-p[0])/l,dz=(q[1]-p[1])/l,o=sd*(r.w/2+(r.id==='main'&&p[0]>-104&&p[0]<20?2.5:1.45)),x=(p[0]+q[0])/2-dz*o,z=(p[1]+q[1])/2+dx*o;
    if(r.id==='main'&&(W.quiet(x,z)||Math.hypot(x+10,z-28)<40||x<-190||inPlaza(x+4,z-4)||inPlaza(x,z)))continue;const nr=nearRoad(x,z,8,r);if(nr&&nr.d<2.2)continue;const own=nearRoad(x,z,8);if(own&&own.d<1.1)continue;let hit=false;solids.near(x,z,14,b=>{if(b.k==='house'){const u=(x-b.x)*b.c-(z-b.z)*b.s,v=(x-b.x)*b.s+(z-b.z)*b.c;if(Math.abs(u)<b.w+1.1&&Math.abs(v)<b.d+1.1)hit=true}});if(hit)continue;
    const a=Math.atan2(dz,dx);if(!done&&left===3&&rnd()<.75){done=1;gate(x,z,a,2.1)}else wallAt(x,z,a,2.12,k,hh+noise2(x/6,z/6)*.12)}}});

  /* Strommasten */
  const wires=[];{const R=ROADS.find(r=>r.id==='main');let prev=null;for(let i=30;i<R.p.length-20;i+=22){const p=R.p[i],q=R.p[i+1],l=Math.hypot(q[0]-p[0],q[1]-p[1]),dx=(q[0]-p[0])/l,dz=(q[1]-p[1])/l,o=R.w/2+2.1,x=p[0]-dz*o,z=p[1]+dx*o;const nr=nearRoad(x,z,8,R);if(nr&&nr.d<1)continue;let bad=false;solids.near(x,z,14,b=>{if(b.k==='house'){const u=(x-b.x)*b.c-(z-b.z)*b.s,v=(x-b.x)*b.s+(z-b.z)*b.c;if(Math.abs(u)<b.w+.4&&Math.abs(v)<b.d+.4)bad=true}});if(bad)continue;
      const F=frame(x,H(x,z),z,Math.atan2(dz,dx)),g=C('#a9adab');for(const u of[-1,1])for(const v of[-1,1]){const n=6;for(let k=0;k<n;k++){const y0=k*1.5,s0=.42*(1-k/n*.65),s1=.42*(1-(k+1)/n*.65);bp.quad(F(u*s0-.04,y0,v*s0),F(u*s0+.04,y0,v*s0),F(u*s1+.04,y0+1.5,v*s1),F(u*s1-.04,y0+1.5,v*s1),g);bp.quad(F(-u*s0,y0,v*s0),F(-u*s0+.06,y0,v*s0),F(u*s1+.06,y0+1.5,v*s1),F(u*s1,y0+1.5,v*s1),g);bp.quad(F(u*s0,y0,-v*s0),F(u*s0,y0,-v*s0+.06),F(u*s1,y0+1.5,v*s1+.06),F(u*s1,y0+1.5,v*s1),g)}}
      box(bp,F,-.07,.07,8.7,8.85,-1.5,1.5,g);box(bp,F,-.07,.07,7.6,7.72,-1.1,1.1,g);addCirc(x,z,.45,'pole');const top=[-1.4,-.5,.5,1.4].map(v=>F(0,8.95,v));if(prev&&Math.hypot(prev[0][0]-top[0][0],prev[0][2]-top[0][2])<100)top.forEach((t,k)=>{const s=prev[k];for(let n=0;n<8;n++)for(const e of[n,n+1]){const f=e/8;wires.push(lerp(s[0],t[0],f),lerp(s[1],t[1],f)-Math.sin(f*Math.PI)*1.1,lerp(s[2],t[2],f))}});prev=top}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(wires,3));scene.add(new T3.LineSegments(g,new T3.LineBasicMaterial({color:'#3c3f41'})))}

  /* Bushäuschen und Müllcontainer am Platz, wie im Dorf */
  {const x=19.5,z=69.8,F=frame(x,H(x,z)+.05,z,.35),g=C('#1f5a3c');box(bp,F,-1.7,1.7,0,2.2,-.65,-.58,g);box(bp,F,-1.7,-1.62,0,2.2,-.65,.5,g);box(bp,F,1.62,1.7,0,2.2,-.65,.5,g);box(bm,F,-2,2,2.2,2.3,-.9,1,C('#2f6b4c'),.4,.4);box(bp,F,-1.4,1.4,.4,.5,-.5,-.1,C('#7a5a38'));addBox(x,z,-.35,3.4,1.3,'wall')}
  function bin(x,z,a){const F=frame(x,H(x,z)+.02,z,a);box(bp,F,-.7,.7,.2,1.15,-.45,.45,C(rnd()<.6?'#3f938f':'#8b9696'));box(bp,F,-.74,.74,1.15,1.24,-.48,.48,C('#357d7a'));for(const u of[-.55,.55])for(const v of[-.35,.35])box(bp,F,u-.06,u+.06,0,.2,v-.06,v+.06,dark);addBox(x,z,-a,1.4,.9,'bin')}
  bin(24.3,69.6,.5);bin(26,70.2,.4);
  /* Platz: Betonsteinmauer, Brunnen, Container, Kiosk */
  const pa=Math.atan2(.751,.66);for(let a=-8;a<69;a+=2.1){const[x,z]=PZ(a,6.7);wallAt(x,z,pa,2.12,1,.75+Math.max(0,20-a)*.02)}
  {const[x,z]=PZ(71.5,6.6),F=frame(x,H(x,z),z,pa),c=C('#c3bba9');box(bp,F,-1.5,1.5,-.6,1.45,-.75,-.45,c,.3,.3);box(bp,F,-1.5,1.5,-.6,.35,-.45,.7,c,.3,.3);for(const[p,q,r,s]of[[-1.5,1.5,.5,.7],[-1.5,-1.3,-.45,.7],[1.3,1.5,-.45,.7]])box(bp,F,p,q,.35,.72,r,s,c,.3,.3);box(bs,F,-1.3,1.3,.36,.58,-.45,.5,C('#6f8f95'));box(bs,F,-.04,.04,.95,1.02,-.45,-.1,steel);addBox(x,z,-pa,3,1.4,'wall')}
  const cont=(x,z,a,l,c,trim,wins=2)=>{const F=frame(x,H(x,z)+.18,z,a);sides(F,l,2.6).forEach(([w,G],i)=>{const u=w/2.6;const B=c==='#fff'?bo:bm,uv=c==='#fff'?[.752,.004,.998,.004,.998,.496,.752,.496]:[0,0,w/1.4,0,w/1.4,1,0,1];B.quad(G(-w/2,0,0),G(w/2,0,0),G(w/2,2.6,0),G(-w/2,2.6,0),sh(C(c),.92),uv,C(c));for(const y of[0,2.45])bp.quad(G(-w/2,y,.03),G(w/2,y,.03),G(w/2,y+.16,.03),G(-w/2,y+.16,.03),C(trim));if(i%2===0)for(let k=0;k<wins;k++)hole(G,(k+.5-wins/2)*w/wins,.95,1.05,1.1,2);if(i===0)hole(G,w/2-.9,.1,.85,2,5)});box(bp,F,-l/2,l/2,2.6,2.68,-1.3,1.3,C('#cfd2d1'),.3,.3);addBox(x,z,-a,l,2.6,'house')};
  cont(...PZ(17,22),pa,13,'#fff','#2b4f9e',5);cont(...PZ(40,39),pa+.3,6.5,'#fff','#b03a33',1);cont(...PZ(82,30),pa+1.57,6,'#fff','#c9cccb',1);cont(...PZ(3,33),pa,7,'#fff','#8f9698',2);
  {const[x,z]=PZ(33,38),F=frame(x,H(x,z)+.1,z,pa);box(brg,F,-2.6,2.6,-1,2.4,-1.6,1.6,C('#a8713f'),.4,.4);hip(br,F,5.2,3.2,2.5,.8,.6,reds[1]);addBox(x,z,-pa,5.2,3.2,'house')}
  /* rote Wellblechhütte mit grünem Tank, Leuchte und blauem Törchen; blaues Bogenzelt; weiße Blechwand */
  {const x=106,z=99.5,a=.12,F=frame(x,H(x,z)+.3,z,a),c=C('#8f2a35');sides(F,10,3.4).forEach(([w,G],i)=>{bm.quad(G(-w/2,-1.5,0),G(w/2,-1.5,0),G(w/2,2.5,0),G(-w/2,2.5,0),sh(c,.8),[0,0,w/1.6,0,w/1.6,1,0,1],c);if(i===0)hole(G,.6,.9,1.5,1.4,2)});box(bm,F,-5.1,5.1,2.5,2.6,-1.8,1.8,sh(c,.8),.4,.4);addBox(x,z,-a,10,3.4,'house');const t=new T3.Mesh(new T3.CylinderGeometry(.62,.62,1.5,18),lam({color:'#1f8a45'}));t.position.set(...F(.8,3.5,-.6));t.rotation.set(0,-a+Math.PI/2,0);t.rotateZ(Math.PI/2);t.castShadow=true;scene.add(t);for(const u of[-.3,1.9])box(bs,F,u-.04,u+.04,2.6,3.2,-.7,-.5,C('#5c3a32'));for(let i=0;i<7;i++)wallAt(100.5+i*2.05,102.7+i*.25,a,2.1,i<3?1:2,1);bs.quad(F(6.1,.0,3.2),F(7.1,0,3.2),F(7.1,1.9,3.2),F(6.1,1.9,3.2),C('#6f9fc4'));const L=F(5.6,0,3);box(bs,frame(L[0],L[1],L[2],a),-.05,.05,-.5,5,-.05,.05,C('#7d4a3a'));box(bs,frame(L[0],L[1],L[2],a),0,1.5,4.9,5.02,-.1,.1,C('#c9c6bd'))}
  {const x=144,z=136.5,F=frame(x,H(x,z),z,.7),c=C('#1d3f8f'),n=12;for(let i=0;i<n;i++){const a=Math.PI*i/n,b=Math.PI*(i+1)/n,p=(t,o)=>F(Math.cos(t)*2.7,Math.sin(t)*2.3-.1,o);bs.quad(p(a,-3),p(a,3),p(b,3),p(b,-3),c);bs.quad(F(0,0,3),p(a,3),p(b,3),F(0,0,3),sh(c,1.15));bs.quad(p(a,3.02),p(b,3.02),F(Math.cos(b)*2.5,Math.sin(b)*2.1-.1,3.03),F(Math.cos(a)*2.5,Math.sin(a)*2.1-.1,3.03),C('#cdbfa6'))}addBox(x,z,-.7,5,6,'wall')}
  {const x=93.5,z=113.5,a=.15,F=frame(x,H(x,z),z,a);for(const s of[1,-1])for(let i=0;i<2;i++)bo.quad(F(s*(-4+i*4),-.3,s*.04),F(s*(i*4),-.3,s*.04),F(s*(i*4),2.3,s*.04),F(s*(-4+i*4),2.3,s*.04),white,[.752,.004,.998,.004,.998,.496,.752,.496]);addBox(x,z,-a,8,.4,'wall')}

  /* Autos und Traktor */
  function car(x,z,a,c,kind=0){const P=kind?[[-2.05,.35],[-2.1,.95],[-1.95,1.05],[-1.6,1.62],[.35,1.66],[1.05,1.08],[1.95,.95],[2.1,.7],[2.1,.35]]:[[-2.15,.35],[-2.2,.85],[-1.5,.95],[-.95,1.4],[.4,1.42],[1.05,.95],[2.05,.82],[2.2,.6],[2.2,.35]];const mk=(pts,w,mat,b)=>{const s=new T3.Shape(pts.map(p=>new T3.Vector2(p[0],p[1]))),g=new T3.ExtrudeGeometry(s,{depth:w-2*b,bevelEnabled:b>0,bevelSize:b,bevelThickness:b,bevelSegments:2});g.translate(0,0,-w/2+b);const m=new T3.Mesh(g,mat);m.castShadow=true;return m};
    const g=new T3.Group(),pm=new T3.MeshPhongMaterial({color:c,shininess:80,specular:'#888'}),gl=new T3.MeshPhongMaterial({color:'#1c242b',shininess:120,specular:'#9ab'});g.add(mk(P,1.72,pm,.08));const t=P.filter(p=>p[1]>1),x0=Math.min(...t.map(p=>p[0])),W2=kind?[[-1.72,1.08],[-1.45,1.55],[.3,1.58],[.85,1.1]]:[[-1.3,1],[-.9,1.33],[.35,1.35],[.85,.98]];g.add(mk(W2,1.78,gl,.0));
    const wm=lam({color:'#1f1e1d'}),rm=lam({color:'#b9bdbe'});for(const u of[-1.32,1.32])for(const s of[-1,1]){const w=new T3.Mesh(new T3.CylinderGeometry(.34,.34,.22,18),wm);w.rotation.x=Math.PI/2;w.position.set(u,.34,s*.78);g.add(w);const r=new T3.Mesh(new T3.CylinderGeometry(.2,.2,.24,10),rm);r.rotation.x=Math.PI/2;r.position.copy(w.position);g.add(r)}
    for(const s of[-1,1]){const l=new T3.Mesh(new T3.BoxGeometry(.06,.14,.34),new T3.MeshBasicMaterial({color:'#e8eef0'}));l.position.set(2.2,.72,s*.58);g.add(l);const b=new T3.Mesh(new T3.BoxGeometry(.06,.16,.3),new T3.MeshBasicMaterial({color:'#a31d1d'}));b.position.set(-2.2,.85,s*.6);g.add(b)}
    const e=1.3,h0=H(x-Math.cos(a)*e,z-Math.sin(a)*e),h1=H(x+Math.cos(a)*e,z+Math.sin(a)*e);g.position.set(x,(h0+h1)/2+.1,z);g.rotation.order='YZX';g.rotation.y=-a;g.rotation.z=Math.atan2(h1-h0,2*e);scene.add(g);addBox(x,z,-a,4.3,1.8,'wall')}
  car(-122.8,-74,pa+Math.PI,'#b9bcbe',1);car(...PZ(74,14),pa+.1,'#27384f');car(...PZ(30,30),pa,'#7a1f26');car(112.6,120.6,1.35,'#1f3f8f',1);car(17,113,1.3,'#eceae6',1);car(210,-46,.4,'#eceae6');car(300,-120,1.4,'#6d7276',1);car(60,-86,.2,'#a9a9a4',1);car(180,18,-.6,'#f0efe9',1);
  function tractor(x,z,a,c,rim){const F=frame(x,H(x,z)+.05,z,a),r=C(c),k=C('#2a2a28');box(bs,F,.1,1.9,.75,1.45,-.36,.36,r);box(bs,F,1.9,1.98,.8,1.4,-.3,.3,k);box(bs,F,-.9,.1,.7,1.1,-.42,.42,k);box(bs,F,-1,-.4,1.1,1.5,-.3,.3,k);box(bs,F,-1.3,.5,2.35,2.45,-.75,.75,r);for(const u of[-1.1,.25])for(const v of[-.66,.66])box(bs,F,u-.03,u+.03,1,2.35,v-.03,v+.03,k);box(bs,F,1.2,1.28,1.45,2.3,-.32,-.24,C('#6b4632'));box(bs,F,-1.3,-.2,1.4,1.5,.5,1,r);box(bs,F,-1.3,-.2,1.4,1.5,-1,-.5,r);
    for(const[u,s,R]of[[-.75,1,.78],[-.75,-1,.78],[1.45,1,.46],[1.45,-1,.46]])for(const[q,w,cc]of[[R,.4,'#232220'],[R*.55,.42,rim]]){const m=new T3.Mesh(new T3.CylinderGeometry(q,q,w,20),lam({color:cc}));m.position.set(...F(u,R-.05,s*.78));m.rotation.set(0,-a,0);m.rotateX(Math.PI/2);m.castShadow=true;scene.add(m)}addBox(x,z,-a,3.4,2,'wall')}
  tractor(-24.6,30.2,pa,'#2f7d3a','#d8b43a');tractor(-104,-16,2.4,'#2458a6','#c9ccca');tractor(296,-38,1.2,'#b83227','#d9d4c6');
  const M_=(b,o)=>b.mesh(lam({vertexColors:true,...o}));
  const DS={side:T3.DoubleSide};scene.add(M_(bp,{map:TX.plaster,...DS}),M_(brg,{map:TX.rough}),M_(brl,{map:TX.relief}),M_(btf,{map:TX.tuff}),M_(bba,{map:TX.basalt}),M_(br,{map:TX.metal,...DS}),M_(bm,{map:TX.metal,...DS}),M_(bs,DS),M_(bk,{map:TX.block,...DS}),M_(bo,{map:TX.open,...DS}));

  /* Ortsschild */
  {const R=ROADS.find(r=>r.id==='main'),q=R.p[24],e=R.p[25],l=Math.hypot(e[0]-q[0],e[1]-q[1]),dx=(e[0]-q[0])/l,dz=(e[1]-q[1])/l,x=q[0]-dz*5.4,z=q[1]+dx*5.4,y=H(x,z);const s=sign('ÇOKYAŞAR\nKöyü',3,1.5,'#fbfaf6','#1c1c1c','900 72px Rubik,sans-serif','#1c1c1c');s.position.set(x,y+2.3,z);s.rotation.y=Math.atan2(-dx,-dz);scene.add(s);for(const k of[-1.1,1.1]){const m=new T3.Mesh(new T3.CylinderGeometry(.05,.05,3,6),lam({color:'#9aa0a3'}));m.position.set(x-dz*k,y+1.4,z+dx*k);scene.add(m)}}

  /* Bäume: Stamm, Äste und viele Blattflächen */
  const free=(x,z,m)=>{const r=nearRoad(x,z,m+3);if(r&&r.d<m)return false;let ok=true;solids.near(x,z,16,b=>{if(b.k==='house'||b.k==='wall'){const u=(x-b.x)*b.c-(z-b.z)*b.s,v=(x-b.x)*b.s+(z-b.z)*b.c;if(Math.abs(u)<b.w+m*.6&&Math.abs(v)<b.d+m*.6)ok=false}});return ok&&Math.hypot(x+7,z-26)>13};
  for(let a=-46;a<30;a+=4.4)for(let o=11;o<42;o+=5){const[x,z]=PZ(a+rr(-1.2,1.2),o+rr(-1.4,1.4));if(free(x,z,2)&&!W.quiet(x,z)&&rnd()<.86)trees.push([x,z,'pine',rr(.85,1.25)])}
  for(const[a,o,s]of[[62,9.5,1.2],[69,10.5,1.35],[84,9.5,1.25],[40,9,1.1],[50,9.4,1.15],[33,9,1.2]]){const[x,z]=PZ(a,o);trees.push([x,z,'pine',s])}
  for(const[x,z,t,s]of[[-70,-1,'fruit',1.1],[-62,7,'fruit',.95],[-74,2,'fruit',.8],[-45,14,'fruit',1.05],[-40,8,'fruit',1],[-9,63,'fruit',1.35],[-19,57,'fruit',1.1],[-14,70,'fruit',.9],[34,72,'fruit',1.2],[28,63,'cyp',1.25],[70,85,'fruit',1.5],[131,116,'fruit',1.45],[148,118,'fruit',1.55],[140,142,'fruit',1.2],[-117,-60,'fruit',1.3],[-88,-20,'fruit',.8]])if(free(x,z,1))trees.push([x,z,t,s]);
  for(let i=0;i<14000&&trees.length<4300;i++){const x=rr(-690,790),z=rr(-560,740),c=soil(x,z),l=(c[0]+c[1]+c[2])/3,w=forest(x,z);if(l>.5&&!w||c[1]>c[0]*1.25&&l>.38)continue;if(!free(x,z,2.6)||W.quiet(x,z))continue;const dn=smooth(.62,.36,l);if(rnd()>dn*(w?1:.6)+(w?.18:.07))continue;trees.push([x,z,rnd()<.32+.4*dn?'pine':rnd()<.25?'oak':'bush',rr(.6,1.2)])}
  for(let i=0;i<3400;i++){const x=rr(-200,520),z=rr(-420,170);if(W.quiet(x,z)||inPlaza(x,z)||!free(x,z,2.4))continue;const d=Math.hypot((x-110)*.9,z+30);if(d>300&&rnd()<.85)continue;trees.push([x,z,rnd()<.66?'fruit':rnd()<.45?'oak':rnd()<.3?'cyp':rnd()<.4?'pine':'bush',rr(.65,1.15)])}
  for(const[cx,cz,a,n,m]of[[395,-310,.2,9,7],[470,-250,.15,7,6],[250,-300,.6,7,5],[-60,-190,.5,7,5],[300,-10,.3,7,5],[420,70,.1,8,7],[530,20,.4,8,8],[590,-120,.2,8,6],[-300,-200,.72,9,4]])for(let i=0;i<n;i++)for(let j=0;j<m;j++){const u=(i-n/2)*7,v=(j-m/2)*7,x=cx+u*Math.cos(a)-v*Math.sin(a),z=cz+u*Math.sin(a)+v*Math.cos(a);if(free(x,z,2.6)&&!W.quiet(x,z))trees.push([x,z,'olive',rr(.8,1.1)])}
  class Plant{constructor(){this.p=[];this.n=[];this.u=[];this.c=[];this.ix=[]}
    card(x,y,z,s,sy,n,cx,cy,cz,k=1,up=0){const a=rnd()*6.3,t=up?0:rr(-.7,.7),X=[Math.cos(a),0,Math.sin(a)],Y=[-Math.sin(a)*Math.sin(t),Math.cos(t),Math.cos(a)*Math.sin(t)],b=this.p.length/3,u0=(n%4)/4+.004,v0=1-((n>>2)+1)/2+.008;
      for(const[i,j]of[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]]){const P=[x+X[0]*i*s+Y[0]*j*sy,y+Y[1]*j*sy,z+X[2]*i*s+Y[2]*j*sy];this.p.push(...P);let N=[P[0]-cx,(P[1]-cy)*1.1+.6,P[2]-cz],l=Math.hypot(...N)||1;this.n.push(N[0]/l,N[1]/l,N[2]/l);this.u.push(u0+(i+.5)*.242,v0+(j+.5)*.484);const q=k*(.8+.3*(j+.5));this.c.push(q,q,q)}this.ix.push(b,b+1,b+2,b,b+2,b+3)}
    limb(a,b,r0,r1){const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],n=6,k=this.p.length/3,l=Math.hypot(...d);const s=Math.abs(d[1])/l>.9?[1,0,0]:[0,1,0];let e=[d[1]*s[2]-d[2]*s[1],d[2]*s[0]-d[0]*s[2],d[0]*s[1]-d[1]*s[0]],m=Math.hypot(...e);e=e.map(v=>v/m);const f=[(d[1]*e[2]-d[2]*e[1])/l,(d[2]*e[0]-d[0]*e[2])/l,(d[0]*e[1]-d[1]*e[0])/l];for(let j=0;j<2;j++)for(let i=0;i<=n;i++){const t=i/n*6.283,c=Math.cos(t),q=Math.sin(t),r=j?r1:r0,o=j?b:a,N=[e[0]*c+f[0]*q,e[1]*c+f[1]*q,e[2]*c+f[2]*q];this.p.push(o[0]+N[0]*r,o[1]+N[1]*r,o[2]+N[2]*r);this.n.push(...N);this.u.push(.76+.22*i/n,.52+.46*j);this.c.push(.95,.95,.95)}for(let i=0;i<n;i++)this.ix.push(k+i,k+i+n+1,k+i+1,k+i+1,k+i+n+1,k+i+n+2)}
    geo(){const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new T3.Float32BufferAttribute(this.n,3));g.setAttribute('uv',new T3.Float32BufferAttribute(this.u,2));g.setAttribute('color',new T3.Float32BufferAttribute(this.c,3));g.setIndex(this.ix);return g}}
  const make=(f)=>{const p=new Plant;f(p);return p.geo()};
  const broad=(n,cell,h,r,tk,cnt,sz)=>make(p=>{const b=[rr(-.2,.2),h*.42,rr(-.2,.2)];p.limb([0,-.4,0],b,tk,tk*.72);const t=[];for(let i=0;i<n;i++){const a=i*6.28/n+rnd(),e=[b[0]+Math.cos(a)*r*rr(.5,.8),h*rr(.62,.92),b[2]+Math.sin(a)*r*rr(.5,.8)];p.limb(b,e,tk*.5,tk*.16);t.push(e)}t.push([0,h,0]);for(let i=0;i<cnt;i++){const e=t[i%t.length],s=sz*rr(.8,1.2);p.card(e[0]+rr(-1,1)*r*.34,e[1]+rr(-.8,.35)*r*.4,e[2]+rr(-1,1)*r*.34,s,s,cell,0,h*.68,0,rr(.82,1.12))}});
  const pine=()=>make(p=>{const l=rr(-.3,.3);p.limb([0,-.5,0],[l,5,.1],.2,.14);p.limb([l,5,.1],[l*1.4,8.6,0],.14,.05);for(let y=2.9;y<8.9;y+=.62){const r=lerp(2.25,.45,(y-2.9)/6);for(let k=0;k<3;k++){const a=rnd()*6.3,e=[l+Math.cos(a)*r,y+rr(-.1,.5),Math.sin(a)*r];if(k<2&&y<7.6)p.limb([l*y/6,y-.25,0],e,.045,.02);p.card(lerp(l,e[0],.72),e[1],e[2]*.72,rr(1.6,2.2),rr(1.1,1.5),1,l,y-1.2,0,rr(.78,1.1))}}p.card(l*1.4,8.9,0,1.1,1.5,1,l,7,0)});
  const cyp=()=>make(p=>{p.limb([0,-.4,0],[0,2,0],.17,.12);for(let i=0;i<26;i++){const y=1.2+i*.3,r=.5*Math.sin(Math.min(1,(y-.4)/8.6)*2.7)+.08,a=rnd()*6.3;p.card(Math.cos(a)*r,y,Math.sin(a)*r,1.5*(1.1-y/14),2.2,4,0,y-.5,0,rr(.8,1.1),1)}});
  const shrub=()=>make(p=>{for(let i=0;i<9;i++){const a=rnd()*6.3,r=rnd()*.7;p.card(Math.cos(a)*r,.55+rnd()*.35,Math.sin(a)*r,1.5,1.3,7,0,0,0,rr(.8,1.1))}});
  const TG={pine:[[pine(),pine(),pine()],.32],oak:[[broad(5,7,5.6,2.3,.26,26,1.9),broad(6,7,5,2.5,.28,28,1.9)],.38],fruit:[[broad(5,0,4.6,2,.16,22,1.75),broad(6,0,4.2,2.2,.17,24,1.7),broad(4,0,5.4,2,.18,24,1.8)],.26],olive:[[broad(5,2,3.2,1.5,.16,18,1.4)],.28],cyp:[[cyp(),cyp()],.36],bush:[[shrub(),shrub()],0]};
  const tm=lam({map:TX.flora,vertexColors:true,alphaTest:.24,side:T3.DoubleSide});tm.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <normal_fragment_begin>',T3.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0','1.0'))};const vm2=lam({map:TX.leaf,vertexColors:true}),M4=new T3.Matrix4,Qn=new T3.Quaternion,UP=new T3.Vector3(0,1,0);
  function merge(list){const p=[],n=[],c=[],u=[];for(let[g,h]of list){if(g.index)g=g.toNonIndexed();const P=g.attributes.position,N=g.attributes.normal,U=g.attributes.uv,k=C(h);let lo=1e9,hi=-1e9;for(let i=0;i<P.count;i++){lo=Math.min(lo,P.getY(i));hi=Math.max(hi,P.getY(i))}for(let i=0;i<P.count;i++){p.push(P.getX(i),P.getY(i),P.getZ(i));n.push(N.getX(i),N.getY(i),N.getZ(i));const s=.72+.38*(P.getY(i)-lo)/(hi-lo||1);c.push(k.r*s,k.g*s,k.b*s);u.push(U?U.getX(i)*2:0,U?U.getY(i)*2:0)}}
    const g=new T3.BufferGeometry();g.setAttribute('position',new T3.Float32BufferAttribute(p,3));g.setAttribute('normal',new T3.Float32BufferAttribute(n,3));g.setAttribute('color',new T3.Float32BufferAttribute(c,3));g.setAttribute('uv',new T3.Float32BufferAttribute(u,2));return g}
  W.merge=merge;
  W.scatter=function(items,geo,mat,sh,far,size=240){const cells=new Map();for(const t of items){const k=Math.floor(t[0]/size)+','+Math.floor(t[1]/size);(cells.get(k)||cells.set(k,[]).get(k)).push(t)}
    for(const a of cells.values()){const m=new T3.InstancedMesh(geo,mat,a.length);let cx=0,cz=0;a.forEach((t,i)=>{Qn.setFromAxisAngle(UP,rnd()*6.3);const s=t[2]||1;M4.compose(new T3.Vector3(t[0],H(t[0],t[1]),t[1]),Qn,new T3.Vector3(s,s*(.9+rnd()*.25),s));m.setMatrixAt(i,M4);cx+=t[0];cz+=t[1]});m.castShadow=!!sh;m.receiveShadow=false;m.computeBoundingSphere();scene.add(m);if(far)W.far.push({m,x:cx/a.length,z:cz/a.length,d:far+size*.6})}};
  for(const k in TG){const G=TG[k][0],l=trees.filter(t=>t[2]===k);G.forEach((g,i)=>W.scatter(l.filter((_,j)=>j%G.length===i).map(t=>[t[0],t[1],t[3]]),g,tm,true,k==='bush'?380:900))}
  trees.forEach(t=>{const r=TG[t[2]][1];if(r)addCirc(t[0],t[1],r*t[3]+.05,'tree')});
  {const p=new Plant;for(const v of W.vine)p.card(v[0],v[1]+.1,v[2],v[3]*2,v[3]*1.6,0,v[0],v[1]-2,v[2],rr(.8,1.05));const m=new T3.Mesh(p.geo(),tm);m.castShadow=true;scene.add(m)}

  /* Gras, Blumen und Steine */
  const gr=[],po=[],st=[];ROADS.forEach(r=>{if(r.id.startsWith('hwy'))return;r.p.forEach(p=>{for(let k=0;k<9;k++){const a=rnd()*6.3,o=r.w/2+.7+rnd()*rnd()*13,x=p[0]+Math.cos(a)*o,z=p[1]+Math.sin(a)*o,n=nearRoad(x,z,14);if(!n||n.d<.6||inPlaza(x,z))continue;const q=noise2(x/14,z/14);(q>.6&&rnd()<.3?po:rnd()<.03?st:gr).push([x,z,rr(.55,1.25)])}})});
  const tuft=(c,w,h)=>make(p=>{for(let i=0;i<3;i++)p.card(rr(-.1,.1),h/2-.04,rr(-.1,.1),w,h,c,0,-9,0,1,1)});
  W.scatter(gr,tuft(5,.95,.5),tm,false,70,56);W.scatter(po,tuft(6,.9,.6),tm,false,75,56);
  {const g=new T3.IcosahedronGeometry(.28,1);const P=g.attributes.position;for(let i=0;i<P.count;i++){const k=.75+noise2(P.getX(i)*9+3,P.getY(i)*7+P.getZ(i)*5)*.5;P.setXYZ(i,P.getX(i)*k,P.getY(i)*k*.65+.04,P.getZ(i)*k)}g.computeVertexNormals();W.scatter(st,merge([[g,'#c9c0ae']]),vm2,true,120,120)}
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
