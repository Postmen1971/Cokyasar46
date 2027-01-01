// Was ein Viertel schön macht: plastische Fensterrahmen, Klappläden, hier und da ein Blumenkasten.
// Alles wird nur in der Nähe gezeichnet, weit weg reicht die flache Fassade.
import * as T from 'three';
import {tex,patch,rng} from './world.js';
const C=h=>new T.Color(h);
// Geometrie mit festem Maß: ecke = Anteil der halben Fenstergröße, position = Zugabe in Metern
class Geo{constructor(){this.e=[];this.p=[];this.n=[];this.i=[];this.u=[]}
  kiste([ax,ox],[bx,px],[ay,oy],[by,py],z0,z1,o={}){const X=[[ax,ox],[bx,px]],Y=[[ay,oy],[by,py]],Z=[z0,z1],f=(n,q)=>{const k=this.p.length/3;for(const[i,j,l]of q){this.e.push(X[i][0],Y[j][0]);this.p.push(X[i][1],Y[j][1],Z[l]);this.n.push(...n);this.u.push(i,j)}this.i.push(k,k+1,k+2,k,k+2,k+3)};
    f([0,0,1],[[0,0,1],[1,0,1],[1,1,1],[0,1,1]]);if(o.nurVorn)return this;f([-1,0,0],[[0,0,0],[0,0,1],[0,1,1],[0,1,0]]);f([1,0,0],[[1,0,1],[1,0,0],[1,1,0],[1,1,1]]);f([0,1,0],[[0,1,1],[1,1,1],[1,1,0],[0,1,0]]);f([0,-1,0],[[0,0,0],[1,0,0],[1,0,1],[0,0,1]]);return this}
  karte(x0,x1,y0,o0,y1,o1,z0,z1,n=[0,.75,.66]){const k=this.p.length/3;for(const[x,y,o,z,u,v]of[[x0,y0,o0,z0,0,0],[x1,y0,o0,z0,1,0],[x1,y1,o1,z1,1,1],[x0,y1,o1,z1,0,1]]){this.e.push(x[0],y);this.p.push(x[1],o,z);this.n.push(...n);this.u.push(u,v)}this.i.push(k,k+1,k+2,k,k+2,k+3);return this}
  aus(){const g=new T.BufferGeometry;g.setAttribute('ecke',new T.Float32BufferAttribute(this.e,2));g.setAttribute('position',new T.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new T.Float32BufferAttribute(this.n,3));g.setAttribute('uv',new T.Float32BufferAttribute(this.u,2));g.setIndex(this.i);return g}}
const rahmen=(sp,zwei)=>{const g=new Geo,d=.05,w=.062;g.kiste([-1,0],[-1,w],[-1,0],[1,0],0,d).kiste([1,-w],[1,0],[-1,0],[1,0],0,d).kiste([-1,w],[1,-w],[-1,0],[-1,w+.015],0,d).kiste([-1,w],[1,-w],[1,-w],[1,0],0,d);if(zwei)g.kiste([0,-.048],[0,.048],[-1,w],[1,-w],0,d+.012);
  if(sp)for(const y of[-.33,.33])g.kiste([-1,w],[1,-w],[y,-.014],[y,.014],0,.022);return g.aus()};
const fasche=()=>{const g=new Geo,b=.115,d=.028;return g.kiste([-1,-b],[-1,0],[-1,-.02],[1,b],0,d).kiste([1,0],[1,b],[-1,-.02],[1,b],0,d).kiste([-1,0],[1,0],[1,0],[1,b],0,d).kiste([-1,-.17],[1,.17],[-1,-.075],[-1,-.005],0,.12).aus()};
const laden=()=>{const g=new Geo;for(const s of[-1,1]){const a=s<0?-1.96:1.03,b=s<0?-1.03:1.96,o=s*.10;g.kiste([a,o],[a,o+.055],[-1,-.02],[1,.03],.012,.052).kiste([b,o-.055],[b,o],[-1,-.02],[1,.03],.012,.052).kiste([a,o+.055],[b,o-.055],[-1,-.02],[-1,.05],.012,.050).kiste([a,o+.055],[b,o-.055],[1,-.04],[1,.03],.012,.050).kiste([a,o+.055],[b,o-.055],[0,-.03],[0,.03],.012,.050).kiste([a,o+.05],[b,o-.05],[-1,0],[1,0],.008,.020,{nurVorn:1});for(let i=1;i<10;i++)if(i!==5)g.kiste([a,o+.055],[b,o-.055],[-1+i/5,-.045],[-1+i/5,.035],.016,.040)}return g.aus()};
const kasten=()=>new Geo().kiste([-1,-.02],[1,.02],[-1,-.20],[-1,-.02],.03,.22).kiste([-1,-.04],[1,.04],[-1,-.035],[-1,-.01],.02,.235).aus();
const blueten=()=>new Geo().karte([-1,-.07],[1,.07],-1,-.36,-1,.40,.235,.25).karte([1,.03],[-1,-.03],-1,-.30,-1,.47,.13,.10).aus();
const MAT={};
function mat(k){return MAT[k]??=(()=>{const blu=k==='blu'||k==='beet',m=new T.MeshStandardMaterial(blu?{map:tex('blumen'),alphaTest:.42,alphaToCoverage:true,side:T.DoubleSide,roughness:.75,envMapIntensity:1}:{roughness:k==='holz'?.5:.62,envMapIntensity:.8});
  m.onBeforeCompile=s=>{s.vertexShader='attribute vec2 ecke,gr;'+(blu?'attribute vec2 zel;':'')+'\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed+=vec3(ecke*gr,0.);').replace('#include <uv_vertex>','#include <uv_vertex>\n'+(blu?'vMapUv=(vec2(.006,.006)+uv*vec2(.988,.985)+zel)*vec2(.25,.5);':''));
    // Blätter und Blüten lassen Sonnenlicht durch
    if(blu)s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=diffuseColor.rgb*.10*(1.-uWet*.5);')};
  return patch(m,{k:'pr'+(blu?'B':'')+k,nosnow:blu?undefined:1,...(k==='beet'?{sway:.035}:{})})})()}
const LADEN=['#3f6b4a','#2f5a7a','#7a3b2c','#8a5a34','#51636b','#a8b7a0','#6b2f36','#e8e2d2','#386a72'],KAST=['#9c4f33','#e9e4d6','#4a5a48','#6d4a30'];
export class Pracht{
  constructor(w,Z,o={}){this.w=w;this.b={};const q=w.q>1,H=new Map;let n=7;
    for(const z of Z){const t=z.o||w;let h=H.get(t);if(!h){const r=rng(n++*7919+13);h={t,Z:[],r,hell:r()<.8,sp:r()<.45,la:r()<.5?C(LADEN[r()*LADEN.length|0]):null,ka:r()<.16?.3:0,zk:[0,0,0,1,1,2,2][r()*7|0],kf:C(KAST[r()*4|0]),be:r()<.85,bz:[3,3,6,5,4,7][r()*6|0]};H.set(t,h)}h.Z.push(z)}
    const snow=w.m.weather==='schnee'||w.m.winter,add=(k,e)=>(this.b[k]??=[]).push(e);
    for(const h of H.values()){const{r,t}=h,real=t.art==='haus';for(const z of h.Z){const L=Math.hypot(...z.u),Hh=Math.hypot(...z.v),ty=z.ty;if([5,7,14,15,99].includes(ty)||z.s||Math.abs(z.n[1])>.3)continue;const X=new T.Vector3(...z.u).normalize(),Y=new T.Vector3(...z.v).normalize(),N=new T.Vector3(...z.n),M0=new T.Matrix4().makeBasis(X,Y,N),pos=d=>M0.clone().setPosition(z.p[0]+N.x*d,z.p[1]+N.y*d,z.p[2]+N.z*d),E=(d,c,zel)=>({M:pos(d),x:z.p[0],y:z.p[1],z:z.p[2],gr:[L,Hh],c:c||C('#fff'),t,zel}),zwei=![10,11,12,14].includes(ty)&&L>.42;
        if(ty!==4)add(zwei?h.sp&&L<1?'rs':'r2':'r1',E(.004,C('#f4f2ec')));if(!z.t||!real)continue;
        if(!z.rah)add('fa',E(z.t,h.hell?C('#f6f2e8'):C(t.col||'#ddd').multiplyScalar(.86)));
        // Platz für Klappläden: kein Nachbarfenster und keine Hausecke im Weg
        const nb=h.Z.every(e=>{if(e===z||e.n[0]*z.n[0]+e.n[2]*z.n[2]<.9)return 1;const dx=e.p[0]-z.p[0],dy=e.p[1]-z.p[1],dz=e.p[2]-z.p[2],u=Math.abs(dx*X.x+dz*X.z);return Math.abs(dx*N.x+dz*N.z)>1||Math.abs(dy)>1.5||u>2*L+2*Math.hypot(...e.u)+.3||e.ty===7&&u>L*2+.9});
        const c=Math.cos(t.a||0),s=Math.sin(t.a||0),uu=Math.abs((z.p[0]-t.x)*(X.x)+(z.p[2]-t.z)*(X.z)),hw=Math.abs(X.x*c+X.z*s)>.7?t.L/2:t.W/2;
        if(h.la&&!z.la&&L<.9&&Hh>.45&&nb&&uu+2*L+.12<hw)add('la',E(z.t,h.la));
        if(!snow&&z.p[1]-w.h(z.p[0],z.p[2])>1.3&&L<1.05&&!z.gross&&r()<h.ka&&ty!==6){add('ka',E(z.t,h.kf));add('blu',E(z.t,null,h.zk))}}}
    const K={r1:[rahmen(0,0),'weiss',q?150:34,q?60:26],r2:[rahmen(0,1),'weiss',q?260:60,q?60:26],rs:[rahmen(1,1),'weiss',q?260:60,q?60:26],fa:[fasche(),'weiss',q?420:110,q?110:48],la:[laden(),'holz',q?260:56,q?120:60],ka:[kasten(),'holz',q?260:90,q?120:70],blu:[blueten(),'blu',q?260:90,q?120:70]};
    this.im=[];for(const k in this.b){const L=this.b[k],[g,m,cap0,R]=K[k],cap=Math.min(cap0,L.length),i=new T.InstancedMesh(g,mat(m),cap);g.setAttribute('gr',new T.InstancedBufferAttribute(new Float32Array(cap*2),2));if(['blu','beet'].includes(m))g.setAttribute('zel',new T.InstancedBufferAttribute(new Float32Array(cap*2),2));i.setColorAt(0,L[0].c);i.count=0;i.frustumCulled=false;i.receiveShadow=true;i.castShadow=q&&k!=='fa';i.userData.keep=1;w.scene.add(i);this.im.push({L,i,g,cap,R})}this.b=null;this.stell({x:0,z:0},1)}
  stell(p,f){if(!f&&this.lp&&Math.hypot(this.lp.x-p.x,this.lp.z-p.z)<4)return;this.lp={x:p.x,z:p.z};for(const{L,i,g,cap,R}of this.im){const S=[];for(const e of L){if(e.t.tot)continue;const d=(e.x-p.x)**2+(e.z-p.z)**2;if(d<R*R)S.push([d,e])}if(S.length>cap){S.sort((a,b)=>a[0]-b[0]);S.length=cap}const G=g.attributes.gr,Z=g.attributes.zel;S.forEach(([,e],k)=>{i.setMatrixAt(k,e.M);i.setColorAt(k,e.c);G.setXY(k,e.gr[0],e.gr[1]);if(Z)Z.setXY(k,e.zel%4,e.zel<4?1:0)});i.count=S.length;i.instanceMatrix.needsUpdate=i.instanceColor.needsUpdate=G.needsUpdate=true;if(Z)Z.needsUpdate=true}}
}
