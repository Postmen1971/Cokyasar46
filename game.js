// Fahren, Gegner, Kamera, Steuerung und Anzeigen.
'use strict';
(async()=>{
const $=i=>document.getElementById(i),TAU=Math.PI*2,wrap=a=>((a+Math.PI)%TAU+TAU)%TAU-Math.PI;
const touch=matchMedia('(pointer:coarse)').matches;
const R=new T3.WebGLRenderer({canvas:$('c'),antialias:true,powerPreference:'high-performance'});
let ratio=Math.min(devicePixelRatio||1,touch?1.6:2);R.setPixelRatio(ratio);R.shadowMap.enabled=true;R.shadowMap.type=T3.PCFSoftShadowMap;
const scene=(R.toneMapping=T3.AgXToneMapping,R.toneMappingExposure=1.42,new T3.Scene()),cam=new T3.PerspectiveCamera(62,1,.25,60000);scene.fog=new T3.Fog('#b9c8d2',250,15000);
scene.add(new T3.HemisphereLight('#dde8f3','#a89a7c',2.5));
const sun=new T3.DirectionalLight('#fff0d8',2.9);sun.castShadow=true;sun.shadow.mapSize.set(touch?1024:2048,touch?1024:2048);Object.assign(sun.shadow.camera,{left:-48,right:48,top:48,bottom:-48,near:1,far:260});sun.shadow.bias=-.0006;sun.shadow.normalBias=.5;scene.add(sun,sun.target);
function size(){const w=innerWidth,h=innerHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.fov=w<h?72:60;cam.updateProjectionMatrix()}
addEventListener('resize',size);size();
await loadGround();buildWorld(scene);buildPeople(scene);

/* ---------- Strecken ---------- */
const nearestV=(P,q)=>P.reduce((b,p,i)=>{const d=Math.hypot(p[0]-q[0],p[1]-q[1]);return d<b[0]?[d,i]:b},[1e9,0])[1],rev=a=>[...a].reverse();
function route(pts,skip=0){const o=[];for(const p of pts){const l=o[o.length-1];if(!l||Math.hypot(l[0]-p[0],l[1]-p[1])>1.5)o.push(p)}
  const p=resample(chaikin(o,3),2).slice(skip),d=p.map((q,i)=>{const a=p[Math.max(0,i-1)],b=p[Math.min(p.length-1,i+1)];return Math.atan2(b[0]-a[0],b[1]-a[1])});return{p,d,n:p.length,L:(p.length-1)*2}}
const RM=RAW.main,ROUTES={
  down:route([...rev(RAW.r14t),...rev(RAW.r14),...rev(RM.slice(0,nearestV(RM,RAW.r14[0])))],105),
  loop:route([...RM.slice(nearestV(RM,RAW.r1[0]),nearestV(RM,RAW.r8[RAW.r8.length-1])+1),...rev(RAW.r8.slice(3)),...RAW.r10.slice(1,4),...rev(RAW.r6),...rev(RAW.r3.slice(1)),...rev(RAW.r1)])};
function at(rt,s,o=0){const f=clamp(s/2,0,rt.n-1.001),i=Math.floor(f),t=f-i,a=rt.p[i],b=rt.p[i+1],h=rt.d[i]+wrap(rt.d[i+1]-rt.d[i])*t;return{x:lerp(a[0],b[0],t)+Math.cos(h)*o,z:lerp(a[1],b[1],t)-Math.sin(h)*o,h}}

/* ---------- Rad mit Fahrer ---------- */
const V=(x,y,z)=>new T3.Vector3(x,y,z),cyl=new T3.CylinderGeometry(1,1,1,7);
function tube(g,m,a,b,r){const q=new T3.Mesh(cyl,m);q.castShadow=true;g.add(q);link(q,a,b,r);return q}
const _d=V(),_u=V(0,1,0);function link(q,a,b,r){_d.subVectors(b,a);const l=_d.length();q.position.copy(a).addScaledVector(_d,.5);q.scale.set(r,l,r);q.quaternion.setFromUnitVectors(_u,_d.multiplyScalar(1/l))}
function makeBike(c){const g=new T3.Group(),lean=new T3.Group(),bike=new T3.Group(),man=new T3.Group();g.add(lean);lean.add(bike,man);
  const m=(k,o)=>new T3.MeshLambertMaterial({color:k,...o}),fr=m(c.frame),blk=m('#23221f'),met=m('#b9bec2'),sh=m(c.shirt),sk=m('#d49d76'),pt=m(c.pants),he=m(c.helmet);
  const wheels=[-.52,.62].map(z=>{const w=new T3.Group();const t=new T3.Mesh(new T3.TorusGeometry(.33,.045,8,26),blk);t.castShadow=true;w.add(t,new T3.Mesh(new T3.TorusGeometry(.285,.013,5,24),met));for(let i=0;i<9;i++){const s=new T3.Mesh(cyl,met);s.scale.set(.004,.56,.004);s.rotation.z=i*Math.PI/9;w.add(s)}
    const ax=new T3.Group();ax.rotation.y=Math.PI/2;ax.position.set(0,.37,z);ax.add(w);bike.add(ax);return w});
  const A=V(0,.37,-.52),B=V(0,.32,-.05),S=V(0,.86,-.2),N=V(0,.86,.36),F=V(0,.37,.62),n2=V(0,.72,.42);
  tube(bike,fr,B,V(0,.7,.41),.03);tube(bike,fr,S,N,.026);tube(bike,fr,B,S,.024);for(const x of[-.05,.05]){tube(bike,fr,V(x,.37,-.52),V(x*.5,.32,-.05),.014);tube(bike,fr,V(x,.37,-.52),V(x*.4,.8,-.18),.013);tube(bike,blk,V(x*1.2,.37,.62),V(x*1.2,.72,.44),.02)}
  tube(bike,met,n2,V(0,1.0,.33),.022);tube(bike,blk,V(-.34,1.02,.32),V(.34,1.02,.32),.016);tube(bike,met,S,V(0,.95,-.23),.016);const sd=new T3.Mesh(new T3.CapsuleGeometry(.055,.17,3,8),blk);sd.rotation.x=Math.PI/2;sd.position.set(0,.97,-.25);sd.scale.set(1.2,1,.6);bike.add(sd);
  const crank=[tube(bike,met,B,V(.1,.2,0),.014),tube(bike,met,B,V(-.1,.4,0),.014)],ch=new T3.Mesh(new T3.TorusGeometry(.09,.012,5,18),met);ch.rotation.y=Math.PI/2;ch.position.set(.05,.32,-.05);bike.add(ch);
  const hip=V(0,1.03,-.25),chest=V(0,1.4,.06);const torso=tube(man,sh,hip,chest,.165);torso.geometry=new T3.CylinderGeometry(1.12,.85,1,10);const top=new T3.Mesh(new T3.SphereGeometry(.185,10,8),sh);top.position.copy(chest);top.castShadow=true;const bt=new T3.Mesh(new T3.SphereGeometry(.15,10,8),pt);bt.position.copy(hip);const hd=new T3.Mesh(new T3.SphereGeometry(.12,12,10),sk);hd.position.set(0,1.63,.17);const hl=new T3.Mesh(new T3.SphereGeometry(.155,14,8,0,TAU,0,1.75),he);hl.position.set(0,1.66,.15);hl.scale.set(.92,1,1.2);hl.rotation.x=.18;hl.castShadow=true;
  const pack=new T3.Mesh(new T3.CapsuleGeometry(.1,.2,3,8),m(c.pack));pack.position.set(0,1.32,-.17);pack.rotation.x=-.5;pack.scale.set(1.2,1,.7);man.add(top,bt,hd,hl,pack);
  const arms=[-1,1].map(s=>{const sh0=V(s*.19,1.42,.08),el=V(s*.32,1.18,.14),ha=V(s*.3,1.05,.32);tube(man,sh,sh0,el,.05);tube(man,sk,el,ha,.038)});
  const legs=[1,-1].map(s=>({s,a:tube(man,pt,hip,B,.075),b:tube(man,sk,hip,B,.05),f:tube(man,blk,hip,B,.05)}));
  const k=V(),ft=V(),h0=V(),toe=V();
  function pose(ph,spin){wheels.forEach(w=>w.rotation.z=-spin);ch.rotation.x=0;legs.forEach((L,i)=>{const a=ph+i*Math.PI;ft.set(L.s*.11,.32-Math.cos(a)*.16,-.05+Math.sin(a)*.16);link(crank[i],V(L.s*.05,.32,-.05),V(L.s*.08,ft.y,ft.z),.014);ft.y+=.05;h0.set(L.s*.09,1.0,-.24);const D=h0.distanceTo(ft),l=.42,m=Math.sqrt(Math.max(0,l*l-D*D/4));k.addVectors(h0,ft).multiplyScalar(.5);const dy=(ft.y-h0.y)/D,dz=(ft.z-h0.z)/D;k.y+=dz*m;k.z-=dy*m;link(L.a,h0,k,.075);link(L.b,k,ft,.05);toe.copy(ft).add(V(0,-.02,.17));link(L.f,ft,toe,.045)})}
  pose(0,0);scene.add(g);return{g,lean,bike,man,pose,ph:0,spin:0}}
const me={...makeBike({frame:'#c8402c',shirt:'#f0b429',pants:'#2d3440',helmet:'#c8402c',pack:'#3f6b3a'}),x:0,z:0,y:0,h:0,v:0,vy:0,st:0};
const ri={...makeBike({frame:'#2d6fb3',shirt:'#2d6fb3',pants:'#3a352d',helmet:'#f4f1ea',pack:'#c8402c'}),x:0,z:0,y:0,h:0,v:0,vy:0,st:0,s:0};

/* ---------- Dinge auf der Strecke ---------- */
let stuff=new T3.Group(),cones=[],ramps=[],rocks=[];scene.add(stuff);
const coneG=W.merge([[new T3.ConeGeometry(.2,.55,10).rotateX(Math.PI).translate(0,0,0),'#dba25a'],[new T3.IcosahedronGeometry(.24,1).translate(0,.36,0),'#fff8ea'],[new T3.IcosahedronGeometry(.18,1).translate(.02,.62,0),'#9cc36a']]),coneM=lam({vertexColors:true,emissive:'#443c2c'});
const rockG=W.merge([[new T3.DodecahedronGeometry(.55,0).scale(1.2,.8,1).translate(0,.2,0),'#bdb5a3'],[new T3.DodecahedronGeometry(.3,0).translate(.6,.1,.3),'#a9a08d']]),baleG=W.merge([[new T3.CylinderGeometry(.62,.62,1.1,16).rotateZ(Math.PI/2).translate(0,.6,0),'#d8b864']]),vcm=lam({vertexColors:true});
function rampMesh(L,w,h){const b=new Batch,c=C('#a8743f'),F=(x,y,z)=>[x,y,z];b.quad(F(-w/2,0,0),F(-w/2,h,L),F(w/2,h,L),F(w/2,0,0),c,[0,0,0,1,1,1,1,0]);b.quad(F(-w/2,-.6,L),F(w/2,-.6,L),F(w/2,h,L),F(-w/2,h,L),C('#6b4526'));b.quad(F(w/2,-.6,0),F(w/2,0,0),F(w/2,h,L),F(w/2,-.6,L),C('#6b4526'));b.quad(F(-w/2,-.6,L),F(-w/2,h,L),F(-w/2,0,0),F(-w/2,-.6,0),C('#6b4526'));for(let i=1;i<6;i++)box(b,F,-w/2,w/2,h*i/6-.01,h*i/6+.012,L*i/6-.03,L*i/6+.03,C('#7d5530'));for(const x of[-w/2,w/2-.12])b.quad(F(x,.01,0),F(x,h+.01,L),F(x+.12,h+.01,L),F(x+.12,.01,0),C('#f3ead6'));return b.mesh(lam({vertexColors:true,side:T3.DoubleSide}))}
function gate(rt,s,text,bg){const q=at(rt,s),g=new T3.Group(),y=H(q.x,q.z);g.position.set(q.x,y,q.z);g.rotation.y=q.h;for(const x of[-4.4,4.4]){const p=new T3.Mesh(new T3.CylinderGeometry(.09,.09,5.4,8),lam({color:'#f4f1ea'}));p.position.set(x,2.2,0);p.castShadow=true;g.add(p)}const b=sign(text,8.8,1.3,bg,'#fff');b.position.y=4.3;b.rotation.y=Math.PI;g.add(b);stuff.add(g)}
function setup(mode){scene.remove(stuff);stuff=new T3.Group();scene.add(stuff);cones=[];ramps=[];rocks=[];
  const cone=(x,z,hy=1)=>{if(W.quiet(x,z))return;const m=new T3.Mesh(coneG,coneM);m.position.set(x,H(x,z)+hy,z);stuff.add(m);cones.push({m,x,z,y:H(x,z)+hy,on:true})};
  if(mode==='free'){ROADS.forEach(r=>{if(!r.id.startsWith('hwy'))for(let i=12;i<r.p.length-4;i+=26)cone(r.p[i][0],r.p[i][1])})}
  else{const rt=ROUTES[mode],E=rt.L-16;gate(rt,8,'BAŞLA','#3f6b3a');gate(rt,E,'VARIŞ · ZIEL','#c8402c');
    const rs=mode==='down'?[60,150,250,345,450,560,810,1040]:[330,720,1080];
    for(const s of rs){if(s>E-60)continue;const q=at(rt,s);if(W.quiet(q.x,q.z)||Math.abs(wrap(at(rt,s+22).h-q.h))>.55)continue;const L=3.4,w=2.5,h=.8,m=rampMesh(L,w,h);const gy=H(q.x,q.z)+.1;m.position.set(q.x,gy,q.z);m.rotation.y=q.h;const f=at(rt,s+L);m.rotation.order='YXZ';m.rotation.x=-Math.atan2(H(f.x,f.z)-H(q.x,q.z),L);stuff.add(m);ramps.push({x:q.x,z:q.z,h:q.h,L,w,ht:h});const c=at(rt,s+11);cone(c.x,c.z,2.4)}
    for(let s=45;s<E-30;s+=46+(s*7%19)){if(ramps.some(r=>Math.abs(wrap(0))+Math.hypot(at(rt,s).x-r.x,at(rt,s).z-r.z)<18))continue;const o=[-1.3,0,1.3][Math.floor(s/7)%3],q=at(rt,s,o);cone(q.x,q.z)}
    for(let s=135;s<E-60;s+=88+(s*13%41)){const q0=at(rt,s);if(W.quiet(q0.x,q0.z)||ramps.some(r=>Math.hypot(q0.x-r.x,q0.z-r.z)<30))continue;const o=(s*31%2<1?-1:1)*(mode==='down'&&s<500?1.95:1.85),q=at(rt,s,o),dirt=mode==='down'&&s<500,m=new T3.Mesh(dirt?rockG:baleG,vcm);m.castShadow=true;m.position.set(q.x,H(q.x,q.z)+.05,q.z);m.rotation.y=q.h+(dirt?s:0);stuff.add(m);rocks.push({x:q.x,z:q.z,r:.62,k:'rock',s,o})}}}
function groundAt(x,z){let g=H(x,z)+.13;for(const r of ramps){const dx=x-r.x,dz=z-r.z,l=dx*Math.sin(r.h)+dz*Math.cos(r.h),o=dx*Math.cos(r.h)-dz*Math.sin(r.h);if(l>0&&l<r.L&&Math.abs(o)<r.w/2+.15)g+=r.ht*l/r.L}return g}

/* ---------- Zustand ---------- */
let best0=0,stX=0,stZ=0,stT=0,mode='menu',phase='menu',diff=0,time=0,falls=0,ate=0,turbo=.3,count=0,T=0,pi=0,camMode=0,fallT=0,inv=0,turboOn=false,look={a:0,p:.35,d:9},rideYaw=0,best={},rTired=0,flat=false,msgT=0,air=0,zoomed=0;
try{best=JSON.parse(localStorage.getItem('cokyasar-best')||'{}')||{}}catch(e){}
const input={k:{},sx:0,brake:false};
function msg(t,d=1.6){$('msg').textContent=t;$('msg').style.opacity=1;msgT=d}
const OUCH=['Hoppla! Weiter geht’s','Nichts passiert, aufsteigen!','Staub abklopfen und weiter','Memo wartet kurz auf dich'];
function start(m){mode=m;setup(m);time=falls=ate=fallT=inv=air=best0=stT=0;turbo=.35;flat=false;rTired=0;turboOn=false;rideYaw=0;input.sx=0;
  if(m==='free'){const q=RAW.main[5]||RM[4];Object.assign(me,{x:-27,z:21,h:Math.atan2(.68,.73),v:0});phase='ride';msg('Gute Fahrt!');ri.g.visible=false}
  else{const rt=ROUTES[m],a=at(rt,4,-1),b=at(rt,4,1.1);Object.assign(me,{x:a.x,z:a.z,h:a.h,v:0});Object.assign(ri,{s:4,o:1.1,x:b.x,z:b.z,h:b.h,v:0});ri.g.visible=true;phase='count';count=3.6;pi=2}
  me.y=groundAt(me.x,me.z);me.vy=0;ri.y=groundAt(ri.x,ri.z);ri.vy=0;me.st=0;me.g.visible=true;
  for(const i of['menu','end','look'])$(i).classList.add('hide');$('hud').classList.remove('hide');const race=m!=='free';$('place').classList.toggle('hide',!race);$('bar').classList.toggle('hide',!race);showRide(true);snapCam();drawMini()}
function showRide(on){for(const i of['bJump','bTurbo','bLook','stick','speed'])$(i).classList.toggle('hide',!on);$('look').classList.toggle('hide',on)}
function menu(){phase='menu';mode='menu';$('hud').classList.add('hide');$('end').classList.add('hide');$('menu').classList.remove('hide');me.g.visible=ri.g.visible=false}
function lookOn(){if(phase!=='ride')return;phase='look';Object.assign(look,{a:me.h+Math.PI+.6,p:.3,d:8});showRide(false);turboOn=false;$('look').firstChild.textContent=mode==='free'?'Wische zum Umschauen.':'Uhr und Gegner warten. Wische zum Umschauen.'}
function lookOff(){if(phase!=='look')return;phase='ride';showRide(true);snapCam()}
function jump(){if(phase==='ride'&&fallT<=0&&air<.12){me.vy=Math.max(me.vy,0)+5.1;me.y+=.05;air=.2;snd('hop')}}
function finish(){const win=ri.s<ROUTES[mode].L-16;phase='end';const t=Math.round(time*10)/10,k=mode+diff,rec=!best[k]||t<best[k];if(rec&&win){best[k]=t;try{localStorage.setItem('cokyasar-best',JSON.stringify(best))}catch(e){}}
  $('end').querySelector('h2').textContent=win?'Gewonnen!':'Knapp Zweiter!';$('end').querySelector('p').textContent=win?(rec?'Neue Bestzeit. Das ganze Dorf jubelt dir zu.':'Das ganze Dorf jubelt dir zu.'):'Memo war einen Tick schneller. Gleich noch einmal?';$('eT').textContent=fmt(t);$('eF').textContent=falls;$('eD').textContent=ate;snd(win?'win':'ding');if(win)confetti();setTimeout(()=>{if(phase==='end'){$('end').classList.remove('hide');$('hud').classList.add('hide')}},1700);msg(win?'Aferin! Gewonnen!':'Ziel!',1.6)}
const fmt=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');

/* ---------- Bewegung ---------- */
function vertical(b,dt){const g=groundAt(b.x,b.z);b.vy-=15*dt;const y0=b.y;b.y+=b.vy*dt;if(b.y<=g){const was=b.vy;b.y=g;const up=(g-y0)/dt;b.vy=clamp(up,-14,7);if(b.air>.35&&b===me){snd('land')}b.air=0}else b.air=(b.air||0)+dt;if(b===me)air=b.air}
const cruise=(v,sl,tb)=>{const top=tb?24:15.5;return 5.2*Math.max(0,1-v/top)*(v<top?1:0)+(tb?5:0)-sl*9.8*(sl>0?.55:.95)-.0024*v*v-.1};
function crash(){fallT=1.25;falls++;me.fv=me.v;me.v=0;me.vy=2.2;msg(OUCH[(falls-1)%OUCH.length],1.9);snd('fall')}
function step(dt){T+=dt;
  if(phase==='count'){const a=Math.ceil(count);count-=dt;const b=Math.ceil(count);if(b!==a&&b>0&&b<4){msg(String(b),.8);snd('beep')}if(count<=0){phase='ride';msg('Haydi!',1);snd('go')}}
  if(phase!=='ride'&&phase!=='end')return;
  const rt=ROUTES[mode],race=!!rt;if(phase==='ride')time+=dt;inv-=dt;
  /* Spieler */
  if(fallT>0){fallT-=dt;me.fv*=Math.exp(-3*dt);const nx=me.x+Math.sin(me.h)*me.fv*dt*.35,nz=me.z+Math.cos(me.h)*me.fv*dt*.35;let ok=true;solids.near(nx,nz,1,()=>{});me.x=nx;me.z=nz;vertical(me,dt);
    if(fallT<=0){if(race){const q=at(rt,pi*2);me.x=q.x;me.z=q.z;me.h=q.h}else{const r=nearRoad(me.x,me.z,60);if(r){me.x=r.o.x;me.z=r.o.z;const h=Math.atan2(r.o.dx,r.o.dz);me.h=Math.abs(wrap(h-me.h))<1.57?h:h+Math.PI}}me.y=groundAt(me.x,me.z);me.vy=0;me.v=8;inv=2.6;turbo=Math.min(1,turbo+.35)}}
  else{
    let u=clamp((input.k.r?1:0)-(input.k.l?1:0)+input.sx,-1,1),lim=99,as=0,off=0;const nr=nearRoad(me.x,me.z,30);off=nr?Math.max(0,nr.d):9;
    if(race){let bi=pi,bd=1e9;for(let i=Math.max(0,pi-4);i<Math.min(rt.n,pi+22);i++){const d=Math.hypot(rt.p[i][0]-me.x,rt.p[i][1]-me.z);if(d<bd){bd=d;bi=i}}pi=bi;
      const q=at(rt,pi*2+4+me.v*.5),h=Math.atan2(q.x-me.x,q.z-me.z);as=clamp(wrap(h-me.h)*2.6,-1,1);const c=Math.abs(wrap(at(rt,pi*2+9+me.v*1.0).h-at(rt,pi*2+2).h));lim=26-19*clamp(c-.14,0,1.05);
      if(bd>26){fallT=.01;me.fv=0;msg('Zurück auf die Strecke',1.4)}}
    else if(nr){const o=nr.o,h0=Math.atan2(o.dx,o.dz),s=Math.abs(wrap(h0-me.h))<1.57?1:-1,lat=((me.x-o.x)*o.dz-(me.z-o.z)*o.dx)*s,h=h0+(s<0?Math.PI:0)-Math.atan(lat/7);const dv=wrap(h-me.h);if(off<4&&Math.abs(dv)<1.2)as=clamp(dv*2,-1,1);lim=21}
    // Lenkung: + = rechts. Rechts herum heißt bei uns kleinerer Winkel h.
    const want=clamp(-u*1.05+as*(1-Math.abs(u)*.86),-1,1);me.st+=(want-me.st)*Math.min(1,dt*9);const rate=2.75/(1+me.v*.045);if(air<.15||1)me.h+=me.st*rate*(me.v<1?me.v:1)*dt*(air>.2?.4:1);
    const e=1.6,sl=(H(me.x+Math.sin(me.h)*e,me.z+Math.cos(me.h)*e)-H(me.x-Math.sin(me.h)*e,me.z-Math.cos(me.h)*e))/(2*e);
    turboOn=(input.k.t||input.turbo)&&turbo>0;if(turboOn){turbo=Math.max(0,turbo-dt*.3)}
    if(input.k.b||input.brake)me.v=Math.max(0,me.v-13*dt);
    else if(air<.15){me.v+=cruise(me.v,sl,turboOn)*dt;if(off>.4)me.v-=(me.v>8?(me.v-8)*1.5:0)*Math.min(1,off/2.5)*dt;if(me.v>lim)me.v-=Math.min(me.v-lim,17*dt);if(me.v<6)me.v+=8*dt}
    me.v=clamp(me.v,0,27);me.x+=Math.sin(me.h)*me.v*dt;me.z+=Math.cos(me.h)*me.v*dt;me.x=clamp(me.x,-690,770);me.z=clamp(me.z,-745,715);vertical(me,dt);
    const hit=(nx,nz,dep,k)=>{me.x+=nx*dep;me.z+=nz*dep;const im=-(Math.sin(me.h)*nx+Math.cos(me.h)*nz)*me.v;if(im>(k==='rock'?4:9)&&inv<=0){crash();return}if(im>0){me.v=Math.max(2,me.v-im*.55);const tx=-nz,tz=nx,s=Math.sin(me.h)*tx+Math.cos(me.h)*tz>=0?1:-1,h=Math.atan2(tx*s+nx*.25,tz*s+nz*.25);me.h+=wrap(h-me.h)*.5}};
    const y0=me.y-H(me.x,me.z),test=o=>{if(fallT>0)return;if((o.k==='wall'||o.k==='bin'||o.k==='rock')&&y0>1||race&&o.k==='wall'&&off>1)return;const dx=me.x-o.x,dz=me.z-o.z;
      if(o.r!==undefined){const d=Math.hypot(dx,dz),m=o.r+.35;if(d<m&&d>.001)hit(dx/d,dz/d,m-d,o.k)}
      else{const uu=dx*o.c-dz*o.s,v=dx*o.s+dz*o.c,ex=o.w+.4-Math.abs(uu),ez=o.d+.4-Math.abs(v);if(ex>0&&ez>0){let lx=0,lz=0,dep;if(ex<ez){lx=Math.sign(uu)||1;dep=ex}else{lz=Math.sign(v)||1;dep=ez}hit(lx*o.c+lz*o.s,-lx*o.s+lz*o.c,dep,o.k)}}};
    solids.near(me.x,me.z,2,test);if(inv<=0)rocks.forEach(test);
    // Hängt jemand fest, geht es nach ein paar Sekunden von selbst auf der Straße weiter.
    const far=race?pi>best0+2:Math.hypot(me.x-stX,me.z-stZ)>3;if(far||me.v<.1&&(input.k.b||input.brake)){best0=pi;stX=me.x;stZ=me.z;stT=0}else if(phase==='ride'&&(stT+=dt)>4.5){stT=0;fallT=.01;me.fv=0;msg('Zurück auf die Strecke',1.4)}
    if(race&&phase==='ride'&&pi*2>=rt.L-17)finish()}
  if(race&&phase==='end'){me.v=Math.max(0,me.v-7*dt)}
  for(const c of cones){c.m.rotation.y=T*2+c.x;if(!c.on){if(mode==='free'&&(c.t-=dt)<0){c.on=c.m.visible=true}continue}const d=Math.hypot(c.x-me.x,c.z-me.z);if(d<1.7&&Math.abs(c.y-me.y-.7)<1.8&&fallT<=0){c.on=c.m.visible=false;c.t=60;ate++;turbo=Math.min(1,turbo+.3);snd('ding');msg('Dondurma!',.7)}}
  /* Gegner */
  if(race){const a=at(rt,ri.s),b=at(rt,ri.s+4),sl=(H(b.x,b.z)-H(a.x,a.z))/4,ps=pi*2,gap=ri.s-ps,E=rt.L-17;let c=Math.abs(wrap(at(rt,ri.s+9+ri.v).h-a.h)),lim=25-18*clamp(c-.16,0,1.05);
    let acc=cruise(ri.v,sl,false),f=1;
    if(diff===0){const goal=ri.s>E-260?-9:-9+17*Math.max(0,Math.sin(ri.s*.0115-.4));f=clamp(1-(gap-goal)/38,.45,1.3)}else f=clamp(1.02-(gap-2)/110,.8,1.14);
    ri.v+=acc*dt;const top=Math.max(6,Math.min(lim,diff?17:Math.max(9,(me.v>7?me.v:14)))*f);if(ri.v>top)ri.v-=Math.min(ri.v-top,14*dt);else ri.v+=Math.min(top-ri.v,4*dt);if(ri.v<3.5)ri.v+=4*dt;
    if(diff===0&&fallT>0)ri.v=Math.min(ri.v,3);
    if(diff===0&&ri.s>E-45&&gap>-3&&phase==='ride'){if(!flat){flat=true;msg('Memo hat einen Platten!',2)}} if(flat)ri.v=ri.s<E-12?Math.min(ri.v,1.5):0;
    ri.s=Math.min(ri.s+ri.v*dt,rt.L-1);let to=Math.sin(ri.s*.021)*1.15;for(const k of rocks)if(k.s-ri.s>-2&&k.s-ri.s<16)to=-Math.sign(k.o)*.9;if(gap>-9&&gap<4&&phase==='ride'){const lat=(me.x-a.x)*Math.cos(a.h)-(me.z-a.z)*Math.sin(a.h);if(Math.abs(lat-ri.o)<1.1)to=lat>0?lat-1.7:lat+1.7}ri.o+=clamp(to-ri.o,-1.6*dt,1.6*dt);
    const q=at(rt,ri.s,ri.o);ri.st+=(clamp(wrap(q.h-ri.h)/dt/2.2,-1,1)-ri.st)*Math.min(1,dt*5);ri.x=q.x;ri.z=q.z;ri.h=q.h;vertical(ri,dt)}
}
function place(b,dt,moving){const e=.6,fx=Math.sin(b.h),fz=Math.cos(b.h);b.g.position.set(b.x,b.y,b.z);b.g.rotation.order='YXZ';b.g.rotation.y=b.h;let pt=-Math.atan2(groundAt(b.x+fx*e,b.z+fz*e)-groundAt(b.x-fx*e,b.z-fz*e),2*e);if((b.air||0)>.12)pt=-clamp(b.vy*.05,-.35,.3);b.g.rotation.x+=(pt-b.g.rotation.x)*Math.min(1,dt*12);
  const fall=b===me&&fallT>0?smooth(0,.35,1.25-fallT)*smooth(0,.3,fallT):0;b.lean.rotation.z=-b.st*Math.min(1,b.v/8)*.5*(b===me?1:1)*-1*-1-fall*1.45;b.man.position.set(fall*.7,fall*.12,fall*.5);b.man.rotation.y=fall*1.2;
  b.spin+=b.v*dt/.37;const ped=moving&&b.v<19&&!((b.air||0)>.12);if(ped)b.ph+=dt*clamp(b.v*.7,3,10);b.pose(b.ph,b.spin);if(!fall){b.man.position.y=(b.air||0)>.12?.12:Math.sin(b.ph*2)*.012}}

/* ---------- Kamera ---------- */
const cp=V(),ct=V();let camH=0;
function snapCam(){camH=me.h;cam.userData.s=true}
function camera(dt){
  if(phase==='menu'){const a=T*.045,x=60+Math.cos(a)*210,z=10+Math.sin(a)*190;cam.position.set(x,Math.max(H(x,z)+34,H(60,10)+62),z);cam.lookAt(40,H(40,10)+(innerWidth<innerHeight?-30:-14),10);return}
  if(phase==='look'){const c=Math.cos(look.p),x=me.x+Math.sin(look.a)*c*look.d,z=me.z+Math.cos(look.a)*c*look.d,y=me.y+1.4+Math.sin(look.p)*look.d;cp.set(x,Math.max(y,H(x,z)+.6),z);cam.position.lerp(cp,1-Math.exp(-dt*9));ct.lerp(V(me.x,me.y+1.4,me.z),1-Math.exp(-dt*9));cam.lookAt(ct);return}
  if(!input.lookId)rideYaw*=Math.exp(-dt*2.4);camH+=wrap(me.h-camH)*(1-Math.exp(-dt*4.2));const h=camH+rideYaw,far=[5.4,9.5,2.9][camMode]+me.v*.05,up=[2.35,4.6,1.75][camMode],x=me.x-Math.sin(h)*far,z=me.z-Math.cos(h)*far;
  let y=Math.max(me.y+up,H(x,z)+1.1);cp.set(x,y,z);
  solids.near(x,z,1.5,o=>{if(o.k==='house'){const dx=x-o.x,dz=z-o.z,u=dx*o.c-dz*o.s,v=dx*o.s+dz*o.c;if(Math.abs(u)<o.w+.4&&Math.abs(v)<o.d+.4){cp.x=lerp(me.x,x,.45);cp.z=lerp(me.z,z,.45);cp.y+=1.2}}});
  const k=cam.userData.s?1:1-Math.exp(-dt*8);cam.position.x+=(cp.x-cam.position.x)*Math.min(1,k*1.6);cam.position.z+=(cp.z-cam.position.z)*Math.min(1,k*1.6);cam.position.y+=(cp.y-cam.position.y)*k;ct.set(me.x+Math.sin(h)*3.2,me.y+1.15,me.z+Math.cos(h)*3.2);cam.userData.s=false;cam.lookAt(ct);
  const f=(innerWidth<innerHeight?72:60)+clamp(me.v-8,0,16)*.55+(turboOn?7:0);zoomed+=(f-zoomed)*(1-Math.exp(-dt*5));if(Math.abs(cam.fov-zoomed)>.05){cam.fov=zoomed;cam.updateProjectionMatrix()}}

/* ---------- Karte und Anzeigen ---------- */
const big=document.createElement('canvas'),MS=.8;big.width=1500*MS;big.height=1550*MS;const mx=x=>(x+640)*MS,mz=z=>(z+680)*MS;
function drawMini(){const g=big.getContext('2d');g.fillStyle='#a5b876';g.fillRect(0,0,big.width,big.height);g.fillStyle='#7f9a63';for(let i=0;i<150;i++)for(let j=0;j<155;j++){const x=i*10-640,z=j*10-680;if(forest(x+5,z+5))g.fillRect(mx(x),mz(z),8.5,8.5)}
  g.lineCap=g.lineJoin='round';const ln=(p,w,c)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();p.forEach((q,i)=>i?g.lineTo(mx(q[0]),mz(q[1])):g.moveTo(mx(q[0]),mz(q[1])));g.stroke()};ROADS.forEach(r=>ln(r.p,r.w*MS+3,'#fff'));if(ROUTES[mode])ln(ROUTES[mode].p,6,'#ffc63a');
  MAP.houses.forEach(h=>h.slice(2).forEach(([x,y,w,d])=>{g.save();g.translate(mx(x),mz(-y));g.rotate(h[0]*Math.PI/180);g.fillStyle=h[1]?'#b5432f':'#8b8680';g.fillRect(-w*MS/2,-d*MS/2,w*MS,d*MS);g.restore()}))}
const mini=$('mini').getContext('2d');
function hud(){const g=mini;g.clearRect(0,0,248,248);g.save();g.beginPath();g.arc(124,124,124,0,TAU);g.clip();g.fillStyle='#a5b876';g.fillRect(0,0,248,248);g.translate(124,124);g.rotate(camH+Math.PI);g.scale(1.25,1.25);g.drawImage(big,-mx(me.x),-mz(me.z));
  const dot=(x,z,c)=>{g.fillStyle=c;g.strokeStyle='#fff';g.lineWidth=2;g.beginPath();g.arc((x-me.x)*MS,(z-me.z)*MS,6,0,TAU);g.fill();g.stroke()};if(mode!=='free')dot(ri.x,ri.z,'#2d6fb3');g.restore();g.fillStyle='#c8402c';g.strokeStyle='#fff';g.lineWidth=4;g.beginPath();g.moveTo(124,108);g.lineTo(137,138);g.lineTo(124,130);g.lineTo(111,138);g.closePath();g.stroke();g.fill();
  $('speed').firstChild.textContent=Math.round(me.v*3);$('turbo').firstChild.style.width=turbo*100+'%';$('alt').textContent=Math.round(me.y+BASE)+' m Höhe';
  if(mode!=='free'){const L=ROUTES[mode].L-17,d=pi*2-ri.s;$('pos').textContent=d>=0?'1.':'2.';$('time').textContent=fmt(time);$('gap').textContent=d>=0?`Memo ${Math.round(d)} m hinter dir`:`Memo ${Math.round(-d)} m vor dir`;$('bar').children[1].style.left=clamp(pi*2/L,0,1)*100+'%';$('bar').children[0].style.left=clamp(ri.s/L,0,1)*100+'%'}}

/* ---------- Staub und Konfetti ---------- */
const DN=60,dg=new T3.InstancedMesh(new T3.IcosahedronGeometry(.16,0),new T3.MeshBasicMaterial({color:'#d9c7a2',transparent:true,opacity:.42,depthWrite:false}),DN),dust=Array.from({length:DN},()=>({t:0}));dg.frustumCulled=false;scene.add(dg);let di=0,dt0=0;const mm=new T3.Matrix4;
let conf=null;function confetti(){const n=160,m=new T3.InstancedMesh(new T3.PlaneGeometry(.12,.2),new T3.MeshBasicMaterial({side:T3.DoubleSide}),n),a=[];for(let i=0;i<n;i++){a.push({x:me.x+Math.sin(me.h)*5+rr(-3,3),y:me.y+3+rnd()*2,z:me.z+Math.cos(me.h)*5+rr(-3,3),vx:rr(-3,3),vy:rr(2,7),vz:rr(-3,3),r:rnd()*6});m.setColorAt(i,C(pick(['#c8402c','#ffc63a','#3f6b3a','#2d6fb3','#fff'])))}m.frustumCulled=false;scene.add(m);conf={m,a,t:4}}
const ob=new T3.Object3D;function fx(dt){dt0-=dt;if(phase==='ride'&&me.v>6&&air<.1&&dt0<0){dt0=.035;const r=nearRoad(me.x,me.z,10);if(!r||r.d>0||r.o.r.t===2||turboOn){const d=dust[di=(di+1)%DN];Object.assign(d,{t:.8,x:me.x-Math.sin(me.h)*.6,y:me.y+.08,z:me.z-Math.cos(me.h)*.6,a:rnd()*6})}}
  dust.forEach((d,i)=>{d.t-=dt;const s=d.t>0?(1-d.t/.8)*3+.5:0;ob.position.set(d.x||0,(d.y||0)+(.8-Math.max(0,d.t))*.6,d.z||0);ob.rotation.set(d.a||0,0,0);ob.scale.setScalar(s*Math.min(1,Math.max(0,d.t)*3));ob.updateMatrix();dg.setMatrixAt(i,ob.matrix)});dg.instanceMatrix.needsUpdate=true;
  if(conf){conf.t-=dt;conf.a.forEach((c,i)=>{c.vy-=5*dt;c.vy=Math.max(c.vy,-1.6);c.vx*=1-dt;c.vz*=1-dt;c.x+=c.vx*dt;c.y+=c.vy*dt;c.z+=c.vz*dt;c.r+=dt*6;ob.position.set(c.x,c.y,c.z);ob.rotation.set(c.r,c.r*.7,0);ob.scale.setScalar(1);ob.updateMatrix();conf.m.setMatrixAt(i,ob.matrix)});conf.m.instanceMatrix.needsUpdate=true;if(conf.t<0){scene.remove(conf.m);conf.m.dispose();conf=null}}}

/* ---------- Ton ---------- */
let ac=null,wind,tick,master,quiet=false,birdT=2,tickT=0;
function audio(){if(ac){ac.state==='suspended'&&ac.resume();return}try{ac=new(window.AudioContext||window.webkitAudioContext)()}catch(e){return}master=ac.createGain();master.gain.value=quiet?0:.7;master.connect(ac.destination);const b=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;const s=ac.createBufferSource();s.buffer=b;s.loop=true;const f=ac.createBiquadFilter();f.type='bandpass';f.frequency.value=500;f.Q.value=.6;wind=ac.createGain();wind.gain.value=0;s.connect(f).connect(wind).connect(master);s.start();audio.noise=b}
function tone(f,t,d,v=.15,type='sine',f2){if(!ac)return;const o=ac.createOscillator(),g=ac.createGain(),n=ac.currentTime+t;o.type=type;o.frequency.setValueAtTime(f,n);if(f2)o.frequency.exponentialRampToValueAtTime(f2,n+d);g.gain.setValueAtTime(0,n);g.gain.linearRampToValueAtTime(v,n+.012);g.gain.exponentialRampToValueAtTime(.0008,n+d);o.connect(g).connect(master);o.start(n);o.stop(n+d+.02)}
function thud(v,fq=300,d=.25){if(!ac)return;const s=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain(),n=ac.currentTime;s.buffer=audio.noise;f.type='lowpass';f.frequency.value=fq;g.gain.setValueAtTime(v,n);g.gain.exponentialRampToValueAtTime(.001,n+d);s.connect(f).connect(g).connect(master);s.start(n);s.stop(n+d)}
function snd(k){if(!ac)return;({ding(){tone(880,0,.18);tone(1320,.08,.3)},hop(){tone(260,0,.18,.1,'triangle',520)},land(){thud(.6)},fall(){thud(.9,500,.4);tone(200,0,.4,.15,'triangle',70)},beep(){tone(440,0,.18,.18,'triangle')},go(){tone(660,0,.4,.2,'triangle')},win(){[523,659,784,1047,784,1047].forEach((f,i)=>tone(f,i*.13,.35,.16,'triangle'));for(let i=0;i<9;i++)setTimeout(()=>thud(.25,2600,.12),i*110)}})[k]()}
function sound(dt){if(!ac)return;const rv=phase==='ride'?me.v:0;wind.gain.setTargetAtTime(rv*rv*.0011+(phase==='look'?.02:0),ac.currentTime,.2);birdT-=dt;if(birdT<0){birdT=1.5+Math.random()*5;const b=2300+Math.random()*1500;for(let i=0;i<2+Math.random()*4;i++)tone(b,i*.11,.08,.018,'sine',b*1.25)}
  if(rv>2&&air<.1&&me.v>=15){tickT-=dt*me.v;if(tickT<0){tickT=.9;tone(3200,0,.02,.02,'square')}}}

/* ---------- Eingaben ---------- */
const KEY={ArrowLeft:'l',a:'l',A:'l',ArrowRight:'r',d:'r',D:'r',ArrowDown:'b',s:'b',S:'b',Shift:'t',ArrowUp:'t',w:'t',W:'t'};
addEventListener('keydown',e=>{const k=KEY[e.key];if(k){input.k[k]=true;if(phase!=='menu')e.preventDefault()}else if(e.key===' '&&phase!=='menu'&&phase!=='end'){e.preventDefault();phase==='look'?lookOff():jump()}else if(e.key==='Enter'||e.key==='e'){if(phase==='look'){e.preventDefault();lookOff()}else if(phase==='ride')lookOn()}});
addEventListener('keyup',e=>{const k=KEY[e.key];if(k)input.k[k]=false});
const cv=$('c');let steerId=null,sx0=0;const ptr=new Map();let pinch=0;
cv.addEventListener('pointerdown',e=>{audio();ptr.set(e.pointerId,[e.clientX,e.clientY]);cv.setPointerCapture(e.pointerId);if(phase==='look'||phase==='menu')return;if(e.clientX<innerWidth*.56&&steerId===null){steerId=e.pointerId;sx0=e.clientX}else input.lookId=e.pointerId});
cv.addEventListener('pointermove',e=>{const p=ptr.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];p[0]=e.clientX;p[1]=e.clientY;
  if(phase==='look'){if(ptr.size>=2){const[a,b]=[...ptr.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)look.d=clamp(look.d*pinch/d,3,150);pinch=d}else{look.a-=dx*.007;look.p=clamp(look.p+dy*.005,-.1,1.45)}return}
  if(e.pointerId===steerId){const r=clamp(innerWidth*.09,46,95);let v=e.clientX-sx0;if(Math.abs(v)>r)sx0=e.clientX-Math.sign(v)*r;v=clamp(v/r,-1,1);input.sx=Math.sign(v)*Math.pow(Math.abs(v),1.25);$('stick').firstChild.style.transform=`translateX(${v*50}px)`}
  else if(e.pointerId===input.lookId)rideYaw=clamp(rideYaw-dx*.008,-3,3)});
const up=e=>{ptr.delete(e.pointerId);pinch=0;if(e.pointerId===steerId){steerId=null;input.sx=0;$('stick').firstChild.style.transform=''}if(e.pointerId===input.lookId)input.lookId=null};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
cv.addEventListener('wheel',e=>{if(phase==='look')look.d=clamp(look.d*(1+Math.sign(e.deltaY)*.12),3,150)},{passive:true});
for(const ev of['gesturestart','contextmenu','dblclick'])document.addEventListener(ev,e=>e.preventDefault());
const hold=(id,on,off)=>{const b=$(id);b.addEventListener('pointerdown',e=>{e.preventDefault();audio();b.classList.add('on');on()});for(const v of['pointerup','pointercancel','pointerleave'])b.addEventListener(v,()=>{b.classList.remove('on');off&&off()})};
hold('bJump',jump);hold('bTurbo',()=>input.turbo=true,()=>input.turbo=false);
$('bLook').onclick=lookOn;$('bGo').onclick=lookOff;$('zIn').onclick=()=>look.d=clamp(look.d/1.6,3,150);$('zOut').onclick=()=>look.d=clamp(look.d*1.6,3,150);
$('bCam').onclick=()=>{camMode=(camMode+1)%3};$('bSnd').onclick=()=>{audio();quiet=!quiet;if(master)master.gain.value=quiet?0:.7;$('bSnd').querySelector('.w').style.display=quiet?'none':''};$('bHome').onclick=menu;$('home').onclick=menu;$('again').onclick=()=>start(mode);
document.querySelectorAll('#modes button').forEach(b=>b.onclick=()=>{audio();start(b.dataset.m)});document.querySelectorAll('#diff button').forEach(b=>b.onclick=()=>{diff=+b.dataset.d;document.querySelectorAll('#diff button').forEach(q=>q.setAttribute('aria-pressed',q===b))});
let hidden=false;document.addEventListener('visibilitychange',()=>{hidden=document.hidden;if(ac)hidden?ac.suspend():ac.resume();if(hidden&&phase==='ride')lookOn()});

/* ---------- Schleife ---------- */
let last=0,cullT=0,slow=0,frames=0;
function frame1(now){requestAnimationFrame(frame1);const raw=(now-last)/1000;last=now;const dt=Math.min(raw,.05);if(hidden)return;tickAll(dt);
  if(raw<.5){slow+=raw;if(++frames===90){const f=slow/90;if(f>1/38&&ratio>.8){ratio=Math.max(.8,ratio*.82);R.setPixelRatio(ratio);size();if(f>1/26&&sun.castShadow&&ratio<1.1)sun.castShadow=false}slow=frames=0}}}
function tickAll(dt,draw=true){const n=Math.max(1,Math.ceil(dt/.017));for(let i=0;i<n;i++)step(dt/n);if(phase==='menu'||phase==='look')T+=dt*(phase==='count'?0:1);
  if(phase!=='menu'){place(me,dt,phase==='ride'&&fallT<=0);if(mode!=='free')place(ri,dt,phase==='ride');me.g.visible=!(inv>0&&Math.floor(T*9)%2&&fallT<=0)}
  if(!draw)return;camera(dt);const px=phase==='menu'?1e5:me.x,pz=phase==='menu'?1e5:me.z;movePeople(dt,T,phase==='menu'?-7:px,phase==='menu'?60:pz);fx(dt);if(phase!=='menu')hud();if(msgT>0&&(msgT-=dt)<=0)$('msg').style.opacity=0;sound(dt);
  const fxx=phase==='menu'?20:me.x,fz=phase==='menu'?20:me.z,fy=H(fxx,fz);sun.target.position.set(Math.round(fxx/2)*2,fy,Math.round(fz/2)*2);sun.position.copy(sun.target.position).add(V(-77,87,63));
  W.sky.position.copy(cam.position);cullT-=dt;if(cullT<0){cullT=.25;for(const f of W.far)f.m.visible=Math.hypot(f.x-cam.position.x,f.z-cam.position.z)<f.d}
  if(mode!=='free'&&mode!=='menu')ri.g.visible=Math.hypot(ri.x-cam.position.x,ri.z-cam.position.z)>2.1;
  R.render(scene,cam)}
window.__spiel={cam,scene,start,tickAll,step,me,ri,input,ROUTES,lookOn,look,get s(){return{phase,time,pi,falls,ate,air,fallT,L:ROUTES[mode]?.L,off:nearRoad(me.x,me.z,30)?.d}},info:()=>R.info.render,tp(x,z,h){Object.assign(me,{x,z,h,v:0,y:groundAt(x,z)});snapCam()},set diff(v){diff=v},R};
menu();$('load').classList.add('hide');requestAnimationFrame(t=>{last=t;frame1(t)});
})();
