// Heldenkräfte: einmal heilen, Schutzschild, Superbombe
import * as T from 'three';
import {sfx} from './sound.js';
import {clamp} from './world.js';
export const AB=5,GRENZE=65,DAUER=9,KRAFT=140,PAUSE=30;// Superbombe nach mehr als AB Gegnern, Schild unter GRENZE Leben
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
let mat=null,geo=null;
function schildMat(){return mat??=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{t:{value:0},k:{value:0},h:{value:0},hd:{value:V(1,0,0)}},
  vertexShader:'varying vec3 n,e,p;void main(){p=position;vec4 m=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-m.xyz;gl_Position=projectionMatrix*m;}',
  fragmentShader:`uniform float t,k,h;uniform vec3 hd;varying vec3 n,e,p;
float wabe(vec2 q){q*=vec2(1.,.57735);vec2 a=fract(q)-.5,b=fract(q+.5)-.5;a.y*=1.732;b.y*=1.732;vec2 g=dot(a,a)<dot(b,b)?a:b;g=abs(g);return max(g.x,dot(g,vec2(.5,.866)));}
void main(){vec3 d=normalize(p);float f=pow(1.-abs(dot(normalize(n),normalize(e))),2.2),u=atan(d.z,d.x)*2.5465,w=smoothstep(.43,.49,wabe(vec2(u,d.y*3.4)*1.25));float auf=smoothstep(-1.1,-.95,k*2.3-1.15-d.y),band=smoothstep(.12,0.,abs(fract(d.y*.5+t*.35)-.5)),tr=h*smoothstep(.75,0.,length(d-hd));
vec3 c=mix(vec3(.16,.62,1.6),vec3(1.8,1.1,.5),clamp(tr*1.4,0.,1.));gl_FragColor=vec4(c*(f*.85+w*(.16+f*.5+tr*2.)+band*.07+tr*.7),1.)*auf*min(1.,k*1.4);}`})}
export class Helden{
  constructor(g,a){this.g=g;this.a=a;this.heil=1;this.hz=0;this.schild=0;this.st=0;this.pause=0;this.bombe=0;this.k=0;this.tr=0;this.gesagt=0;this.weiss=0;geo??=new T.SphereGeometry(1,40,28);this.m=new T.Mesh(geo,schildMat());this.m.scale.set(1.02,1.24,1.02);this.m.frustumCulled=false;this.m.renderOrder=6;this.m.visible=false;g.w.scene.add(this.m)}
  // Was gerade geht, für die Knöpfe
  kannHeilen(){const p=this.g.pl;return this.heil>0&&p.hp<92&&!p.tot&&!this.hz}
  kannSchild(){const p=this.g.pl;return this.st<=0&&this.pause<=0&&p.hp<GRENZE&&!p.tot}
  heilen(){if(!this.kannHeilen())return this.a.hinweis(this.heil?'Heilen geht erst, wenn du verletzt bist':'Heilung schon verbraucht');this.heil--;this.hz=1;sfx.heil();navigator.vibrate?.([30,40,30]);this.a.knoepfe()}
  schirm(){if(this.st>0)return;if(!this.kannSchild())return this.a.hinweis(this.pause>0?`Schutzschild lädt noch ${Math.ceil(this.pause)} Sekunden`:'Schutzschild geht erst, wenn du verletzt bist');this.st=DAUER;this.schild=KRAFT;sfx.schild(1);navigator.vibrate?.(60);this.a.funk('Schutzschild steht. Sie kommen nicht durch!');this.a.knoepfe()}
  super(){if(this.bombe!==1)return;const p=this.a.ziel();if(!p)return;this.bombe=2;this.a.abwurf(p);this.a.funk('Superbombe fällt! Alle in Deckung!');this.a.knoepfe()}
  // Schaden abfangen; true = nichts kommt durch
  fang(d,s){if(this.st<=0)return false;this.schild-=d;this.tr=1;const p=this.g.pl.p;if(s?.p)mat.uniforms.hd.value.set(s.p.x-p.x,.25,s.p.z-p.z).normalize();sfx.schild(2);if(this.schild<=0)this.st=Math.min(this.st,.01);return true}
  tick(dt){const g=this.g,p=g.pl,u=mat.uniforms;if(g.sz)return;
    if(!this.bombe&&g.kills>AB){this.bombe=1;sfx.ui();navigator.vibrate?.([60,40,60]);this.a.funk('Superbombe ist bereit, Ali! Such dir ein Ziel und geh auf Abstand!');g.pk.pop.unshift({t:'Superbombe bereit!',l:3.5,c:'#ff7a4a'});this.a.knoepfe()}
    if(this.hz>0){this.hz-=dt/1.1;p.hp=Math.min(100,p.hp+dt*95);p.hurt*=Math.exp(-dt*6);if(this.hz<=0){this.hz=0;p.hp=100;g.hurtSaid=0;this.a.knoepfe()}}
    if(this.st>0){this.st-=dt;if(p.tot)this.st=0;if(this.st<=0){this.st=0;this.pause=PAUSE;sfx.schild(0);this.a.knoepfe()}}else if(this.pause>0&&(this.pause-=dt)<=0)this.a.knoepfe();
    this.k=clamp(this.k+(this.st>0?dt*3:-dt*4),0,1);this.tr*=Math.exp(-dt*5);this.weiss*=Math.exp(-dt*2.6);u.k.value=this.k*(this.st>0&&this.st<1.6?.55+.45*Math.sin(this.st*18):1);u.t.value+=dt;u.h.value=this.tr;this.m.visible=this.k>.01&&g.td>.3;this.m.position.set(p.p.x,p.p.y+Math.max(.55,p.eyeH*.56),p.p.z);
    const z=(this.kannHeilen()?1:0)+(this.kannSchild()?2:0);if(z!==this.z){this.z=z;this.a.knoepfe();if(z&2&&!this.gesagt){this.gesagt=1;this.a.funk('Du bist verletzt, Ali! Schutzschild hoch oder heil dich!')}}}
  // Rand in der Ich-Sicht, Lebensbalken und Blitz
  zeichne(H,vw,vh,f){if(this.weiss>.01){H.globalAlpha=Math.min(1,this.weiss);H.fillStyle='#fff3df';H.fillRect(0,0,vw,vh);H.globalAlpha=1}
    if(this.k>.01&&this.g.td<.5){const q=H.createRadialGradient(vw/2,vh/2,vh*.5,vw/2,vh/2,Math.hypot(vw,vh)*.55);q.addColorStop(0,'rgba(70,170,255,0)');q.addColorStop(1,`rgba(70,170,255,${(.26+this.tr*.4)*this.k})`);H.fillStyle=q;H.fillRect(0,0,vw,vh)}
    if(this.st>0){const w=150,x=vw/2-w/2,y=vh-28;H.fillStyle='rgba(0,0,0,.5)';H.fillRect(x,y,w,5);H.fillStyle='#5db8ff';H.fillRect(x,y,w*Math.min(this.st/DAUER,this.schild/KRAFT),5)}}
}
