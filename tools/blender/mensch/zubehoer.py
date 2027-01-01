# Rüstung, Gurte, Hauer, Hörner, Waffen
import mathutils
_m=open('/home/claude/src/bl/monster2.py').read();exec(_m[_m.index('def platte('):_m.index('def faerb(')]+_m[_m.index('def rohr('):_m.index('def zu_drache')].split('def drache')[0])
STARR={}
faerb=lambda o,f:None
def eisen(q):
    n=fbm(q,14,3,3);kr=sm(.58,.72,fbm(q*np.array([1,3,1]),20,3,5));ro=sm(.52,.70,fbm(q,6,4,9));c=np.array([.17,.175,.185])*(.55+.7*n)[:,None]*(1-.5*kr)[:,None];c=misch(c,ro*.75,(.115,.045,.018));return c,np.stack([0*n,.36+.3*n+.25*ro,.9-.75*ro],1)
def klinge(q):
    n=fbm(q*np.array([1,1,3]),12,3,3);ro=sm(.56,.74,fbm(q,5,4,2));c=np.array([.36,.37,.38])*(.6+.5*n)[:,None];c=misch(c,ro*.6,(.13,.05,.02));return c,np.stack([0*n,.25+.3*n+.2*ro,.92-.6*ro],1)
def holz(q):n=fbm(q*np.array([1,1,6]),9,3,3);return np.array([.085,.052,.028])*(.4+1.1*n)[:,None],np.stack([0*n,.8+0*n,0*n],1)
def rind(f=(.065,.040,.024)):
    def g(q):n=fbm(q,16,4,6);c=np.array(f)*(.4+1.15*n)[:,None];return misch(c,sm(.6,.78,n)*.4,np.array(f)*2.4),np.stack([0*n,.7+.1*n,0*n],1)
    return g
def horn_(f=(.40,.33,.22),sp=(.10,.075,.05),z0=None,z1=None):
    def g(q):
        n=fbm(q,22,3,4);c=np.array(f)*(.45+.8*n)[:,None]
        if z0 is not None:t=np.clip(np.linalg.norm(q-np.array(z0),axis=1)/z1,0,1);c=misch(c,(1-sm(0,.55,t))*.8,sp);c*=(.75+.25*np.sin(t*70+n*3))[:,None]
        return c,np.stack([0*n,.42+.2*n,0*n],1)
    return g
def fell(q):n=fbm(q*np.array([1,1,.25]),45,2,6);m=fbm(q,5,3,2);return np.array([.085,.060,.040])*(.25+1.2*n)[:,None]*(.5+m)[:,None],np.stack([0*n,.95+0*n,0*n],1)
def pt(x,y,z):# Punkt des Grundkörpers (links, oben, vorn) -> jetzige Lage
    i=np.argmin(((R0-np.array([x,y,z]))**2).sum(1));return XE[i],NE[i]
XE=np.array([v.co for v in bo.data.vertices]);NE=nrm(XE,F4)
def schale(mask,ab,dick,f,gl=6,teil=1,bev=.006,grenze=.5):
    """ Rüstungsteil, das der Körperform folgt """
    ok=[g for g in F if all(mask[a]>grenze for a in g)];
    if not ok:print('leer!');return
    G=glatt(XE,gl);Nn=nrm(G,F4);Y=G+Nn*(ab if np.ndim(ab)==0 else np.asarray(ab)[:,None]);ids_=sorted({a for g in ok for a in g});mp={a:i for i,a in enumerate(ids_)};me=bpy.data.meshes.new('s');me.from_pydata(Y[ids_].tolist(),[],[[mp[a] for a in g] for g in ok]);o=bpy.data.objects.new('s',me);bpy.context.scene.collection.objects.link(o);an(o)
    b=bmesh.new();b.from_mesh(me)
    for _ in range(3):bmesh.ops.smooth_vert(b,verts=[v for v in b.verts if v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    b.to_mesh(me);b.free()
    if teil<1:m=o.modifiers.new('d','DECIMATE');m.ratio=teil;bpy.ops.object.modifier_apply(modifier='d')
    m=o.modifiers.new('s','SOLIDIFY');m.thickness=dick;m.offset=1;m.use_rim=True;bpy.ops.object.modifier_apply(modifier='s');return dazu(o,f)
def kurve(P,r0,r1,f,seg=8):return dazu(rohr([tuple(p) for p in P],r0,r1,'steel',seg),f)
def bogen(a,ri,oben,l,n=6):# gekrümmter Zahn/Horn von a in Richtung ri, biegt sich nach oben
    a=np.array(a);ri=np.array(ri,float);ri/=np.linalg.norm(ri);o=np.array(oben,float);return [a+ri*l*t*(1-.35*t)+o*l*t*t for t in np.linspace(0,1,n)]
def niete(p,nn,r,f):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=5,radius=r,location=tuple(np.array(p)+np.array(nn)*r*.2));o=bpy.context.object;dazu(o,f)
def lappen(p0,p1,unten,f,n=7,m=8,wel=.02,zack=.05,seed=1,dick=.012,rich=(1,0,0)):
    """ hängendes Tuch/Leder zwischen zwei Gürtelpunkten """
    V_=[];r=np.random.RandomState(seed);ri=np.array(rich,float)
    for j in range(m):
        t=j/(m-1)
        for i in range(n):
            s=i/(n-1);p=np.array(p0)*(1-s)+np.array(p1)*s;q=p+(np.array(unten)*(1-.0*abs(s-.5)))*t;q=q+ri*(wel*math.sin(s*9+seed)*t+.03*math.sin(t*3.1));
            if j==m-1:q[2]+=zack*r.rand()
            V_.append(tuple(q))
    me=bpy.data.meshes.new('l');me.from_pydata(V_,[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)]);o=bpy.data.objects.new('l',me);bpy.context.scene.collection.objects.link(o);an(o);q=o.modifiers.new('s','SOLIDIFY');q.thickness=dick;bpy.ops.object.modifier_apply(modifier='s');return dazu(o,f)
wX=lambda *p:np.clip(wb(*p),0,1)
def guertel(y0,y1,ab=.03,dick=.02,f=None):return schale((abs(R0[:,1]-(y0+y1)/2)<(y1-y0)/2+.02)*(1-wX('upperarm','lowerarm','wrist','finger','metacarpal')),ab,dick,f or rind(),20)
def hand(s):return (PO['metacarpal2'+s][1]+PO['metacarpal3'+s][1])/2,(PO['metacarpal2'+s][1]-PO['metacarpal4'+s][1])
def setz_waffe(L,von,nach,f,bn):
    for o,g in zip(L,f):
        for v in o.data.vertices:v.co=mathutils.Vector(np.array(v.co)-np.array(von)+np.array(nach))
        dazu(o,g);STARR[o.name]=bn
def hauer(x,l,r,f=None,y=None):
    lm=ML.maske('lips');i=np.where((lm>.5)&(abs(R0[:,0])<.5))[0];ym=np.median(R0[i,1]);zm=R0[i,2].max()
    for s in(-1,1):
        p,n=pt(s*x,ym-.06,zm-.02);p=p-np.array([.012,0,0]);kurve(bogen(p,(.35,s*.25,.9),(-.10,s*.12,.25),l),r,r*.12,f or horn_((.50,.42,.26),(.22,.13,.07),p,l),8)
def z_ork():
    ey=JP['l-eye'][1]
    for s,S in((1,'.L'),(-1,'.R')):
        sh=PO['upperarm01'+S][0];
        for i,(a,b,ab) in enumerate(((.95,.20,.085),(.20,-.45,.062),(-.45,-1.0,.045))):
            u=wX('upperarm01'+S,'shoulder01'+S,'clavicle'+S,'upperarm02'+S);e=JP[('l' if s>0 else 'r')+'-shoulder'];z=(R0[:,1]-e[1])+ (abs(R0[:,0])-abs(e[0]))*-.25;m=(u>.45)*(z<a)*(z>b-.12)*((abs(R0[:,0])-abs(e[0]))>-.25);schale(m*1.,ab,.022,eisen,14)
        for dx in(-.5,.1,.7):
            p,nn=pt(e[0]+s*.35,e[1]+.55-abs(dx)*.1,e[2]+dx);kurve(bogen(p+nn*.095,nn+np.array([0,0,.5]),(0,0,.25),.17,5),.030,.004,horn_((.42,.36,.25),(.14,.10,.07),p,.3),8)
    guertel(1.45,1.85,.045,.03);b0,_=pt(0,1.65,2);kurve([b0+np.array([.03,0,0]),b0+np.array([.085,0,0])],.095,.082,eisen,14);kurve([b0+np.array([.08,0,0]),b0+np.array([.105,0,0])],.045,.03,eisen,10)
    a,_=pt(.55,1.5,2);b,_=pt(-.55,1.5,2);lappen(a+np.array([.05,0,0]),b+np.array([.05,0,0]),(.02,0,-.52),rind((.075,.035,.022)),seed=2);a,_=pt(.6,1.5,-2);b,_=pt(-.6,1.5,-2);lappen(a-np.array([.05,0,0]),b-np.array([.05,0,0]),(-.03,0,-.50),fell,seed=4,rich=(-1,0,0))
    # Brustgurt
    hauer(.21,.070,.0125)
    yk=JP['l-knee'][1]
    for s,S in((1,'.L'),(-1,'.R')):
        k=JP[('l' if s>0 else 'r')+'-knee'];m=(np.hypot((R0[:,0]-k[0])/.55,(R0[:,1]-k[1])/.55)<1)*(R0[:,2]>k[2]+.1);schale(m*1.,.05,.022,eisen,8)
        w=JP[('l' if s>0 else 'r')+'-hand'];l=np.linalg.norm(R0-w,axis=1);m=(l>.5)*(l<1.75)*(wX('lowerarm01'+S,'lowerarm02'+S)>.5);schale(m*1.,.030,.016,eisen,10)
    y=.80;L=zu_ork();h,_=hand('.L');setz_waffe(L[:4],(.30,y,1.13),h,[klinge,eisen,rind(),eisen],'uarmR');h2,_=hand('.R');setz_waffe(L[4:],(.20,-.90,1.36),PO['lowerarm02.R'][0]*.5+h2*.5+np.array([0,-.02,0]),[schild]+[eisen]*9,'uarmL')
def schild(q):
    c=q.mean(0);r=np.hypot(q[:,0]-c[0],q[:,2]-c[2]);a,ea=holz(q);b,eb=eisen(q);m=((r<.17)|(r>.37))[:,None];return np.where(m,b,a),np.where(m,eb,ea)

def lenden(f1,f2,l1=.62,l2=.55):
    for z_,ri,f,l,sd in((2,1,f1,l1,2),(-2,-1,f2,l2,4)):
        a,_=pt(.75,1.5,z_);b,_=pt(-.75,1.5,z_);o=np.array([ri*.05,0,0]);lappen(a+o,b+o,(ri*.03,0,-l),f,n=9,seed=sd,rich=(ri,0,0),zack=.10)
def krallen(l,r,f):
    for S in('.L','.R'):
        for k in('1-3','2-3','3-3','4-3','5-3'):
            a,b=PO['finger'+k+S];d=b-a;d/=np.linalg.norm(d);kurve(bogen(b-d*.018,d,(-.1,0,-.35),l),r,r*.12,f,6)
def z_brocken():
    guertel(1.35,1.75,.05,.035,rind((.07,.045,.028)));lenden(fell,fell,.60,.62);hauer(.24,.055,.017,horn_((.44,.34,.17),(.2,.11,.05)))
    m=(R0[:,1]>6.25)*(R0[:,1]<6.85)*(wX('neck','spine01','clavicle')>.4)*(abs(R0[:,0])<1.3);schale(m*1.,.035,.035,eisen,10)
    for S,k in(('.L','l'),('.R','r')):
        w=JP[k+'-elbow'];l=np.linalg.norm(R0-w,axis=1);schale((l>.55)*(l<1.35)*(wX('lowerarm01'+S,'lowerarm02'+S)>.5)*1.,.022,.018,eisen,10)
def z_stein():
    guertel(1.35,1.7,.05,.03,rind((.05,.042,.034)));lenden(rind((.055,.048,.036)),rind((.055,.048,.036)),.70,.62)
def z_horn():
    guertel(1.5,1.85,.035,.025,rind((.03,.022,.02)));b0,_=pt(0,1.68,2);kurve([b0+np.array([.02,0,0]),b0+np.array([.07,0,0])],.075,.06,eisen,12);lenden(rind((.035,.014,.014)),rind((.035,.014,.014)),.75,.75)
    H_=horn_((.060,.050,.045),(.018,.014,.013));
    for s in(1,-1):
        p,nn=pt(s*.42,JP['l-eye'][1]+.78,.9);P_=[p-nn*.02];d=np.array([.25,s*.75,.65])
        for i in range(9):
            t=i/8;d=d/np.linalg.norm(d);P_.append(P_[-1]+d*.062);d=d+np.array([-.16+.52*t,-s*.30*t-s*.02,.10+.10*t])
        kurve(P_,.050,.006,horn_((.085,.070,.060),(.020,.014,.013),p,.55),10)
        for i,(x,y) in enumerate(((.22,.95),(.20,1.10))):q,nn=pt(s*x,JP['l-eye'][1]+y-.2,1);kurve(bogen(q-nn*.01,nn+np.array([0,0,.4]),(-.2,0,.1),.05,4),.012,.002,H_,6)
        sh=JP[('l' if s>0 else 'r')+'-shoulder']
        for k,(dx,dy) in enumerate(((.15,.45),(.45,.30),(.68,-.05))):q,nn=pt(sh[0]+s*dx,sh[1]+dy,sh[2]-.1);kurve(bogen(q-nn*.02,nn,(-.1,0,.25),.16-.02*k,5),.030,.003,H_,7)
        el=JP[('l' if s>0 else 'r')+'-elbow'];q,nn=pt(el[0],el[1],el[2]-.6);kurve(bogen(q-nn*.02,nn+np.array([-.3,0,.3]),(0,0,.1),.14,4),.026,.003,H_,7)
    for y in(6.1,5.5,4.9,4.3,3.6,2.9):q,nn=pt(0,y,-3);kurve(bogen(q-nn*.03,nn,(0,0,.35),.15,4),.032,.003,H_,7)
    hauer(.17,.045,.009);krallen(.10,.0125,H_)
