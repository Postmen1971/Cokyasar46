// Gewehr und Arme aus der Ich-Sicht
import * as T from 'three';
import {clone} from './../lib/utils/SkeletonUtils.js';
import {Builder} from './build.js';
import {soldierSource,soldierMat,ik,tints} from './soldier.js';
import {patch} from './world.js';
const F=(u,v,w)=>[w,v,-u];const lathe=(b,m,pts,c,x=0,y=0)=>{const g=new T.LatheGeometry(pts.map(p=>new T.Vector2(p[1],p[0])),26);g.rotateX(-Math.PI/2);b.geo(m,g,new T.Matrix4().setPosition(x,y,0),c)};
const ext=(b,m,pts,w,c,bv=.004)=>{const g=new T.ExtrudeGeometry(new T.Shape(pts.map(p=>new T.Vector2(...p))),{depth:w-2*bv,bevelEnabled:true,bevelSize:bv,bevelThickness:bv,bevelSegments:3,curveSegments:10});g.translate(0,0,-w/2+bv);g.rotateY(Math.PI/2);b.geo(m,g,new T.Matrix4,c)};
export function makeGun(r,sc,sd){const G=new T.Group,b=new Builder,S='#262725',D='#1c1d1c',C=r.col,L=(r.long?.72:.62)+(r.heavy?.12:0),k=r.heavy?1.25:1;const add=(fn)=>{const g=new T.Group;fn(b);b.flush(g,{cast:false});g.traverse(o=>{o.castShadow=false;o.frustumCulled=false});G.add(g);return g};
  add(b=>{// Schaft: Vorderschaft, Griffstück, Kolben mit Wangenauflage
    ext(b,'paint',[[.4,.002],[.4,-.03],[.33,-.042],[.05,-.046],[.04,-.06],[-.075,-.058],[-.09,-.05],[-.1,-.075],[-.125,-.135],[-.165,-.14],[-.172,-.125],[-.15,-.06],[-.16,-.035],[-.2,-.028],[-.23,-.05],[-.3,-.082],[-.42,-.1],[-.428,-.09],[-.428,.022],[-.42,.03],[-.24,.034],[-.23,.012],[-.16,.004],[-.1,.004]],.046*k,C,.009);
    ext(b,'rubber',[[-.428,.028],[-.428,-.1],[-.448,-.1],[-.45,.02]],.044*k,'#3a3a38',.004);ext(b,'paint',[[-.25,.03],[-.38,.03],[-.38,.046],[-.26,.046]],.034,'#2d2e2b',.006);
    for(let i=0;i<7;i++)b.box('steel',F,.12+i*.036,.142+i*.036,-.028,-.016,.0225*k,.0245*k,'#121212',{ao:1});for(let i=0;i<7;i++)b.box('steel',F,.12+i*.036,.142+i*.036,-.028,-.016,-.0245*k,-.0225*k,'#121212',{ao:1});
    ext(b,'steel',[[.1,.0],[.1,.032],[-.12,.034],[-.135,.02],[-.135,.0]],.036*k,S,.005);b.box('steel',F,-.13,.1,.036,.044,-.011,.011,D,{ao:1});for(let i=0;i<14;i++)b.box('steel',F,-.125+i*.016,-.117+i*.016,.044,.048,-.0105,.0105,D,{ao:1});
    lathe(b,'steel',[[.08,0],[.08,.0165*k],[.18,.0155*k],[.24,.0125*k],[L,.0098*k],[L,0]],S,0,.014);
    if(sd)lathe(b,'steel',[[L-.04,0],[L-.04,.018],[L-.03,.0205*k],[L+.17,.0205*k],[L+.18,.018],[L+.18,.0055],[L+.17,0]],'#1a1b1a',0,.014);else{lathe(b,'steel',[[L-.01,0],[L-.01,.014*k],[L+.055,.014*k],[L+.06,.011],[L+.06,.005],[L+.05,0]],D,0,.014);for(const v of[.008,.026,.044])b.box('steel',F,L+v-.004,L+v+.004,.009,.019,-.0148*k,.0148*k,'#050505',{ao:1})}
    b.box('steel',F,-.085,-.02,-.066,-.062,-.006,.006,D,{ao:1});b.box('steel',F,-.022,-.017,-.066,-.045,-.006,.006,D,{ao:1});b.box('steel',F,-.058,-.052,-.062,-.04,-.004,.004,'#444',{ao:1});
    for(const s of[-1,1])b.box('steel',F,.17,.38,-.052,-.043,s*.014-.004,s*.014+.004,D,{ao:1});b.box('steel',F,.36,.39,-.05,-.03,-.02,.02,D,{ao:1});
    // Zielfernrohr
    const y=.094,z=sc.z.at(-1)>12?1.12:1;lathe(b,'steel',[[-.165,.0165],[-.165,.021],[-.1,.0215],[-.085,.0165],[-.045,.0155],[.06,.0155],[.085,.0205*z],[.13,.0275*z],[.2,.0285*z],[.2,.0255*z],[.17,.024*z]],'#1b1c1b',0,y);for(const u of[-.055,.045]){lathe(b,'steel',[[u-.009,.0157],[u-.009,.0205],[u+.009,.0205],[u+.009,.0157]],D,0,y);b.box('steel',F,u-.009,u+.009,.046,y-.012,-.011,.011,D,{ao:1})}
    const kn=(x,yy,ax)=>{const g=new T.CylinderGeometry(.0105,.0115,.02,18);if(ax)g.rotateZ(Math.PI/2);b.geo('steel',g,new T.Matrix4().setPosition(x,yy,.005),'#222')};kn(0,y+.024);kn(.024,y,1);{const g=new T.CylinderGeometry(.0252*z,.0252*z,.002,24);g.rotateX(Math.PI/2);b.geo('glass',g,new T.Matrix4().setPosition(0,y,-.186),'#fff')}{const g=new T.CylinderGeometry(.0175,.0175,.002,24);g.rotateX(Math.PI/2);b.geo('glass',g,new T.Matrix4().setPosition(0,y,.158),'#fff')}
  });
  const bolt=add(b=>{b.box('steel',F,-.13,.0,.012,.028,-.009,.009,'#8b8d8a',{ao:1});const g=new T.CylinderGeometry(.0045,.0045,.055,10);b.geo('steel',g,new T.Matrix4().compose(new T.Vector3(.04,.004,.085),new T.Quaternion().setFromEuler(new T.Euler(0,0,1.05)),new T.Vector3(1,1,1)),'#7d7f7c');b.geo('steel',new T.SphereGeometry(.0105,14,10),new T.Matrix4().setPosition(.066,-.011,.085),'#222')});
  const mag=add(b=>{ext(b,'steel',[[.075,-.03],[.0,-.03],[-.004,-.1-(r.mag>6?.045:0)],[.067,-.108-(r.mag>6?.045:0)]],.026,'#20211f',.003)});
  const tip=new T.Object3D;tip.position.set(0,.014,-(L+(sd?.2:.08)));G.add(tip);G.userData={bolt,mag,tip};
  G.traverse(o=>{if(o.isMesh){const c=o.material.clone();c.onBeforeCompile=()=>{};c.customProgramCacheKey=()=>'vm';if(o.userData.mat==='steel'){c.metalness=.7;c.roughness=.42;c.envMapIntensity=.9}if(o.userData.mat==='paint'){c.map=c.map;c.metalness=.05;c.roughness=.7;c.envMapIntensity=.6}o.material=c}});return G}
export class Arms{constructor(tint){const g=soldierSource(),s=clone(g.scene);this.root=new T.Group;this.root.add(s);this.b={};s.traverse(o=>{if(o.isBone)this.b[o.name.replace(/mixamorig:?/,'')]=o;if(o.isMesh){o.frustumCulled=false;o.castShadow=false;o.receiveShadow=true;if(/visor/i.test(o.name))o.visible=false;else{o.material=patch(soldierMat().clone(),{k:'arm',desat:.3,nosnow:1});o.material.color.set(tint);o.material.metalness=0;o.material.roughness=.85}}});const m=new T.AnimationMixer(s);m.clipAction(g.animations.find(a=>a.name==='Idle')).play();m.update(.1);
    for(const n of['Neck','LeftUpLeg','RightUpLeg'])this.b[n].scale.setScalar(.0001);
    this.root.updateMatrixWorld(true);this.sh=this.b.Neck.getWorldPosition(new T.Vector3);s.position.set(-this.sh.x,-this.sh.y-.2,-this.sh.z-.06);
    // Finger zum Greifen krümmen
    for(const n in this.b){const q=n.match(/^(Left|Right)Hand(Index|Middle|Ring|Pinky|Thumb)(\d)/);if(q&&q[3]<4){const t=q[2]==='Thumb';this.b[n].rotation.x+=t?.15:.62;if(t&&q[1]==='Right')this.b[n].rotation.z+=.7;}}}
  pose(rh,lh,cam){const s=new T.Vector3(1,0,0).applyQuaternion(cam.quaternion),d=new T.Vector3(0,-1,0).applyQuaternion(cam.quaternion);this.root.updateMatrixWorld(true);ik(this.b.RightArm,this.b.RightForeArm,this.b.RightHand,rh,d.clone().addScaledVector(s,.9));ik(this.b.LeftArm,this.b.LeftForeArm,this.b.LeftHand,lh,d.clone().addScaledVector(s,-.5))}}
