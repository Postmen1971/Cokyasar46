// Modelle aus der Blender-Werkstatt (tools/blender): Fahrzeuge, Autos, Waffen
import * as T from 'three';
import {tex,patch} from './world.js';
export const BL={};
export async function ladeBL(n){if(BL[n])return BL[n];const r=await fetch('assets/models/'+n+'.bin');if(!r.ok)throw new Error(n+' fehlt');const b=await r.arrayBuffer(),l=new DataView(b).getUint32(0,true),k=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,l))),o={};
  for(const t in k.teile){const d=k.teile[t],N=d.n;let p=4+l+d.o;const P=new Uint16Array(b,p,N*3);p+=N*6;p+=(4-p%4)%4;const Q=new Uint8Array(b,p,N*3);p+=N*3;p+=(4-p%4)%4;const U=new Uint16Array(b,p,N*2);p+=N*4;const I=new (d.big?Uint32Array:Uint16Array)(b,p,d.i),g=new T.BufferGeometry;
    g.setAttribute('position',new T.BufferAttribute(Float32Array.from(P,(v,i)=>v/65535*d.S+d.lo[i%3]),3));g.setAttribute('normal',new T.BufferAttribute(Float32Array.from(Q,v=>(v-128)/127),3));g.setAttribute('uv',new T.BufferAttribute(Float32Array.from(U,v=>v/65535),2));g.setIndex(new T.BufferAttribute(I,1));g.computeBoundingSphere();g.computeBoundingBox();o[t]=g}
  return BL[n]=o}
const M={};
// Karten: Farbe; im zweiten Bild Rot = Lackmaske, Grün = Rauheit, Blau = Metall
export function blMat(t,o={}){return M[t+(o.k||'')]??=(()=>{const r=tex(t+'_r',false),m=new T.MeshStandardMaterial({map:tex(t),roughnessMap:r,metalnessMap:r,roughness:1,metalness:1,envMapIntensity:o.env??1,color:o.color||'#fff'});if(o.beid)m.side=T.DoubleSide;if(o.nackt)return m;if(o.lack)m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>','diffuseColor.rgb*=mix(vec3(1.),vColor,texture2D(roughnessMap,vRoughnessMapUv).r);')};return patch(m,{k:'bl'+(o.lack?'L':'')+(o.k||''),nosnow:o.nosnow})})()}
export const mesh=(g,m)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;o.userData.keep=1;return o};
// Reifen: nah das genaue Netz, weiter weg ein einfacher Zylinder
let RF,RM;function rad(){const L=new T.LOD,q=mesh(BL.f_rad.k,blMat('f_rad'));RF??=new T.CylinderGeometry(1,1,.66,14).rotateX(Math.PI/2);RM??=new T.MeshStandardMaterial({color:'#17181a',roughness:.95});const f=new T.Mesh(RF,RM);f.receiveShadow=true;f.userData.keep=1;L.addLevel(q,0);L.addLevel(f,16);return L}
const RAD={truck:[[2.78,.56,.38],[-1.65,.56,.38],[-3,.56,.38]],jeep:[[1.62,.54,.34],[-1.75,.54,.34]],panzer:[[2.35,.56,.36],[1.05,.56,.36],[-.75,.56,.36],[-2.1,.56,.36]]},SP={truck:1,jeep:.98,panzer:1.18},MASS={truck:[7.8,2.5,3],jeep:[5.6,2.45,2.5],panzer:[7.4,2.9,2.4]};
export function fahrzeug(k){const b=BL['f_'+k];if(!b||!BL.f_rad)return null;const G=new T.Group,R=[];G.add(mesh(b.k,blMat('f_'+k,{beid:k==='truck'})));for(const[x,r,w]of RAD[k])for(const s of[1,-1]){const a=new T.Group,q=rad();q.scale.set(r,r,w/.66);if(s>0)q.rotation.y=Math.PI;a.position.set(x,r,s*SP[k]);a.rotation.z=x*2;a.add(q);G.add(a);R.push([a,r])}const[L,W,H]=MASS[k];Object.assign(G.userData,{L,W,H,rad:R});return G}
const FARBE=['#b4b8bc','#15181c','#7a1512','#1d3658','#e4e4e0','#3a3e42','#80837b','#17301f','#8f1a16','#c9c9c4','#0f1a2b'];
const brand='#3b2f28';
export function wrack(){if(!BL.a_0)return null;const m=mesh(BL.a_0.nah,blMat('a_0',{k:'b',color:brand,env:.35}));const G=new T.Group;G.add(m);Object.assign(G.userData,{L:4.3,W:1.8,H:1.45});return G}
// Parkende Autos: nah das volle Modell, weiter weg eine einfache Fassung
export class Autos{constructor(w){this.w=w;this.l=[];this.im=[]}
  add(x,y,z,a,r,burnt){const t=r.pick([0,0,0,1,1,2]);this.l.push({M:new T.Matrix4().compose(new T.Vector3(x,y-(burnt?.07:0),z),new T.Quaternion().setFromEuler(new T.Euler(burnt?.025:0,-a,0,'YXZ')),new T.Vector3(1,1,1)),x,z,t,b:burnt?1:0,c:new T.Color(r.pick(FARBE))})}
  fertig(){this.cap=this.w.q>1?26:5;for(let t=0;t<3;t++)for(let b=0;b<2;b++){const L=this.l.filter(q=>q.t===t&&q.b===b);if(!L.length)continue;const g=BL['a_'+t],m=blMat('a_'+t,b?{k:'b',color:brand,env:.35}:{lack:1,env:1.15}),mk=(geo,n)=>{const i=new T.InstancedMesh(geo,m,n);i.setColorAt(0,L[0].c);i.castShadow=i.receiveShadow=true;i.frustumCulled=false;i.userData.keep=1;this.w.scene.add(i);return i};this.im.push({L,n:mk(g.nah,Math.min(L.length,this.cap)),f:mk(g.fern,L.length)})}this.stell(null)}
  stell(p){if(p&&this.lp&&this.lp.distanceToSquared(p)<16)return;this.lp=p&&p.clone();const R=this.w.q>1?75:22;let N=0;const nah=p?this.l.map(q=>[(q.x-p.x)**2+(q.z-p.z)**2,q]).filter(q=>q[0]<R*R).sort((a,b)=>a[0]-b[0]).slice(0,this.cap).map(q=>q[1]):[],S=new Set(nah);for(const{L,n,f}of this.im){let a=0,b=0;for(const q of L){const i=S.has(q)?n:f,k=i===n?a++:b++;i.setMatrixAt(k,q.M);i.setColorAt(k,q.b?WEISS:q.c)}n.count=a;f.count=b;for(const i of[n,f]){i.instanceMatrix.needsUpdate=true;i.instanceColor.needsUpdate=true}}}}
const WEISS=new T.Color('#fff');
// Kleinteile (Tonnen, Sandsäcke, Schüsseln): nur in der Nähe gezeichnet
export class Kram{constructor(w){this.w=w;this.a={}}
  add(n,x,y,z,a,c='#fff',s=[1,1,1],rx=0,rz=0){(this.a[n]??=[]).push({x,z,M:new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,-a,rz,'YXZ')),new T.Vector3(...s)),c:new T.Color(c)})}
  fertig(){this.im=[];const q=this.w.q>1;for(const n in this.a){const L=this.a[n],cap=Math.min(L.length,{p_sack:q?420:70,p_tonne:q?46:16,p_schuessel:q?30:9}[n]),i=new T.InstancedMesh(BL[n].k,blMat(n,{lack:1}),cap);i.setColorAt(0,L[0].c);i.castShadow=q;i.receiveShadow=true;i.frustumCulled=false;i.userData.keep=1;this.w.scene.add(i);this.im.push({L,i,cap,R:(q?{p_sack:140,p_tonne:80,p_schuessel:70}:{p_sack:36,p_tonne:30,p_schuessel:34})[n]})}this.stell({x:0,z:0,distanceToSquared:()=>99,clone(){return this}},1)}
  stell(p,f){if(!f&&this.lp&&this.lp.distanceToSquared(p)<25)return;if(!f)this.lp=p.clone();for(const{L,i,cap,R}of this.im||[]){const S=L.map(q=>[(q.x-p.x)**2+(q.z-p.z)**2,q]).filter(q=>q[0]<R*R).sort((a,b)=>a[0]-b[0]).slice(0,cap);S.forEach(([,q],k)=>{i.setMatrixAt(k,q.M);i.setColorAt(k,q.c)});i.count=S.length;i.instanceMatrix.needsUpdate=true;i.instanceColor.needsUpdate=true}}}
