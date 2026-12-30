import re,sys
A=sys.argv[1:] or ['hund','heli'];sys.argv=[sys.argv[0],'nix']
exec(open('/home/claude/src/bl/requisiten.py').read())
def teil(o,k):
    a=o.data.attributes.get('teil') or o.data.attributes.new('teil','INT','FACE');a.data.foreach_set('value',np.full(len(o.data.polygons),k,'i4'));return o
def haut(P,E,R,mid,col,sub=2):# Gliedmaßen aus Achsen und Radien (Skin-Modifier)
    me=bpy.data.meshes.new('h');me.from_pydata(P,E,[]);o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o);an(o);m=o.modifiers.new('s','SKIN')
    for v,r in zip(me.skin_vertices[0].data,R):v.radius=r if isinstance(r,tuple) else (r,r)
    me.skin_vertices[0].data[0].use_root=True;m.use_smooth_shade=True;m=o.modifiers.new('u','SUBSURF');m.levels=sub
    for n in('s','u'):bpy.ops.object.modifier_apply(modifier=n)
    return setz(o,mid,col)
def fertig2(name,G,n,ex,staub,ab,ecke,ao,pv):
    T=[]
    for i,(k,L) in enumerate(G.items()):
        for o in L:teil(o,i);T.append(o)
    an(T[0])
    for t in T:t.select_set(True)
    bpy.ops.object.join();o=T[0];o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');uv(o,.004,55);R=backen(o,n,ecke,ao);c,a,ro,me,mk=malen(R,staub=staub,ab=ab,extra=ex);bild(TX+name+'.webp',srgb(c),86);bild(TX+name+'_r.webp',np.dstack([a,ro,me]),82,n//2)
    for p in o.data.polygons:p.use_smooth=True
    an(o);o.modifiers.new('w','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier='w');D={}
    import bmesh
    for i,k in enumerate(G):
        q=o.copy();q.data=o.data.copy();bpy.context.scene.collection.objects.link(q);b=bmesh.new();b.from_mesh(q.data);l=b.faces.layers.int['teil'];bmesh.ops.delete(b,geom=[f for f in b.faces if f[l]!=i],context='FACES');b.to_mesh(q.data);D[k]=q;print(name,k,len(q.data.polygons))
    schreiben(OM+name+'.bin',roh(D))
if 'hund' in A:
    leer();S=(.05,.042,.035);c=S;Y=.0
    # Blick nach +x, Schulterhöhe 0.62
    rumpf=haut([(.42,0,.585),(.30,0,.51),(.10,0,.485),(-.14,0,.515),(-.33,0,.535),(.50,0,.68),(.585,0,.775),(-.43,0,.53)],[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(4,7)],[(.100,.125),(.122,.170),(.116,.155),(.092,.110),(.098,.122),(.078,.095),(.066,.070),(.060,.070)],'cloth',c)
    kopf=haut([(.515,0,.785),(.60,0,.805),(.675,0,.778),(.775,0,.750),(.815,0,.745)],[(0,1),(1,2),(2,3),(3,4)],[(.070,.076),(.090,.088),(.056,.060),(.036,.038),(.026,.026)],'cloth',c)
    ohr=[]
    for s in(-1,1):
        o=quader(.555,s*.055,.898,.030,.074,.105,'cloth',c,.010,-.62,-.12);ohr.append(o)
    nase=zyl(.800,0,.757,.018,.02,'rubber',(.012,.012,.012),'x',12);au=[]
    for s in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.0115,segments=12,ring_count=8,location=(.652,s*.047,.822));au.append(setz(bpy.context.object,'licht',(.10,.045,.012)))
    hals=zyl(.468,0,.685,.082,.035,'rubber',(.03,.03,.03),'z',24)
    # Halsband schräg um den Hals
    hals.data.transform(mathutils.Matrix.Translation((.468,0,.69))@mathutils.Matrix.Rotation(-.62,4,'Y')@mathutils.Matrix.Diagonal((1.06,.92,1,1))@mathutils.Matrix.Translation((-.468,0,-.685)))
    schw=haut([(-.36,0,.56),(-.50,0,.49),(-.61,0,.38),(-.70,0,.30),(-.76,0,.27)],[(0,1),(1,2),(2,3),(3,4)],[.042,.048,.050,.040,.012],'cloth',c)
    vo=haut([(.33,0,.58),(.335,0,.48),(.325,0,.38),(.31,0,.27)],[(0,1),(1,2),(2,3)],[(.050,.080),(.058,.082),(.044,.056),(.030,.036)],'cloth',c)
    vu=haut([(.31,0,.35),(.313,0,.27),(.32,0,.14),(.325,0,.05),(.375,0,.024),(.395,0,.02)],[(0,1),(1,2),(2,3),(3,4),(4,5)],[(.030,.036),(.030,.034),(.023,.026),(.026,.028),(.034,.024),(.022,.016)],'cloth',c)
    ho=haut([(-.34,0,.58),(-.31,0,.48),(-.27,0,.38),(-.285,0,.30),(-.38,0,.20)],[(0,1),(1,2),(2,3),(3,4)],[(.056,.090),(.068,.110),(.056,.080),(.040,.050),(.024,.030)],'cloth',c)
    hu=haut([(-.355,0,.255),(-.365,0,.20),(-.348,0,.10),(-.34,0,.045),(-.29,0,.024),(-.27,0,.02)],[(0,1),(1,2),(2,3),(3,4),(4,5)],[(.024,.030),(.026,.032),(.021,.024),(.025,.026),(.033,.023),(.022,.016)],'cloth',c)
    for o in(vo,vu,ho,hu):
        for v in o.data.vertices:v.co.y+=0
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):
        P=np.stack([X,Y,Z],-1);n=fbm(P*np.array([1,1,1.]),6.,3,5)-.5;f=fbm(P*np.array([.35,1,1]),60.,2,9)-.5;fell=mid==MAT.index('cloth')
        obn=sm(.49,.58,Z+n*.10-np.clip(X-.4,0,1)*.80+np.clip(-X-.35,0,1)*.4);maul=sm(.70,.76,X+n*.05)+sm(.85,.87,Z)*.8;maul=np.clip(maul,0,1);beine=sm(.44,.36,Z+n*.06)
        tan=np.array([.165,.078,.030]);hell=np.array([.215,.120,.055]);sw=np.array([.022,.019,.017]);k=tan+(hell-tan)*beine[...,None];k=k*(1-obn[...,None])+sw*obn[...,None];k=k*(1-maul[...,None])+sw*maul[...,None];k=k*(1+1.0*f+.35*n)[...,None];c=np.where(fell[...,None],np.clip(k,.004,1)*(.55+.45*ao)[...,None],c);ro=np.where(fell,.82,ro);ro=np.where(mid==MAT.index('licht'),.08,ro);me=me*0;return c,ro,me,mk
    # Beine einzeln neben den Körper gestellt gebacken (y=0 liegt im Rumpf): seitlich versetzen und beim Schreiben zurück
    for i,o in enumerate((vo,vu,ho,hu)):
        for v in o.data.vertices:v.co.y+=.8+.35*i
    fertig2('p_hund',{'rumpf':[rumpf,hals],'kopf':[kopf,nase]+ohr+au,'schwanz':[schw],'vo':[vo],'vu':[vu],'ho':[ho],'hu':[hu]},1024,ex,.05,0,.01,.12,None)
if 'heli' in A:
    leer();D=(.050,.056,.058);GL=(.012,.016,.02)
    def loft(st,mid,col,n=28,zu=True):
        V=[];F=[]
        for x,zc,hw,hh,e in st:
            for i in range(n):
                a=i/n*2*math.pi;ca,sa=math.cos(a),math.sin(a);V.append((x,hw*math.copysign(abs(ca)**(2/e),ca),zc+hh*math.copysign(abs(sa)**(2/e),sa)))
        for j in range(len(st)-1):
            for i in range(n):a=j*n+i;b=j*n+(i+1)%n;F.append((a,b,b+n,a+n))
        if zu:F+= [tuple(range(n))[::-1],tuple((len(st)-1)*n+i for i in range(n))]
        me=bpy.data.meshes.new('l');me.from_pydata(V,[],F);o=bpy.data.objects.new('l',me);bpy.context.scene.collection.objects.link(o);an(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');return setz(o,mid,col)
    R0=[loft([(4.55,1.15,.12,.12,2),(4.45,1.18,.45,.35,2.2),(4.1,1.26,.80,.62,2.6),(3.5,1.42,1.02,.88,3),(2.6,1.60,1.14,1.08,3.6),(1.2,1.66,1.18,1.14,4.2),(-1.4,1.66,1.18,1.14,4.2),(-2.6,1.78,1.0,.96,3.6),(-3.6,2.02,.62,.60,2.8),(-4.4,2.14,.40,.40,2.4),(-8.4,2.36,.20,.22,2.2)],'paint',D,32),
        loft([(2.2,2.72,.42,.10,2.6),(1.5,2.92,.62,.34,3),(-.4,2.98,.66,.42,3.4),(-1.8,2.92,.56,.34,3),(-2.8,2.66,.30,.16,2.4)],'paint',D,24)]
    # Verglasung
    for s in(-1,1):
        R0.append(quader(2.62,s*1.13,1.98,.80,.05,.62,'glass',GL,.02));pass
        # offene Schiebetür, Innenraum dunkel, Tür nach hinten geschoben
        R0.append(quader(.55,s*1.165,1.58,1.75,.05,1.50,'rubber',(.006,.006,.007),.01));R0.append(quader(-1.32,s*1.225,1.62,1.55,.05,1.52,'paint',D,.03));R0.append(quader(-1.32,s*1.255,2.02,.62,.03,.46,'glass',GL,.04));R0.append(quader(-.35,s*1.225,2.42,3.9,.05,.06,'steel',(.10,.10,.10),.01))
        # Triebwerkseinläufe, Auspuff
        R0.append(zyl(1.75,s*.40,2.96,.22,.30,'steel',(.05,.05,.05),'x',20));R0.append(zyl(1.92,s*.40,2.96,.165,.05,'rubber',(.004,.004,.004),'x',20));R0.append(zyl(-2.15,s*.55,2.92,.17,.75,'steel',(.10,.085,.07),'x',20))
        # Fahrwerk
        R0.append(zyl(1.75,s*1.18,.24,.26,.20,'rubber',(.022,.022,.022),'y',24));R0.append(zyl(1.75,s*1.29,.24,.13,.03,'steel',(.2,.2,.2),'y',16));R0.append(quader(1.55,s*1.10,.62,.10,.10,.80,'steel',(.12,.12,.12),.02,0,-.35));R0.append(quader(-7.9,s*.75,2.36,.55,1.35,.05,'paint',D,.02))
        R0.append(quader(-.2,s*1.19,1.05,2.2,.03,.05,'steel',(.12,.12,.12),.01))
        R0.append(quader(-3.9,s*.53,2.05,1.5,.05,.13,'lack',(.42,.015,.012),.005,0,-.03))
    R0+=[quader(-8.55,0,3.05,.75,.10,1.75,'paint',D,.035,-.12,-.42),zyl(-7.2,0,1.72,.17,.14,'rubber',(.022,.022,.022),'y',18),quader(-7.05,0,2.0,.07,.07,.6,'steel',(.12,.12,.12),.01,0,.25),zyl(0.1,0,3.45,.13,.62,'steel',(.12,.12,.12),'z',18),zyl(4.15,0,.72,.17,.24,'steel',(.05,.05,.05),'z',18),zyl(3.2,-.35,.50,.012,1.0,'steel',(.1,.1,.1),'x',6)]
    ro=[zyl(.1,0,3.78,.24,.16,'steel',(.13,.13,.13),'z',20)]
    for i in range(4):
        w=i*math.pi/2+.4;b=quader(0,0,0,5.7,.36,.035,'rubber',(.026,.027,.028),.012);b.data.transform(mathutils.Matrix.Translation((.1,0,3.80))@mathutils.Matrix.Rotation(w,4,'Z')@mathutils.Matrix.Translation((3.15,0,0))@mathutils.Matrix.Rotation(.07,4,'X'));ro.append(b)
        g=quader(0,0,0,.7,.12,.09,'steel',(.12,.12,.12),.02);g.data.transform(mathutils.Matrix.Translation((.1,0,3.80))@mathutils.Matrix.Rotation(w,4,'Z')@mathutils.Matrix.Translation((.38,0,0)));ro.append(g)
    hr=[zyl(-8.95,.16,3.62,.09,.16,'steel',(.13,.13,.13),'y',14)]
    for i in range(4):
        b=quader(0,0,0,1.05,.02,.14,'rubber',(.03,.03,.03),.006);b.data.transform(mathutils.Matrix.Translation((-8.95,.24,3.62))@mathutils.Matrix.Rotation(i*math.pi/2,4,'Y')@mathutils.Matrix.Translation((.58,0,0)));hr.append(b)
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):
        p=mid==MAT.index('paint');naht=np.zeros_like(X)
        for x0 in(3.0,1.55,-.5,-2.2,-3.3,-4.6,-5.9,-7.2):naht=np.maximum(naht,np.exp(-((X-x0)/.012)**2))
        for z0 in(1.0,2.3):naht=np.maximum(naht,np.exp(-((Z-z0)/.010)**2)*(X>-3.4))
        niet=(np.exp(-(((X*6.6)%1-.5)/.10)**2)*np.exp(-((Z-1.06)/.014)**2));c=np.where(p[...,None],c*(1-.6*naht)[...,None]*(1+.5*niet)[...,None],c);russ=sm(-2.2,-3.6,X)*sm(2.5,2.9,Z+.12*ns[1])*p*(X>-5.5);c=c*(1-.55*russ[...,None]);ro=np.where(p,.58+.12*ns[1],ro);me=np.where(p,.15,me);gz=p&(X>2.98)&(X<4.2)&(Z>1.52+.10*(X-3))&(Z<2.40)&(np.abs(Y)>.045)&(np.abs(X-3.42-.0*Z)>.04*(np.abs(Y)>.62));gk=p&(X>3.75)&(Z<1.12)&(np.abs(Y)>.12)&(np.abs(Y)<.55)&(Z>.80);gg=gz|gk;c=np.where(gg[...,None],np.array([.010,.014,.018]),c);me=np.where(gg,.35,me);ro=np.where((mid==MAT.index('glass'))|gg,.05,ro);return c,ro,me,mk
    fertig2('f_heli',{'k':R0,'r':ro,'t':hr},1024,ex,.12,.35,.02,.6,None)
