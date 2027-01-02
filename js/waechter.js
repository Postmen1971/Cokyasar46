// Wächter: Das Regime steuert gefangene Wesen mit einem Halsband. Sie bewachen Punkte. Ist das Halsband zerstört, kämpfen sie für Ali.
import * as T from 'three';
import {BL} from './blender.js';
import {clamp} from './world.js';
import {sfx} from './sound.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),rnd=(a,b)=>a+Math.random()*(b-a);
// Punkt (von hinten gezählt: -1 ist der letzte) und Wesen je Angriff
const PLAN=[{1:'brocken','-1':'drache'},{1:'horn','-1':'stein'},{1:'brocken','-1':'horn'},{2:'stein','-1':'drache'},{1:'horn','-1':'drache'},{1:'brocken',3:'stein','-1':'drache'},{1:'stein','-1':'drache'}];
const HOCH={brocken:3.9,stein:4.6,horn:3.8},BAND={brocken:9,stein:12,horn:10,drache:15},NAME={brocken:'Gefangener Troll',stein:'Gefangener Steinriese',horn:'Gefangener Dämon',drache:'Gefangener Drache'};
let geo=null,eisen=null;
export class Waechter{
  constructor(g,A){this.g=g;this.A=A;this.B=A.regie.brut;this.plan=PLAN[(g.m.nr??0)%PLAN.length];this.t=0;this.an=null;this.fertig={};this.gaeste=[]}
  art(k){const n=this.A.punkte.length,p=this.plan;if(!this.B?.E)return null;const a=k===n-1?p['-1']:k<n-1?p[k]:null;return a==='drache'&&!this.B.dr?'stein':a}
  // Halsband als Eisenring mit roten Lampen
  ring(R,d){geo??={r:new T.TorusGeometry(1,.17,10,28).rotateX(Math.PI/2),l:new T.SphereGeometry(.17,10,8),s:new T.TorusGeometry(1.06,.045,6,32).rotateX(Math.PI/2)};eisen??=new T.MeshStandardMaterial({color:'#33363a',roughness:.38,metalness:.85});const G=new T.Group,rot=this.rot??=new T.MeshBasicMaterial({color:new T.Color(7,.35,.15)});const m=new T.Mesh(geo.r,eisen),s=new T.Mesh(geo.s,rot);m.castShadow=true;G.add(m,s);for(let i=0;i<6;i++){const q=new T.Mesh(geo.l,rot),a=i/6*6.283;q.position.set(Math.cos(a)*1.14,0,Math.sin(a)*1.14);G.add(q)}G.scale.set(R,R*(d||1.2),R);G.traverse(o=>{o.frustumCulled=false});return G}
  neu(){this.t=0}
  spawn(a){const A=this.A,g=this.g,w=g.w,P=g.pl.p,Z=A.ziel;
    if(a==='drache'){const d=this.B.dr;if(!d.frei)return false;d.komm();d.boss(Z,this);d.band=d.bandM=BAND.drache;const r=this.ring(.36,1.5);r.position.set(.32,0,0);r.rotation.z=-Math.PI/2;d.b.hals2.add(r);d.ringM=r;this.an=d;A.fu.ruf('drache');return true}
    const t=this.B.E;if(!t.frei)return false;let ort=null;for(let i=0;i<40&&!ort;i++){const q=rnd(0,6.283),r=rnd(3,15),[x,z]=A.frei_(Z.x+Math.cos(q)*r,Z.z+Math.sin(q)*r),e=Math.hypot(x-P.x,z-P.z);if(e<13||i<30&&!A.regie.platz(x,z)||w.floor(x,z,40)>w.h(x,z)+.5)continue;ort=[x,z]}if(!ort)return false;const[x,z]=ort,y=w.h(x,z),h=HOCH[a];
    t.form(a,h,'ohne');t.team=t.kam=0;t.hp=t.max=t.max*1.5;t.post=V(Z.x,0,Z.z);t.band=t.bandM=BAND[a];t.at=0;t.ank='boden';t.los_(x,y-h*1.1,z,Math.atan2(P.z-z,P.x-x));const M=BL['t_'+a].meta,r=this.ring(a==='brocken'?.20:a==='stein'?.22:.175,1.25);r.position.set(.02,.0,0);r.rotation.z=-.35;t.b.kopf.add(r);t.ringM=r;this.an=t;A.fu.ruf('waechter');setTimeout(()=>{if(this.an===t&&!g.over)A.fu.ruf('halsband')},6500);return true}
  ab(t){if(t.ringM){t.ringM.removeFromParent();t.ringM=null}}
  // Treffer am Halsband
  treffer(t,d,mine){if(!t.band)return;const g=this.g,v=Math.min(t.band,d);t.band-=v;const p=t.ringM?t.ringM.getWorldPosition(V()):t.eye();g.fx.puff(p,V(0,1,0),'metall',g.w.night);sfx.hit(p.distanceTo(g.cam.position),0,'metall');if(mine)g.hm=Math.max(g.hm||0,.2);if(t.band>0){const h=t.bandM*.5;if(t.band<h&&t.band+v>=h)this.A.fu.ruf('halsband');return}
    t.band=0;this.ab(t);g.fx.boom(p,1.6,g.w.night);sfx.boom(p.distanceTo(g.cam.position)+12,0);g.z.brocken(p,14,6,['#33363a','#6b6f75','#a02818'],.14);g.shake=Math.max(g.shake||0,.5);g.pk.plus(t.flug?1500:800,NAME[t.art]+' befreit','#8fe0a0');this.fertigt();this.A.fu.feind('monster');
    if(t.flug){t.befreit();this.A.fu.ruf('drachefrei')}else{t.post=null;t.team=t.kam=1;t.ziel=null;t.akt=null;t.drop();t.tu('bruell',1.5);t.hp=t.max;sfx.bruell(t.dCam,0,.9);t.heim=75;for(const k in t.sk)for(const q of t.sk[k].z.band||[])q.visible=true;this.A.fu.ruf('frei')}}
  fertigt(){this.fertig[this.A.k]=1;this.an=null;this.A.a.ui()}
  get name(){return this.an?NAME[this.an.art]:''}
  tick(dt){const A=this.A,g=this.g,P=g.pl;this.rot&&this.rot.color.setRGB(4+3*Math.sin(g.t*9),.3,.12);if(this.k!==A.k){this.k=A.k;this.t=0;if(this.an){this.ab(this.an);this.an=null}}
    const t=this.B?.E;if(t&&t.heim&&!t.frei&&!t.dead){t.heim-=dt;if(t.heim<=0){t.ank='heim';t.heim=0;t.at=0}}
    if(this.an){if(this.an.dead||this.an.frei){const tot=this.an.dead;this.ab(this.an);this.fertigt();if(tot)A.fu.ruf('monstertot')}return}
    if(this.fertig[A.k]||P.tot||g.sz?.stumm)return;const a=this.art(A.k);if(!a)return;this.t+=dt;const d=Math.hypot(A.ziel.x-P.p.x,A.ziel.z-P.p.z);if(a!=='drache'&&t&&!t.frei&&!t.dead&&!t.ank){t.ank='heim';t.at=0;t.heim=0}if(d<(a==='drache'?75:58)||this.t>45){if(this.spawn(a))A.a.ui();else this.t-=2}}
  // Balken oben im Bild
  balken(){const t=this.an;return t&&!t.ank?[this.name,t.band/t.bandM,t.flug?(t.ph==='schweb'?'Jetzt auf das rote Licht schießen!':t.ph==='liegt'?'Er liegt! Auf das Halsband schießen!':'Panzerfaust: Die Rakete findet ihn von selbst'):'Auf das rote Licht am Halsband schießen']:null}
}
