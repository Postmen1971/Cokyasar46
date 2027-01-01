// Echte Physik für Trümmer, Autos und Hausteile mit Jolt Physics (lib/jolt, MIT).
// Wird im Hintergrund geladen; klappt das nicht, läuft das Spiel mit der einfachen Berechnung weiter.
import * as T from 'three';
let J=null,lade=null;
export const physikLaden=()=>lade??=import('../lib/jolt/jolt-physics.wasm.js').then(m=>m.default()).then(j=>J=j).catch(e=>{console.info('Physik aus:',e?.message);return null});
const ST=0,DY=1,Z=24;
export class Physik{
  static da(){return!!J}
  constructor(w,handy){this.w=w;this.handy=handy;const s=new J.JoltSettings;s.mMaxBodies=1200;s.mMaxBodyPairs=handy?2048:4096;s.mMaxContactConstraints=handy?1024:2048;s.mMaxWorkerThreads=0;
    const f=new J.ObjectLayerPairFilterTable(2);f.EnableCollision(ST,DY);f.EnableCollision(DY,DY);const a=new J.BroadPhaseLayer(0),b=new J.BroadPhaseLayer(1),bp=new J.BroadPhaseLayerInterfaceTable(2,2);bp.MapObjectToBroadPhaseLayer(ST,a);bp.MapObjectToBroadPhaseLayer(DY,b);J.destroy(a);J.destroy(b);s.mObjectLayerPairFilter=f;s.mBroadPhaseLayerInterface=bp;s.mObjectVsBroadPhaseLayerFilter=new J.ObjectVsBroadPhaseLayerFilterTable(bp,2,f,2);
    this.j=new J.JoltInterface(s);J.destroy(s);this.bi=this.j.GetPhysicsSystem().GetBodyInterface();this.b=new Set;this.zellen=new Map;this.ak=0;this.pr=0;this.v=new J.Vec3(0,0,0);this.v2=new J.Vec3(0,0,0);this.form=new Map}
  box(x,y,z){const q=v=>Math.max(.03,Math.round(v*25)/25),k=[q(x),q(y),q(z)],n=k.join();let s=this.form.get(n);if(!s){const h=new J.Vec3(...k);s=new J.BoxShape(h,Math.min(.02,Math.min(...k)*.4));s.AddRef();J.destroy(h);this.form.set(n,s)}return s}
  neu(s,p,r,mo,la,f){const P=new J.RVec3(p.x,p.y,p.z),R=new J.Quat(r.x,r.y,r.z,r.w),c=new J.BodyCreationSettings(s,P,R,mo,la);f?.(c);const b=this.bi.CreateBody(c);J.destroy(c);J.destroy(P);J.destroy(R);this.bi.AddBody(b.GetID(),la===DY?J.EActivation_Activate:J.EActivation_DontActivate);return b}
  weg(b){this.bi.RemoveBody(b.GetID());this.bi.DestroyBody(b.GetID())}
  // Boden und Hindernisse nur dort, wo gerade etwas herumfliegt
  zelle(x,z){const i=Math.floor(x/Z),j=Math.floor(z/Z),k=i+','+j;let c=this.zellen.get(k);if(c){c.t=0;return}c={t:0,b:null,k:new Map,i,j};this.zellen.set(k,c);const w=this.w,N=10,h=[],L=new J.TriangleList,V=(a,b)=>[i*Z+a*Z/N,h[a*(N+1)+b],j*Z+b*Z/N];for(let a=0;a<=N;a++)for(let b=0;b<=N;b++)h.push(w.h(i*Z+a*Z/N,j*Z+b*Z/N)+.06);
    const v=[0,0,0].map(()=>new J.Vec3(0,0,0)),tri=(...q)=>{q.forEach((p,n)=>v[n].Set(...p));const t=new J.Triangle(v[0],v[1],v[2],0);L.push_back(t);J.destroy(t)};for(let a=0;a<N;a++)for(let b=0;b<N;b++){tri(V(a,b),V(a,b+1),V(a+1,b));tri(V(a+1,b),V(a,b+1),V(a+1,b+1))}v.forEach(q=>J.destroy(q));
    const s=new J.MeshShapeSettings(L),r=s.Create();if(r.IsValid())c.b=this.neu(r.Get(),{x:0,y:0,z:0},{x:0,y:0,z:0,w:1},J.EMotionType_Static,ST,q=>{q.mFriction=.8});J.destroy(s);J.destroy(L);this.kaesten(c)}
  um(p){for(const a of[-10,10])for(const b of[-10,10])this.zelle(p.x+a,p.z+b)}
  kaesten(c){const w=this.w,x=(c.i+.5)*Z,z=(c.j+.5)*Z;w.cols.near(x,z,Z*.75,b=>{if(b.off||c.k.has(b)||b.kind==='holz'&&b.hecke||Math.abs(b.x-x)>Z/2+.01||Math.abs(b.z-z)>Z/2+.01)return;const h=(b.y1-b.y0)/2;if(h<.05)return;const r=b.r,s=this.box(r??b.w,h,r??b.d),a=r?0:-Math.atan2(b.s,b.c)/2;c.k.set(b,this.neu(s,{x:b.x,y:b.y0+h,z:b.z},{x:0,y:Math.sin(a),z:0,w:Math.cos(a)},J.EMotionType_Static,ST,q=>{q.mFriction=.7}))})}
  // Beweglicher Kasten: p Mitte, q Drehung, m halbe Maße, v Tempo, d Drehtempo
  kasten(p,q,m,v,d,o={}){if(this.b.size>=(this.handy?110:240)){const a=this.b.values().next().value;this.los(a)}this.um(p);const b=this.neu(this.box(...m),p,q,J.EMotionType_Dynamic,DY,c=>{c.mFriction=o.reib??.65;c.mRestitution=o.fed??.18;c.mAngularDamping=o.dd??.25;c.mLinearDamping=.05;c.mGravityFactor=1.1;c.mLinearVelocity.Set(v.x,v.y,v.z);c.mAngularVelocity.Set(d.x,d.y,d.z)});const e={b,p:new T.Vector3().copy(p),q:new T.Quaternion().copy(q),ruh:0,o};this.b.add(e);return e}
  los(e){if(!this.b.delete(e))return;this.weg(e.b);e.tot=1}
  // Druckwelle auf alles, was schon herumliegt
  knall(p,R,k){for(const e of this.b){const x=e.p.x-p.x,y=e.p.y-p.y+.6,z=e.p.z-p.z,d=Math.hypot(x,y,z)||1;if(d>R)continue;const f=k*(1-d/R);this.v.Set(x/d*f,Math.abs(y/d)*f+f*.5,z/d*f);this.v2.Set((Math.random()-.5)*f,(Math.random()-.5)*f,(Math.random()-.5)*f);this.bi.AddLinearAndAngularVelocity?.(e.b.GetID(),this.v,this.v2);this.bi.ActivateBody(e.b.GetID())}}
  tick(dt){if(!this.b.size){if(this.zellen.size&&(this.leer=(this.leer||0)+dt)>6){for(const c of this.zellen.values())this.zelleWeg(c);this.zellen.clear();this.leer=0}return}this.leer=0;this.ak=Math.min(this.ak+dt,1/24);let n=0;while(this.ak>=1/60&&n<2){this.j.Step(1/60,1);this.ak-=1/60;n++}
    this.pr-=dt;const pr=this.pr<0;if(pr){this.pr=.25;for(const c of this.zellen.values()){c.t+=.25;for(const[k,b]of c.k)if(k.off){this.weg(b);c.k.delete(k);this.wecke=1}this.kaesten(c)}if(this.wecke){this.wecke=0;for(const e of this.b)this.bi.ActivateBody(e.b.GetID())}}
    for(const e of this.b){const b=e.b;e.an=b.IsActive();if(!e.an&&e.ruh)continue;e.ruh=!e.an;const P=b.GetPosition(),R=b.GetRotation();e.p.set(P.GetX(),P.GetY(),P.GetZ());e.q.set(R.GetX(),R.GetY(),R.GetZ(),R.GetW());if(pr){if(e.an)this.um(e.p);if(e.p.y<-60)this.los(e)}}
    if(pr)for(const[k,c]of this.zellen)if(c.t>8&&![...this.b].some(e=>Math.abs(e.p.x-(c.i+.5)*Z)<Z&&Math.abs(e.p.z-(c.j+.5)*Z)<Z)){this.zelleWeg(c);this.zellen.delete(k)}}
  zelleWeg(c){if(c.b)this.weg(c.b);for(const b of c.k.values())this.weg(b)}
  ende(){for(const e of[...this.b])this.los(e);for(const c of this.zellen.values())this.zelleWeg(c);this.zellen.clear();for(const s of this.form.values())s.Release();this.form.clear();J.destroy(this.v);J.destroy(this.v2);J.destroy(this.j);this.j=null}
}
