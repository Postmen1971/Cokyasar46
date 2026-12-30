from sold import *
from PIL import Image
TX='/home/claude/sniper/assets/tex/';M=.925
def basis(n):
    P,U,I,J,W,ib,na,A,m=koerper(n);me=bpy.data.meshes.new(n);me.from_pydata((P*M).tolist(),[],I.tolist());u=me.uv_layers.new(name='u');f=I.ravel();uv=U[f].copy();uv[:,1]=1-uv[:,1];u.data.foreach_set('uv',uv.astype('f4').ravel());o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    a=me.attributes.new('mid','INT','FACE');me.color_attributes.new('col','FLOAT_COLOR','CORNER')
    for p in me.polygons:p.use_smooth=True
    return o,np.linalg.inv(ib),na,P*M,J,W
if 'ao' in sys.argv:
    for n in('sm002','sm004','sm005','sm022'):
        leer();o,B,na,P,J,W=basis(n);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);b.to_mesh(o.data);b.free();R=backen(o,1024,.01,.16);ao=np.clip(R['ao'][...,0],0,1);be=R['ao'][...,3]>.5;ao=np.where(be,ao,1).astype('f4');ao=cv2.GaussianBlur(ao,(0,0),1.1);ao=cv2.resize(ao,(2048,2048),interpolation=cv2.INTER_CUBIC).clip(0,1)
        q='orig_'+n+'.webp'
        if not os.path.exists(q):import shutil;shutil.copy(TX+n+'.webp',q)
        a=np.array(Image.open(q).convert('RGBA')).astype('f4');s=ao.shape[0];a=cv2.resize(a,(s,s)) if a.shape[0]!=s else a;rgb=a[...,:3];rgb=rgb+(rgb-cv2.GaussianBlur(rgb,(0,0),2.2))*.55;rgb=rgb*(.36+.64*ao**1.25)[...,None];Image.fromarray(np.dstack([rgb.clip(0,255),a[...,3]]).astype('uint8')).save(TX+n+'.webp',quality=86,exact=True,method=6);print(n,ao.mean())
if 'teile' in sys.argv:
    leer();o,B,na,P,J,W=basis('sm002');bo={n:B[i][:3,3]*M for i,n in enumerate(na)};t=bo['Bip01_L_Toe0']-bo['Bip01_L_Foot'];print('Zehen',t);v=-1 if t[1]<0 else 1;h=-v
    import mathutils
    Ts=[];KN=[]
    def add(ob,m,c,k):setz_(ob,m,c);Ts.append(ob);KN.append(k)
    def setz_(o,mid,col):
        me=o.data
        for nn in('mid','col'):
            if nn in me.attributes:me.attributes.remove(me.attributes[nn])
        a=me.attributes.new('mid','INT','FACE');a.data.foreach_set('value',np.full(len(me.polygons),MAT.index(mid),'i4'));c=me.color_attributes.new('col','FLOAT_COLOR','CORNER');k=np.ones((len(me.loops),4),'f4');k[:,:3]=col;c.data.foreach_set('color',k.ravel())
    def kissen(x,y,z,a,b,c,m,col,k,bev=.02,seg=3,puff=0,rot=None):
        bpy.ops.mesh.primitive_cube_add(size=1);q=bpy.context.object;q.scale=(a,b,c);bpy.ops.object.transform_apply(scale=True);w=q.modifiers.new('b','BEVEL');w.width=bev;w.segments=seg;bpy.ops.object.modifier_apply(modifier='b')
        if puff:
            bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>min(a,b,c)*.35],cuts=2,use_grid_fill=True)
            for vv in bm.verts:
                d=mathutils.Vector((vv.co.x/a,vv.co.y/b,vv.co.z/c));f=puff*(1-min(1,4*d.x*d.x))*(1-min(1,4*d.z*d.z));vv.co.y+=math.copysign(f,vv.co.y) if abs(d.y)>.3 else 0;n_=mathutils.noise.noise(vv.co*22+mathutils.Vector((k_seed[0],0,0)));vv.co+=vv.co.normalized()*n_*.006
            bm.to_mesh(q.data);bm.free();k_seed[0]+=3.7
        if rot:q.rotation_euler=rot
        q.location=(x,y,z);bpy.ops.object.transform_apply(rotation=True,location=True)
        for p in q.data.polygons:p.use_smooth=True
        add(q,m,col,k);return q
    k_seed=[0.];OL=(.135,.140,.092);DK=(.050,.052,.038);SW=(.016,.017,.017);S=bo['Bip01_Spine2'];ch=P[(abs(P[:,2]-(S[2]+.02))<.05)&(abs(P[:,0])<.12)];ry=(ch[:,1]*h).max();print('Rücken',ry);Y=lambda d:h*(ry+d);zS=S[2]
    r='Bip01_Spine2'
    kissen(0,Y(.085),zS+.03,.30,.17,.42,'cloth',OL,r,.05,3,.018);kissen(0,Y(.185),zS-.06,.23,.075,.22,'cloth',tuple(x*.92 for x in OL),r,.03,3,.012);kissen(0,Y(.175),zS+.135,.22,.05,.10,'cloth',tuple(x*1.05 for x in OL),r,.022,2,.008)
    for s in(-1,1):
        kissen(s*.178,Y(.075),zS-.05,.07,.12,.21,'cloth',tuple(x*.95 for x in OL),r,.025,2,.006);kissen(s*.082,Y(.178),zS+.02,.026,.012,.40,'cloth',DK,r,.003,1);kissen(s*.082,Y(.226),zS-.02,.032,.012,.03,'steel',SW,r,.004,1)
    kissen(0,Y(.07),zS+.265,.33,.11,.10,'cloth',(.12,.115,.075),r,.045,4,.004) # Schlafsackrolle
    for s in(-1,1):kissen(s*.10,Y(.07),zS+.265,.024,.118,.108,'cloth',DK,r,.03,3)
    kissen(-.155,Y(.055),zS+.20,.065,.05,.17,'steel',(.03,.032,.024),r,.008,2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.0045,depth=.42,location=(-.165,Y(.055),zS+.49));add(bpy.context.object,'rubber',SW,r)
    # Kopf: NVG-Halter, Gehörschutz, Batteriefach
    H=bo['Bip01_Head'];hp=P[P[:,2]>H[2]+.02];top=hp[:,2].max();fr=(hp[:,1]*v);zf=top-.075;f_=hp[(abs(hp[:,2]-zf)<.02)&(abs(hp[:,0])<.04)];yf=(f_[:,1]*v).max();yb=(f_[:,1]*h).max();sx=abs(hp[abs(hp[:,2]-(top-.12))<.02][:,0]).max();print('Helm',top,yf,yb,sx);k='Bip01_Head'
    kissen(0,v*(yf+.008),zf+.004,.055,.022,.045,'steel',SW,k,.006,2);kissen(0,v*(yf+.034),zf+.030,.036,.045,.022,'steel',SW,k,.005,2)
    for s in(-1,1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.021,depth=.075,location=(s*.031,v*(yf+.070),zf+.045),rotation=(math.pi/2+.25*v,0,0));add(bpy.context.object,'steel',(.028,.03,.024),k);bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.0165,depth=.006,location=(s*.031,v*(yf+.1075),zf+.055),rotation=(math.pi/2+.25*v,0,0));add(bpy.context.object,'glass',(1,1,1),k)
        kissen(s*(sx+.006),h*.0+S[1]*0+H[1]+v*.005,top-.155,.030,.075,.085,'rubber',(.055,.058,.042),k,.014,3)
    kissen(0,h*(yb+.012),zf-.01,.075,.03,.045,'cloth',OL,k,.009,2)
    for s,L_ in((1,'L'),(-1,'R')): # Knieschoner
        c=bo[f'Bip01_{L_}_Calf'];q=P[(abs(P[:,2]-c[2])<.02)&(P[:,0]*s>0)];yk=(q[:,1]*v).max();xk=np.median(q[:,0]);bn=f'Bip01_{L_}_Calf';kissen(xk,v*(yk+.004),c[2]-.012,.125,.05,.165,'paint',(.055,.057,.042),bn,.024,3);kissen(xk,v*(yk+.026),c[2]-.012,.085,.028,.10,'rubber',(.030,.031,.026),bn,.013,3)
        for dz in(-.06,.045):
            zz=c[2]-.012+dz;w=P[(abs(P[:,2]-zz)<.02)&(P[:,0]*s>0)];x0,x1,y0,y1=w[:,0].min(),w[:,0].max(),w[:,1].min(),w[:,1].max();V=[];F=[]
            for i in range(16):
                a=i/16*6.283
                for d,z_ in((.006,-.011),(.010,-.008),(.010,.008),(.006,.011)):V.append(((x0+x1)/2+math.cos(a)*((x1-x0)/2+d),(y0+y1)/2+math.sin(a)*((y1-y0)/2+d),zz+z_))
            for i in range(16):
                for g in range(3):A=i*4+g;C_=((i+1)%16)*4+g;F.append((A,C_,C_+1,A+1))
            z=netz('g',V,F,[0]*len(F));add(z,'cloth',DK,bn)
    # Holster am rechten Oberschenkel
    c=bo['Bip01_R_Thigh'];zz=c[2]-.20;q=P[(abs(P[:,2]-zz)<.03)&(P[:,0]<0)];xo=q[:,0].min();bn='Bip01_R_Thigh';ym=np.median(q[:,1]);kissen(xo-.018,ym,zz,.04,.085,.17,'cloth',DK,bn,.012,2,.002);kissen(xo-.024,ym+h*.01,zz+.10,.026,.035,.085,'rubber',SW,bn,.008,2,0,(.25*v,0,0));kissen(xo-.012,ym+v*.055,zz-.0,.045,.05,.11,'cloth',OL,bn,.012,2,.003)
    # zusammenfügen
    for i,(q,k) in enumerate(zip(Ts,KN)):
        a=q.data.attributes.new('kn','INT','FACE');a.data.foreach_set('value',np.full(len(q.data.polygons),na.index(k),'i4'))
    a=Ts[0];an(a)
    for q in Ts:q.select_set(True)
    bpy.ops.object.join();t_=a.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');b=bmesh.new();b.from_mesh(a.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(a.data);b.free();print('Ausrüstung',len(a.data.polygons));uv(a,.004,55);R=backen(a,1024,.006,.10)
    def ex(X,Y_,Z,mid,c,ro,me,mk,ns,ao,ek):
        Pp=R['pos'][...,:3];s=mid==MAT.index('cloth');we=(np.sin(Pp[...,0]*2600)+np.sin(Pp[...,2]*2600))*.05;c=c*(1+we*s)[...,None];f=sm(.50,.56,fbm(Pp,13,3,4));g=sm(.56,.62,fbm(Pp,16,3,9));ol=s&(c.mean(-1)>.08);z=(f*.7*ol)[...,None];c=c*(1-z)+np.array([.060,.068,.042])*z;z=(g*.6*ol)[...,None];c=c*(1-z)+np.array([.085,.062,.040])*z;return c,ro,me,mk
    c,ao,ro,me,mk=malen(R,staub=0,ab=.5,extra=ex);bild(TX+'s_aus.webp',srgb(c),86);bild(TX+'s_aus_r.webp',np.dstack([ao,ro,me]),80,512)
    kn=np.empty(len(a.data.polygons),'i4');a.data.attributes['kn'].data.foreach_get('value',kn)
    for p in a.data.polygons:p.use_smooth=True
    an(a);w=a.modifiers.new('w','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier='w')
    # je Knochen ein Teil; Lage im Raum des gebundenen Modells
    D={}
    for i in sorted(set(kn)):
        q=a.copy();q.data=a.data.copy();bpy.context.scene.collection.objects.link(q);b=bmesh.new();b.from_mesh(q.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[f for f,k in zip(b.faces,kn) if k!=i],context='FACES');bmesh.ops.delete(b,geom=[v_ for v_ in b.verts if not v_.link_faces],context='VERTS');b.to_mesh(q.data);b.free();D[na[i]]=q
    schreiben('/home/claude/sniper/assets/models/s_aus.bin',roh(D,M))
    # Vorschau
    for q in D.values():q.hide_render=True
    s=bpy.context.scene;im=Image.open(TX+'sm002.webp').convert('RGB');im.save('/tmp/t/k.png');im=Image.open(TX+'s_aus.webp').convert('RGB').save('/tmp/t/a.png')
    for ob,f in((o,'/tmp/t/k.png'),(a,'/tmp/t/a.png')):
        m=bpy.data.materials.new('p');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f);m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;ob.data.materials.clear();ob.data.materials.append(m)
    c1=o.copy();c1.location.x=2;c1.rotation_euler.z=math.pi;s.collection.objects.link(c1);c2=a.copy();c2.location.x=2;c2.rotation_euler.z=math.pi;s.collection.objects.link(c2);s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.95,1);l=bpy.data.lights.new('s','SUN');l.energy=3;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.9*(-v),.3,0);s.collection.objects.link(lo);c=bpy.data.cameras.new('c');c.lens=50;co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;co.location=(1,v*5.2,.35);co.rotation_euler=(Vector((1,0,0))-co.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=1400;s.render.resolution_y=800;s.cycles.samples=24;s.render.image_settings.file_format='JPEG';s.render.filepath='/tmp/t/s.jpg';bpy.ops.render.render(write_still=True)
