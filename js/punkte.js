// Punkte: Serien, Bestenliste auf dem Gerät, Medaillen und der Artillerieschlag als Belohnung
import {ERSTER} from './data.js';
export const SCHLAG=7;
const MED=[['Bronze','#c07a45'],['Silber','#c9d0d4'],['Gold','#e8b93c'],['Platin','#9fe3ee']];
const GRENZE=i=>i>=ERSTER?[3000,8000,14000,22000]:[1000,2500,4500,7000];
export const zahl=n=>Math.round(n).toLocaleString('de-DE');
export function medaille(i,p){const G=GRENZE(i);let k=-1;while(k<3&&p>=G[k+1])k++;return{k,name:MED[k]?.[0],col:MED[k]?.[1],naechste:k<3?{name:MED[k+1][0],p:G[k+1]}:null}}
export const rekord=(save,i)=>save.best?.[i]?.[0]?.p||0;
export class Punkte{
  constructor(g,save,sag){this.g=g;this.save=save;this.sag=sag;this.s=0;this.x=1;this.z=0;this.serie=0;this.lang=0;this.pop=[];this.schlag=0;this.alt=rekord(save,g.i);this.neu=0}
  plus(n,t,c='#f3f1e2'){this.s+=n;this.pop.unshift({t:'+'+zahl(n)+(t?' '+t:''),l:1.7,c});if(this.pop.length>4)this.pop.pop();if(!this.neu&&this.alt&&this.s>this.alt){this.neu=1;this.pop.unshift({t:'Neuer Rekord!',l:3,c:'#ffcf5a'})}}
  treffer(s,part,art){const d=s.p.distanceTo(this.g.pl.p);let n=100,t='';if(this.z>0)this.x=Math.min(5,this.x+1);else this.x=1;this.z=this.g.angriff?5:14;
    if(art==='schlag'){n=60;t='Artillerie'}else if(art==='super'){n=80;t='Superbombe'}else if(art==='haus'){n=110;t='Verschüttet'}else if(art==='rakete'){n=130;t='Volltreffer'}else if(art==='knall'){n=130;t='Granate'}else if(art==='nah'){n=175;t='Nahkampf'}else if(part==='kopf'){n=150;t='Kopftreffer'}if(d>90&&!/schlag|nah/.test(art||'')){n+=60;t=t||'Weitschuss'}if(s.o.hund){n+=20;t=t||'Wachhund'}if(s.o.troll){n+=300+Math.round(s.h*90);t=s.name}if(s.o.hvt){n+=400;t='Zielperson'}
    if(art!=='schlag'&&art!=='super'&&++this.serie%SCHLAG===0){this.schlag=Math.min(2,this.schlag+1);this.pop.unshift({t:'Artillerie bereit!',l:3,c:'#ff9a5a'});this.sag?.()}this.lang=Math.max(this.lang,this.serie);this.plus(n*this.x,t+(this.x>1?`  ×${this.x}`:''),this.x>2?'#ffcf5a':undefined)}
  gestorben(){this.serie=0;this.x=1;this.z=0}
  tick(dt){if(this.z>0&&(this.z-=dt)<=0)this.x=1;for(const p of this.pop)p.l-=dt;this.pop=this.pop.filter(p=>p.l>0)}
  zeichne(H,f,cx,cy,klein){let y=cy-26;H.textAlign='left';H.shadowColor='#000';H.shadowBlur=4;for(const p of this.pop){H.globalAlpha=Math.min(1,p.l*2);H.fillStyle=p.c;H.font=f(klein?15:18,700);H.fillText(p.t,cx+(klein?52:70),y);y-=klein?19:23}H.globalAlpha=1;H.shadowBlur=0;if(this.x>1&&this.z>0){const w=64,X=cx+(klein?52:70),k=this.z/(this.g.angriff?5:14);H.fillStyle='rgba(0,0,0,.5)';H.fillRect(X,cy-18,w,4);H.fillStyle='#ffcf5a';H.fillRect(X,cy-18,w*k,4)}H.textAlign='center'}
  // Abschluss: Zuschläge, Bestenliste speichern
  ende(ok){const g=this.g,L=[];if(ok){L.push(['Auftrag erfüllt',1000]);if(g.angriff)L.push(['Übrige Leben: '+g.angriff.leben,g.angriff.leben*300]);const q=g.shots?Math.min(1,g.hits/g.shots):0;L.push([`Trefferquote ${Math.round(q*100)} %`,Math.round(q*100)*8]);L.push(['Zeit',Math.max(0,Math.round((g.angriff?900:600)-g.t))])}for(const q of L)this.s+=q[1];const e={p:Math.round(this.s),d:new Date().toISOString().slice(0,10),k:g.kills},b=(this.save.best??={})[g.i]??=[];let platz=0;if(e.p>0){b.push(e);b.sort((x,y)=>y.p-x.p);platz=b.indexOf(e)+1;b.length=Math.min(5,b.length)}this.save.gesamt=(this.save.gesamt||0)+e.p;return this.erg={L,e,platz,b,neu:platz===1,m:medaille(g.i,e.p)}}
  html(){const{e,b,platz,m,L}=this.erg;return`<div class="punkte"><p class="unter">Deine Punkte</p><b class="gross">${zahl(e.p)}</b><p class="${platz===1?'neu':'unter'}">${platz===1?'Neuer Rekord!':platz&&platz<=5?`Platz ${platz} deiner Bestenliste`:`Zum Rekord fehlen ${zahl(Math.max(1,(b[0]?.p||0)-e.p))}`}</p><p>${m.name?`<i class="med" style="background:${m.col}"></i>${m.name}`:'Noch keine Medaille'}${m.naechste?`<span class="unter">, ${m.naechste.name} ab ${zahl(m.naechste.p)}</span>`:''}</p><p class="unter">Längste Serie: ${this.lang}${L.length?' · Zuschläge: '+zahl(L.reduce((a,q)=>a+q[1],0)):''}</p><ol>${b.map(q=>`<li class="${q===e?'an':''}"><b>${zahl(q.p)}</b><span>${q.d.split('-').reverse().join('.')}</span></li>`).join('')}</ol></div>`}
}
