# Trolle: Körper als Abstandsfeld modelliert (weich verschmolzene Muskeln), in Blender vereinfacht, ausgepackt und gebacken
import sys
WAHL=sys.argv[1:] or ['brocken','stein','horn'];sys.argv=[sys.argv[0],'nix']
exec(open('/home/claude/src/bl/requisiten.py').read())
from skimage.measure import marching_cubes
HAUT,HORN,AUGE,LEDER=0,1,2,3
class Koerper:
    def __init__(s,k):s.k=k;s.T=[]
    def kap(s,a,b,ra,rb=None,mat=HAUT,k=None,kn='brust',fl=(1,1,1)):s.T.append((np.array(a,'f4'),np.array(b,'f4'),ra,rb or ra,mat,s.k if k is None else k,np.array(fl,'f4')))
    def paar(s,a,b,*r,**o):
        for e in(1,-1):s.kap((a[0],a[1]*e,a[2]),(b[0],b[1]*e,b[2]),*r,**o)
    def kette(s,P,R,**o):
        for i in range(len(P)-1):s.kap(P[i],P[i+1],R[i],R[i+1],**o)
    def feld(s,P,mats=False):
        D=np.full(P.shape[:-1],9.,'f4');A=np.full((4,)+P.shape[:-1],9.,'f4') if mats else None
        for a,b,ra,rb,m,k,fl in s.T:
            q=(P-a)/fl;v=(b-a)/fl;t=np.clip((q@v)/max(1e-9,float(v@v)),0,1);d=(np.sqrt(((q-t[...,None]*v)**2).sum(-1))-(ra+(rb-ra)*t))*float(fl.min())
            if mats:A[m]=np.minimum(A[m],d)
            h=np.clip(.5+.5*(D-d)/k,0,1);D=D*(1-h)+d*h-k*h*(1-h)
        return (D,A) if mats else D
def zellen(P,f,seed=0):# zwei nächste Zellpunkte: Abstand und Kante
    Q=P*f;i=np.floor(Q);d1=np.full(P.shape[:-1],9.,'f4');d2=d1.copy();w=np.zeros(P.shape[:-1],'f4')
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                c=i+np.array([dx,dy,dz]);h=lambda a:(np.sin(c[...,0]*a+c[...,1]*a*2.31+c[...,2]*a*.77+seed)*43758.5453)%1
                d=np.sqrt((c[...,0]+h(127.1)-Q[...,0])**2+(c[...,1]+h(311.7)-Q[...,1])**2+(c[...,2]+h(74.7)-Q[...,2])**2);r=h(19.19);n=d<d1;d2=np.where(n,d1,np.minimum(d2,d));w=np.where(n,r,w);d1=np.where(n,d,d1)
    return d1,d2-d1,w
def brocken():
    K=Koerper(.12);K.kap((-.06,0,1.24),(-.06,0,1.34),.43,.46,fl=(.9,1.1,1));K.kap((.14,0,1.50),(.10,0,1.95),.55,.56,fl=(.95,1.12,1));K.kap((-.16,0,2.05),(.02,0,2.22),.44,.38,fl=(.9,1.25,.9));K.paar((.33,.25,2.02),(.28,.38,2.08),.22,.2)
    K.kap((.16,0,2.26),(.56,0,2.36),.27,.235);K.kap((.64,0,2.20),(.74,0,2.15),.20,.19,fl=(1,1.15,.72),k=.06);K.kap((.72,-.13,2.44),(.72,.13,2.44),.075,k=.05);K.kap((.82,0,2.38),(.885,0,2.29),.045,.07,k=.04);K.kap((.84,-.09,2.155),(.84,.09,2.155),.052,k=.03)
    K.paar((.50,.22,2.38),(.40,.46,2.52),.07,.02,k=.04);K.paar((.765,.105,2.385),(.77,.105,2.385),.033,mat=AUGE,k=.004);K.paar((.83,.125,2.14),(.90,.15,2.36),.038,.010,mat=HORN,k=.010);K.paar((.86,.06,2.15),(.88,.065,2.24),.022,.008,mat=HORN,k=.008)
    K.paar((.02,.58,2.14),(.05,.70,2.02),.30,.27);K.paar((.05,.74,1.98),(.06,.95,1.52),.225,.17);K.paar((.07,.97,1.50),(.18,1.06,1.20),.185,.20,k=.09);K.paar((.18,1.06,1.20),(.25,1.09,.95),.20,.145,k=.08);K.paar((.27,1.10,.84),(.31,1.08,.76),.165,.17,k=.07)
    for dy in(-.11,0,.11):K.paar((.34,1.09+dy,.72),(.42,1.08+dy,.56),.072,.062,k=.03);K.paar((.42,1.08+dy,.56),(.36,1.05+dy*.9,.44),.062,.042,k=.02);K.paar((.37,1.05+dy*.9,.44),(.34,1.03+dy*.9,.37),.030,.012,mat=HORN,k=.008)
    K.paar((.36,.95,.80),(.46,.93,.66),.065,.05,k=.03)
    K.paar((-.03,.30,1.18),(.12,.37,.72),.30,.21);K.paar((.12,.37,.70),(.0,.40,.26),.20,.15,k=.08);K.paar((-.04,.40,.14),(.26,.44,.11),.15,.135,k=.08)
    for dy in(-.11,0,.11):K.paar((.30,.44+dy,.10),(.42,.45+dy*1.15,.07),.075,.06,k=.03);K.paar((.44,.45+dy*1.15,.085),(.49,.45+dy*1.2,.06),.032,.012,mat=HORN,k=.008)
    # Lendenschurz, Gürtel
    K.kap((-.02,0,1.17),(-.02,0,1.20),.49,.49,mat=LEDER,k=.01,fl=(.98,1.08,.32));K.kap((.34,0,1.10),(.30,0,.78),.17,.15,mat=LEDER,k=.02,fl=(.30,1.2,1));K.kap((-.42,0,1.08),(-.40,0,.80),.20,.16,mat=LEDER,k=.02,fl=(.26,1.2,1))
    B=dict(becken=[None,(-.05,0,1.28),(-.05,0,1.35),.42],brust=['becken',(.02,0,1.45),(.05,0,2.1),.55],kopf=['brust',(.22,0,2.28),(.72,0,2.28),.24])
    for n,e in(('L',-1),('R',1)):B.update({'oarm'+n:['brust',(.02,e*.60,2.10),(.06,e*.95,1.52),.25],'uarm'+n:['oarm'+n,(.06,e*.96,1.51),(.35,e*1.08,.55),.2],'osch'+n:['becken',(-.03,e*.30,1.18),(.12,e*.37,.72),.27],'usch'+n:['osch'+n,(.12,e*.37,.70),(-.02,e*.40,.20),.18],'fuss'+n:['usch'+n,(-.02,e*.40,.18),(.42,e*.44,.08),.13]})
    def det(P,d,A):
        n=fbm(P,2.6,3,3)-.5;f=fbm(P*np.array([1,1,2.2]),7,3,8)-.5;w,e,_=zellen(P,4.2,2);warze=np.clip(.16-w,0,.16)/.16;bauch=np.exp(-((P[...,0]-.5)/.3)**2-((P[...,2]-1.62)/.4)**2);falte=np.sin(P[...,2]*34+6*n)*bauch*.012
        return n*.055+f*.030+falte-warze**1.5*.030*(fbm(P,1.5,2,20)>.5)
    def farbe(P,ao,n1,n2,A):
        oben=sm(1.6,2.5,P[...,2]+n1*.5)[...,None];c=np.array([.155,.170,.095])*(1-oben)+np.array([.075,.095,.060])*oben;bauch=np.exp(-((P[...,0]-.6)/.35)**2-((P[...,2]-1.7)/.45)**2)[...,None];c=c*(1-.6*bauch)+np.array([.30,.27,.165])*.6*bauch;rot=(sm(.52,.70,n2)*.35)[...,None];c=c*(1-rot)+np.array([.20,.10,.065])*rot;return c,.62+.2*n2,0*n1
    return K,B,det,farbe,.020
def stein():
    K=Koerper(.05);K.kap((-.04,0,1.22),(-.04,0,1.36),.40,.42,fl=(.9,1.15,1));K.kap((.05,0,1.55),(.08,0,2.02),.46,.60,fl=(.85,1.2,1));K.kap((-.18,-.25,2.28),(-.18,.25,2.28),.33,.33);K.paar((.30,.24,1.98),(.28,.36,2.06),.26,.24)
    K.kap((.20,0,2.34),(.52,0,2.42),.23,.22);K.kap((.58,0,2.26),(.66,0,2.24),.19,.19,fl=(1,1.05,.7),k=.02);K.kap((.64,-.14,2.50),(.64,.14,2.50),.085,k=.02);K.paar((.70,.10,2.415),(.71,.10,2.415),.036,mat=AUGE,k=.004)
    K.paar((-.02,.66,2.22),(.02,.80,2.10),.35,.33);K.paar((.03,.84,1.98),(.05,1.00,1.56),.21,.19);K.paar((.06,1.02,1.46),(.20,1.12,1.02),.25,.29);K.paar((.26,1.12,.82),(.34,1.10,.66),.27,.26)
    for dy in(-.15,0,.15):K.paar((.40,1.12+dy,.62),(.46,1.10+dy,.46),.10,.085,k=.02)
    K.paar((.42,.88,.74),(.52,.88,.60),.09,.08,k=.02)
    K.paar((-.03,.32,1.16),(.08,.40,.74),.30,.24);K.paar((.08,.40,.62),(.0,.42,.26),.26,.27);K.paar((-.04,.42,.15),(.30,.46,.13),.20,.19,k=.03)
    for i,(x,z) in enumerate(((-.45,1.75),(-.50,2.05),(-.42,2.40))):
        for y in((-.2,.22),(-.34,.05,.36),(-.15,.2))[i]:K.kap((x+.08,y,z),(x-.20,y*1.25,z+.24),.13,.03,k=.02)
    K.paar((.0,.86,2.38),(-.06,1.02,2.66),.13,.03,k=.02)
    B=dict(becken=[None,(-.05,0,1.28),(-.05,0,1.35),.40],brust=['becken',(.0,0,1.45),(.03,0,2.15),.58],kopf=['brust',(.22,0,2.34),(.64,0,2.36),.24])
    for n,e in(('L',-1),('R',1)):B.update({'oarm'+n:['brust',(.0,e*.66,2.16),(.05,e*1.0,1.54),.28],'uarm'+n:['oarm'+n,(.05,e*1.01,1.52),(.36,e*1.10,.55),.27],'osch'+n:['becken',(-.03,e*.32,1.18),(.08,e*.40,.72),.28],'usch'+n:['osch'+n,(.08,e*.40,.70),(-.02,e*.42,.22),.26],'fuss'+n:['usch'+n,(-.02,e*.42,.20),(.42,e*.46,.12),.18]})
    def det(P,d,A):
        w,e,r=zellen(P,3.4,5);w2,e2,r2=zellen(P,9.,7);n=fbm(P,5,4,3)-.5;return (r-.5)*.13+.060*np.exp(-(e/.07)**2)+(r2-.5)*.030+.014*np.exp(-(e2/.08)**2)+n*.035
    def farbe(P,ao,n1,n2,A):
        w,e,r=zellen(P,3.4,5);c=np.array([.115,.112,.108])*(.65+.7*r)[...,None];mo=(sm(.50,.66,n1)*sm(1.1,2.2,P[...,2]))[...,None];c=c*(1-mo*.8)+np.array([.065,.085,.030])*mo*.8;gl=np.exp(-(e/.045)**2)*sm(.47,.60,fbm(P,1.6,2,31))*sm(.5,.9,P[...,2]);c=c*(1-gl[...,None])+np.array([.5,.10,.015])*gl[...,None];return c,.86+.1*n2,gl
    return K,B,det,farbe,.020
def horn():
    K=Koerper(.085);K.kap((-.10,0,1.36),(-.08,0,1.44),.27,.28,fl=(1,1.05,1));K.kap((-.02,0,1.56),(.16,0,1.98),.27,.42,fl=(.95,1.08,1));K.kap((.02,-.15,2.14),(.02,.15,2.14),.30,.30);K.paar((.38,.17,2.00),(.34,.28,2.06),.17,.16,k=.06)
    K.kap((.20,0,2.24),(.52,0,2.46),.23,.17);K.kap((.56,0,2.50),(.64,0,2.50),.185,.17,k=.06);K.kap((.68,0,2.46),(.92,0,2.38),.125,.085,k=.06);K.kap((.64,0,2.33),(.86,0,2.27),.085,.060,k=.025);K.paar((.64,.15,2.60),(.76,.11,2.585),.040,k=.025);K.paar((.690,.145,2.535),(.70,.143,2.535),.040,mat=AUGE,k=.004)
    for x in(.76,.82,.88):K.paar((x,.062,2.335),(x+.01,.060,2.275),.017,.005,mat=HORN,k=.005);K.paar((x+.02,.055,2.275),(x+.03,.055,2.335),.014,.004,mat=HORN,k=.005)
    for e in(1,-1):K.kette([(.54,e*.13,2.62),(.42,e*.33,2.76),(.36,e*.50,2.96),(.46,e*.58,3.18),(.62,e*.56,3.32)],[.075,.066,.052,.032,.008],mat=HORN,k=.02)
    for i,(x,z,l) in enumerate(((-.30,2.42,.30),(-.36,2.20,.34),(-.36,1.96,.30),(-.34,1.72,.24),(-.34,1.52,.18),(.02,2.50,.22))):K.kap((x+.12,0,z-.04),(x-l*.75,0,z+l*.55),.065,.008,mat=HORN,k=.02)
    K.paar((.02,.44,2.16),(.05,.54,2.06),.21,.19);K.paar((.05,.56,2.02),(.02,.80,1.54),.15,.11);K.paar((.03,.81,1.52),(.18,.88,1.26),.115,.125,k=.05);K.paar((.18,.88,1.26),(.34,.90,.98),.12,.08,k=.05);K.paar((.37,.90,.90),(.40,.90,.84),.10,.10,k=.05)
    for dy in(-.085,0,.085):K.paar((.42,.90+dy,.80),(.50,.90+dy*1.2,.66),.042,.034,k=.02);K.paar((.50,.90+dy*1.2,.66),(.46,.89+dy*1.2,.42),.032,.005,mat=HORN,k=.008)
    K.paar((-.08,.22,1.30),(.20,.30,.86),.22,.14);K.paar((.20,.30,.84),(-.16,.33,.44),.135,.075,k=.05);K.paar((-.16,.33,.42),(-.02,.34,.13),.07,.075,k=.04);K.paar((-.04,.34,.10),(.16,.36,.08),.09,.085,k=.05)
    for dy in(-.08,0,.08):K.paar((.18,.36+dy,.075),(.27,.37+dy*1.2,.055),.05,.04,k=.02);K.paar((.28,.37+dy*1.2,.06),(.38,.37+dy*1.3,.02),.026,.005,mat=HORN,k=.008)
    K.kette([(-.30,0,1.36),(-.56,0,1.16),(-.80,0,.92),(-1.04,0,.78),(-1.24,0,.80)],[.14,.10,.075,.05,.02],k=.05)
    B=dict(becken=[None,(-.10,0,1.36),(-.10,0,1.42),.27],brust=['becken',(-.05,0,1.52),(.12,0,2.1),.36],kopf=['brust',(.24,0,2.28),(.80,0,2.42),.18],schwanz=['becken',(-.30,0,1.34),(-1.2,0,.82),.09])
    for n,e in(('L',-1),('R',1)):B.update({'oarm'+n:['brust',(.03,e*.46,2.12),(.02,e*.80,1.54),.17],'uarm'+n:['oarm'+n,(.02,e*.81,1.53),(.46,e*.90,.60),.11],'osch'+n:['becken',(-.08,e*.22,1.28),(.20,e*.30,.86),.2],'usch'+n:['osch'+n,(.20,e*.30,.85),(-.16,e*.33,.43),.11],'fuss'+n:['usch'+n,(-.16,e*.33,.42),(.20,e*.36,.07),.08]})
    def det(P,d,A):
        n=fbm(P,4,3,3)-.5;m=np.abs(fbm(P*np.array([1.,1.,.45]),9,2,8)-.5);w,e,r=zellen(P*np.array([1,1,1.3]),11.,4);return n*.035+.020*np.exp(-(m/.05)**2)+.011*np.exp(-(e/.10)**2)*sm(.0,.3,-P[...,0]+.25)
    def farbe(P,ao,n1,n2,A):
        ru=sm(.25,-.15,P[...,0]-.18*np.clip(P[...,2]-1.5,0,1)+n1*.2)[...,None];c=np.array([.235,.070,.042])*(1-ru)+np.array([.040,.022,.022])*ru;hell=(np.exp(-((P[...,0]-.45)/.2)**2)*sm(1.4,1.9,P[...,2]))[...,None];c=c*(1-.45*hell)+np.array([.33,.17,.10])*.45*hell;m=np.abs(fbm(P*np.array([1.,1.,.45]),9,2,8)-.5);c=c*(.62+.38*sm(.0,.10,m))[...,None];return c,.5+.25*n2,0*n1
    return K,B,det,farbe,.016
def bau(name,ziel,N=1024):
    leer();K,B,det,farbe,h=globals()[name]();lo=np.array([-1.35,-1.6,-.02]);hi=np.array([1.15,1.6,3.4]);ax=[np.arange(lo[i],hi[i],h,dtype='f4') for i in range(3)];F=np.empty([len(a) for a in ax],'f4')
    for i in range(0,len(ax[0]),12):
        P=np.stack(np.meshgrid(ax[0][i:i+12],ax[1],ax[2],indexing='ij'),-1);D=K.feld(P);n=np.abs(D)<.22;q=P[n];D2,A=K.feld(q,True);h_=(A[HAUT]<np.minimum(np.minimum(A[HORN],A[AUGE]),A[LEDER])+.004);D[n]=D2+det(q,D2,A)*h_*.9;F[i:i+12]=D
    F[:,:,0]=1;V,Fa,_,_=marching_cubes(F,0,spacing=(h,h,h));V+=lo
    me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],Fa[:,::-1].tolist());o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);an(o)
    import bmesh;b=bmesh.new();b.from_mesh(me);
    # nur das größte Stück behalten
    b.verts.ensure_lookup_table();seen=set();best=[]
    for v in b.verts:
        if v.index in seen:continue
        S=[v];seen.add(v.index);k=0
        while k<len(S):
            for e in S[k].link_edges:
                w=e.other_vert(S[k])
                if w.index not in seen:seen.add(w.index);S.append(w)
            k+=1
        if len(S)>len(best):best=S
    g=set(best);bmesh.ops.delete(b,geom=[v for v in b.verts if v not in g],context='VERTS');bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();print(name,'fein',len(me.polygons))
    m=o.modifiers.new('d','DECIMATE');m.ratio=ziel/len(me.polygons);m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');setz(o,'cloth',(1,1,1))
    for p in o.data.polygons:p.use_smooth=True
    uv(o,.004,62);R=backen(o,N,.01,.35);P=R['pos'][...,:3].copy();ok=R['pos'][...,3]>.5;nor=R['nor'][...,:3]*1.;nor/=np.maximum(1e-6,np.linalg.norm(nor,axis=-1,keepdims=True));ao=np.clip(R['ao'][...,0],0,1)
    Q=P[ok];dd=.006
    def voll(q):
        D,A=K.feld(q,True);h_=A[HAUT]<np.minimum(np.minimum(A[HORN],A[AUGE]),A[LEDER])+.004;return D+(det(q,D,A)+(fbm(q,38,3,12)-.5)*.010)*h_
    g=np.stack([voll(Q+np.eye(3)[i]*dd)-voll(Q-np.eye(3)[i]*dd) for i in range(3)],-1);g/=np.maximum(1e-6,np.linalg.norm(g,axis=-1,keepdims=True));G=nor.copy();G[ok]=g
    # Tangentenraum aus der Lage der Punkte im Bild
    S=P.astype('f4');U=(np.roll(S,-1,1)-np.roll(S,1,1))/2;Vv=-(np.roll(S,-1,0)-np.roll(S,1,0))/2;lu=np.linalg.norm(U,axis=-1);lv=np.linalg.norm(Vv,axis=-1);med=np.median(lu[ok]);gut=ok&(lu<med*4)&(lv<med*4)&(lu>1e-7)&(lv>1e-7);t=U-nor*(U*nor).sum(-1,keepdims=True);t/=np.maximum(1e-9,np.linalg.norm(t,axis=-1,keepdims=True));bt=np.cross(nor,t);bt*=np.sign((bt*Vv).sum(-1,keepdims=True)+1e-12);ns=np.stack([(G*t).sum(-1),(G*bt).sum(-1),np.maximum(.25,(G*nor).sum(-1))],-1);ns[~gut]=(0,0,1);ns/=np.linalg.norm(ns,axis=-1,keepdims=True)
    D,A=K.feld(Q,True);n1=fbm(Q,2.2,4);n2=fbm(Q,10,4,3);c,ro,gl=farbe(Q,ao[ok],n1,n2,A);i=np.argmin(A,0);ho=i==HORN;au=i==AUGE;le=i==LEDER
    c=np.where(ho[...,None],np.array([.42,.36,.24])*(.55+.7*n2)[...,None]*(.6+.4*sm(-.05,.02,0*n1))[...,None],c);ro=np.where(ho,.42,ro);c=np.where(le[...,None],np.array([.085,.050,.028])*(.5+.9*n2)[...,None],c);ro=np.where(le,.85,ro);c=np.where(au[...,None],np.array([1.,.55,.12]),c);ro=np.where(au,.2,ro);gl=np.where(au,1,gl)
    # Vertiefungen dunkler: Unterschied zwischen feiner und grober Fläche
    tief=np.clip(.5-voll(Q)*22,0,1);c=c*(.55+.6*tief)[...,None]*(.35+.65*ao[ok]**1.2)[...,None]*(1+(fbm(Q,55,2,9)-.5)*.35)[...,None];dr=(sm(.5,.05,Q[...,2])*.5*(.4+n1))[...,None];c=np.where(au[...,None],c,c*(1-dr)+np.array([.16,.12,.08])*dr)
    C=np.zeros(P.shape,'f4');C[ok]=np.clip(c,0,1);X=np.zeros(P.shape,'f4');X[ok]=np.stack([np.clip(gl,0,1),np.clip(ro,.05,1),0*ro],-1);leerp=(~ok).astype('uint8')
    def fuell(a):
        for _ in range(8):
            w=cv2.blur((1-leer_[0]).astype('f4'),(3,3));bl=cv2.blur(a*(1-leer_[0])[...,None].astype('f4'),(3,3))/np.maximum(w,1e-6)[...,None];neu=(leer_[0]==1)&(w>0);a[neu]=bl[neu];leer_[0]=np.where(neu,0,leer_[0])
        return a
    leer_=[leerp.copy()];C=fuell(C);leer_=[leerp.copy()];X=fuell(X);nn=ns.astype('f4')*.5+.5
    bild(TX+'t_'+name+'.webp',srgb(C),84);bild(TX+'t_'+name+'_r.webp',X,80,N//2);bild(TX+'t_'+name+'_n.webp',nn,86)
    M={k:dict(e=v[0],a=[round(v[1][0],3),round(v[1][2],3),round(-v[1][1],3)],b=[round(v[2][0],3),round(v[2][2],3),round(-v[2][1],3)],r=v[3]) for k,v in B.items()};schreiben(OM+'t_'+name+'.bin',roh({'k':o}),M);print(name,len(o.data.polygons))
    if '--bild' in sys.argv or 1:bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/t_'+name+'.blend') if 0 else None
for n in WAHL:bau(n,{'brocken':6600,'stein':6200,'horn':7000}[n])
