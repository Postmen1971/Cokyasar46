// Gefühl: alles, was man im Körper spürt. Kamera mit Gewicht, Waffe mit Trägheit, Erschütterung, Beschuss, Hülsen und Einschusslöcher
import * as T from 'three';
import {sfx} from './sound.js';
import {clamp,lerp} from './world.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),rnd=(a,b)=>a+Math.random()*(b-a);
// Feder: zieht weich zum Ziel und schwingt ein wenig nach
class Feder{constructor(s=120,d=14){this.s=s;this.d=d;this.x=0;this.v=0}tick(dt,z=0){const n=Math.max(1,Math.ceil(dt/.008)),h=dt/n;for(let i=0;i<n;i++){this.v+=((z-this.x)*this.s-this.v*this.d)*h;this.x+=this.v*h}return this.x}stoss(v){this.v+=v}}
const M4=new T.Matrix4,NULL=new T.Matrix4().makeScale(0,0,0),Q=new T.Quaternion,E=new T.Euler,S=V();
let lochM=null,hM=null,hG=null;
function lochMat(){if(lochM)return lochM;const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,2,32,32,31);q.addColorStop(0,'rgba(8,7,6,1)');q.addColorStop(.22,'rgba(12,10,9,1)');q.addColorStop(.30,'rgba(150,142,130,.95)');q.addColorStop(.52,'rgba(120,112,102,.55)');q.addColorStop(1,'rgba(60,55,50,0)');g.fillStyle=q;g.fillRect(0,0,64,64);g.globalCompositeOperation='destination-out';for(let i=0;i<46;i++){const a=i*2.4,r=17+(i*7%15);g.beginPath();g.arc(32+Math.cos(a)*r,32+Math.sin(a)*r,1.5+(i%4),0,7);g.fill()}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return lochM=new T.MeshStandardMaterial({map:t,transparent:true,depthWrite:false,roughness:1,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4})}
export class Gefuehl{
  constructor(g,handy){this.g=g;this.handy=handy;this.roll=new Feder(90,15);this.dip=new Feder(170,17);this.nick=new Feder(150,15);this.sx=new Feder(150,15);this.sy=new Feder(150,15);this.sz=new Feder(190,17);this.wr=new Feder(130,13);this.t=Math.random()*50;this.sup=0;this.oh=0;this.yA=g.pl.yaw;this.pA=g.pl.pit;this.luft=0;this.vA=0;this.at=0;this.at2=0;
    const sc=g.w.scene,im=(geo,m,n)=>{const i=new T.InstancedMesh(geo,m,n);for(let j=0;j<n;j++)i.setMatrixAt(j,NULL);i.frustumCulled=false;i.receiveShadow=true;sc.add(i);return i};
    this.lo=im(new T.PlaneGeometry(1,1),lochMat(),handy?60:160);this.ln=0;this.lb=[];hG??=new T.CylinderGeometry(.0052,.0058,.036,8);hM??=new T.MeshStandardMaterial({color:'#d8a850',metalness:.85,roughness:.28,envMapIntensity:1.3});this.hu=im(hG,hM,handy?16:40);this.hl=Array.from({length:this.hu.count},()=>null);this.hn=0}
  // Kugeln pfeifen vorbei, Einschläge in der Nähe
  beschuss(k){this.sup=Math.max(this.sup,Math.min(.55,this.sup+k*.6))}
  // Explosion: Ohren dröhnen, alles klingt dumpf
  knall(d){const k=clamp(1-d/16,0,1);if(k<=0)return;this.sup=Math.min(1,this.sup+k*.9);this.dip.stoss(-k*1.1);this.roll.stoss((Math.random()<.5?-1:1)*k*1.4);if(k>.3)sfx.taub(.8+k*2.4,k)}
  treffer(d){this.nick.stoss(rnd(.3,.6)*Math.min(1,d/18));this.roll.stoss(rnd(-1,1)*Math.min(1.2,d/12));this.sup=Math.min(1,this.sup+.25)}
  schuss(kick,auto,ad){this.roll.stoss(rnd(-1,1)*(auto?.10:.35)*kick);this.sz.stoss((auto?.34:.9)*kick*(ad?.6:1));this.sx.stoss(rnd(-1,1)*(auto?.10:.2)*kick*(ad?.4:1));this.sy.stoss(rnd(.0,.12)*kick*(ad?.4:1))}
  huelse(cam){const i=this.hn++%this.hl.length,r=V(1,0,0).applyQuaternion(cam.quaternion),u=V(0,1,0).applyQuaternion(cam.quaternion),f=V(0,0,-1).applyQuaternion(cam.quaternion),P=this.g.pl;this.hl[i]={p:cam.position.clone().addScaledVector(r,.135).addScaledVector(u,-.095).addScaledVector(f,.40),v:r.multiplyScalar(rnd(1.5,2.5)).addScaledVector(u,rnd(1.1,2)).addScaledVector(f,rnd(-.5,.3)).add(P.v),r:[rnd(0,6),rnd(0,6),rnd(0,6)],d:[rnd(-22,22),rnd(-22,22),rnd(-22,22)],l:4,b:0}}
  // Einschussloch: Fläche aus dem getroffenen Körper bestimmen
  einschuss(r){const b=r.b,p=r.p;if(r.man||r.truck||b?.boom)return;let n=null;if(b&&b.w!==undefined){const X=p.x-b.x,Z=p.z-b.z,u=X*b.c+Z*b.s,v=-X*b.s+Z*b.c,du=Math.abs(Math.abs(u)-b.w),dv=Math.abs(Math.abs(v)-b.d),dy=Math.abs(p.y-b.y1);if(Math.min(du,dv,dy)>.25||b.obj&&['hecke','tonne','auto'].includes(b.obj.art))return;n=dy<du&&dy<dv?V(0,1,0):du<dv?V(b.c,0,b.s).multiplyScalar(Math.sign(u)):V(-b.s,0,b.c).multiplyScalar(Math.sign(v))}else if(r.k==='boden')n=V(0,1,0);else return;if(n.dot(r.d)>0)return;const i=this.ln++%this.lo.count,s=rnd(.10,.19)*(r.k==='holz'?.7:1);Q.setFromUnitVectors(V(0,0,1),n);this.lo.setMatrixAt(i,M4.compose(p.clone().addScaledVector(n,.035),Q.multiply(new T.Quaternion().setFromAxisAngle(V(0,0,1),rnd(0,6))),S.set(s,s,1)));this.lo.instanceMatrix.needsUpdate=true;this.lb[i]=b?.obj||null;return n}
  tick(dt,cam){const g=this.g,P=g.pl;this.t+=dt;const ya=((P.yaw-this.yA+Math.PI)%6.2832+6.2832)%6.2832-Math.PI,pa=P.pit-this.pA;this.yA=P.yaw;this.pA=P.pit;const wy=clamp(ya/Math.max(dt,.004),-7,7),wp=clamp(pa/Math.max(dt,.004),-5,5),c=Math.cos(P.yaw),s=Math.sin(P.yaw),seit=-P.v.x*s+P.v.z*c,vor=P.v.x*c+P.v.z*s,z=1-.72*(P.adA||0);
    // Waffe hängt beim Drehen und Laufen etwas nach
    this.sx.tick(dt,(-wy*.0085-seit*.0032)*z);this.sy.tick(dt,(wp*.0075+(P.air?clamp(-P.vy,-4,6)*.006:0))*z);this.sz.tick(dt,vor*.0022*z);this.wr.tick(dt,(-wy*.022-seit*.014)*z);
    this.roll.tick(dt,-seit*.0042*z-wy*.0040);
    // Landen, Springen
    if(this.luft&&!P.air){const k=clamp(-this.vA/7,0,1.3);this.dip.stoss(-k*1.5);this.nick.stoss(-k*.5);this.sy.stoss(-k*.7)}else if(!this.luft&&P.air)this.sy.stoss(-.25);this.luft=P.air;this.vA=P.vy||0;this.dip.tick(dt);this.nick.tick(dt);this.sup*=Math.exp(-dt*(this.sup>.6?1.1:1.6));
    // Atem: nach dem Rennen und verletzt hörbar
    this.at=lerp(this.at,P.run?1:P.hp<40?.8:0,1-Math.exp(-dt*(P.run?.22:.5)));this.at2-=dt;if(this.at>.42&&this.at2<0&&!P.tot){this.at2=lerp(1.25,.62,this.at);this.ein^=1;sfx.atem(this.ein,this.at)}
    this.hz=(this.hz||0)-dt;if(P.hp<35&&!P.tot&&this.hz<0){this.hz=.78;sfx.heart()}
    for(const[i,o]of this.lb.entries())if(o?.tot){this.lb[i]=null;this.lo.setMatrixAt(i,NULL);this.lo.instanceMatrix.needsUpdate=true}
    let neu=0;const w=g.w;for(let i=0;i<this.hl.length;i++){const h=this.hl[i];if(!h)continue;neu=1;h.l-=dt;if(h.l<=0){this.hl[i]=null;this.hu.setMatrixAt(i,NULL);continue}if(!h.still){h.v.y-=9.81*dt;h.p.addScaledVector(h.v,dt);const y=w.floor(h.p.x,h.p.z,h.p.y+.1)+.008;if(h.p.y<y){h.p.y=y;if(!h.b)sfx.huelse(h.p.distanceTo(cam.position));if(++h.b>3)h.still=1;h.v.y*=-.36;h.v.x*=.5;h.v.z*=.5;h.d=h.d.map(q=>q*.5)}for(let j=0;j<3;j++)h.r[j]+=h.d[j]*dt}this.hu.setMatrixAt(i,M4.compose(h.p,Q.setFromEuler(E.set(...h.r)),S.set(1,1,1)))}if(neu)this.hu.instanceMatrix.needsUpdate=true}
  // Kamera: Erschütterung als weiche Bewegung statt Zittern
  kamera(cam,dt){const g=this.g,P=g.pl,k=Math.min(1.2,g.shake||0),t=this.t,n=(a,b)=>Math.sin(t*a+b)*.6+Math.sin(t*a*1.73+b*2.1)*.4,q=k*k*.055+k*.012,z=1/Math.max(1,(g.zoom||1)**.9),m=(P.moving||0)*(1-.8*(P.adA||0))*(P.air?.2:1)*z,r=P.run?1:0;
    this.b=lerp(this.b||0,m*(1+r*.9),1-Math.exp(-dt*6));const b=this.b,f=P.bob;cam.position.y+=this.dip.x*.16;cam.position.addScaledVector(V(1,0,0).applyQuaternion(cam.quaternion),Math.cos(f)*.012*b);
    cam.rotateX((n(31,0)*q+this.nick.x*.05+Math.sin(f*2)*.0021*b+Math.sin(t*1.15)*.0011)*z);cam.rotateY((n(27,4)*q+Math.cos(f)*.0022*b+Math.sin(t*.83+1)*.0009)*z);cam.rotateZ((n(23,8)*q*1.25+this.roll.x*.9+Math.sin(f)*.0045*b)*z)}
}
