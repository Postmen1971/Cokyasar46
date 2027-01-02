// Wer sagt was und wann: Gespräche, Zurufe, Gegner und Lautsprecher. Nichts wiederholt sich, solange es noch Ungehörtes gibt.
import {WER,KAPITEL,RUHE,RUF,FEIND,VOSS} from './drehbuch.js';
import {zuruf} from './sound.js';
const rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],wrap=a=>((a+Math.PI)%6.2832+6.2832)%6.2832-Math.PI;
// Alte Funksprüche auf die neuen Zurufe umleiten
const ALT=[[/Achtung, Artillerie/,'artillerie'],[/^Hinterhalt/,'hinterhalt'],[/Nebel/,'nebel'],[/Panzerwagen zerstört/,'panzerab'],[/Panzerwagen/,'panzer'],[/Versorgung|Kiste/,'kiste'],[/^Gegenangriff/,'gegen'],[/Stellung gehalten/,'gehalten'],[/lagert ihre Munition/,'sprengen'],[/Anführer ist hier/,'chef'],[/ihre Pläne/,'papiere'],[/von uns gefangen/,'geisel'],[/Hubschrauber abgeschossen/,'heliab'],[/Achtung, Hubschrauber/,'heli'],[/Wachhunde/,'hund'],[/Ali ist getroffen/,'runter'],[/gehört uns|ist sicher|^Sehr gut, Ali! Auf/,'genommen'],[/Superbombe ist bereit/,'super'],[/Superbombe fällt/,'superweg'],[/Häuser sind weg/,'superda'],[/Schutzschild steht/,'schild'],[/Du bist verletzt/,'verletzt'],[/Artillerie ist feuerbereit/,'schlag'],[/Orks/,'orks'],[/^Ali, Sie sind getroffen/,'blut'],[/^hurt$/,'blut'],[/Monster liegt/,'monstertot']];
const DRING=new Set(['hinten','hinterhalt','artillerie','luft','feuer','waechter','drache','drachefrei','frei','phoenix','runter','umwurf','amboden','wachauf','hochauf','grabenauf','heliraus','gegen','genommen']);
export class Funk{
  constructor(g,A,api){this.g=g;this.A=A;this.a=api;this.z={};this.still=0;this.ruhig=0;this.tr=rnd(30,45);this.tv=rnd(35,60);this.tf=rnd(2,5);this.tb=9;this.k=KAPITEL[(g.m.nr??0)%KAPITEL.length];this.mi=0;this.ms=null;this.kt=[];this.geh=api.save.gehoert??={}}
  wahl(L){let b=[],n=1e9;for(const q of L){const k=q[0][1]||q,c=this.geh[k]||0;if(c<n){n=c;b=[q]}else if(c===n)b.push(q)}const q=pick(b),k=q[0][1]||q;this.geh[k]=(this.geh[k]||0)+1;this.neu=1;return q}
  // Spricht jemand, der gerade am Leben ist?
  lebt(s){const w=WER[s];if(s==='K'||s==='V')return true;const m=this.A.team.find(t=>t.name===w.name);return!m||!m.dead}
  gespraech(q,hoch=1){for(const[s,t]of q)this.a.sag(t,WER[s],hoch);this.still=0;this.tb=rnd(9,15)}
  // Zuruf; false, wenn er gerade nicht passt
  ruf(k,pause=26){const g=this.g,L=RUF[k];if(!L||g.over)return false;const d=DRING.has(k);if(g.t-(this.z[k]??-99)<(d?6:pause)||!d&&(g.talk||g.rq.length||this.tb>0))return false;const M=L.filter(q=>this.lebt(q[0][0])),q=this.wahl(M.length?M:L);this.z[k]=g.t;this.a.dazwischen(q[0][1],WER[q[0][0]],d);this.still=0;this.tb=d?rnd(3,6):rnd(6,11);return true}
  deute(t){for(const[r,k]of ALT)if(r.test(t)){this.ruf(k,12);return true}return false}
  // Ruf eines Gegners aus seiner Richtung
  feind(k,s){const P=this.g.pl.p;let m=s;if(!m){let bd=46;for(const q of this.A.feinde)if(!q.dead&&!q.frei){const d=q.p.distanceTo(P);if(d<bd&&Math.random()<.6){bd=d;m=q}}}if(!m)return;const q=this.wahl(FEIND[k].map(t=>[['X',t]]));zuruf(m.id%2?'feind1':'feind2',q[0][1],m.p.distanceTo(P),this.a.pan(m.p))}
  voss(t){const q=t||this.wahl(VOSS.map(t=>[['V',t]]))[0][1];zuruf('voss',q,40,rnd(-.6,.6),1);this.a.text(q,WER.V)}
  auftakt(){this.gespraech(this.k.auf);this.tr=rnd(40,60)}
  kapitel(){if(this.mi<this.k.m.length)this.ms=rnd(7,11)}
  treffer(part,s){const t=this.g.t;this.kt.push(t);this.kt=this.kt.filter(q=>t-q<5);if(this.kt.length>=4){this.kt=[];this.ruf('serie')}else if(part==='kopf'&&Math.random()<.25)this.ruf('kopf',40)}
  tick(dt){const g=this.g,A=this.A,P=g.pl;if(g.over||g.sz?.stumm)return;if(g.talk||g.rq.length)this.still=0;else{this.still+=dt;this.tb-=dt}const nah=A.nahe.length;this.ruhig=nah?0:this.ruhig+dt;this.tr-=dt;this.tv-=dt;this.tf-=dt;
    if(this.neu&&(this.st=(this.st||0)+dt)>12){this.st=0;this.neu=0;this.a.store()}
    if(this.ms!==null&&!P.tot){this.ms-=dt;if(this.ms<0&&this.still>1.5&&(nah<2||this.ms<-15)){this.ms=null;this.gespraech(this.k.m[this.mi++]);this.tr=rnd(45,70);return}}
    if(this.tf<0){this.tf=rnd(4,9);if(nah)this.feind(Math.random()<.5?'sicht':Math.random()<.6?'angriff':Math.random()<.5?'laden':'rueck')}
    if(this.tv<0&&this.still>2&&!nah){this.tv=rnd(70,110);this.voss();return}
    if(this.still<1)return;
    // Gefahr außerhalb des Bildes
    let b=null,bd=42;for(const s of A.nahe){const d=s.p.distanceTo(P.p);if(d<bd&&!A.imBild(s.p.x,s.p.y,s.p.z)){b=s;bd=d}}if(b){const a=wrap(Math.atan2(b.p.z-P.p.z,b.p.x-P.p.x)-P.yaw);if(this.ruf(Math.abs(a)>2.1?'hinten':a>0?'rechts':'links',18))return}
    if(P.hp<38&&!P.tot&&this.ruf('blut',45))return;if(P.rel>.5&&nah&&this.ruf('laden',50))return;
    if(A.da&&!A.wae?.an&&A.ziel.p>.15&&A.ziel.p<.8&&this.ruf('punkt',60))return;
    this.sz=P.moving>.2||nah?0:(this.sz||0)+dt;if(this.sz>11&&!A.da){this.sz=0;if(this.ruf('steht',60))return}
    if(nah&&this.tb<-4&&this.ruf(Math.random()<.5?'knapp':'vor',55))return;
    if(this.ruhig>5&&this.tr<0&&!P.tot){this.tr=rnd(60,95);this.gespraech(this.wahl(RUHE))}}
  ende(){this.gespraech(this.k.end)}
}
