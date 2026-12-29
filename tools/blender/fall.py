# Fallbewegungen mit der Starrkörperphysik von Blender (Bullet) auf dem Skelett der Soldaten
import sys;sys.path.insert(0,'/home/claude/src/bl')
import bpy,math,json,numpy as np
from mathutils import Matrix,Vector,Quaternion
from skel import *
sk=Sk();cl=clips()
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float) # glTF -> Blender
P=lambda W,n:Vector(C@W[n][:3,3]/100)
J={'becken':'Bip01','brust':'Bip01_Spine1','kopf':'Bip01_Neck','oaL':'Bip01_L_UpperArm','uaL':'Bip01_L_Forearm','oaR':'Bip01_R_UpperArm','uaR':'Bip01_R_Forearm','osL':'Bip01_L_Thigh','usL':'Bip01_L_Calf','fL':'Bip01_L_Foot','osR':'Bip01_R_Thigh','usR':'Bip01_R_Calf','fR':'Bip01_R_Foot'}
def rot(axis,deg):return Matrix.Rotation(math.radians(deg),3,axis)
def bend(W,R,n,axis,deg): # Gelenk n in Weltachsen drehen
    i=sk.ix[n];pw=W[sk.n[sk.par[i]]][:3,:3];pw=pw/np.linalg.norm(pw,axis=0);a=np.array(Matrix.Rotation(math.radians(deg),3,axis));cur=W[n][:3,:3];cur=cur/np.linalg.norm(cur,axis=0);R[n]=mq(pw.T@a@cur)
def sim(name,clip,t0,knie,vel,spin,kopfv,dauer=1.75,fps=60,seed=0,ruck=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=fps;sc.frame_start=1;N=int(dauer*fps);sc.frame_end=N
    R,T=sample(cl[clip],t0);W=sk.fk(R,T)
    for s,k in(('L',knie[0]),('R',knie[1])):
        bend(W,R,f'Bip01_{s}_Thigh','X',-k*.55);W=sk.fk(R,T);bend(W,R,f'Bip01_{s}_Calf','X',k);W=sk.fk(R,T);bend(W,R,f'Bip01_{s}_Foot','X',-k*.45);W=sk.fk(R,T)
    T=dict(T);low=min(W[f'Bip01_{s}_Toe0'][1,3] for s in'LR')-1.2;T['Bip01']=np.array(T.get('Bip01',sk.T[sk.ix['Bip01']]),float);b=T['Bip01'].copy();b[1]-=low;T['Bip01']=b;W=sk.fk(R,T)
    bpy.ops.rigidbody.world_add();rw=sc.rigidbody_world;rw.substeps_per_frame=20;rw.solver_iterations=60;rw.point_cache.frame_end=N;col=bpy.data.collections.new('RB');sc.collection.children.link(col);rw.collection=col;cc=bpy.data.collections.new('RC');sc.collection.children.link(cc);rw.constraints=cc
    p=lambda n:P(W,n);head=p('Bip01_Head');tip=lambda s:p(f'Bip01_{s}_Hand')+(p(f'Bip01_{s}_Hand')-p(f'Bip01_{s}_Forearm')).normalized()*.15
    seg={'becken':(p('Bip01')+Vector((0,0,-.06)),p('Bip01_Spine1')+Vector((0,0,-.03)),(.17,.125),13),'brust':(p('Bip01_Spine1'),p('Bip01_Neck')+Vector((0,0,-.03)),(.185,.13),24),'kopf':(p('Bip01_Neck')+Vector((0,0,.02)),head+Vector((0,0,.22)),(.09,.105),5.5)}
    for s in'LR':
        seg['oa'+s]=(p(f'Bip01_{s}_UpperArm'),p(f'Bip01_{s}_Forearm'),(.05,.05),2.6);seg['ua'+s]=(p(f'Bip01_{s}_Forearm'),tip(s),(.042,.042),2.0)
        seg['os'+s]=(p(f'Bip01_{s}_Thigh'),p(f'Bip01_{s}_Calf'),(.078,.078),8.5);seg['us'+s]=(p(f'Bip01_{s}_Calf'),p(f'Bip01_{s}_Foot'),(.055,.06),4);f=p(f'Bip01_{s}_Foot');z=p(f'Bip01_{s}_Toe0');seg['f'+s]=(f+Vector((0,.07,-.045)),z+Vector((0,-.07,.0)),(.045,.04),1.4)
    ob={}
    def body(n,a,b,r,m):
        d=b-a;L=d.length;q=d.to_track_quat('Z','X') if n[0]!='f' else d.to_track_quat('Z','X');me=bpy.data.meshes.new(n);h=L/2*(.94 if n not in('becken','brust') else 1);
        x,y=r;vs=[(i*x*c,j*y*c+(.13*c if n=='brust' and j>0 else .03*c if n=='becken' and j>0 else 0),k*h*e) for k in(-1,1) for c,e in((1,.72),(.6,1)) for i in(-1,1) for j in(-1,1)];o=bpy.data.objects.new(n,me);me.from_pydata(vs,[],[]);col.objects.link(o)
        if n in('becken','brust','kopf'):q=Quaternion()
        o.location=(a+b)/2;o.rotation_mode='QUATERNION';o.rotation_quaternion=q;return o
    for n,(a,b,r,m) in seg.items():
        o=body(n,a,b,r,m);ob[n]=o
        import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.convex_hull(bm,input=bm.verts);bm.to_mesh(o.data);bm.free()
    bpy.context.view_layer.update()
    for n,o in ob.items():
        rb=o.rigid_body or None
        if not rb:
            with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):bpy.ops.rigidbody.object_add()
            rb=o.rigid_body
        rb.type='ACTIVE';rb.mass=seg[n][3];rb.collision_shape='CONVEX_HULL';rb.friction=.9 if n[0]!='f' else 1.1;rb.restitution=0;rb.linear_damping=.06;rb.angular_damping=.35;rb.use_margin=True;rb.collision_margin=.004;rb.use_deactivation=False
    me=bpy.data.meshes.new('boden');me.from_pydata([(x,y,z) for z in(-.5,.5) for x in(-9,9) for y in(-9,9)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);g=bpy.data.objects.new('boden',me);col.objects.link(g);g.location=(0,0,-.5)
    if not g.rigid_body:
        with bpy.context.temp_override(object=g,active_object=g,selected_objects=[g]):bpy.ops.rigidbody.object_add()
    g.rigid_body.type='PASSIVE';g.rigid_body.collision_shape='BOX';g.rigid_body.friction=1
    lim={ # Beugung um X, Spreizen um Y, Drehen um Z in Grad (min,max); Feder
     ('brust','becken'):('Bip01_Spine1',(-28,42),(-16,16),(-22,22),60,6),('kopf','brust'):('Bip01_Neck',(-38,42),(-28,28),(-45,45),14,1.6)}
    for s,v in(('L',1),('R',-1)):
        lim[('oa'+s,'brust')]=(f'Bip01_{s}_UpperArm',(-150,45),(-95,25) if v>0 else (-25,95),(-50,50),3,.5);lim[('ua'+s,'oa'+s)]=(f'Bip01_{s}_Forearm',(-128,2),(-3,3),(-40,40),2.5,.35)
        _d=lambda a,b:(C@(W[b][:3,3]-W[a][:3,3]));_a=lambda u:math.degrees(math.atan2(-u[1],-u[2]));hu=_a(_d(f'Bip01_{s}_Thigh',f'Bip01_{s}_Calf'));k=max(2,hu-_a(_d(f'Bip01_{s}_Calf',f'Bip01_{s}_Foot')));lim[('os'+s,'becken')]=(f'Bip01_{s}_Thigh',(-105+hu,22+hu),(-38,12) if v>0 else(-12,38),(-25,25),8,1.6);lim[('us'+s,'os'+s)]=(f'Bip01_{s}_Calf',(-k,134-k),(-2,2),(-5,5),5,1.4);lim[('f'+s,'us'+s)]=(f'Bip01_{s}_Foot',(-22,34),(-10,10),(-10,10),7,.6)
    # Oberschenkel und Unterschenkel mit Vorbeugung: Grenzen gelten relativ zur Startpose
    for (a,b),(n,x,y,z,st,da) in lim.items():
        e=bpy.data.objects.new('j_'+a,None);cc.objects.link(e);e.location=p(n);bpy.context.view_layer.update()
        if not e.rigid_body_constraint:
            with bpy.context.temp_override(object=e,active_object=e,selected_objects=[e]):bpy.ops.rigidbody.constraint_add()
        c=e.rigid_body_constraint;c.type='GENERIC_SPRING';c.object1=ob[b];c.object2=ob[a];c.disable_collisions=True;c.use_override_solver_iterations=True;c.solver_iterations=80
        for ax,l in zip('xyz',(x,y,z)):
            setattr(c,f'use_limit_lin_{ax}',True);setattr(c,f'limit_lin_{ax}_lower',0);setattr(c,f'limit_lin_{ax}_upper',0);setattr(c,f'use_limit_ang_{ax}',True);setattr(c,f'limit_ang_{ax}_lower',math.radians(l[0]));setattr(c,f'limit_ang_{ax}_upper',math.radians(l[1]));setattr(c,f'use_spring_ang_{ax}',True);setattr(c,f'spring_stiffness_ang_{ax}',st);setattr(c,f'spring_damping_ang_{ax}',da)
    # Anfangsgeschwindigkeit: die ersten Bilder geführt, danach frei
    dt=1/fps
    for n,o in ob.items():
        z=o.location.z;f=max(0,min(1,z/1.3));v=Vector(vel)*(f**1.2);
        if n=='kopf':v+=Vector(kopfv)
        if n=='brust':v+=Vector(kopfv)*.35
        c0=o.location.copy();q0=o.rotation_quaternion.copy()
        for k in range(4):
            a=spin*f*dt*k;r=Quaternion((0,0,1),a);q=c0.copy();q.xy=(Matrix.Rotation(a,2)@Vector(c0.xy));o.location=q+v*dt*k;o.rotation_quaternion=r@q0;o.keyframe_insert('location',frame=1+k);o.keyframe_insert('rotation_quaternion',frame=1+k)
        o.rigid_body.kinematic=True;o.rigid_body.keyframe_insert('kinematic',frame=1);o.rigid_body.kinematic=False;o.rigid_body.keyframe_insert('kinematic',frame=4)
    M0=None;fr=[]
    for k in range(1,N+1):
        sc.frame_set(k);dg=bpy.context.evaluated_depsgraph_get();M={n:np.array(o.evaluated_get(dg).matrix_world) for n,o in ob.items()}
        if M0 is None:M0=M
        fr.append(M)
    return W,R,T,M0,fr
C4=np.eye(4);C4[:3,:3]=C/100
IC=np.linalg.inv(C4)
BO={'becken':['Bip01','Bip01_Pelvis'],'brust':['Bip01_Spine2'],'kopf':['Bip01_Head']}
for s in'LR':BO.update({'oa'+s:[f'Bip01_{s}_UpperArm'],'ua'+s:[f'Bip01_{s}_Forearm'],'os'+s:[f'Bip01_{s}_Thigh'],'us'+s:[f'Bip01_{s}_Calf'],'f'+s:[f'Bip01_{s}_Foot']})
of={b:k for k,v in BO.items() for b in v}
def track(W,R,T,M0,fr,step=2):
    names=[n for n in(sk.n[i] for i in sk.order) if n in of or n in('Bip01_Spine','Bip01_Spine1','Bip01_Neck')];out={n:[] for n in names};pos=[];low=[]
    for M in fr[::step]:
        D={k:IC@M[k]@np.linalg.inv(M0[k])@C4 for k in M};cur={}
        def ori(m):r=m[:3,:3];return r/np.linalg.norm(r,axis=0)
        Rn=dict(R);Tn=dict(T);b=(D['becken']@W['Bip01'])[:3,3];Tn['Bip01']=b
        for i in sk.order:
            n=sk.n[i];pw=cur[sk.par[i]] if sk.par[i]>=0 else np.eye(3)
            if n in of:w=ori(D[of[n]]@W[n])
            elif n in('Bip01_Spine','Bip01_Spine1','Bip01_Neck'):
                a,bb,f={'Bip01_Spine':('becken','brust',.33),'Bip01_Spine1':('becken','brust',.7),'Bip01_Neck':('brust','kopf',.45)}[n];w=qm(slerp(mq(ori(D[a]@W[n])),mq(ori(D[bb]@W[n])),f))
            else:w=pw@qm(R.get(n,sk.R[i]))
            if n in out:q=mq(pw.T@w);out[n].append(q if not out[n] or q@out[n][-1]>=0 else -q);Rn[n]=out[n][-1]
            cur[i]=w
        pos.append(b);V=sk.fk(Rn,Tn);low.append(min(m[1,3] for m in V.values()))
    return out,pos,low
if __name__=='__main__':
    ALL={ # Blender-Achsen: -Y ist vorn
     'TodHinten':dict(clip='Idle',t0=0,knie=(14,20),vel=(.15,2.0,.2),spin=.5,kopfv=(0,.8,0)),
     'TodSack':dict(clip='Idle',t0=2,knie=(30,24),vel=(-.15,-.3,-.3),spin=-.7,kopfv=(0,-.2,0)),
     'TodVorn':dict(clip='Idle',t0=4,knie=(18,30),vel=(-.2,-1.7,0),spin=.6,kopfv=(0,-.3,0)),
     'TodSeite':dict(clip='Idle',t0=6,knie=(26,12),vel=(1.6,.5,.1),spin=2.2,kopfv=(.3,.2,0)),
     'TodLauf':dict(clip='Run',t0=.36,knie=(4,4),vel=(.25,-3.3,.2),spin=.3,kopfv=(0,.2,0),dauer=2.0)}
    pick=sys.argv[1:] or list(ALL);import pickle
    try:res=pickle.load(open('fall.pkl','rb'))
    except Exception:res={}
    for n in pick:
        W,R,T,M0,fr=sim(n,**ALL[n]);tr,pos,low=track(W,R,T,M0,fr);res[n]=(tr,pos,R,T,30);h=[(C4@np.append(p,1))[2] for p in pos];print(n,len(pos),'Becken',round(h[0],2),round(h[10],2),round(h[20],2),round(h[-1],2),'tiefster',round(min(low),1),'Weg',(np.array(pos[-1])-pos[0]).round(0));pickle.dump(res,open('fall.pkl','wb'))
