// Leistung: hält das Bild flüssig. Vier Stufen, die Automatik wählt nach gemessener Bildzeit.
import * as T from 'three';
export const STUFEN=[
 {n:'Flüssig',pr:.72,ms:0,ao:0,bl:0,sh:4,laub:.45,klein:32,gras:.55},
 {n:'Mittel',pr:1.1,ms:0,ao:0,bl:.5,sh:3,laub:.55,klein:45,gras:.65},
 {n:'Schön',pr:1.2,ms:4,ao:1,bl:.55,sh:2,laub:.8,klein:80,gras:1},
 {n:'Voll',pr:1.6,ms:4,ao:1,bl:.55,sh:1,laub:1,klein:1e9,gras:1}];
export class Leistung{
  constructor(R,handy,save,neu){this.R=R;this.handy=handy;this.save=save;this.neu=neu;this.f=[];this.pause=40;this.zu=new Set;this.gut=0;this.takt=33.4;this.kappe=0;this.k=0;R.shadowMap.autoUpdate=false;const w=save.set.grafik??-1;this.s=w>=0?w:handy?Math.min(2,save.set.stufe??1):3}
  get p(){return STUFEN[this.s]}
  setze(s,auto){this.s=s;this.f.length=0;this.pause=30;this.gut=0;if(auto)this.save.set.stufe=s;this.welt(this.w);this.neu()}
  wahl(v){this.zu.clear();this.kappe=0;this.vor=null;if(v>=0)this.setze(v);else this.setze(this.handy?1:3)}
  // einmal je Karte: Kleinteile einsammeln, die in der Ferne wegfallen dürfen
  welt(w){if(!w)return;if(this.w!==w){this.w=w;this.kl=[];w.scene.traverse(o=>{if(o.isMesh&&o.userData.klein){o.geometry.computeBoundingSphere();this.kl.push(o)}})}w.gras=this.p.gras;w.lastG=null;for(const o of this.kl)o.visible=true;for(const a of w.near||[])for(const im of a){const g=im.geometry;if(g.userData.laub)g.setDrawRange(0,Math.ceil(g.index.count/24*this.p.laub)*24)}}
  bild(cam,zoom=1){this.R.shadowMap.needsUpdate=this.k++%this.p.sh===0;if(this.k%6!==1||!this.kl)return;const d=this.p.klein*Math.max(1,zoom),c=cam.position;for(const o of this.kl){const s=o.geometry.boundingSphere;o.visible=Math.hypot(s.center.x-c.x,s.center.z-c.z)<d+s.radius*.35}}
  messe(ms){if((this.save.set.grafik??-1)>=0||ms>250)return;if(this.pause>0){this.pause--;return}this.f.push(ms);if(this.f.length<36)return;const a=this.f.splice(0).sort((x,y)=>x-y),m=a[18],h=a[30];
    if(this.vor){const v=this.vor;this.vor=null;if(m>29&&m<36&&Math.abs(m-v.m)<2.5){this.kappe=1;this.setze(v.s,1);return}}// Gerät begrenzt selbst auf 30 Bilder
    const zuviel=this.kappe?m>37:m>21.5||h>29;if(zuviel){this.gut=0;if(this.s>0){this.zu.add(this.s);this.vor=this.kappe?null:{m,s:this.s};this.setze(this.s-(m>45&&this.s>1?2:1),1)}}
    else if(!this.kappe&&m<17.6&&h<20){if(++this.gut>14&&this.s<(this.handy?2:3)&&!this.zu.has(this.s+1))this.setze(this.s+1,1)}else this.gut=0}
}
// Blätter mischen, damit ein Teil der Karten eine gleichmäßig lichtere Krone ergibt; Schatten mit einem Drittel
export function laubNetz(g){const a=g.index.array,n=Math.floor(a.length/24),o=new a.constructor(a.length),r=Array.from({length:n},(_,i)=>i);let s=7;for(let i=n-1;i>0;i--){s=(s*16807)%2147483647;const j=s%(i+1);[r[i],r[j]]=[r[j],r[i]]}r.forEach((q,i)=>o.set(a.subarray(q*24,q*24+24),i*24));g.setIndex(new T.BufferAttribute(o,1));g.userData.laub=1;return g}
export function laubSchatten(im){let c=0;im.onBeforeShadow=(r,o,k,s,g)=>{c=g.drawRange.count;g.setDrawRange(0,Math.ceil(g.index.count/24*.2)*24)};im.onAfterShadow=(r,o,k,s,g)=>g.setDrawRange(0,c)}
