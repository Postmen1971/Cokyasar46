# Ork, Drache und Phönix: Körper als Abstandsfeld wie bei den Trollen, Waffen, Flughäute und Federn als eigene Netze
import sys;WAHL2=sys.argv[1:] or ['ork','drache','phoenix'];sys.argv=[sys.argv[0],'x']
T_=open('/home/claude/src/bl/troll.py').read().replace("sys.argv[1:] or ['brocken','stein','horn']","[]");T_=T_[:T_.index('def brocken')]+T_[T_.index('def bau('):]
def er(a,b):
    global T_
    assert a in T_,a;T_=T_.replace(a,b)
er("HAUT,HORN,AUGE,LEDER=0,1,2,3","HAUT,HORN,AUGE,LEDER,METALL=0,1,2,3,4");er("np.full((4,)","np.full((5,)");er("A[LEDER])+.004","np.minimum(A[LEDER],A[METALL]))+.004")
er("lo=np.array([-1.35,-1.6,-.02]);hi=np.array([1.15,1.6,3.4])","lo,hi=map(np.array,RAUM[name])");er("F[:,:,0]=1;","F[:,:,0]=F[:,:,-1]=F[0]=F[-1]=1;")
er("    uv(o,.004,62);","    o=dazu(name,o);uv(o,.004,62);");er("ho=i==HORN;","mi_=np.rint(R['mid'][...,0]*10).astype(int)[ok];vc=R['col'][...,:3][ok];eigen=mi_==MAT.index('cloth');i=np.where(eigen,i,-1);ho=i==HORN;")
er("gl=np.where(au,1,gl)\n","gl=np.where(au,1,gl);mt=i==METALL;kr=sm(.60,.72,fbm(Q*np.array([1,1,4]),14,3,5));c=np.where(mt[...,None],(np.array([.20,.205,.215])*(.55+.8*n2)[...,None]*(1-.5*kr)[...,None]+np.array([.18,.07,.03])*(sm(.55,.7,n1)*.35)[...,None]),c);ro=np.where(mt,.38+.25*n2,ro);met=np.where(mt,.85,0.);c,ro,gl,met=fremd(name,mi_,vc,Q,n1,n2,c,ro,gl,met)\n")
er("np.clip(ro,.05,1),0*ro]","np.clip(ro,.05,1),met]");er("tief=np.clip(.5-voll(Q)*22,0,1)","tief=np.where(eigen,np.clip(.5-voll(Q)*22,0,1),.7)")
er("G=nor.copy();G[ok]=g","mq=np.rint(R['mid'][...,0]*10).astype(int)[ok]==MAT.index('cloth');G=nor.copy();G[ok]=np.where(mq[...,None],g,nor[ok])")
T_=T_[:T_.index("for n in WAHL:bau")]
RAUM=dict(ork=((-.75,-1.25,-.02),(.95,1.25,3.0)),drache=((-4.8,-.95,-1.25),(3.3,.95,1.65)),phoenix=((-.85,-.45,-.55),(1.35,.45,1.0)))
exec(T_)
def dazu(name,o):
    L=globals().get('zu_'+name,lambda:[])()
    if not L:return o
    an(o)
    for q in L:q.select_set(True)
    bpy.ops.object.join();return o
def fremd(name,mi,vc,Q,n1,n2,c,ro,gl,met):
    M=lambda k:mi==MAT.index(k)
    s=M('steel');kr=sm(.58,.70,fbm(Q*np.array([1,3,1]),16,3,5));c=np.where(s[...,None],np.array([.33,.34,.35])*(.6+.5*n2)[...,None]*(1-.35*kr)[...,None]*(.55+.6*vc[...,:1])+np.array([.16,.02,.01])*(sm(.52,.66,n1)*(1-vc[...,0])*.9)[...,None],c);ro=np.where(s,.28+.3*n2,ro);met=np.where(s,.9,met);gl=np.where(s,0,gl)
    w=M('wood');c=np.where(w[...,None],np.array([.06,.035,.02])*(.6+.9*n2)[...,None],c);ro=np.where(w,.8,ro)
    h=M('glass') # Flughaut: dünn, mit Adern
    ad=np.exp(-(np.abs(fbm(Q*np.array([1,1,1]),3.2,3,7)-.5)/.022)**2)*.5;t=vc[...,0];c=np.where(h[...,None],(np.array([.30,.045,.018])*(1-t)[...,None]+np.array([.55,.16,.05])*t[...,None])*(.65+.5*n1)[...,None]*(1-ad)[...,None],c);ro=np.where(h,.62,ro);gl=np.where(h,0,gl)
    f=M('licht') # Federn: vc.r = Lage entlang der Feder, vc.g = Schicht, vc.b = Kiel
    a=np.array([.34,.006,.003]);b=np.array([.90,.12,.005]);d=np.array([1.,.52,.045]);t=np.clip(vc[...,0]*.85+.25*(n2-.5)+vc[...,1]*.15,0,1);fc=np.where((t<.5)[...,None],a+(b-a)*(t*2)[...,None],b+(d-b)*(t*2-1)[...,None])*(.55+.55*n1+.25*(np.sin(Q[...,0]*160+Q[...,1]*160)>0))[...,None];kiel=np.exp(-(vc[...,2]/.10)**2);fc=fc*(1-.5*kiel)[...,None];c=np.where(f[...,None],fc,c);ro=np.where(f,.55,ro);gl=np.where(f,.12+.55*t**2,gl);return c,ro,gl,met
def ork():
    K=Koerper(.06);k=K.kap;p=K.paar
    k((-.04,0,1.26),(-.04,0,1.38),.255,.265,fl=(1,1.2,1));k((.0,0,1.48),(.05,0,1.76),.245,.32,fl=(.95,1.12,1));k((.05,0,1.86),(.03,0,2.06),.36,.37,fl=(.84,1.28,1));p((.25,.15,2.00),(.22,.27,2.05),.165,.15);k((-.12,-.22,2.20),(-.12,.22,2.20),.19,.19);p((-.16,.16,1.95),(-.14,.24,2.05),.20,.18)
    for z in(1.50,1.62,1.74):p((.245+.10*(z-1.5),.075,z),(.245+.10*(z-1.5),.085,z+.03),.072,k=.03)
    k((.02,0,2.22),(.18,0,2.40),.18,.155);k((.16,0,2.56),(.27,0,2.56),.168,.155);k((.29,0,2.425),(.395,0,2.40),.125,.118,fl=(1,1.2,.82),k=.045);k((.385,-.085,2.575),(.385,.085,2.575),.046,k=.03);k((.40,0,2.53),(.445,0,2.475),.028,.043,k=.02);p((.44,.032,2.470),(.455,.035,2.465),.022,k=.01);k((.425,-.05,2.415),(.425,.05,2.415),.030,k=.012)
    p((.395,.070,2.535),(.40,.070,2.535),.026,mat=AUGE,k=.003);p((.455,.082,2.395),(.50,.100,2.53),.024,.006,mat=HORN,k=.006);p((.475,.045,2.40),(.49,.047,2.445),.012,.004,mat=HORN,k=.004);p((.20,.15,2.55),(.07,.40,2.64),.050,.008,k=.03);p((.36,.13,2.50),(.30,.15,2.47),.045,k=.03)
    for i,(x,z,l) in enumerate(((.22,2.70,.10),(.12,2.735,.13),(.02,2.72,.14),(-.06,2.66,.13))):k((x,0,z-.03),(x-l*.7,0,z+l),.050,.012,mat=LEDER,k=.02)
    p((.02,.48,2.12),(.02,.58,2.02),.205,.185);p((.03,.60,1.98),(.05,.74,1.58),.155,.115);p((.10,.655,1.84),(.10,.69,1.74),.105);p((.05,.75,1.56),(.20,.82,1.25),.128,.082,k=.04);p((.23,.83,1.17),(.265,.83,1.11),.088,.085,k=.04)
    for i in range(4):p((.275+.012*i,.745+.0*i,1.155-.045*i),(.325,.80,1.145-.045*i),.030,.030,k=.012)
    p((.20,.755,1.19),(.285,.735,1.205),.032,.028,k=.015)
    p((-.03,.17,1.24),(.07,.25,.76),.205,.145);p((.07,.25,.74),(-.02,.27,.26),.142,.082,k=.05);p((-.05,.262,.56),(-.05,.265,.46),.085,k=.05)
    p((-.05,.27,.11),(.19,.30,.085),.098,.088,mat=LEDER,k=.03);p((-.02,.27,.34),(-.02,.27,.14),.112,.100,mat=LEDER,k=.02)
    k((-.02,0,1.24),(-.02,0,1.27),.325,.325,mat=LEDER,k=.01,fl=(.98,1.14,.34));k((.27,0,1.17),(.24,0,.82),.15,.13,mat=LEDER,k=.02,fl=(.30,1.2,1));k((-.30,0,1.16),(-.28,0,.84),.17,.14,mat=LEDER,k=.02,fl=(.28,1.2,1));k((.30,0,1.27),(.315,0,1.27),.095,mat=METALL,k=.004,fl=(.45,1.1,1))
    for a,b in(((.27,-.36,2.20),(.36,.0,1.86)),((.36,.0,1.86),(.24,.30,1.36)),((-.30,-.34,2.16),(-.33,.02,1.80)),((-.33,.02,1.80),(-.22,.28,1.36))):k(a,b,.050,.050,mat=LEDER,k=.008,fl=(.7,1,1))
    k((.375,-.015,1.90),(.385,-.015,1.90),.10,mat=METALL,k=.004,fl=(.45,1,1))
    for i,(z,r) in enumerate(((2.20,.255),(2.10,.245),(2.00,.225))):p((.02,.555+.045*i,z-.03),(.02,.585+.045*i,z-.05),r,r,mat=METALL,k=.003,fl=(1.0,.92,.42))
    for x in(-.10,.02,.14):p((x,.60,2.24),(x*1.3,.74,2.42),.040,.006,mat=HORN,k=.004)
    p((.07,.763,1.515),(.175,.812,1.315),.142,.108,mat=METALL,k=.003);p((.095,.255,.72),(.045,.272,.36),.135,.10,mat=METALL,k=.003,fl=(1,.95,1));p((.15,.25,.78),(.16,.25,.78),.085,mat=METALL,k=.003,fl=(.6,1,1))
    B=dict(becken=[None,(-.05,0,1.26),(-.05,0,1.36),.26],brust=['becken',(.0,0,1.48),(.04,0,2.1),.36],kopf=['brust',(.12,0,2.36),(.34,0,2.52),.16])
    for n,e in(('L',-1),('R',1)):B.update({'oarm'+n:['brust',(.02,e*.56,2.08),(.05,e*.74,1.58),.16],'uarm'+n:['oarm'+n,(.05,e*.75,1.57),(.26,e*.83,1.10),.11],'osch'+n:['becken',(-.03,e*.18,1.20),(.07,e*.25,.76),.19],'usch'+n:['osch'+n,(.07,e*.25,.74),(-.02,e*.27,.24),.12],'fuss'+n:['usch'+n,(-.03,e*.27,.14),(.18,e*.30,.08),.09]})
    def det(P,d,A):
        n=fbm(P,4.5,3,3)-.5;m=np.abs(fbm(P*np.array([1.,1.,.5]),8,2,8)-.5);w,e,_=zellen(P,7,2);return n*.022+.012*np.exp(-(m/.045)**2)+(fbm(P,24,2,4)-.5)*.010
    def farbe(P,ao,n1,n2,A):
        c=np.array([.085,.135,.050])*(.75+.6*n1)[...,None];b=(np.exp(-((P[...,0]-.35)/.18)**2)*sm(1.3,1.7,P[...,2]))[...,None];c=c*(1-.45*b)+np.array([.20,.22,.10])*.45*b;ge=((np.abs(P[...,2]-2.535)<.032)&(P[...,0]>.20)&(np.abs(P[...,1])<.16))[...,None]*.85;c=c*(1-ge)+np.array([.30,.015,.01])*ge
        st=((np.abs(np.sin(P[...,2]*21+np.abs(P[...,1])*9))>.90)&(np.abs(P[...,1])>.5)&(P[...,2]>1.55)&(P[...,2]<1.9))[...,None]*.7;c=c*(1-st)+np.array([.28,.015,.01])*st;na=(sm(.70,.74,fbm(P*np.array([1,1,.25]),7,2,33)))[...,None]*.5;c=c*(1-na)+np.array([.30,.16,.12])*na;return c,.50,0*n1
    return K,B,det,farbe,.0145
def platte(P,dick,ax=(0,1,0),mid='steel',zu=None):
    V=[];n=len(P);a=np.array(ax,float)
    for s in(-1,1):
        for q in P:V.append(tuple(np.array(q,float)+a*dick*s/2*(1 if zu is None else zu(q))))
    F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];o=netz('p',V,F,[MAT.index(mid)]*len(F));b=bmesh.new();b.from_mesh(o.data);bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();return o
def faerb(o,f):
    me=o.data;c=me.color_attributes['col'];li=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',li);co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);k=np.ones((len(li),4),'f4');k[:,:3]=np.array([f(p) for p in co])[li];c.data.foreach_set('color',k.ravel())
def rohr(P,r0,r1,mid,seg=8):
    P=[np.array(p,float) for p in P];V=[];F=[]
    for i,p in enumerate(P):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);u=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0));u/=np.linalg.norm(u);v=np.cross(d,u);r=r0+(r1-r0)*i/(len(P)-1)
        for k in range(seg):a=k/seg*6.283;V.append(tuple(p+u*math.cos(a)*r+v*math.sin(a)*r))
    for i in range(len(P)-1):
        for k in range(seg):A=i*seg+k;B=i*seg+(k+1)%seg;F.append((A,B,B+seg,A+seg))
    F.append(tuple(range(seg))[::-1]);F.append(tuple(range(len(V)-seg,len(V))));o=netz('r',V,F,[MAT.index(mid)]*len(F));b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free()
    for q in o.data.polygons:q.use_smooth=True
    return o
def zu_ork():
    # Schwert in der rechten Hand: Blender-y ist hier links/rechts wie im Abstandsfeld
    y=.80;h=np.array([.30,1.13]);d=np.array([math.cos(.5),math.sin(.5)]);n=np.array([-d[1],d[0]]);pt=lambda u,v:(h[0]+d[0]*u+n[0]*v,y,h[1]+d[1]*u+n[1]*v)
    kl=[pt(*q) for q in((.14,-.055),(.60,-.085),(.64,-.055),(.68,-.095),(1.02,-.125),(1.07,-.085),(1.11,-.13),(1.34,-.11),(1.56,.10),(1.30,.085),(1.10,.060),(1.04,.10),(.98,.055),(.14,.045))]
    sch=lambda q:.35 if ((q[0]-h[0])*n[0]+(q[2]-h[1])*n[1])<-.05 or ((q[0]-h[0])*d[0]+(q[2]-h[1])*d[1])>1.5 else 1.
    k=platte(kl,.034,zu=sch);faerb(k,lambda p:(.15 if abs(p[1]-y)<.010 else 1,1,1));L=[k,platte([pt(.11,-.13),pt(.145,-.13),pt(.145,.13),pt(.11,.13)],.085),rohr([pt(-.20,0),pt(0,0),pt(.12,0)],.024,.024,'wood'),rohr([pt(-.27,0),pt(-.235,0),pt(-.20,0)],.020,.040,'steel')]
    # Rundschild am linken Unterarm
    m=np.array([.20,-.965,1.36]);V=[tuple(m+np.array([0,-.085,0]))];F=[];N=26
    for r,t in((.15,-.075),(.30,-.045),(.43,-.005),(.46,-.02),(.47,.02),(.43,.03)):
        for i in range(N):a=i/N*6.283;V.append(tuple(m+np.array([math.cos(a)*r,t,math.sin(a)*r])))
    F=[(0,1+i,1+(i+1)%N) for i in range(N)]
    for j in range(5):F+=[(1+j*N+i,1+(j+1)*N+i,1+(j+1)*N+(i+1)%N,1+j*N+(i+1)%N) for i in range(N)]
    F.append(tuple(1+5*N+i for i in range(N)));mm=[MAT.index('steel')]*N+[MAT.index('wood')]*(2*N)+[MAT.index('steel')]*(3*N)+[MAT.index('wood')];o=netz('s',V,F,mm);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();L.append(o)
    for i in range(6):a=i*1.047;c=m+np.array([math.cos(a)*.37,-.03,math.sin(a)*.37]);L.append(rohr([c,c+np.array([0,-.05,0]),c+np.array([0,-.15,0])],.030,.003,'steel',6))
    return L
def drache():
    K=Koerper(.09);k=K.kap;p=K.paar
    K.kette([(-.95,0,.02),(-.35,0,-.05),(.45,0,-.02),(.95,0,.12)],[.30,.44,.50,.36]);K.kette([(.95,0,.16),(1.42,0,.40),(1.82,0,.74),(2.22,0,.96)],[.33,.235,.185,.165]);K.kette([(-.95,0,.04),(-1.7,0,.04),(-2.5,0,.05),(-3.3,0,.10),(-4.15,0,.20)],[.29,.20,.13,.08,.035])
    k((2.25,0,.99),(2.50,0,1.00),.185,.165);k((2.50,0,.985),(2.98,0,.88),.135,.085,fl=(1,1.15,.82),k=.07);k((2.42,0,.84),(2.90,0,.745),.085,.050,fl=(1,1.25,.8),k=.02);k((2.45,-.12,1.10),(2.45,.12,1.10),.055,k=.05);p((2.95,.05,.945),(2.98,.05,.94),.030,k=.02);p((2.575,.125,1.055),(2.585,.126,1.055),.036,mat=AUGE,k=.003)
    for i in range(7):x=2.55+i*.062;p((x,.085-.004*i,.87-.014*i),(x+.008,.088-.004*i,.805-.014*i),.016,.003,mat=HORN,k=.003);p((x+.03,.075-.004*i,.80-.012*i),(x+.034,.08-.004*i,.86-.012*i),.013,.003,mat=HORN,k=.003)
    for e in(1,-1):K.kette([(2.28,e*.12,1.10),(2.02,e*.20,1.26),(1.74,e*.25,1.33),(1.46,e*.22,1.50)],[.070,.055,.035,.006],mat=HORN,k=.02);K.kette([(2.25,e*.17,.96),(2.02,e*.29,.97),(1.82,e*.35,1.05)],[.050,.030,.005],mat=HORN,k=.015)
    k((2.93,0,.94),(2.90,0,1.07),.035,.004,mat=HORN,k=.01)
    X=[(1.95,1.02),(1.72,.86),(1.50,.68),(1.26,.56),(1.02,.50),(.78,.50),(.52,.52),(.25,.48),(-.02,.44),(-.30,.42),(-.58,.38),(-.86,.33),(-1.16,.27),(-1.46,.23),(-1.78,.20),(-2.1,.18),(-2.42,.17),(-2.74,.17),(-3.05,.17),(-3.36,.18)]
    for i,(x,z) in enumerate(X):l=.28-.010*abs(i-5);k((x+.05,0,z-.07),(x-l*.55,0,z+l*.72),.060-.0016*i,.005,mat=HORN,k=.02)
    k((-4.05,0,.19),(-4.62,0,.24),.16,.02,mat=HORN,k=.03,fl=(1,1,.22))
    p((-.58,.24,-.10),(-.72,.44,-.52),.27,.15);p((-.72,.44,-.54),(-1.18,.44,-.70),.145,.080,k=.05);p((-1.2,.44,-.72),(-1.02,.46,-.92),.075,.07,k=.04)
    p((.72,.30,-.14),(.70,.46,-.55),.18,.11);p((.70,.46,-.57),(1.02,.46,-.74),.10,.065,k=.04);p((1.03,.46,-.76),(1.12,.46,-.86),.06,.055,k=.03)
    for dy in(-.07,0,.07):p((-1.02,.46+dy,-.93),(-.86,.46+dy*1.5,-1.10),.034,.005,mat=HORN,k=.01);p((1.12,.46+dy,-.88),(1.26,.46+dy*1.5,-1.02),.028,.004,mat=HORN,k=.01)
    p((.50,.26,.28),(.48,.56,.42),.24,.15)
    B=dict(becken=[None,(-.9,0,.0),(-.3,0,-.02),.40],brust=['becken',(-.2,0,-.02),(.8,0,.08),.45],hals=['brust',(.95,0,.16),(1.55,0,.50),.24],hals2=['hals',(1.56,0,.52),(2.15,0,.93),.18],kopf=['hals2',(2.2,0,.97),(2.95,0,.92),.15],schwanz=['becken',(-.95,0,.03),(-1.9,0,.04),.22],schwanz2=['schwanz',(-1.95,0,.04),(-3.0,0,.08),.11],schwanz3=['schwanz2',(-3.05,0,.08),(-4.5,0,.22),.05])
    for n,e in(('L',-1),('R',1)):B.update({'fl1'+n:['brust',(.48,e*.52,.42),(.15,e*1.35,.75),.10],'fl2'+n:['fl1'+n,(.15,e*1.36,.755),(.64,e*2.22,.85),.08],'fl3'+n:['fl2'+n,(.65,e*2.25,.85),(-.1,e*3.9,.5),.06],'osch'+n:['becken',(-.58,e*.26,-.12),(-.72,e*.44,-.52),.2],'vorn'+n:['brust',(.72,e*.32,-.16),(.9,e*.46,-.7),.14]})
    def det(P,d,A):
        un=sm(-.15,-.35,P[...,2]-np.interp(P[...,0],[-4,-1,.9,2.2,3],[.1,.0,.1,.95,.9]));w,e,r=zellen(P*np.array([1.,1.,1.2]),9.5,4);pl=np.abs(np.sin(P[...,0]*26));return (fbm(P,3,3,3)-.5)*.05+(1-un)*(.020*(1-sm(.0,.42,w))-.006)+un*.022*sm(.1,.5,pl)
    def farbe(P,ao,n1,n2,A):
        ry=P[...,2]-np.interp(P[...,0],[-4,-1,.9,1.5,2.2,3],[.1,.0,.1,.45,.95,.9]);w,e,r=zellen(P*np.array([1.,1.,1.2]),9.5,4);c=np.array([.20,.018,.012])*(.55+.8*r)[...,None];o=sm(.05,.38,ry+n1*.15)[...,None];c=c*(1-o*.8)+np.array([.022,.010,.012])*o*.8;u=sm(-.10,-.34,ry)[...,None];c=c*(1-u)+np.array([.50,.27,.10])*u;return c,.42,0*n1
    return K,B,det,farbe,.027
def zu_drache():
    L=[]
    for e in(1,-1):
        v=lambda *q:np.array([q[0],e*q[1],q[2]],float);S,E,W=v(.48,.50,.42),v(.15,1.35,.75),v(.65,2.25,.85);T=[v(.62,4.45,.62),v(-.45,4.05,.52),v(-1.35,3.25,.42),v(-1.62,2.05,.34)];A=v(-1.05,.27,.08)
        bo=lambda a,b,h:[a+(b-a)*t+np.array([0,0,h*math.sin(t*3.1416)]) for t in np.linspace(0,1,7)]
        L+=[rohr([S,S+(E-S)*.5+np.array([0,0,.03]),E],.135,.085,'paint'),rohr([E,E+(W-E)*.35,E+(W-E)*.7,W],.095,.060,'paint'),rohr([W,W+v(.14,.05,.10),W+v(.30,.03,.02)],.045,.006,'wood',6)]+[rohr(bo(W,t,.14),.045,.010,'paint',6) for t in T]
        def haut(f,nu,nv):
            V=[];C=[]
            for i in range(nu+1):
                for j in range(nv+1):a=f(i/nu,j/nv);V.append(tuple(a));C.append((i/nu,0,0))
            F=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
            if e<0:F=[f_[::-1] for f_ in F]
            o=netz('h',V,F,[MAT.index('glass')]*len(F),C)
            for q in o.data.polygons:q.use_smooth=True
            return o
        for a,b in zip(T,T[1:]):L.append(haut(lambda u,w,a=a,b=b:W+(a+(b-a)*w-W)*u*(1-.20*math.sin(w*3.1416)*u)+np.array([0,0,.14*math.sin(u*3.1416)*(1-math.sin(w*3.1416))-.16*math.sin(w*3.1416)*math.sin(u*2.6)]),8,6))
        ob=lambda t:W+(E-W)*min(1,t*2) if t<.5 else E+(S-E)*(t*2-1)
        L.append(haut(lambda u,w:(lambda a,b:a+(b-a)*u*(1-.16*math.sin(w*3.1416)*u)+np.array([0,0,(.10*math.sin(u*3.1416) if w<.05 else 0)-.15*math.sin(w*3.1416)*math.sin(u*2.7)]))(ob(w),T[3]+(A-T[3])*w),8,10))
    return L
def phoenix():
    K=Koerper(.05);k=K.kap;p=K.paar
    K.kette([(-.52,0,.02),(-.05,0,-.03),(.38,0,.05)],[.12,.235,.20]);K.kette([(.38,0,.10),(.62,0,.34),(.76,0,.60)],[.165,.095,.078]);k((.79,0,.66),(.86,0,.67),.098,.085);K.kette([(.92,0,.665),(1.06,0,.64),(1.14,0,.56)],[.045,.028,.004],mat=HORN,k=.01);p((.885,.064,.695),(.89,.065,.695),.019,mat=AUGE,k=.002)
    p((.02,.10,-.20),(-.10,.12,-.34),.07,.04);p((-.10,.12,-.34),(-.02,.12,-.46),.024,.020,mat=HORN,k=.01)
    for dy in(-.03,0,.03):p((-.02,.12+dy*.4,-.46),(.06,.12+dy*1.6,-.52),.014,.003,mat=HORN,k=.004)
    B=dict(becken=[None,(-.45,0,.0),(-.1,0,-.02),.17],brust=['becken',(-.05,0,-.02),(.36,0,.05),.2],hals=['brust',(.38,0,.1),(.62,0,.34),.10],kopf=['hals',(.70,0,.48),(.88,0,.67),.09],schwanz=['becken',(-.5,0,.02),(-1.3,0,.0),.10],schwanz2=['schwanz',(-1.35,0,.0),(-2.3,0,-.1),.08])
    for n,e in(('L',-1),('R',1)):B.update({'fl1'+n:['brust',(.20,e*.17,.12),(.02,e*.72,.32),.07],'fl2'+n:['fl1'+n,(.02,e*.73,.325),(.26,e*1.36,.40),.06],'fl3'+n:['fl2'+n,(.26,e*1.38,.40),(.05,e*2.5,.30),.05]})
    def det(P,d,A):w,e,r=zellen(P*np.array([.7,1.,1.]),16.,4);return .004*(1-sm(.0,.5,w))
    def farbe(P,ao,n1,n2,A):w,e,r=zellen(P*np.array([.7,1.,1.]),16.,4);t=sm(-.5,.9,P[...,0])*.6+.4*r;a=np.array([.30,.008,.003]);b=np.array([.85,.16,.010]);return a+(b-a)*t[...,None],.55,.10+.25*t*r
    return K,B,det,farbe,.0125
def feder(b,d,n,l,w,sch=0.,kr=.12,seg=5):
    b,d,n=[np.array(q,float) for q in(b,d,n)];d/=np.linalg.norm(d);s=np.cross(n,d);s/=np.linalg.norm(s);n=np.cross(d,s);V=[];F=[];C=[]
    for i in range(seg+1):
        t=i/seg;q=w*(math.sin(math.pi*min(1,.12+t*.86))**.6)*(1 if t<1 else .12)
        for j in(-1,0,1):V.append(tuple(b+d*l*t+s*q*j-n*(kr*l*t*t)-n*abs(j)*q*.22));C.append((t,sch,abs(j)))
    for i in range(seg):
        for j in(0,1):A=i*3+j;F.append((A,A+3,A+4,A+1))
    o=netz('f',V,F,[MAT.index('licht')]*len(F),C)
    for q in o.data.polygons:q.use_smooth=True
    return o
def zu_phoenix():
    L=[];up=(0,0,1)
    for e in(1,-1):
        v=lambda *q:np.array([q[0],e*q[1],q[2]],float);S,E,W=v(.20,.15,.12),v(.02,.72,.32),v(.26,1.38,.40)
        for i in range(10):t=i/9;a=math.radians(8+92*t);L.append(feder(W+v(-.01*i,-.02*i,.002*i),v(-math.sin(a)*1.0+.10,math.cos(a),-.05),up,1.35-.45*t,.085,.2))
        for i in range(8):t=i/7;L.append(feder(W+(E-W)*t+v(0,0,.008),v(-1,.28-.22*t,-.05),up,.88-.10*t,.085,.1))
        for i in range(7):t=i/6;L.append(feder(E+(S-E)*t+v(0,0,.008),v(-1,.08-.10*t,-.06),up,.76-.12*t,.09,.1))
        for i in range(8):t=i/7;L.append(feder(W+(E-W)*t+v(.03,0,.030),v(-1,.35-.2*t,-.02),up,.44,.075,0));L.append(feder(W+(E-W)*t+v(.05,0,.045),v(-1,.3-.2*t,.0),up,.24,.06,0,.2,3))
        for i in range(6):t=i/5;L.append(feder(E+(S-E)*t+v(.03,0,.030),v(-1,.1,-.02),up,.42,.08,0));L.append(feder(E+(S-E)*t+v(.05,0,.05),v(-1,.1,.0),up,.24,.07,0,.2,3))
        for i in range(5):t=i/4;L.append(feder(W+v(-.0*i,.10+.16*i,.035),v(-.55-.3*t,.8-.3*t,0),up,.46,.065,0))
        L+=[rohr([S,E],.060,.045,'paint',7),rohr([E,W],.046,.028,'paint',7)]
    for i in range(9):t=(i-4)/4;L.append(feder((-.50,t*.07,.03-.02*abs(t)),(-1,t*.34,-.03-.03*abs(t)),up,2.15-.75*abs(t),.085+.02*(1-abs(t)),.5,.06,8))
    for i in range(7):t=(i-3)/3;L.append(feder((-.42,t*.08,.07),(-1,t*.5,.05),up,.75,.085,.2,.15))
    # Gefieder auf Rumpf, Hals und Kopf
    C=[(-.45,0,.02,.13),(-.28,0,-.0,.185),(-.10,0,-.03,.235),(.08,0,-.02,.235),(.24,0,.01,.215),(.36,0,.07,.19),(.46,0,.17,.145),(.55,0,.27,.11),(.63,0,.37,.092),(.69,0,.48,.083),(.75,0,.58,.082),(.80,0,.66,.090)]
    for i,(x,_,z,r) in enumerate(C):
        x0,_,z0,_=C[max(0,i-1)];x1,_,z1,_=C[min(len(C)-1,i+1)];d=np.array([x0-x1,0,z0-z1]);d/=np.linalg.norm(d);u=np.array([0,1.,0]);w=np.cross(d,u);n=11 if r>.15 else 8
        for k in range(n):a=(k+.5*(i%2))/n*6.283;o=u*math.cos(a)+w*math.sin(a);L.append(feder(np.array([x,0,z])+o*r*1.0,d+o*.24,o,.26 if r>.15 else .17,.066 if r>.15 else .042,.1+.5*(i/11),.04,3))
    for i in range(6):L.append(feder((.80-.03*i,0,.74),(-.75-.1*i,(i%3-1)*.16,.85-.16*i),(.6,0,.5),.36-.02*i,.030,.9,-.1,4))
    return L
for n in WAHL2:bau(n,{'ork':8600,'drache':9000,'phoenix':2600}[n])
