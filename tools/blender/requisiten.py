from edel import *
import mathutils
TX='/home/claude/sniper/assets/tex/';OM='/home/claude/sniper/assets/models/'
def setz(o,mid,col=(1,1,1)):
    me=o.data
    for nn in('mid','col'):
        if nn in me.attributes:me.attributes.remove(me.attributes[nn])
    a=me.attributes.new('mid','INT','FACE');a.data.foreach_set('value',np.full(len(me.polygons),MAT.index(mid),'i4'));c=me.color_attributes.new('col','FLOAT_COLOR','CORNER');k=np.ones((len(me.loops),4),'f4');k[:,:3]=col;c.data.foreach_set('color',k.ravel());return o
def quader(x,y,z,a,b,c,mid,col,bev=.01,taper=0,rot=0,seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:
        f=1+taper*(v.co.z/c);v.co.x*=f;v.co.y*=f
    m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=seg;bpy.ops.object.modifier_apply(modifier='b');o.rotation_euler=(0,rot,0);o.location=(x,y,z);bpy.ops.object.transform_apply(rotation=True,location=True);return setz(o,mid,col)
def zyl(x,y,z,r,l,mid,col,ax='z',n=20,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=l,location=(x,y,z),rotation={'z':(0,0,0),'y':(math.pi/2,0,0),'x':(0,math.pi/2,0)}[ax]);o=bpy.context.object;bpy.ops.object.transform_apply(rotation=True,location=True);return setz(o,mid,col)
def fertig(name,T,n,ex=None,staub=.5,ab=.4,ecke=.01,ao=.25,fern=None):
    an(T[0])
    for t in T:t.select_set(True)
    bpy.ops.object.join();o=T[0];m=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');uv(o,.004,55);R=backen(o,n,ecke,ao);c,a,ro,me,mk=malen(R,staub=staub,ab=ab,extra=ex);MK=cv2.dilate((np.rint(R['mid'][...,0]*10).astype(int)==MAT.index('lack')).astype('f4'),np.ones((3,3)));bild(TX+name+'.webp',srgb(c),86);bild(TX+name+'_r.webp',np.dstack([MK,ro,me]),82,n//2)
    for p in o.data.polygons:p.use_smooth=True
    an(o);w=o.modifiers.new('w','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier='w');schreiben(OM+name+'.bin',roh({'k':o}));print(name,len(o.data.polygons))
W=sys.argv[1:] or ['tonne','schuessel','sack']
if 'tonne' in W: # 120-Liter-Mülltonne, Deckelfarbe über Maske
    leer();G=(.045,.047,.048);T=[quader(0,0,.50,.44,.47,.84,'rubber',G,.035,.10,0,3),quader(0,-.02,.955,.50,.56,.05,'lack',(.8,.8,.8),.022,0,0,3),quader(0,-.03,.985,.40,.44,.03,'lack',(.8,.8,.8),.014),quader(0,.0,.905,.49,.52,.035,'rubber',G,.010),quader(0,.285,.95,.40,.03,.035,'rubber',G,.012),quader(0,-.272,.80,.30,.02,.10,'rubber',G,.008)]
    for s in(-1,1):T+= [zyl(s*.235,.22,.10,.10,.055,'rubber',(.03,.03,.03),'x',22),zyl(s*.266,.22,.10,.045,.012,'steel',(.3,.3,.3),'x',14),quader(s*.16,.27,.93,.03,.05,.06,'rubber',G,.008),quader(s*.13,-.245,.42,.022,.018,.62,'rubber',G,.006,.0)]
    T.append(zyl(0,.22,.10,.012,.46,'steel',(.25,.25,.25),'x',8));T.append(quader(0,-.249,.62,.16,.006,.11,'licht',(.72,.72,.68),.002))
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):ro=np.where(mid==MAT.index('rubber'),.62,ro);ro=np.where(mid==MAT.index('lack'),.55,ro);me=np.where(mid==MAT.index('lack'),0,me);return c,ro,me,mk
    fertig('p_tonne',T,512,ex)
if 'schuessel' in W:
    leer();V=[];F=[];n=28;K=7
    for d in(0,.006):
        for j in range(K+1):
            r=.40*j/K
            for i in range(n):a=i/n*6.2832;V.append((r*math.cos(a),-(r*r*.42)-d*0+(.007 if d else 0),r*math.sin(a)*1.08))
    q=(K+1)*n
    for s,b in((0,0),(1,q)):
        for j in range(K):
            for i in range(n):A=b+j*n+i;B=b+j*n+(i+1)%n;f=(A,B,B+n,A+n);F.append(f if s else f[::-1])
    for i in range(n):A=K*n+i;B=K*n+(i+1)%n;F.append((A,B,B+q,A+q))
    d=netz('d',V,F,[MAT.index('metal')]*len(F));setz(d,'paint',(.62,.61,.57));T=[d,quader(0,.10,-.02,.09,.14,.12,'steel',(.4,.4,.4),.008),zyl(0,.17,-.18,.022,.42,'steel',(.42,.42,.42)),quader(0,.24,-.36,.05,.16,.05,'steel',(.4,.4,.4),.006),quader(0,.325,-.36,.14,.012,.18,'steel',(.4,.4,.4),.004)]
    a=zyl(0,-.21,-.29,.009,.44,'steel',(.4,.4,.4),'y',8);T+=[a,quader(0,-.42,-.21,.02,.02,.16,'steel',(.4,.4,.4),.003),zyl(0,-.40,-.10,.026,.09,'paint',(.55,.55,.52),'y',14),zyl(0,-.45,-.09,.03,.03,'paint',(.5,.5,.48),'y',14)]
    fertig('p_schuessel',T,256,None,.35,.3)
if 'sack' in W:
    leer();bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=(.60,.30,.17);bpy.ops.object.transform_apply(scale=True);m=o.modifiers.new('s','SUBSURF');m.levels=4;m.subdivision_type='SIMPLE';bpy.ops.object.modifier_apply(modifier='s')
    for v in o.data.vertices:
        x,y,z=v.co;u=abs(x)/.30;w=min(1,abs(y)/.15);u=min(1,u);h=max(.12,(1-u**5)*(1-w**4)**.6);z2=z*(.25+.85*h);y*=1-.14*u**6;x*=1-.05*w**4;p=Vector((x,y,z2));n=mathutils.noise.noise(p*9)*.010+mathutils.noise.noise(p*26)*.004;f=math.sin(x*95)*.0022*(w**2);v.co=p+Vector((0,0,1 if z>0 else -.5))*n+Vector((0,0,f))
    k=o.copy();k.data=o.data.copy();setz(o,'cloth',(.30,.25,.16));e=quader(.300,0,0,.05,.17,.012,'cloth',(.26,.21,.13),.004);m=o.modifiers.new('d','DECIMATE');m.ratio=.13;an(o);bpy.ops.object.modifier_apply(modifier='d')
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):P=X*0;w=(np.sin(X*1500)*np.sin(Y*1500));c=c*(1+.16*w+.25*(ns[1]-.5))[...,None];return c,ro,me,mk
    fertig('p_sack',[o,e],512,ex,.25,0,.02,.12)
