from edel import *
TX='/home/claude/sniper/assets/tex/';OM='/home/claude/sniper/assets/models/'
L=lambda a,b,t:a+(b-a)*t
def karosse(typ):
    H=[1.46,1.48,1.80][typ]
    # x, Unterkante, halbe Breite, Gürtellinie, Dachhöhe
    S=[(-2.17,.34,.70,.86,.86),(-2.13,.27,.79,.93,.94),(-2.02,.23,.83,.965,[1.02,1.10,1.24][typ]),(-1.72,.20,.865,.985,[1.25,H-.08,H-.05][typ]),(-1.35,.19,.88,.985,[H-.09,H-.02,H][typ]),(-.80,.19,.888,.975,H),(-.16,.19,.892,.965,H),(.38,.19,.892,.955,H-.045),(.74,.19,.888,.95,[1.27,1.27,1.60][typ]),(1.16,.20,.88,.945,[.975,.975,1.20][typ]),(1.50,.21,.868,.915,[.935,.935,1.02][typ]),(1.86,.23,.84,.84,[.865,.865,.92][typ]),(2.06,.25,.79,.74,.755),(2.15,.30,.72,.62,.625)]
    V=[];F=[];M=[]
    def pr(x,y0,w,yb,yr):
        g=max(yr-yb,.004);k=min(1,g/.35);iw=w*L(.95,.79,k);return[(x,y0,-w*.90),(x,y0+(yb-y0)*.22,-w*.985),(x,y0+(yb-y0)*.62,-w*1.006),(x,yb-.05,-w*.985),(x,yb,-w*.955),(x,yb+g*.10,-L(w*.95,iw,.12)),(x,yb+g*.86,-iw*.955),(x,yr-g*.03,-iw*.83),(x,yr+.018*k,-iw*.42),(x,yr+.026*k,0),(x,yr+.018*k,iw*.42),(x,yr-g*.03,iw*.83),(x,yb+g*.86,iw*.955),(x,yb+g*.10,L(w*.95,iw,.12)),(x,yb,w*.955),(x,yb-.05,w*.985),(x,y0+(yb-y0)*.62,w*1.006),(x,y0+(yb-y0)*.22,w*.985),(x,y0,w*.90),(x,y0-.01,0)]
    for s in S:V+= [(x,-z,y) for x,y,z in pr(*s)]
    n=20;hoch=[s[4]-s[3]>.17 for s in S]
    for i in range(len(S)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;F.append((a,a+n,b+n,b));m='lack'
            if hoch[i] and hoch[i+1] and j in(5,12):m='glass'
            if i in(8,) and 6<=j<=11 or typ==2 and i==9 and 6<=j<=11:m='glass'
            if i==(2 if typ<2 else 1) and 6<=j<=11:m='glass'
            M.append(MAT.index(m))
    F.append(tuple(range(n)));M.append(MAT.index('lack'));F.append(tuple((len(S)-1)*n+k for k in range(n))[::-1]);M.append(MAT.index('lack'))
    o=netz('k',V,F,M);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);cr=b.edges.layers.float.new('crease_edge');mi=b.faces.layers.int['mid'];gl=MAT.index('glass')
    for e in b.edges:
        f=[q[mi]==gl for q in e.link_faces]
        if len(f)==2 and f[0]!=f[1]:e[cr]=.75
        j=[v.index%n for v in e.verts]
        if all(q in(0,18,19) for q in j):e[cr]=.6
        if all(q in(3,) for q in j) or all(q in(15,) for q in j):e[cr]=.35
    b.to_mesh(o.data);b.free();an(o);m=o.modifiers.new('s','SUBSURF');m.levels=2;m.render_levels=2;bpy.ops.object.modifier_apply(modifier='s')
    # Scheiben etwas zurücksetzen, B-Säule
    b=bmesh.new();b.from_mesh(o.data);mi=b.faces.layers.int['mid']
    for f in b.faces:
        c=f.calc_center_median()
        if f[mi]==gl and abs(c.y)>.55 and -.22<c.x<-.13 :f[mi]=MAT.index('steel')
    g=[f for f in b.faces if f[mi]==gl];r=bmesh.ops.inset_region(b,faces=g,thickness=.016,depth=-.010,use_even_offset=True)
    for f in r['faces']:f[mi]=MAT.index('rubber')
    b.to_mesh(o.data);b.free();return o,H
def zyl(r,l,x,y,z,mid,seg=28,ax='Y'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=l,location=(x,-z,y),rotation=(math.pi/2,0,0) if ax=='Y' else (0,math.pi/2,0));o=bpy.context.object;bpy.ops.object.transform_apply(rotation=True,location=True);setz(o,mid);return o
def setz(o,mid,col=(1,1,1)):
    me=o.data;a=me.attributes.new('mid','INT','FACE');a.data.foreach_set('value',np.full(len(me.polygons),MAT.index(mid),'i4'));c=me.color_attributes.new('col','FLOAT_COLOR','CORNER');k=np.ones((len(me.loops),4),'f4');k[:,:3]=col;c.data.foreach_set('color',k.ravel())
def kiste(x0,x1,y0,y1,z0,z1,mid,w=.01):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,-(z0+z1)/2,(y0+y1)/2),scale=(x1-x0,z1-z0,y1-y0));o=bpy.context.object;bpy.ops.object.transform_apply(scale=True,location=True);setz(o,mid);m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=2;an(o);bpy.ops.object.modifier_apply(modifier='b');return o
def rad():
    V=[];F=[];M=[]
    def d(p,seg,m):
        n0=len(V);q=len(p)
        for i in range(seg):
            a=i/seg*2*math.pi;V.extend([(r*math.cos(a),y,r*math.sin(a)) for r,y in p])
        for i in range(seg):
            for j in range(q-1):A=n0+i*q+j;B=n0+((i+1)%seg)*q+j;F.append((A,B,B+1,A+1));M.append(MAT.index(m))
    R=.325;d([(R*.66,-.085),(R*.72,-.105),(R*.90,-.108),(R*.975,-.092),(R,-.070),(R,.070),(R*.975,.092),(R*.90,.108),(R*.72,.105),(R*.66,.085)],32,'rubber');d([(R*.66,.085),(R*.69,.096),(R*.66,.100),(R*.635,.090),(R*.62,.02),(R*.60,-.03),(.001,-.03)],32,'metal')
    o=netz('r',V,F,M);b=bmesh.new();b.from_mesh(o.data);mi=b.faces.layers.int['mid'];cl=b.loops.layers.float_color['col']
    def qu(p,h,ax):
        vs=[b.verts.new(np.array(p)+np.array(ax[0])*h[0]*i+np.array(ax[1])*h[1]*j+np.array(ax[2])*h[2]*k*(1 if i<0 else 1.35)) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):q=b.faces.new([vs[i] for i in f]);q[mi]=MAT.index('metal')
    for i in range(5):
        for e in(-1,1):a=i/5*2*math.pi+e*.17;qu((R*.37*math.cos(a),.078,R*.37*math.sin(a)),(R*.28,.012,R*.045),((math.cos(a),0,math.sin(a)),(0,1,0),(-math.sin(a),0,math.cos(a))))
    bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();k=zyl(R*.16,.05,0,0,0,'metal',18);k.location.y=.072;an(o);k.select_set(True);bpy.ops.object.join();kanten(o,.004,1,40,1e-4);return o
def bau(typ):
    leer();o,H=karosse(typ);XR=(1.36,-1.30)
    for x in XR:
        for s in(1,-1):
            c=zyl(.385,.34,x,.325,s*.80,'innen',36);an(o);m=o.modifiers.new('x','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=c;bpy.ops.object.modifier_apply(modifier='x');bpy.data.objects.remove(c)
    kanten(o,.007,2,50,1e-4);T=[o]
    for s in(1,-1):
        for x in(-.96,-.10):T.append(kiste(x,x+.18,.815,.843,s*.872-.02,s*.872+.032*(1 if s>0 else -1) if False else s*.872+.02,'lack',.006))
        z0,z1=sorted((s*.92,s*1.08));T.append(kiste(.60,.74,.99,1.11,z0,z1,'lack',.03));z0,z1=sorted((s*.84,s*.95));T.append(kiste(.66,.71,.96,1.01,z0,z1,'steel',.006))
        T.append(kiste(-1.0,.95,.17,.215,s*.80-.03,s*.80+.03,'rubber',.01))
    T.append(kiste(2.145,2.175,.40,.515,-.27,.27,'licht',.004));T.append(kiste(-2.20,-2.165,.56,.675,-.27,.27,'licht',.004));T.append(kiste(-1.9,1.9,.17,.24,-.62,.62,'innen',.01))
    an(o)
    for t in T[1:]:t.select_set(True)
    bpy.ops.object.join();r=rad();r.location=(0,0,3);an(o);a1=o.data.attributes.new('tl','INT','FACE');a1.data.foreach_set('value',np.zeros(len(o.data.polygons),'i4'));a1=r.data.attributes.new('tl','INT','FACE');a1.data.foreach_set('value',np.ones(len(r.data.polygons),'i4'));r.select_set(True);bpy.ops.object.join();uv(o,.003,60);R=backen(o,1024,.012,.45)
    # Unterseiten der Räder sollen Schatten vom Radkasten nicht erben: beim Rad ist alles frei
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):
        Y,Z=Z,Y;ist=lambda k:mid==MAT.index(k);rd=Y>2.4;az=np.abs(Z);lk=ist('lack')&~rd;c=np.where(ist('lack')[...,None],.86,c)
        c=np.where((ist('rubber')|ist('innen'))[...,None],.018,c);c=np.where(ist('steel')[...,None],.02,c);c=np.where(ist('metal')[...,None],np.array([.42,.43,.44]),c);pf=ist('glass')&(az>.5)&((np.abs(X+.17)<.05)|(np.abs(X+1.06)<.035));c=np.where(pf[...,None],.02,c);ro=np.where(pf,.55,ro)
        fuge=np.zeros(X.shape);seite=lk&(az>.70)
        for x0,y1 in((.86,.95),(-.17,1.0),(-1.02,.98)):fuge=np.maximum(fuge,(1-sm(.0035,.0075,np.abs(X-x0)))*(Y>.27)*(Y<y1)*seite)
        fuge=np.maximum(fuge,(1-sm(.003,.007,np.abs(Y-.27)))*(X>-1.02)*(X<.86)*seite)
        oben=lk&(az<.80);fuge=np.maximum(fuge,(1-sm(.004,.008,np.abs(az-(.70-.10*(X-1.0)))))*(X>1.02)*(X<1.98)*(Y>.72)*lk);fuge=np.maximum(fuge,(1-sm(.004,.008,np.abs(X-1.99)))*(az<.61)*lk*(Y>.6))
        fuge=np.maximum(fuge,(1-sm(.004,.008,np.abs(Y-.60)))*(X<-1.96)*(az<.72)*lk);fuge=np.maximum(fuge,(1-sm(.004,.008,np.abs(az-(.70))))*(X<-1.96)*(Y>.60)*(Y<1.0)*lk)
        tank=np.abs(np.hypot((X+1.62)*1.0,(Y-.80)*1.1)-.075);fuge=np.maximum(fuge,(1-sm(.003,.007,tank))*(Z>.6)*lk)
        c=c*(1-fuge*.93)[...,None];mk=mk*1
        lam=lk&(X>1.80)&(az>.50)&(Y>.625+(2.15-X)*.12)&(Y<.755+(2.15-X)*.22);ra=lam&((Y<.64+(2.15-X)*.12)|(Y>.74+(2.15-X)*.22)|(az<.515));li=np.where(np.hypot((az-.66)*1.0,(Y-.70)*1.4)<.05,.92,.55);c=np.where(lam[...,None],li[...,None]*np.array([.95,.98,1.]),c);c=np.where(ra[...,None],.02,c);ro=np.where(lam,.08,ro);me=np.where(lam,.35,me);mk=np.where(lam,0,mk)
        gr=lk&(X>1.95)&((az<.44)&(Y>.575)&(Y<.665)|(az<.60)&(Y>.30)&(Y<.41));c=np.where(gr[...,None],(.010+.05*(np.sin(Y*420)>.55))[...,None],c);mk=np.where(gr,0,mk);ro=np.where(gr,.6,ro)
        rl=lk&(X<-1.90)&(az>.56)&(Y>.70)&(Y<.90+(.12 if typ==2 else 0));c=np.where(rl[...,None],np.where((Y<.76)[...,None],np.array([.75,.70,.66]),np.array([.42,.012,.01])),c);mk=np.where(rl,0,mk);ro=np.where(rl,.12,ro)
        bu=lk&(Y<.30)&(az<.86)&(np.abs(X)>1.75);c=np.where(bu[...,None],.02,c);mk=np.where(bu,0,mk);ro=np.where(bu,.75,ro)
        sch=ist('licht')&~rd;c=np.where(sch[...,None],.80,c);c=np.where((sch&(Z*np.sign(X)<-.235))[...,None],np.array([.01,.06,.35]),c);bs=sch&(np.abs(Z)<.215)&(np.abs(Y-np.where(X>0,.457,.617))<.032)&(np.sin(Z*88)>-.35)&(np.abs(Z-.02)>.03);c=np.where(bs[...,None],.03,c)
        return c,ro,me,mk
    c,ao,ro,me,mk=malen(R,staub=.42,ab=.10,extra=ex);lackig=(np.rint(R['mid'][...,0]*10).astype(int)==MAT.index('lack'));MK=cv2.dilate(((mk>.05)&lackig).astype('f4'),np.ones((3,3)));bild(TX+f'a_{typ}.webp',srgb(c),86);bild(TX+f'a_{typ}_r.webp',np.dstack([MK,ro,me]),84)
    tl=np.empty(len(o.data.polygons),'i4');o.data.attributes['tl'].data.foreach_get('value',tl)
    def teil(i):
        q=o.copy();q.data=o.data.copy();bpy.context.scene.collection.objects.link(q);b=bmesh.new();b.from_mesh(q.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[f for f,t in zip(b.faces,tl) if t!=i],context='FACES');bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');b.to_mesh(q.data);b.free();return q
    def mit(kn,rn):
        T=[]
        k=teil(0);w=teil(1)
        for q,a in((k,kn),(w,rn)):
            an(q)
            if a<1:m=q.modifiers.new('d','DECIMATE');m.ratio=a;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
        for v in w.data.vertices:v.co.z-=3
        for x in XR:
            for s in(1,-1):
                q=w.copy();q.data=w.data.copy();bpy.context.scene.collection.objects.link(q)
                for v in q.data.vertices:v.co.x=v.co.x*(1 if s<0 else -1)+x;v.co.y=v.co.y*(1 if s<0 else -1)-s*.775;v.co.z+=.325
                T.append(q)
        bpy.data.objects.remove(w);an(k)
        for q in T:q.select_set(True)
        bpy.ops.object.join()
        for p in k.data.polygons:p.use_smooth=True
        an(k);m=k.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;bpy.ops.object.modifier_apply(modifier='w');return k
    ng=len(o.data.polygons);nk=(tl==0).sum();nr=(tl==1).sum();print('auto',typ,nk,nr);schreiben(OM+f'a_{typ}.bin',roh({'nah':mit(min(1,7000/nk),min(1,520/nr)),'fern':mit(620/nk,40/nr)}))
for t in(map(int,sys.argv[1:]) if len(sys.argv)>1 else range(3)):bau(t)
