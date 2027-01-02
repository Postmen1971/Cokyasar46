// Musik, die mitgeht: ruhig beim Vorrücken, treibend im Gefecht, schwer beim Endgegner. Wird live im Gerät gespielt.
import {ton,S} from './sound.js';
const AK=[[38,41,45],[34,38,41],[36,39,43],[33,37,40]];// d-Moll, B-Dur, c-Moll, A-Dur
const hz=m=>440*2**((m-69)/12);
export class Musik{
  constructor(){this.z=0;this.w=0;this.s=0;this.n=0;this.boss=0}
  an(){const q=ton();if(!q||this.g)return;this.A=q.A;const A=q.A;this.g=A.createGain();this.g.gain.value=0;this.g.connect(q.out);this.h=A.createGain();this.h.gain.value=.35;this.h.connect(this.g);this.h.connect(q.rev);this.n=A.currentTime+.1}
  aus(){if(this.g){const g=this.g;g.gain.setTargetAtTime(0,this.A.currentTime,.5);setTimeout(()=>g.disconnect(),2500);this.g=null}}
  ton(t,l,f,v,typ,lp,a=.01,r=0){const A=this.A,o=A.createOscillator(),e=A.createGain(),F=A.createBiquadFilter();o.type=typ;o.frequency.value=f;o.detune.value=(Math.random()-.5)*8;F.type='lowpass';F.frequency.value=lp;e.gain.setValueAtTime(1e-4,t);e.gain.linearRampToValueAtTime(v,t+a);e.gain.exponentialRampToValueAtTime(1e-4,t+l);o.connect(F).connect(e).connect(r?this.h:this.g);o.start(t);o.stop(t+l+.05)}
  trommel(t,v,f=74){const A=this.A,o=A.createOscillator(),e=A.createGain();o.frequency.setValueAtTime(f*1.7,t);o.frequency.exponentialRampToValueAtTime(f*.55,t+.22);e.gain.setValueAtTime(v,t);e.gain.exponentialRampToValueAtTime(1e-4,t+.5);o.connect(e).connect(this.g);e.connect(this.h);o.start(t);o.stop(t+.55)}
  // stufe 0 still, 1 Anspannung, 2 Gefecht, 3 Endgegner
  tick(dt,stufe){if(!S.on||S.musik===0){if(this.g)this.aus();return}this.an();if(!this.g)return;const A=this.A;this.w+=(stufe-this.w)*Math.min(1,dt*(stufe>this.w?.9:.22));this.g.gain.setTargetAtTime(.10+.07*Math.min(3,this.w),A.currentTime,.6);if(A.state!=='running')return;if(this.n<A.currentTime-.5)this.n=A.currentTime+.05;
    while(this.n<A.currentTime+.25){const k=this.s%16,t=Math.floor(this.s/16),a=AK[Math.floor(t/2)%4],w=this.w,n=this.n,S16=60/(w>2.4?128:116)/4;
      if(k===0&&t%2===0)for(const m of[a[0]-12,a[0],a[1],a[2]])this.ton(n,S16*33,hz(m),.16+.05*w,'sawtooth',260+170*w,1.2,1);
      if(w>.9){const p=[0,0,7,0,0,3,7,0,0,0,7,0,12,0,7,3][k];if(w>1.4||k%2===0)this.ton(n,S16*.95,hz(a[0]+p),(k%4?.13:.22)*Math.min(1.3,w*.7),'sawtooth',500+420*w,.004)}
      if(w>1.3){if([0,3,6,10,12].includes(k))this.trommel(n,(k?.55:.95)*Math.min(1,w*.5),k===0?62:84);if(w>1.8&&k%8===4)this.trommel(n,.55,120)}else if(k===0)this.trommel(n,.35*(.4+w*.6),52);
      if(w>2.4){if(k===0||k===6&&t%2)for(const m of[a[0],a[2],a[0]+12])this.ton(n,S16*(k?5:7),hz(m),.20,'sawtooth',1500,.03,1);if(t%4===3&&k>=12)this.trommel(n,.7,96)}
      if(w>1.1&&w<=2.4&&t%4>=2&&k%8===0)this.ton(n,S16*8,hz(a[[2,1,0,1][(t%2)*2+(k>>3)]]+24),.055,'triangle',2200,.12,1);
      this.n+=S16;this.s++}}
}
