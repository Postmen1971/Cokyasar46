# Sieben verschiedene Autos: eigene Karosserieformen, Lichter, Grills, Felgen
import re
q_=open('/home/claude/src/bl/autos.py').read()
exec(q_[:q_.index('def karosse')]);exec(q_[q_.index('def zyl('):q_.index('def rad():')])
def reihe(s,w=.89,y=.19):return s
D={
0:dict(n='klein',S=[(-1.88,.36,.70,.84,.84),(-1.85,.28,.78,.93,.95),(-1.77,.23,.815,.97,1.12),(-1.60,.20,.835,.985,1.36),(-1.25,.19,.845,.985,1.47),(-.75,.19,.85,.975,1.50),(-.15,.19,.85,.96,1.50),(.32,.19,.85,.95,1.45),(.68,.19,.848,.945,1.27),(1.08,.20,.84,.935,.985),(1.38,.21,.83,.90,.925),(1.64,.23,.80,.83,.855),(1.80,.25,.75,.73,.745),(1.87,.30,.68,.60,.605)],hg=(2,),ws=8,xr=(1.20,-1.16),r=.315,sau=(-.22,),tuer=(.72,-.22,-.93),griff=(-.16,),lamp='rund',heck='eck',grill='klein',felge=7),
1:dict(n='limo',S=[(-2.40,.36,.72,.84,.84),(-2.36,.28,.80,.95,.96),(-2.22,.23,.84,.985,1.005),(-1.85,.20,.87,.985,1.035),(-1.48,.19,.885,.985,1.085),(-1.05,.19,.89,.98,1.35),(-.62,.19,.895,.97,1.435),(-.10,.19,.895,.965,1.44),(.40,.19,.895,.955,1.40),(.78,.19,.892,.95,1.245),(1.22,.20,.885,.94,.975),(1.60,.21,.87,.91,.935),(2.0,.23,.84,.84,.865),(2.22,.25,.78,.74,.755),(2.33,.30,.70,.62,.625)],hg=(4,),ws=9,xr=(1.46,-1.38),r=.335,sau=(-.17,-1.0),tuer=(.86,-.17,-1.0),griff=(-.10,-.94),lamp='schmal',heck='band',grill='breit',felge=5),
2:dict(n='suv',S=[(-2.28,.42,.74,.98,.98),(-2.25,.34,.83,1.08,1.10),(-2.16,.29,.875,1.12,1.27),(-1.98,.26,.90,1.135,1.52),(-1.60,.25,.915,1.135,1.655),(-.95,.25,.92,1.12,1.695),(-.2,.25,.92,1.10,1.70),(.38,.25,.92,1.09,1.645),(.78,.25,.918,1.085,1.44),(1.16,.26,.91,1.08,1.12),(1.55,.27,.895,1.05,1.075),(1.95,.30,.865,.98,1.0),(2.18,.33,.81,.87,.885),(2.28,.40,.73,.74,.745)],hg=(2,),ws=8,xr=(1.42,-1.32),r=.375,sau=(-.17,-1.05),tuer=(.86,-.17,-1.02),griff=(-.10,-.96),lamp='schmal',heck='band',grill='gross',felge=6,schutz=1,reling=1),
3:dict(n='kombi',S=[(-2.33,.36,.73,.86,.86),(-2.30,.28,.81,.95,.97),(-2.20,.23,.845,.985,1.14),(-1.92,.20,.87,.99,1.38),(-1.50,.19,.885,.985,1.455),(-.9,.19,.89,.975,1.49),(-.15,.19,.895,.965,1.49),(.40,.19,.895,.955,1.43),(.78,.19,.892,.95,1.26),(1.22,.20,.885,.94,.975),(1.60,.21,.87,.91,.935),(2.0,.23,.84,.84,.865),(2.24,.25,.78,.74,.755),(2.34,.30,.70,.62,.625)],hg=(2,),ws=8,xr=(1.44,-1.36),r=.335,sau=(-.17,-1.02),tuer=(.86,-.17,-1.0),griff=(-.10,-.94),lamp='eck',heck='hoch',grill='breit',felge=10,reling=1),
4:dict(n='sport',S=[(-2.18,.36,.76,.82,.82),(-2.14,.26,.85,.92,.95),(-1.98,.20,.90,.95,1.0),(-1.62,.17,.925,.95,1.06),(-1.15,.16,.93,.93,1.17),(-.62,.15,.925,.91,1.255),(-.12,.15,.915,.89,1.27),(.32,.15,.91,.88,1.20),(.68,.15,.91,.87,1.06),(1.12,.16,.915,.86,.885),(1.5,.17,.91,.83,.855),(1.9,.19,.875,.74,.765),(2.10,.22,.80,.62,.635),(2.19,.28,.72,.50,.505)],hg=(3,),ws=8,xr=(1.34,-1.32),r=.35,sau=(-.62,),tuer=(.74,-.62),griff=(-.52,),lamp='schmal',heck='band',grill='tief',felge=5,spoiler=1,auspuff=1),
5:dict(n='transporter',S=[(-2.60,.38,.88,1.15,1.95),(-2.58,.30,.93,1.17,2.08),(-2.45,.26,.955,1.18,2.13),(-1.6,.24,.96,1.18,2.15),(-.5,.24,.96,1.18,2.15),(.30,.24,.96,1.17,2.13),(.80,.24,.955,1.16,2.07),(1.15,.24,.95,1.15,1.86),(1.85,.26,.93,1.12,1.24),(2.15,.28,.90,1.04,1.09),(2.40,.30,.85,.88,.92),(2.52,.36,.78,.70,.71)],hg=(),ws=7,seit=(5,6,7),xr=(1.72,-1.38),r=.35,sau=(),tuer=(1.32,.30,-1.0),griff=(.42,-.86),lamp='hoch',heck='hoch',grill='breit',felge=0,kasten=1,spiegel=1.42),
6:dict(n='pickup',S=[(-2.62,.50,.84,1.05,1.06),(-2.58,.42,.91,1.13,1.14),(-2.3,.36,.935,1.15,1.16),(-1.4,.34,.94,1.15,1.16),(-.80,.33,.94,1.15,1.18),(-.66,.33,.94,1.145,1.69),(-.35,.33,.94,1.14,1.79),(.15,.33,.94,1.13,1.80),(.62,.33,.94,1.12,1.73),(1.0,.33,.935,1.115,1.50),(1.40,.34,.93,1.11,1.15),(1.8,.35,.915,1.08,1.11),(2.25,.38,.88,1.0,1.03),(2.50,.42,.82,.86,.875),(2.60,.50,.74,.70,.705)],hg=(4,),ws=9,xr=(1.64,-1.56),r=.40,sau=(.12,),tuer=(1.06,.12,-.70),griff=(.20,-.60),lamp='eck',heck='hoch',grill='gross',felge=6,schutz=1,ladung=1)}
def karosse(d):
    S=d['S'];V=[];F=[];M=[];n=20
    def pr(x,y0,w,yb,yr):
        g=max(yr-yb,.004);k=min(1,g/.35);iw=w*L(.95,.88 if d.get('kasten') else .80,k);h=yb-y0
        return[(x,y0,-w*.88),(x,y0+h*.16,-w*.975),(x,y0+h*.55,-w*.985),(x,yb-.085,-w*1.006),(x,yb,-w*.962),(x,yb+g*.08,-L(w*.95,iw,.10)),(x,yb+g*.86,-iw*.955),(x,yr-g*.03,-iw*.84),(x,yr+.016*k,-iw*.42),(x,yr+.024*k,0),(x,yr+.016*k,iw*.42),(x,yr-g*.03,iw*.84),(x,yb+g*.86,iw*.955),(x,yb+g*.08,L(w*.95,iw,.10)),(x,yb,w*.962),(x,yb-.085,w*1.006),(x,y0+h*.55,w*.985),(x,y0+h*.16,w*.975),(x,y0,w*.88),(x,y0-.01,0)]
    for s in S:V+=[(x,-z,y) for x,y,z in pr(*s)]
    hoch=[s[4]-s[3]>.17 for s in S]
    for i in range(len(S)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;F.append((a,a+n,b+n,b));m='lack';seit=d.get('seit')
            if (i in seit if seit else hoch[i] and hoch[i+1]) and j in(5,12):m='glass'
            if (i==d['ws'] or i in d['hg']) and 6<=j<=11:m='glass'
            M.append(MAT.index(m))
    F.append(tuple(range(n)));M.append(MAT.index('lack'));F.append(tuple((len(S)-1)*n+k for k in range(n))[::-1]);M.append(MAT.index('lack'))
    o=netz('k',V,F,M);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);cr=b.edges.layers.float.new('crease_edge');mi=b.faces.layers.int['mid'];gl=MAT.index('glass')
    for e in b.edges:
        f=[q[mi]==gl for q in e.link_faces]
        if len(f)==2 and f[0]!=f[1]:e[cr]=.8
        j=[v.index%n for v in e.verts]
        if all(q in(0,18,19) for q in j):e[cr]=.6
        if all(q==3 for q in j) or all(q==15 for q in j):e[cr]=.62
        if all(q==4 for q in j) or all(q==14 for q in j):e[cr]=.35
        if d.get('kasten') and all(v.index<n for v in e.verts):e[cr]=.7
        if d.get('ladung') and all(v.index//n in(4,) for v in e.verts) and all(4<=q<=14 for q in j):e[cr]=.9
    b.to_mesh(o.data);b.free();an(o);m=o.modifiers.new('s','SUBSURF');m.levels=2;m.render_levels=2;bpy.ops.object.modifier_apply(modifier='s')
    b=bmesh.new();b.from_mesh(o.data);mi=b.faces.layers.int['mid']
    g=[f for f in b.faces if f[mi]==gl];r=bmesh.ops.inset_region(b,faces=g,thickness=.018,depth=-.011,use_even_offset=True)
    for f in r['faces']:f[mi]=MAT.index('rubber')
    b.to_mesh(o.data);b.free();return o,max(s[4] for s in S)
def rad(d):
    R=d['r'];V=[];F=[];M=[]
    def dr(p,seg,m):
        n0=len(V);q=len(p)
        for i in range(seg):
            a=i/seg*2*math.pi;V.extend([(r*math.cos(a),y,r*math.sin(a)) for r,y in p])
        for i in range(seg):
            for j in range(q-1):A=n0+i*q+j;B=n0+((i+1)%seg)*q+j;F.append((A,B,B+1,A+1));M.append(MAT.index(m))
    f=.72 if d['n'] in('sport','limo') else .66
    dr([(R*f,-.085),(R*(f+.05),-.108),(R*.90,-.110),(R*.975,-.092),(R,-.070),(R,.070),(R*.975,.092),(R*.90,.110),(R*(f+.05),.108),(R*f,.088)],36,'rubber');dr([(R*f,.088),(R*(f+.022),.102),(R*(f-.01),.104),(R*(f-.035),.092),(R*(f-.05),.02),(R*(f-.06),-.03),(.001,-.03)],36,'metal')
    if not d['felge']:dr([(R*(f-.03),.088),(R*.50,.100),(R*.44,.088),(R*.30,.082),(R*.24,.106),(.001,.110)],30,'metal')
    o=netz('r',V,F,M);b=bmesh.new();b.from_mesh(o.data);mi=b.faces.layers.int['mid'];n=d['felge'];zw=2 if n==5 else 1;br=.046 if n==5 else .05 if n==10 else .085
    for i in range(n):
        for e in((-1,1) if zw==2 else(0,)):
            a=i/n*2*math.pi+e*.17;ax=(np.array([math.cos(a),0,math.sin(a)]),np.array([0,1,0]),np.array([-math.sin(a),0,math.cos(a)]))
            P=[];L0=R*.10;L1=R*(f-.02)
            for l,wd,y0,y1 in((L0,br*1.5,.050,.092),((L0+L1)/2,br*.85,.058,.086),(L1,br*1.25,.070,.098)):
                for s,y in((-1,y0),(-1,y1),(1,y1),(1,y0)):P.append(b.verts.new(ax[0]*l+ax[1]*y+ax[2]*s*wd*R*.5))
            for k in(0,4):
                for j in range(4):q=b.faces.new((P[k+j],P[k+(j+1)%4],P[k+4+(j+1)%4],P[k+4+j]));q[mi]=MAT.index('metal')
    bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();T=[o]
    if n:k=zyl(R*.17,.05,0,0,0,'metal',18);k.location.y=.074;T.append(k)
    s=zyl(R*.52,.02,0,0,0,'steel',24);s.location.y=.0;T.append(s)
    an(o)
    for t in T:t.select_set(True)
    bpy.ops.object.join();kanten(o,.004,1,40,1e-4);return o
def uv2(o,Xh,Xv):
    # Front und Heck bekommen viermal so viele Bildpunkte, damit Lichter und Grill scharf sind
    me=o.data;c=np.empty(len(me.polygons)*3,'f4');me.polygons.foreach_get('center',c);c=c.reshape(-1,3);rd=c[:,2]>3.2;g=np.where(rd,3,np.where(c[:,0]>Xv-.46,1,np.where(c[:,0]<Xh+.30,2,0)));an(o)
    for k in range(4):
        me.polygons.foreach_set('select',g==k);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.003,area_weight=.6,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
    L_=me.uv_layers.active.data;u=np.empty(len(L_)*2,'f4');L_.foreach_get('uv',u);u=u.reshape(-1,2);ls=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('loop_start',ls);lt=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('loop_total',lt);gl=np.repeat(g,lt);u[(gl==1)|(gl==2)]*=1.9;L_.foreach_set('uv',u.ravel())
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin=.002,rotate=True,shape_method='CONVEX');bpy.ops.object.mode_set(mode='OBJECT')
def ob(typ):
    d=D[typ];leer();o,H=karosse(d);XR=d['xr'];R=d['r'];S=d['S'];xs=[s[0] for s in S];at=lambda x,k:float(np.interp(x,xs,[s[k] for s in S]));Xv=S[-1][0];Xh=S[0][0]
    wr=at(0,2)
    for x in XR:
        for s in(1,-1):
            c=zyl(R*1.17,.36,x,R+.01,s*(wr-.09),'innen',40);an(o);m=o.modifiers.new('x','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=c;bpy.ops.object.modifier_apply(modifier='x');bpy.data.objects.remove(c)
    if d.get('ladung'):
        c=kiste(-2.50,-.93,.74,1.5,-.77,.77,'innen',.02);an(o);m=o.modifiers.new('x','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=c;bpy.ops.object.modifier_apply(modifier='x');bpy.data.objects.remove(c)
    kanten(o,.007,2,50,1e-4);T=[o]
    for s in(1,-1):
        for x in d['griff']:
            y=at(x,3)-.145;w=at(x,2)*.992;T.append(kiste(x-.01,x+.18,y,y+.026,s*w-.018,s*w+.018,'lack',.008))
        x=d.get('spiegel',d['tuer'][0]-.20);y=at(x,3);w=at(x,2);z0,z1=sorted((s*(w+.02),s*(w+.20)));hh=.24 if d.get('kasten') else .125;T.append(kiste(x-.03,x+.10,y+.045,y+.045+hh,z0,z1,'lack',.035));z0,z1=sorted((s*(w-.09),s*(w+.08)));T.append(kiste(x+.01,x+.06,y+.02,y+.07,z0,z1,'steel',.008))
        y=at(0,1);T.append(kiste(XR[1]+R+.10,XR[0]-R-.10,y-.03,y+.03,s*wr*.90-.04,s*wr*.90+.04,'rubber',.015))
        if d.get('reling'):
            ra=at(-.5,2)*.80;T.append(kiste(-1.55,.15,H+.012,H+.04,s*ra*.86-.014,s*ra*.86+.014,'metal',.008))
            for u in(-1.5,.10):T.append(kiste(u-.04,u+.04,H-.03,H+.03,s*ra*.86-.014,s*ra*.86+.014,'metal',.005))
        # Radlauf: Kante oder breiter Kunststoffschutz
        bw=.06 if d.get('schutz') else .022;mt='rubber' if d.get('schutz') else 'lack'
        for x in XR:
            V=[];F=[];N=22;w=at(x,2)*(.992 if d.get('schutz') else .982)
            for i in range(N+1):
                a=math.radians(-6)+math.radians(192)*i/N
                for r_,z_ in((R*1.155,w-.05),(R*1.155,w+.018),(R*1.155+bw,w+.014),(R*1.155+bw*1.2,w-.03)):V.append((x+math.cos(a)*r_,-s*z_,R+.01+math.sin(a)*r_))
            for i in range(N):
                for j in range(3):A=i*4+j;F.append((A,A+4,A+5,A+1) if s>0 else (A,A+1,A+5,A+4))
            k=netz('b',V,F,[MAT.index(mt)]*len(F));T.append(k)
    nv=(.33,.44) if d['n']!='sport' else(.24,.35);nv=(nv[0]+(S[-1][1]-.30),nv[1]+(S[-1][1]-.30));T.append(kiste(Xv-.006,Xv+.018,nv[0],nv[1],-.26,.26,'licht',.004));hy=at(Xh+.05,3)-.34;T.append(kiste(Xh-.022,Xh+.004,hy,hy+.11,-.26,.26,'licht',.004));y=at(0,1);T.append(kiste(-abs(Xh)+.3,Xv-.3,y-.03,y+.04,-.60,.60,'innen',.01))
    if d.get('spoiler'):T.append(kiste(-2.14,-1.92,1.10,1.128,-.72,.72,'lack',.012));T+= [kiste(-2.06,-1.98,.93,1.11,s*.52-.015,s*.52+.015,'rubber',.004) for s in(1,-1)];T.append(kiste(-2.20,-2.05,.22,.33,-.62,.62,'rubber',.02))
    for s in((1,-1) if d.get('auspuff') else(-1,)):
        if d['n'] in('suv','limo','sport','pickup'):T.append(zyl(.040,.14,Xh+.03,S[0][1]-.07,s*.50,'metal',16,'X'))
    if not d.get('kasten') and not d.get('ladung'):yA=at(-1.1,4);T.append(kiste(-1.19,-1.02,yA-.03,yA+.055,-.018,.018,'lack',.014))
    for s in(.32,-.28):
        x0=S[d['ws']+1][0]-.03;T.append(kiste(x0-.02,x0+.015,at(x0,4)+.02,at(x0,4)+.035,s-.34,s+.30,'rubber',.004))
    an(o)
    for t in T[1:]:t.select_set(True)
    bpy.ops.object.join();r=rad(d);r.location=(0,0,4);an(o)
    for q,k in((o,0),(r,1)):a1=q.data.attributes.new('tl','INT','FACE');a1.data.foreach_set('value',np.full(len(q.data.polygons),k,'i4'))
    r.select_set(True);bpy.ops.object.join();uv2(o,Xh,Xv);Rk=backen(o,1536,.012,.5)
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):
        Y,Z=Z,Y;ist=lambda k:mid==MAT.index(k);rd=Y>3.2;az=np.abs(Z);lk=ist('lack')&~rd;I=lambda k:np.interp(X,xs,[s[k] for s in S]);yb=I(3);y0=I(1);wb=I(2)
        c=np.where(ist('lack')[...,None],.90,c);c=np.where((ist('rubber')|ist('innen'))[...,None],.016,c);c=np.where(ist('steel')[...,None],.02,c);c=np.where(ist('metal')[...,None],np.array([.60,.61,.62]) if d['felge']!=10 else np.array([.10,.10,.105]),c);ro=np.where(ist('metal'),.24,ro);me=np.where(ist('metal'),.9,me)
        sg=ist('glass')&(az>wb*.60)
        for s in d['sau']:pf=sg&(np.abs(X-s)<.045);c=np.where(pf[...,None],.015,c);ro=np.where(pf,.3,ro)
        fuge=np.zeros(X.shape);li=lambda e,w=.0062:1-sm(w*.5,w,np.abs(e));seite=lk&(az>wb*.80)
        for x0 in d['tuer']:fuge=np.maximum(fuge,li(X-x0)*(Y>y0+.07)*seite)
        fuge=np.maximum(fuge,li(Y-(y0+.085))*(X>d['tuer'][-1])*(X<d['tuer'][0])*seite)
        if d.get('kasten'):fuge=np.maximum(fuge,li(Y-1.13,.016)*(X<.2)*(X>-2.4)*seite);fuge=np.maximum(fuge,li(Z,.008)*(X<-2.5))
        x1=S[d['ws']+1][0];fr=np.clip((X-x1)/(Xv-x1),0,1);hz=wb*(.84-.10*fr);haub=(X>x1+.02)*(X<Xv-.16)*lk*(Y>yb-.16);fuge=np.maximum(fuge,li(az-hz)*haub);fuge=np.maximum(fuge,li(X-(Xv-.15))*(az<hz)*(Y>yb-.16)*lk)
        if not d.get('ladung') and not d.get('kasten'):hk=(X<S[d['hg'][0]][0]+.02)*lk;fuge=np.maximum(fuge,li(Y-(hy-.05))*hk*(az<wb*.84));fuge=np.maximum(fuge,li(az-wb*.84)*hk*(Y>hy-.05)*(Y<yb+.05))
        if d.get('ladung'):hk=(X<-2.5)*lk;fuge=np.maximum(fuge,li(az-.74)*hk*(Y>.62));fuge=np.maximum(fuge,li(Y-.62)*hk*(az<.74))
        tk=np.abs(np.hypot(X-(XR[1]-.02),(Y-(yb-.20))*1.1)-.075);fuge=np.maximum(fuge,(1-sm(.003,.007,tk))*(Z>.6)*lk)
        c=c*(1-fuge*.94)[...,None]
        def malt(M,f,r_,m_=0.):
            nonlocal c,ro,me,mk
            c=np.where(M[...,None],f,c);ro=np.where(M,r_,ro);me=np.where(M,m_,me);mk=np.where(M,0,mk)
        vx=lk&(X>Xv-.52);yv=np.interp(Xv-.12,xs,[s[3] for s in S]);q=Xv-X # Abstand von der Nase
        # Scheinwerfer
        t=d['lamp'];wv=wb
        if t=='schmal':
            m=yv-.075+q*.20;h=.050+q*.03;L_=vx&(az>wv*.50)&(np.abs(Y-m)<h)&(q<.36);malt(L_,np.array([.035,.038,.042]),.06,.3)
            tg=L_&((np.abs(Y-(m+h*.70))<.010)|(np.abs(Y-(m-h*.55))<.008)&(az>wv*.72));malt(tg,np.array([1.,1.,1.]),.1)
            for zc in(.64,.76):pj=L_&(np.hypot(az-wv*zc,(Y-m))<.026);malt(pj,np.array([.75,.82,.92]),.05,.5)
        if t=='rund':
            zc=wv*.74;e=np.hypot(az-.56,Y-(yv-.10));L_=vx&(e<.115);malt(L_,np.array([.05,.052,.056]),.06,.3);malt(vx&(np.abs(e-.098)<.011),np.array([1.,1.,1.]),.1);malt(vx&(e<.045),np.array([.75,.82,.92]),.05,.5);malt(vx&(np.abs(e-.118)<.006),np.array([.62,.63,.64]),.2,.9)
        if t=='eck':
            m=yv-.085+q*.14;L_=vx&(az>wv*.55)&(np.abs(Y-m)<.075)&(q<.42);malt(L_,np.array([.06,.063,.068]),.06,.3);malt(L_&(np.abs(Y-(m-.055))<.011),np.array([1.,1.,1.]),.1);malt(L_&(np.abs(az-wv*.585)<.011),np.array([1.,1.,1.]),.1)
            for zc in(.68,.82):malt(L_&(np.hypot(az-wv*zc,Y-m-.01)<.036),np.array([.75,.82,.92]),.05,.5)
        if t=='hoch':
            m=yv-.10;L_=vx&(az>wv*.66)&(Y>m-.17)&(Y<m+.09+q*.1)&(q<.44);malt(L_,np.array([.07,.073,.078]),.06,.3);malt(L_&(np.abs(az-wv*.70)<.012),np.array([1.,1.,1.]),.1);malt(L_&(np.hypot(az-wv*.83,Y-m-.0)<.055),np.array([.75,.82,.92]),.05,.5);malt(L_&(np.hypot(az-wv*.83,Y-m+.11)<.03),np.array([.9,.45,.06]),.1)
        # Grill
        gr=np.zeros(X.shape,bool);g=d['grill'];vn=lk&(X>Xv-.30);u=S[-1][1]
        if g=='breit':gr=vn&(az<wv*.47-(yv-Y)*.25)&(Y<yv-.06)&(Y>yv-.19)|vn&(az<wv*.66)&(Y>u+.0)&(Y<u+.12)
        if g=='gross':gr=vn&(az<wv*.44)&(Y<yv-.03)&(Y>yv-.27)|vn&(az<wv*.70)&(Y>u-.01)&(Y<u+.10)
        if g=='klein':gr=vn&(az<wv*.52)&(Y<yv-.08)&(Y>yv-.12)|vn&(az<wv*.58)&(Y>u+.0)&(Y<u+.13)
        if g=='tief':gr=vn&(az<wv*.50)&(Y<u+.16)&(Y>u-.02)|vn&(az>wv*.58)&(az<wv*.88)&(Y<u+.15)&(Y>u-.02)
        wab=(np.sin(Y*330)*np.sin(Z*260)>.1) if g in('tief','gross') else(np.sin(Y*300)>.35);malt(gr,(.008+.05*wab)[...,None]*np.ones(3),.45,.3)
        if g in('breit','gross'):
            rand=vn&~gr&(az<wv*.47)&((np.abs(Y-(yv-(.045 if g=='breit' else .018)))<.010)|(np.abs(Y-(yv-(.20 if g=='breit' else .282)))<.008));malt(rand,np.array([.70,.71,.72]),.12,.95)
        # Rücklichter
        hx=lk&(X<Xh+.34);yh=np.interp(Xh+.10,xs,[s[3] for s in S]);e=X-Xh;t=d['heck'];rot=np.array([.34,.006,.008]);hell=np.array([1.,.05,.04])
        if t=='band':
            m=yh-.075;L_=hx&(np.abs(Y-m-e*.05)<.045)&(e<.30)&(az>wb*.0);malt(L_,rot,.08);malt(L_&(np.abs(Y-m-e*.05)<.011),hell,.1);malt(L_&(az<wb*.48)&(np.abs(Y-m)>.022),np.array([.02,.02,.022]),.15)
        if t=='eck':L_=hx&(az>wb*.62)&(Y>yh-.22)&(Y<yh+.02)&(e<.26);malt(L_,rot,.08);malt(L_&(np.abs(np.hypot(az-wb*.80,Y-yh+.10)-.065)<.014),hell,.1);malt(L_&(Y<yh-.17),np.array([.8,.78,.75]),.1)
        if t=='hoch':
            h0=yh-.28;h1=yh+(.42 if d.get('kasten') else .02 if d.get('ladung') else .14);L_=(hx|ist('glass')&(X<Xh+.1))&(az>wb*.80)&(Y>h0)&(Y<h1)&(e<.22);malt(L_,rot,.08);malt(L_&(np.abs(az-wb*.86)<.012),hell,.1);malt(L_&(np.abs(Y-h0-.06)<.035),np.array([.85,.82,.78]),.1);malt(L_&(np.abs(Y-h0-.14)<.03),np.array([.85,.35,.04]),.1)
        if d.get('kasten'):malt(lk&(X<-2.5)&(az>.07)&(az<.70)&(Y>1.34)&(Y<1.86),np.array([.012,.016,.018]),.1,.35)
        bu=lk&(Y<y0+(.10 if not d.get('schutz') else .16))&(az<wb*.97)&((X>Xv-.42)|(X<Xh+.42))&~gr;malt(bu,np.array([.02,.02,.021]),.7)
        if d.get('schutz'):malt(lk&(Y<y0+.11)&(az>wb*.7),np.array([.02,.02,.021]),.7)
        sch=ist('licht')&~rd;c=np.where(sch[...,None],.82,c);c=np.where((sch&(Z*np.sign(X)<-.225))[...,None],np.array([.01,.06,.35]),c);ym=np.where(X>0,sum(nv)/2,hy+.055);bs=sch&(az<.205)&(np.abs(Y-ym)<.031)&(np.sin(Z*88+typ)>-.35)&(np.abs(Z-.02)>.03);c=np.where(bs[...,None],.03,c)
        return c,ro,me,mk
    c,ao,ro,me,mk=malen(Rk,staub=.10,ab=.0,extra=ex);lackig=(np.rint(Rk['mid'][...,0]*10).astype(int)==MAT.index('lack'));MK=cv2.dilate(((mk>.05)&lackig).astype('f4'),np.ones((5,5)));bild(TX+f'a_{typ}.webp',cv2.resize(srgb(c).astype('f4'),(1024,1024),interpolation=cv2.INTER_AREA),88);bild(TX+f'a_{typ}_r.webp',np.dstack([MK,ro,me]),84,512)
    tl=np.empty(len(o.data.polygons),'i4');o.data.attributes['tl'].data.foreach_get('value',tl)
    def teil(i):
        q=o.copy();q.data=o.data.copy();bpy.context.scene.collection.objects.link(q);b=bmesh.new();b.from_mesh(q.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[f for f,t in zip(b.faces,tl) if t!=i],context='FACES');bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');b.to_mesh(q.data);b.free();return q
    def mit(kn,rn):
        T=[];k=teil(0);w=teil(1)
        for q,a in((k,kn),(w,rn)):
            an(q)
            if a<1:m=q.modifiers.new('d','DECIMATE');m.ratio=a;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
        for v in w.data.vertices:v.co.z-=4
        for x in XR:
            for s in(1,-1):
                q=w.copy();q.data=w.data.copy();bpy.context.scene.collection.objects.link(q)
                for v in q.data.vertices:v.co.x=v.co.x*(1 if s<0 else -1)+x;v.co.y=v.co.y*(1 if s<0 else -1)-s*(wr-.115);v.co.z+=R
                T.append(q)
        bpy.data.objects.remove(w);an(k)
        for q in T:q.select_set(True)
        bpy.ops.object.join()
        for p in k.data.polygons:p.use_smooth=True
        an(k);m=k.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;bpy.ops.object.modifier_apply(modifier='w');return k
    nk=(tl==0).sum();nr=(tl==1).sum();print('auto',typ,nk,nr);schreiben(OM+f'a_{typ}.bin',roh({'nah':mit(min(1,7600/nk),min(1,640/nr)),'fern':mit(680/nk,44/nr)}),dict(L=round(Xv-Xh,2),W=round(2*wr,2),H=round(H,2)))
for t in(map(int,sys.argv[1:]) if len(sys.argv)>1 else range(7)):ob(t)
