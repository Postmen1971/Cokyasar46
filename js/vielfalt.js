// Vielfalt: jeder Start läuft anders ab. Tageszeit, Wetter, Stellungen, Angriffsweg, Aufgaben je Punkt und Überraschungen werden neu gemischt.
import * as T from 'three';
import {Soldier} from './soldier.js';
import {Site,Builder} from './build.js';
import {fahrzeug,blMat} from './blender.js';
import {clamp,lerp} from './world.js';
import {sfx} from './sound.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],misch=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const LICHT={clear:'klarer Tag',day:'heller Tag',dawn:'früher Morgen',dusk:'Abenddämmerung',overcast:'bedeckter Himmel',night:'Nacht'},WETTER={nebel:'Nebel',regen:'Regen',sturm:'Gewitter',schnee:'Schneefall',sand:'Sandsturm'};
const TRUPPE=[['gemischte Truppen',['ak','ak','ak','mg','flinte']],['Stoßtrupps mit Flinten',['flinte','flinte','ak']],['viele Maschinengewehre',['mg','mg','ak','ak']],['Sturmtruppen',['sturm','ak','mp']]];
export const ARTEN=['halten','sprengen','chef','papiere','geisel','gegen'];
// Eine neue Fassung des Einsatzes würfeln, nie zweimal hintereinander dieselbe
export function variante(m,save){const alt=save.lage?.[m.id]||{},fest=/Nacht|Dämmerung|dämmerung|Morgen|[Nn]ebel|neblig|Regen|Gewitter|[Ss]turm zieht|Sandsturm|Schneef|dunkel|Licht/.test(m.brief)&&!m.angriff;let L;
  if(m.winter)L=[['dusk','schnee'],['overcast','schnee'],['dawn','schnee'],['dusk','']];else if(m.angriff&&m.weather==='regen')L=[['overcast','regen'],['dusk','regen'],['overcast','sturm'],['night','regen']];
  else if(fest||m.weather||m.sky==='night')L=[[m.sky,m.weather]];else if(m.biome==='wueste')L=[['day',''],['clear',''],['dusk',''],['dawn',''],...(m.angriff?[['dusk','sand']]:[])];
  else L=[['clear',''],['day',''],['dusk',''],['dawn',''],['overcast',''],['overcast','regen'],['dawn','nebel'],...(m.angriff?[['night','']]:[])];
  let k=L.findIndex(q=>q[0]===alt.s&&q[1]===alt.w);if(k>=0&&L.length>1)L=L.filter((_,i)=>i!==k);const[sky,weather]=pick(L);let v=Math.random()*4|0;if(v===alt.v)v=(v+1+(Math.random()*3|0))%4;
  const o={...m,sky,weather,v,st:m.st.map(q=>[...q])};if(m.site!=='goeppingen')o.seed=m.seed+v*1000;o.sun=(m.sun||0)+(m.biome==='goeppingen'?0:v*1.3);
  const H=[LICHT[sky]+(weather?' mit '+WETTER[weather]:'')];
  if(m.angriff){const t=TRUPPE[(alt.t===undefined?Math.random()*4|0:(alt.t+1+(Math.random()*3|0))%4)];o.truppe=t[1];o.tr=TRUPPE.indexOf(t);H.push(t[0]);if(m.gp&&!m.weg){o.umkehr=Math.random()<.5?1:0;if(alt.u!==undefined&&Math.random()<.5)o.umkehr=alt.u?0:1}
    // Aufgaben: nie zweimal dieselbe hintereinander, immer bunt gemischt
    const n=m.st[0][1],A=[];let D=[];while(A.length<n){if(!D.length)D=misch(ARTEN);const q=D.pop();if(q===A.at(-1)||!A.length&&q===alt.a)D.unshift(q);else A.push(q)}o.arten=A}
  else{o.n=Math.max(3,m.n+(m.n?(Math.random()*4|0)-1:0));if(!m.n)o.n=0;const k=m.st.map(q=>q[0]),O=['praezision','unverletzt','zeit'];if(!k.some(q=>/protect|convoy|clear|sabotage|mast/.test(q)))O.push('leise');if(m.n>5)O.push('kopf');o.opt=pick(/kein Schuss/.test(m.brief)?['zeit','leise']:O.filter(q=>q!==alt.o));H.push('neue Stellungen')}
  o.heute=H.join(', ');(save.lage??={})[m.id]={s:sky,w:weather,v,t:o.tr,u:o.umkehr,a:o.arten?.[0],o:o.opt};return o}
// Nebel zieht auf und wieder ab
export class Nebel{constructor(w){this.w=w;this.k=0;this.t=0;this.d=w.scene.fog.density;this.hz=w.dome?.material.uniforms.k;this.h0=this.hz?.value}
  an(t){this.t=t}tick(dt){const z=this.t>0?1:0;this.t-=dt;if(!z&&this.k<=0)return;this.k=clamp(this.k+(z?dt/5:-dt/8),0,1);const k=this.k*this.k*(3-2*this.k);this.w.scene.fog.density=lerp(this.d,Math.max(this.d,1.25/62),k);if(this.hz)this.hz.value=lerp(this.h0,Math.max(this.h0,1.1),k)}}
/* ---- Aufgaben an den Punkten im Sturmangriff ---- */
const TITEL={halten:'einnehmen',sprengen:'Munition sprengen',chef:'Anführer ausschalten',papiere:'Unterlagen holen',geisel:'Gefangenen befreien',gegen:'einnehmen und halten'};
const SAG={sprengen:'Hier lagert ihre Munition. Jag sie in die Luft, Ali!',chef:'Ihr Anführer ist hier. Schalt ihn aus, Ali!',papiere:'Hier liegen ihre Pläne. Hol sie dir, Ali!',geisel:'Sie halten hier einen von uns gefangen. Hol ihn raus, Ali!'};
export class Aufgaben{
  constructor(A,g){this.A=A;this.g=g;const w=g.w,L=g.m.arten||[];A.punkte.forEach((Z,i)=>{Z.art=L[i]||'halten';const ort=(R0,R1)=>{for(let k=0;k<30;k++){const a=rnd(0,6.283),d=rnd(R0,R1),[x,z]=A.frei_(Z.x+Math.cos(a)*d,Z.z+Math.sin(a)*d);if(Math.hypot(x-Z.x,z-Z.z)<R1+3&&A.platzda(x,z))return[x,z]}return[Z.x,Z.z]};
    if(Z.art==='sprengen'){Z.b=[];for(let k=0;k<3;k++){let p=ort(3,11);for(let q=0;q<12&&Z.b.some(b=>Math.hypot(b.x-p[0],b.z-p[1])<6);q++)p=ort(3,13);Z.b.push(this.lager(p[0],p[1]))}}
    else if(Z.art==='chef'){const s=new Soldier(g,Z.x,Z.z,{hvt:1,krieg:1,waffe:'ak',tint:'#4a4438'});A.ein(s,0);s.posten=Z;s.hp=s.max=3.4;s.dead=99;s.frei=1;s.root.visible=false;Z.s=s}
    else if(Z.art==='papiere'){const p=ort(1,7),y=w.floor(p[0],p[1],w.h(p[0],p[1])+.5),b=new Builder,F=(u,h,v)=>[u,h,v];b.box('wood',F,-.5,.5,0,.72,-.35,.35,'#7a6a4e');for(const e of[-.52,.46])b.box('wood',F,e,e+.06,0,.76,-.37,.37,'#5f513b');const G=new T.Group;b.flush(G);G.position.set(p[0],y,p[1]);w.scene.add(G);const f=new T.Mesh(new T.BoxGeometry(.34,.05,.26),new T.MeshStandardMaterial({color:'#c89a50',roughness:.8,emissive:'#4a3008'}));f.position.set(p[0],y+.76,p[1]);f.castShadow=true;w.scene.add(f);w.addBox(p[0],p[1],0,1,.7,y,y+.74,'holz');Z.i={f,p:f.position,got:0}}
    else if(Z.art==='geisel'){const p=ort(1,7),s=new Soldier(g,p[0],p[1],{unarmed:1,team:1,bound:1,tint:'#b9b4a4'});g.men.push(s);Z.h=s;s.hp=9}})}
  lager(x,z){const w=this.g.w,y=w.floor(x,z,w.h(x,z)+.5),b=new Builder,F=(u,h,v)=>[u,h,v],a=rnd(0,6);for(const[u,v,s,h]of[[-.45,0,.8,0],[.42,.12,.8,0],[0,.02,.7,.8]]){const c=s/2;b.box('wood',F,u-c,u+c,h,h+s,v-c,v+c,'#6f7350');for(const e of[h+.06,h+s-.14])b.box('wood',F,u-c-.02,u+c+.02,e,e+.08,v-c-.02,v+c+.02,'#4b4e36');b.box('paint',F,u-.2,u+.2,h+s*.35,h+s*.62,v-c-.025,v+c+.025,'#c9a227')}for(const u of[-.3,.35])b.cyl('metal',F,u,0,.85,.27,.86,'#a3392a',{n:16});const G=new T.Group;b.flush(G);G.position.set(x,y,z);G.rotation.y=a;w.scene.add(G);const B=w.addCyl(x,z,.95,y,y+1.5,'holz'),o={g:G,x,y:y+.7,z,hp:1.5,r:8,b:B,kind:'Munition'};B.boom=o;w.S.boom.push(o);return o}
  get Z(){return this.A.ziel}
  titel(){const Z=this.Z,W=this.A.wae?.an;if(W)return`Punkt ${Z.n}: ${W.flug?'Drachen':W.art==='stein'?'Steinriesen':W.art==='horn'?'Dämon':'Troll'} befreien`;if(Z.art==='sprengen')return`Punkt ${Z.n}: ${TITEL.sprengen} ${Z.b.filter(b=>b.dead).length}/3`;if(Z.art==='gegen'&&Z.halt)return`Punkt ${Z.n} halten!`;return['halten','gegen'].includes(Z.art)?`Punkt ${Z.n} ${TITEL[Z.art]}`:`Punkt ${Z.n}: ${TITEL[Z.art]}`}
  // Wird gerufen, sobald ein Punkt das neue Ziel ist
  neu(){const g=this.g,Z=this.Z,A=this.A;this.an=Z;this.t=0;g.intel=null;if(g.host&&g.host!==Z.h){const h=g.host;g.men=g.men.filter(m=>m!==h);g.w.scene.remove(h.root)}g.host=null;if(Z.i)g.intel=Z.i;if(Z.h)g.host=Z.h;if(Z.s){const s=Z.s;s.wieder(Z.x,Z.y,Z.z,A.richt(A.k)+Math.PI);s.hp=3.4;s.frei=0;s.bahn=[];s.dest=null;s.ziel=null;s.stand=2}if(SAG[Z.art])setTimeout(()=>{if(!g.over&&this.an===Z)A.a.radio(SAG[Z.art],0,pick(A.team.filter(q=>!q.dead))||A.team[0])},A.k?2600:5200);A.a.ui()}
  // true = Punkt ist gewonnen
  tick(dt){const A=this.A,g=this.g,Z=this.Z,P=g.pl;if(this.an!==Z)this.neu();const d=Math.hypot(P.p.x-Z.x,P.p.z-Z.z);if(d<40)this.t+=dt;
    if(Z.art==='sprengen'){const n=Z.b.filter(b=>b.dead).length;if(n!==Z.nb){Z.nb=n;if(n)g.pk.plus(150,'Munition');A.a.ui()}
      // Hängt es, hilft das Team
      if(this.t>70){this.t=45;const b=Z.b.find(b=>!b.dead&&Math.hypot(b.x-P.p.x,b.z-P.p.z)>11);if(b)A.a.sprenge(b)}return n>=3}
    if(Z.art==='chef')return!!Z.s.dead;if(Z.art==='papiere')return!!Z.i.got;if(Z.art==='geisel')return!!(Z.h.free||Z.h.dead);
    if(Z.art==='gegen'&&Z.halt){if(d<32&&!P.tot){const a=Math.ceil(Z.halt);Z.halt-=dt;if(Math.ceil(Z.halt)!==a)A.a.ui()}if(Z.halt<=0){A.a.radio('Stellung gehalten! Starke Leistung!',0,A.team[0]);g.pk.plus(400,'Stellung gehalten');return true}return false}return null}
  // Punkt ist eingenommen: beim Gegenangriff geht es jetzt erst richtig los
  voll(){const Z=this.Z;if(Z.art==='gegen'&&!Z.halt){Z.halt=30;this.A.vorrat+=this.A.handy?16:24;this.A.nt=.2;this.A.a.radio('Gegenangriff! Haltet die Stellung!',1,this.A.team[0]);this.A.a.ui();return false}return true}
}
const A_=S=>S.A.wae?.an?.flug;
/* ---- Überraschungen: gemischter Stapel, keine kommt zweimal, bevor alle dran waren ---- */
const ringG=new T.RingGeometry(.86,1,40).rotateX(-Math.PI/2);let ringM=null;
export class Stapel{
  constructor(g,A,R){this.g=g;this.A=A;this.R=R;this.t=rnd(13,26);this.D=[];this.nebel=new Nebel(g.w);this.stufe=0;
    if(g.w.convoy?.p){const v=fahrzeug('panzer');if(v){v.visible=false;g.w.scene.add(v);this.v=v}}
    const b=new Builder,F=(u,h,w)=>[u,h,w];b.box('wood',F,-.7,.7,0,1.05,-.55,.55,'#7d6a48');for(const e of[.05,.86])b.box('wood',F,-.74,.74,e,e+.12,-.59,.59,'#55482f');b.box('paint',F,-.18,.18,.28,.80,-.575,.575,'#d8d5c6');b.box('paint',F,-.34,.34,.45,.63,-.58,.58,'#2f8a4a');this.kiste=new T.Group;b.flush(this.kiste);const s=this.schirm=new T.Mesh(new T.SphereGeometry(2.6,20,8,0,6.283,0,1.25),new T.MeshStandardMaterial({color:'#9aa37c',roughness:1,side:T.DoubleSide}));s.position.y=3.6;s.castShadow=true;this.kiste.add(s);this.kiste.visible=false;g.w.scene.add(this.kiste)}
  sag(t){const A=this.A;A.a.radio(t,1,pick(A.team.filter(q=>!q.dead))||A.team[0]);A.ruhe=rnd(6,10)}
  tick(dt){const g=this.g,P=g.pl;this.nebel.tick(dt);this.panzerTick(dt);this.kisteTick(dt);if(g.over||P.tot)return;if(this.ant&&(this.ant[0]-=dt)<0){if(this.R.brut.komm(this.ant[1]))this.ant=null;else if(this.ant[0]<-12)this.ant=null;else this.ant[0]=Math.min(this.ant[0],-.01)}if(this.ph&&(this.ph-=dt)<=0){this.ph=0;this.R.brut.fliegt('phoenix')}this.t-=dt;if(g.sz||A_(this))return;if(this.t>0)return;if(!this.D.length){this.D=misch(['hund','heli','artillerie','panzer','hinterhalt','nebel','kiste','orks','haus','flieger','haus']);if(this.D.at(-1)===this.letzte)this.D.reverse()}
    const k=this.D.pop();if(k===this.letzte){this.t=.5;return}let ok=false;try{ok=this['ev_'+k]()}catch(e){console.error(e)}if(ok){this.letzte=k;(this.log??=[]).push(k);this.t=rnd(20,38)}else{this.fe=(this.fe||0)+1;if(this.fe<3)this.D.splice(Math.max(0,this.D.length-2),0,k);else this.fe=0;this.t=2}}
  // Erst sie, dann wir, oder umgekehrt
  ev_monster(){const b=this.R.brut;if(!b?.l.length)return false;const t=Math.random()<.35&&!b.lebt(1)?1:0;if(!t&&b.lebt(0)&&!b.E2)return false;if(!b.komm(t))return false;this.ant=b.lebt(1-t)||Math.random()<.2?null:[rnd(5,12),1-t];return true}
  ev_orks(){return!!this.R.brut?.orks&&!this.R.brut.orks.some(o=>!o.frei)&&this.R.brut.trupp_()}
  // Vor Ali schlägt eine Rakete in ein Haus ein
  ev_haus(){const g=this.g,P=g.pl,A=this.A;if((this.hn||0)>3)return false;let b=null,bd=62;for(const o of g.w.dinge||[]){if(o.art!=='haus'||o.tot||o.fest)continue;const d=Math.hypot(o.x-P.p.x,o.z-P.p.z),a=Math.abs(((Math.atan2(o.z-P.p.z,o.x-P.p.x)-P.yaw+Math.PI)%6.2832+6.2832)%6.2832-Math.PI);if(d<22||d>bd||a>.55||Math.hypot(o.x-A.ziel.x,o.z-A.ziel.z)<14||g.z.abstand(o,P.p)<13)continue;b=o;bd=d}if(!b)return false;this.hn=(this.hn||0)+1;const p=V(b.x,g.w.h(b.x,b.z)+3,b.z);sfx.pfeif(18,0);setTimeout(()=>{if(g.over)return;A.a.schlag(p,2.1);g.z.kaputt(b,P.p.clone(),1);g.shake=1;A.a.dreck(.5);setTimeout(()=>A.fu.ruf('haus',5),900)},850);return true}
  // Eigene Jets räumen die Straße vor Ali
  ev_flieger(){const g=this.g,P=g.pl,A=this.A;if(!g.stm?.jet||g.stm.jet.visible)return false;A.fu.ruf('flieger',5);g.stm.tj=0;const a=Math.atan2(A.ziel.z-P.p.z,A.ziel.x-P.p.x),q=rnd(-.5,.5);for(let i=0;i<7;i++){const d=30+i*6.5,x=clamp(P.p.x+Math.cos(a)*d-Math.sin(a)*(q*16+rnd(-3,3)),-290,290),z=clamp(P.p.z+Math.sin(a)*d+Math.cos(a)*(q*16+rnd(-3,3)),-290,290);g.gr_.push({p:V(x,g.w.h(x,z)+.2,z),t:3.7+i*.16})}return true}
  ev_drache(){const b=this.R.brut;if(!b?.fliegt||!b.fliegt('drache'))return false;if(Math.random()<.4)this.ph=rnd(14,24);return true}
  ev_phoenix(){return!!this.R.brut?.fliegt?.('phoenix')}
  ev_hund(){return this.R.hunde_()}
  ev_heli(){return this.R.heli_()}
  ev_artillerie(){const g=this.g,P=g.pl.p,w=g.w,n=w.q>1?9:7;this.sag('Achtung, Artillerie! Raus aus der Straße!');ringM??=new T.MeshBasicMaterial({color:new T.Color(4,.5,.2),transparent:true,opacity:.7,depthWrite:false,blending:T.AdditiveBlending});const v=g.pl.v;for(let i=0;i<n;i++){const a=rnd(0,6.283),d=i<2?rnd(9,14):rnd(3,19),x=clamp(P.x+v.x*1.2+Math.cos(a)*d,-290,290),z=clamp(P.z+v.z*1.2+Math.sin(a)*d,-290,290),p=V(x,w.h(x,z)+.15,z),m=new T.Mesh(ringG,ringM);m.scale.setScalar(5.5);m.position.copy(p).y+=.2;w.scene.add(m);g.gr_.push({p,t:2.6+i*.55+rnd(0,.25),feind:1,m})}return true}
  ev_hinterhalt(){const A=this.A,g=this.g,P=g.pl,L=A.feinde.filter(q=>q.frei).slice(0,A.handy?4:6);if(L.length<3)return false;let n=0;const a0=P.yaw+Math.PI+rnd(-.7,.7);for(const s of L)for(let i=0;i<14;i++){const a=a0+rnd(-.5,.5),d=rnd(24,42),[x,z]=A.frei_(P.p.x+Math.cos(a)*d,P.p.z+Math.sin(a)*d),y=g.w.floor(x,z,g.w.h(x,z)+.45);if(Math.hypot(x-P.p.x,z-P.p.z)<19||i<11&&A.imBild(x,y,z))continue;s.wieder(x,y,z,Math.atan2(P.p.z-z,P.p.x-x));s.hp=s.pz||1;s.frei=0;s.stand=0;s.bahn=[];s.dest=null;s.ziel=null;s.jagd=1;n++;break}if(n)this.sag('Hinterhalt! Sie kommen von hinten!');return n>0}
  ev_nebel(){if(this.g.m.weather==='nebel')return false;this.nebel.an(rnd(24,36));this.sag('Sie werfen Nebel! Augen auf!');return true}
  ev_panzer(){const v=this.v,g=this.g,A=this.A;if(!v||this.pz&&!this.pz.dead)return false;if(this.pz)return false;const L=g.w.convoy.p,P=g.pl.p;let k=0,bd=1e9;L.forEach((q,i)=>{const d=Math.hypot(q.x-P.x,q.z-P.z);if(d<bd){bd=d;k=i}});if(bd>26)return false;const Z=A.ziel,e=Math.hypot(L[Math.min(k+4,L.length-1)].x-Z.x,L[Math.min(k+4,L.length-1)].z-Z.z)<Math.hypot(L[Math.max(k-4,0)].x-Z.x,L[Math.max(k-4,0)].z-Z.z)?1:-1;let i=k,len=0;while(L[i+e]&&len<115){len+=Math.hypot(L[i+e].x-L[i].x,L[i+e].z-L[i].z);i+=e;if(Math.abs(L[i].x)>300||Math.abs(L[i].z)>300)break}if(len<55)return false;
    const a=Math.atan2(L[i-e].z-L[i].z,L[i-e].x-L[i].x);this.pz={v,U:v.userData,a,hp:4,panzer:1,i,e:-e,u:0,sp:0,t:0,fz:3,n:0,dead:0};v.visible=true;v.position.set(L[i].x,L[i].y+.1,L[i].z);g.truck.push(this.pz);g.pl.rak=Math.max(g.pl.rak,2);this.sag('Panzerwagen! Nimm die Panzerfaust, Ali!');return true}
  panzerTick(dt){const t=this.pz;if(!t||t.dead)return;const g=this.g,A=this.A,L=g.w.convoy.p,P=g.pl,w=g.w;t.t+=dt;const q=L[t.i+t.e],p=t.v.position,d=Math.hypot(P.p.x-p.x,P.p.z-p.z);let soll=q?t.t>75?0:5.5:0;if(d<20)soll=0;const vx=Math.cos(t.a),vz=Math.sin(t.a);for(const s of g.men)if(!s.dead&&!s.frei){const x=s.p.x-p.x,z=s.p.z-p.z,u=x*vx+z*vz;if(u>2&&u<9&&Math.abs(-x*vz+z*vx)<2.2){if(s.team)soll=Math.min(soll,1.2);}}
    t.sp=lerp(t.sp,soll,1-Math.exp(-dt*1.5));if(q){const dx=q.x-p.x,dz=q.z-p.z,l=Math.hypot(dx,dz);if(l<1.2)t.i+=t.e;else{const a=Math.atan2(dz,dx);t.a+=(((a-t.a+Math.PI)%6.2832+6.2832)%6.2832-Math.PI)*Math.min(1,dt*2);p.x+=Math.cos(t.a)*t.sp*dt;p.z+=Math.sin(t.a)*t.sp*dt}}
    const c=Math.cos(t.a),s=Math.sin(t.a),f=w.h(p.x+c*2.4,p.z+s*2.4),r=w.h(p.x-c*2.4,p.z-s*2.4);p.y=(f+r)/2+.1;t.v.rotation.set(0,-t.a,Math.atan2(f-r,4.8),'YXZ');for(const[q,R]of t.U.rad)q.rotation.z-=t.sp*dt/R;
    // Platz machen: wer im Weg steht, wird zur Seite geschoben
    for(const q of[P,...g.men])if(!q.dead&&!q.frei){const x=q.p.x-p.x,z=q.p.z-p.z,u=x*c+z*s,v=-x*s+z*c,W=1.75-Math.abs(v);if(Math.abs(u)<4&&W>0&&q.p.y<p.y+2){const e=v<0?-1:1;q.p.x-=s*e*W;q.p.z+=c*e*W}}
    t.fz-=dt;if(t.fz<0&&d<85&&!P.tot){if(t.n<=0){t.n=10;t.fz=rnd(1.6,2.8);return}t.n--;t.fz=.1;const m=V(p.x+c*1.2,p.y+2.5,p.z+s*1.2);A.a.bord({rec:0,p,muzzle:()=>m.clone()},P,clamp(.2-d/600,.05,.16)*(P.moving>.9?.6:1))}}
  ev_kiste(){const A=this.A,g=this.g,P=g.pl;if(this.kz)return false;for(let i=0;i<20;i++){const a=A.richt(A.k)+rnd(-1.2,1.2),d=rnd(13,24),[x,z]=A.frei_(P.p.x+Math.cos(a)*d,P.p.z+Math.sin(a)*d);if(!A.platzda(x,z)||g.w.floor(x,z,40)>g.w.h(x,z)+.6)continue;this.kz={x,z,y:g.w.h(x,z),h:42};this.kiste.visible=this.schirm.visible=true;this.sag('Ali, eine Versorgungskiste kommt runter. Hol sie dir!');return true}return false}
  kisteTick(dt){const k=this.kz;if(!k)return;const g=this.g,P=g.pl,K=this.kiste;if(k.h>0){k.h=Math.max(0,k.h-dt*6.5);K.rotation.z=Math.sin(k.h*.6)*.1*Math.min(1,k.h/6);if(!k.h){this.schirm.visible=false;sfx.hit(V(k.x,k.y,k.z).distanceTo(g.cam.position),0,'holz');K.rotation.z=0}}K.position.set(k.x,k.y+k.h,k.z);K.rotation.y=k.x+k.h*.06;k.p=K.position;if(k.h<1&&!P.tot&&Math.hypot(P.p.x-k.x,P.p.z-k.z)<2.4){this.kz=null;K.visible=false;P.hp=100;P.gran=Math.min(8,P.gran+3);P.rak=Math.min(8,P.rak+3);if(g.h)g.h.heil=1;g.pk.plus(300,'Versorgung');sfx.heil();this.A.a.jubel()}}
}
/* ---- Wendungen in den Scharfschützen-Einsätzen ---- */
export class Wendung{
  constructor(g,api){this.g=g;this.a=api;const m=g.m,still=/kein Schuss/.test(m.brief),k=m.st.map(q=>q[0]);this.nebel=new Nebel(g.w);this.t=rnd(32,70);this.D=misch(still?['nebel']:k.includes('protect')?['nebel']:['nebel','streife','streife']);this.zusatz=!still&&Math.random()<.72}
  // Vor dem Rückzug kommt oft noch ein neuer Befehl
  vorAbzug(){if(!this.zusatz)return null;this.zusatz=0;const g=this.g,S=g.w.S,k=g.m.st.map(q=>q[0]),L=[];if(!k.includes('intel')&&S.intel.length)L.push('intel');if(!k.includes('sabotage')&&S.boom.some(b=>b!==S.mast&&!b.dead&&!b.fall))L.push('sabotage');if(!k.includes('hvt')&&S.post.length>3)L.push('hvt');if(!k.includes('clear')&&g.men.filter(q=>!q.team&&!q.dead).length>2&&g.men.filter(q=>!q.team&&!q.dead).length<7)L.push('clear');const q=L.length?pick(L):null;if(!q)return null;this.a[q]?.();this.a.funk({intel:'Planänderung, Ali: Sichern Sie vor dem Rückzug noch die Unterlagen.',sabotage:'Planänderung, Ali: Zerstören Sie noch ein Treibstofflager.',hvt:'Neue Lage, Ali: Ein Befehlshaber ist eingetroffen. Schalten Sie ihn aus!',clear:'Planänderung, Ali: Es darf keiner entkommen. Schalten Sie alle aus!'}[q]);return[q,1,1]}
  tick(dt){this.nebel.tick(dt);if(this.g.over||!this.D.length)return;this.t-=dt;if(this.t>0)return;this.t=rnd(45,80);const k=this.D.pop();if(k==='nebel'){if(this.g.m.weather)return;this.nebel.an(rnd(30,50));this.a.funk('Nebel zieht auf. Nutzen Sie ihn, Ali.')}else if(this.a.streife())this.a.funk('Achtung, Ali! Der Gegner schickt Verstärkung.')}
}
