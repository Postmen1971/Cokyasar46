// Sturmangriff: großes Team gegen viele Gegner, Straßenzug um Straßenzug
import * as T from 'three';
import {Soldier} from './soldier.js';
import {clamp,lerp} from './world.js';
import {Wege} from './trupp.js';
import {Regie} from './ueberraschung.js';
import {Aufgaben} from './vielfalt.js';
import {Waechter} from './waechter.js';
import {Funk} from './funk.js';
import {Szene} from './szene.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.floor(Math.random()*a.length)];
const TEAM=['Wolf','Luchs','Bär','Falke','Fuchs','Dachs','Adler','Marder','Habicht'];
const g_=g=>g.pk.gestorben();
export class Angriff{
  constructor(g,api,handy){this.g=g;this.ali={get p(){return g.pl.p},eye(){const P=g.pl;return V(P.p.x,P.p.y+P.eyeH*.9,P.p.z)},spieler:1,dead:0};this.a=api;const w=g.w,m=g.m;this.wege=new Wege(w);this.handy=handy;this.leben=4;this.k=0;this.t=0;this.nt=6;this.weg_();
    this.nTeam=handy?6:9;this.cap=handy?11:18;const s0=this.start,r=this.richt(0);const P=g.pl;P.p.set(s0.x,w.floor(s0.x,s0.z,w.h(s0.x,s0.z)+.4),s0.z);P.yaw=r;P.pit=-.03;P.st=0;P.eyeH=1.66;this.sicher=s0;
    this.team=[];this.feinde=[];
    for(let i=0;i<this.nTeam;i++){const q=this.frei_(s0.x-Math.cos(r)*rnd(-3,5)+Math.sin(r)*(i-this.nTeam/2)*1.7,s0.z-Math.sin(r)*rnd(-3,5)-Math.cos(r)*(i-this.nTeam/2)*1.7);const s=new Soldier(g,q[0],q[1],{team:1,krieg:1,tint:m.winter?'#dfe6e6':'#767c63',waffe:pick(['sturm','sturm','mg','mp']),yaw:r});this.ein(s,1);s.name=TEAM[i];s.ton=(i%2?1.08:.82)+i*.013;s.held=i<(handy?3:4)?i+1:0;this.team.push(s)}
    for(let i=0;i<this.cap+(handy?3:6);i++){const s=new Soldier(g,0,0,{krieg:1,tint:pick(m.winter?['#8d8468','#7b7462']:['#a08a62','#8c7a5a','#94805e']),waffe:pick(m.truppe||['ak','ak','ak','mg','flinte'])});this.ein(s,0);s.frei=1;s.dead=99;s.root.visible=false;this.feinde.push(s)}
    this.vorrat=this.menge();for(let i=0;i<Math.min(this.cap,10);i++)this.nach(1);this.nahe=[];this.fu=new Funk(g,this,api.funk);this.regie=new Regie(g,this);this.wae=new Waechter(g,this);this.sze=new Szene(g,this,api.szene);this.auf=new Aufgaben(this,g)}
  platzda(x,z){let ok=1;this.g.w.cols.near(x,z,2,c=>{if(!c.off&&c.y1-this.g.w.h(x,z)>.3){const X=x-c.x,Z=z-c.z;if(c.r!==undefined?Math.hypot(X,Z)<c.r+1.1:Math.abs(X*c.c+Z*c.s)<c.w+1.1&&Math.abs(-X*c.s+Z*c.c)<c.d+1.1)ok=0}});return ok}
  // Kommt man zu Fuß hin?
  erreichbar(a,b){let r=null;this.wege.suche(a.x,a.z,b.x,b.z,(c,da)=>{r=da});for(let i=0;i<40&&r===null;i++)this.wege.tick(3000);if(r===null)this.wege.jobs.length=0;return!!r}
  ein(s,team){s.krieg=1;s.team=team;s.hp=s.max=team?3.2:s.pz||1;s.state='kampf';s.stand=0;s.lt=0;s.zz=Math.random()*.5;s.bahn=[];s.wt=Math.random()*2;s.sus=0;s.los=false;s.aimW=0;this.g.men.push(s)}
  menge(){return Math.round((this.handy?16:22)+this.k*2+this.g.m.lvl*2)}
  // Angriffsweg: entlang der Hauptstraße, sonst quer durch das Gelände
  weg_(){const w=this.g.w,n=this.g.m.st[0][1];let L;if(w.convoy?.p&&this.g.m.site==='goeppingen'){const W=this.g.m.weg,[ox,oz]=this.g.m.gp,p=W?w.convoy.p.filter(q=>q.x+ox>W[0]&&q.z+oz<W[1]):w.convoy.p.filter(q=>Math.hypot(q.x,q.z)<150);L=p;if(this.g.m.umkehr)L=[...p].reverse()}else{const s=w.spawn,l=Math.hypot(s.x,s.z),R=Math.min(l,95),a0=Math.atan2(s.z,s.x),bau=a=>{const q=[],c=Math.cos(a),z=Math.sin(a);for(let i=0;i<=20;i++)q.push({x:c*lerp(R,-62,i/20),z:z*lerp(R,-62,i/20)});return q};L=bau(a0);
      // Andere Himmelsrichtung, wenn der Weg dort frei ist
      for(const d of[rnd(.5,1.2),-rnd(.5,1.2),rnd(1.9,2.8),-rnd(1.9,2.8)].sort(()=>Math.random()-.5).slice(0,this.g.m.v?3:0)){const q=bau(a0+d),F=i=>{const[x,z]=this.frei_(q[i].x,q[i].z);return{x,z}},P=[F(0),F(6),F(13),F(20)];if(Math.max(...P.map(p=>Math.abs(w.h(p.x,p.z)-w.h(0,0))))<9&&this.erreichbar(P[0],P[1])&&this.erreichbar(P[1],P[2])&&this.erreichbar(P[2],P[3])){L=q;break}}}
    const len=[0];for(let i=1;i<L.length;i++)len.push(len[i-1]+Math.hypot(L[i].x-L[i-1].x,L[i].z-L[i-1].z));const G=len.at(-1),an=u=>{u*=G;let i=1;while(i<len.length-1&&len[i]<u)i++;const k=(u-len[i-1])/(len[i]-len[i-1]||1);return[lerp(L[i-1].x,L[i].x,k),lerp(L[i-1].z,L[i].z,k)]};const q=u=>{const[a,b]=an(u),[x,z]=this.frei_(a,b);return{x,z,y:w.floor(x,z,w.h(x,z)+.5)}};this.start=q(.02);this.punkte=[];for(let i=0;i<n;i++){const u=.24+.74*i/(n-1)+(i<n-1?rnd(-.05,.05):0);let p=q(u);
      // Oft liegt der Punkt abseits: im Hof, in einer Seitenstraße
      if(Math.random()<.6){const[x0,z0]=an(Math.max(0,u-.02)),[x1,z1]=an(Math.min(1,u+.02)),a=Math.atan2(z1-z0,x1-x0),s=Math.random()<.5?1:-1;for(const e of[s,-s]){const d=rnd(15,32),X=p.x-Math.sin(a)*d*e,Z=p.z+Math.cos(a)*d*e;if(Math.abs(X)>270||Math.abs(Z)>270)continue;const[x,z]=this.frei_(X,Z);if(Math.hypot(x-p.x,z-p.z)>10&&this.platzda(x,z)&&this.erreichbar(p,{x,z})){p={x,z,y:w.floor(x,z,w.h(x,z)+.5)};break}}}
      this.punkte.push({...p,n:'ABCDEF'[i],p:0,own:0})}}
  richt(i){const a=i?this.punkte[i-1]:this.start,b=this.punkte[i];return Math.atan2(b.z-a.z,b.x-a.x)}
  frei_(x,z,R=0){for(let i=0;i<40;i++){const r=R?rnd(2,R):i*.35,a=Math.random()*6.283,X=clamp(x+Math.cos(a)*r,-285,285),Z=clamp(z+Math.sin(a)*r,-285,285);if(this.wege.frei(this.wege.idx(X,Z)))return this.wege.punkt(this.wege.idx(X,Z))}return[x,z]}
  get ziel(){return this.punkte[Math.min(this.k,this.punkte.length-1)]}
  imBild(x,y,z){const c=this.g.cam.position,d=this.g.cdir;if(!d)return true;const X=x-c.x,Z=z-c.z,l=Math.hypot(X,Z)||1;if((X*d.x+Z*d.z)/l<this.g.ccos-.04)return false;return this.g.w.sees(c,V(x,y+1.4,z))}
  // Nachschub der Gegner: vorn, außer Sicht
  nach(erst){const s=this.feinde.find(q=>q.frei);if(!s||this.vorrat<=0)return false;const P=this.g.pl.p,Z=this.ziel,nx=this.punkte[this.k+1]||{x:Z.x+Math.cos(this.richt(this.k))*30,z:Z.z+Math.sin(this.richt(this.k))*30};for(let i=0;i<14;i++){const f=erst?rnd(-.1,.35):rnd(.25,1),[x,z]=this.frei_(lerp(Z.x,nx.x,f),lerp(Z.z,nx.z,f),erst?16:24),d=Math.hypot(x-P.x,z-P.z);if(d<(erst?26:30)||d>130)continue;const y=this.g.w.floor(x,z,this.g.w.h(x,z)+.45);if(!erst&&i<11&&this.imBild(x,y,z))continue;s.wieder(x,y,z,Math.atan2(P.z-z,P.x-x));s.hp=s.pz||1;s.frei=0;s.jagd=0;s.stand=erst?rnd(1,4):0;s.bahn=[];s.dest=null;s.ziel=null;s.sus=0;this.vorrat--;return true}return false}
  teamNach(s){const P=this.g.pl,a=P.yaw+Math.PI;for(let i=0;i<12;i++){const[x,z]=this.frei_(P.p.x+Math.cos(a+rnd(-.9,.9))*rnd(9,22),P.p.z+Math.sin(a+rnd(-.9,.9))*rnd(9,22));const y=this.g.w.floor(x,z,this.g.w.h(x,z)+.45);if(this.imBild(x,y,z)&&i<11)continue;s.wieder(x,y,z,P.yaw);s.hp=s.max;s.bahn=[];s.dest=null;s.ziel=null;s.stand=0;return}}
  // Wen nimmt ein Kämpfer aufs Korn?
  suche(s){const g=this.g,e=s.eye(),L=[];if(s.team){for(const q of [...this.feinde,...(this.regie?.hunde||[]),...(this.regie?.brut?.l||[]).filter(t=>!t.team&&!t.ank),...(this.regie?.brut?.fg||[]).filter(t=>!t.team&&t.p.y<60)])if(!q.dead)L.push([q.p.distanceTo(s.p)*(q===s.ziel?.7:1)+Math.random()*8,q])}else{for(const q of[...this.team,...(this.regie?.brut?.l||[]).filter(t=>t.team&&!t.ank)])if(!q.dead)L.push([q.p.distanceTo(s.p)*(q===s.ziel?.7:1)+Math.random()*8,q]);if(!g.over&&!g.pl.tot)L.push([g.pl.p.distanceTo(s.p)*(s.ziel===this.ali?.7:.95),this.ali])}L.sort((a,b)=>a[0]-b[0]);for(let i=0;i<Math.min(3,L.length);i++)if(L[i][0]<72-40*(this.regie?.st?.nebel.k||0)&&g.w.sees(e,L[i][1].eye()))return L[i][1];return null}
  krieger(s,dt){const g=this.g,w=g.w,P=g.pl;if(s.frei||s.seil)return;if(s.halt){s.dest=null;s.sp=0;s.aimOn=s.hcr>.5?0:1;s.kpit=0;s.cr=lerp(s.cr,s.hcr||0,Math.min(1,dt*6));if(s.hyaw!==undefined)s.turn(s.hyaw,dt*8);return}s.zz-=dt;if(s.zz<0){s.zz=rnd(.35,.7);s.ziel=this.suche(s);s.los=s.ziel===this.ali;s.sus=s.los?.5:0}if(s.ziel?.dead)s.ziel=null;const fern=s.held&&!P.tot&&Math.hypot(P.p.x-s.p.x,P.p.z-s.p.z)>19,t=fern&&s.stand<=0?null:s.ziel;
    if(t){const d=t.p.distanceTo(s.p),nk=s.id%4===0&&d<13;s.hz=(s.hz||0)-dt;if(d<2.2&&Math.abs(t.p.y-s.p.y)<1.4){this.hieb(s,t,dt);return}if(nk){s.stand=0;s.aimOn=0;s.cr=0;if(!s.dest||s.lt<=0){s.lt=.4;s.goTo(t.p.x,t.p.z,true)}s.lt-=dt;s.move(dt,5.6);return}const wu=nk?1.4:s.o.waffe==='flinte'?9:s.o.waffe==='mg'?24:15;
      if(s.stand>0){s.stand-=dt;s.dest=null;s.bahn=[];s.sp=0;s.turn(Math.atan2(t.p.z-s.p.z,t.p.x-s.p.x),dt*9);s.kpit=Math.atan2(t.p.y+1.1-s.p.y-1.4,d);s.cr=lerp(s.cr,s.id%3===0?.9:0,Math.min(1,dt*6));s.fire-=dt;if(s.fire<0&&s.aimW>.6)this.schiesse(s,t,d)}
      else if(s.lt<=0){// neuer Standort: vor, seitlich oder in Deckung
        const a=Math.atan2(t.p.z-s.p.z,t.p.x-s.p.x),v=d>wu?rnd(-.7,.7):rnd(1.1,1.9)*(Math.random()<.5?-1:1);let ok=0;for(let i=0;i<5&&!ok;i++){const r=rnd(4,d>30?14:8),x=s.p.x+Math.cos(a+v*(1-i*.15))*r,z=s.p.z+Math.sin(a+v*(1-i*.15))*r;if(this.wege.gerade(s.p.x,s.p.z,x,z)){s.goTo(x,z,true);s.lt=r/4.4+.2;ok=1}}if(!ok)s.stand=1.5}
      else{s.lt-=dt;s.cr=0;if(!s.dest||s.move(dt,4.6)||s.lt<=0){s.lt=0;s.dest=null;s.stand=rnd(1.4,s.o.waffe==='mg'?4.2:2.8);s.fire=rnd(.05,.35)}}
      s.aimOn=1;return}
    // Kein Gegner in Sicht: weiter vorrücken
    s.stand=0;s.lt=0;s.cr=0;s.wt-=dt;const Z=s.held&&!P.tot?this.neben(s):s.team?(this.k&&P.p.distanceTo(V(this.ziel.x,P.p.y,this.ziel.z))>70?P.p:this.ziel):(s.posten||(s.jagd||s.id%2?P.p:this.ziel));const d=Math.hypot(Z.x-s.p.x,Z.z-s.p.z);if(!s.dest&&s.bahn.length){const q=s.bahn.shift();s.goTo(q[0],q[1],true)}
    if(s.dest){const v=s.tries||0;s.move(dt,s.held?(s.p.distanceTo(P.p)>9?7:P.run?6.6:4.9):s.team&&s.p.distanceTo(P.p)>28?5.4:4.6);if((s.tries||0)>v&&s.tries>2){s.tries=0;s.dest=null;s.bahn=[];s.wt=0}}else s.sp=0;
    if(s.wt<=0&&!s.such&&(d>(s.held?2.5:6)||!s.dest)){s.wt=s.held?rnd(.9,1.6):rnd(4,7);const[x,z]=s.held?this.frei_(Z.x,Z.z):this.frei_(Z.x,Z.z,s.team?11:9);if(d>(s.held?2.5:5))s.such=this.wege.suche(s.p.x,s.p.z,x,z,b=>{s.such=null;s.bahn=b;s.dest=null})||null;else s.yaw+=rnd(-1,1)}s.aimOn=s.dest?0:1;s.kpit=0}
  // Platz eines Kameraden: im Blick, schräg vor oder neben Ali
  neben(s){const P=this.g.pl,i=s.held,a=P.yaw+[0,.62,-.66,1.25,-1.3][i],d=[0,6.5,7.5,4.5,5][i],Z=this.ziel,e=Math.hypot(Z.x-P.p.x,Z.z-P.p.z);return e<11?{x:Z.x+Math.cos(i*2.1)*6,z:Z.z+Math.sin(i*2.1)*6}:{x:P.p.x+Math.cos(a)*d,z:P.p.z+Math.sin(a)*d}}
  // Nahkampf: Stoß mit dem Gewehr
  hieb(s,t,dt){s.dest=null;s.bahn=[];s.sp=0;s.cr=0;s.aimOn=1;s.kpit=0;s.turn(Math.atan2(t.p.z-s.p.z,t.p.x-s.p.x),dt*12);if(s.hz>0)return;if(t===this.ali&&this.sze.zwei(s))return;s.hz=rnd(.9,1.5);s.schlag=.45;const g=this.g,d=V(t.p.x-s.p.x,0,t.p.z-s.p.z).normalize();setTimeout(()=>{if(g.over||s.dead||t.p.distanceTo(s.p)>2.7)return;if(t===this.ali)this.a.stoss(s,d);else if(!t.dead){if(!s.team)t.hp-=1.2;else t.byAlly=1;if(s.team?Math.random()<.7:t.hp<=0){t.hp=.1;t.hit('rumpf',d,4)}this.a.klang(t.p)}},170)}
  schiesse(s,t,d){const mg=s.o.waffe==='mg',fl=s.o.waffe==='flinte';s.burst=(s.burst||0)+1;const n=mg?9:fl?1:4;s.fire=s.burst%n?(mg?.085:.105):rnd(.5,fl?1.4:1.1);if(t===this.ali){const P=this.g.pl;this.druck=(this.druck||0)+1;const voll=this.nahe.indexOf(s)<3,p=clamp(.42-d/200,.05,.36)*(P.rutsch>0?.25:P.moving>1?.45:P.moving>.4?.7:1)*(voll?1:.3)*this.g.hard;this.a.enemyShot(s,P,p,fl?15:7+this.g.m.lvl)}else this.a.npcShot(s,t,s.team?clamp(.12-d/600,.03,.1):clamp(.13-d/500,.03,.11))}
  sag(t,s){this.a.radio(t,0,s||pick(this.team.filter(q=>!q.dead))||undefined);this.ruhe=rnd(7,13)}
  sag2(k){this.a.radio({heli:'Achtung, Hubschrauber! Der setzt Verstärkung ab!',hund:'Vorsicht, Wachhunde!',ab:'Hubschrauber abgeschossen! Sauber, Ali!'}[k],1,pick(this.team.filter(q=>!q.dead))||this.team[0]);this.ruhe=rnd(6,10)}
  gefallen(){const P=this.g.pl;if(P.tot)return true;const ph=this.regie.brut?.ph;if(ph?.frei&&!this.phx&&this.k>0){this.phx=1;this.rett=1;P.tot=7;P.trig=0;P.sc=P.ad=P.bin=0;ph.rette();return true}if(this.leben<=1){this.leben=0;return false}this.leben--;g_(this.g);P.tot=2.4;P.trig=0;P.sc=P.ad=P.bin=0;this.a.radio('Ali ist getroffen! Gebt ihm Deckung!',1,this.team[0]);this.a.ui();return true}
  // Vom Phönix gerettet: Ali steht an Ort und Stelle wieder auf
  wieder_(){const P=this.g.pl;this.rett=0;P.tot=0;P.hp=100;P.hurt=0;P.schutz=5;P.mag=this.g.rf.mag;this.fu.ruf('phoenix');this.a.ui()}
  aufstehen(){if(this.rett){this.wieder_();return}const g=this.g,P=g.pl,q=this.sicher,[x,z]=this.frei_(q.x,q.z);P.p.set(x,g.w.floor(x,z,g.w.h(x,z)+.4),z);P.v.set(0,0,0);P.hp=100;P.tot=0;P.schutz=3;P.yaw=Math.atan2(this.ziel.z-z,this.ziel.x-x);P.pit=0;P.mag=g.rf.mag;P.rel=0;P.hurt=0;P.gran=Math.max(P.gran,3);this.a.ui()}
  genommen(){const Z=this.ziel,g=this.g;Z.own=1;Z.p=1;this.sicher=Z;g.pl.gran=Math.min(6,g.pl.gran+3);g.pl.rak=Math.min(8,g.pl.rak+2);g.pk.plus(500,'Punkt '+Z.n);g.pl.hp=100;this.a.jubel();this.fu.kapitel();this.k++;g.prog=this.k;if(this.k>=this.punkte.length){this.a.sieg();return}this.vorrat=this.menge();this.nt=1.5;this.a.radio(pick([`Punkt ${Z.n} gehört uns! Weiter zu ${this.ziel.n}!`,`${Z.n} ist sicher. Alle Mann vor zu ${this.ziel.n}!`,`Sehr gut, Ali! Auf zu Punkt ${this.ziel.n}!`]),1,this.team[0]);for(const s of this.team){s.wt=Math.random();s.bahn=[];s.dest=null}this.a.ui()}
  tick(dt){const g=this.g,P=g.pl;this.t+=dt;this.wege.tick(this.handy?500:900);const c=g.cam.position;this.nz=(this.nz||0)-dt;if(this.nz<0){this.nz=.25;const L=g.men.filter(s=>!s.frei).sort((a,b)=>a.p.distanceToSquared(c)-b.p.distanceToSquared(c));L.forEach((s,i)=>s.fein=i<(this.handy?4:11));this.nahe=this.feinde.filter(s=>!s.dead&&s.los).sort((a,b)=>a.p.distanceToSquared(P.p)-b.p.distanceToSquared(P.p))}
    this.nahe??=[];this.regie.tick(dt);if(!g.over){this.wae.tick(dt);this.fu.tick(dt)}if(P.schutz>0)P.schutz-=dt;if(P.tot){P.tot-=dt;if(P.tot<=0)this.aufstehen();}if(g.over)return;
    let leb=0;for(const s of this.feinde){if(s.dead&&!s.frei&&s.dead>7){s.frei=1;s.root.visible=false}if(!s.dead)leb++}for(const s of this.team)if(s.dead>7)this.teamNach(s);
    this.nt-=dt;if(this.nt<0&&leb<this.cap){this.nt=this.nach()?rnd(.5,1.5):.4}
    // Punkt einnehmen
    const Z=this.ziel,dA=Math.hypot(P.p.x-Z.x,P.p.z-Z.z),da=dA<15&&!P.tot,tm=this.team.filter(s=>!s.dead&&Math.hypot(s.p.x-Z.x,s.p.z-Z.z)<15).length,fe=this.feinde.filter(s=>!s.dead&&Math.hypot(s.p.x-Z.x,s.p.z-Z.z)<15).length;this.da=da;this.streit=fe>0;let v=(da?1/11:0)+(tm>1&&dA<70?1/30:0);if(this.wae.an)v=0;if(fe)v*=fe>tm+(da?2:0)?0:.35;else if(!da&&!tm&&Z.p>0)v=-.02;const er=this.auf.tick(dt);if(er===null){Z.p=clamp(Z.p+v*dt,0,1);if(Z.p>=1&&!this.wae.an&&this.auf.voll()){this.genommen();return}}else{this.streit=fe>0;if(er&&!this.wae.an){this.genommen();return}}
  }
}
