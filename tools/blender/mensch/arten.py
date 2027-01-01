U_='expression/units/caucasian/'
def misch(c,m,f):return c*(1-m[:,None])+np.broadcast_to(np.array(f,float),c.shape)*m[:,None]
def faust(H,s,w=1.,daumen=1.):
    # Finger krümmen: Achse quer zu Fingerrichtung in der Handfläche
    h=lambda b:np.array(H.K[b+s][0]);qu=h('finger5-1')-h('finger2-1');qu/=np.linalg.norm(qu);e=-1 if s=='.L' else 1
    for f in '2345':
        for g,a in(('1',62),('2',78),('3',48)):
            b=f'finger{f}-{g}'+s;H.dreh(b,qu,-a*w*e)
    for g,a in(('2',30),('3',35)):H.dreh(f'finger1-{g}'+s,qu,-a*daumen*w*e)
def haut_allg(M,fein,T):
    """ Gemeinsame Hautzeichnung. T: ton, rot, dunkel, falten, adern, warzen, narben, seed """
    P=M.P;R=M.R;s=T.get('seed',0);kopf=M.w('head','jaw','oris','levator','orbi','oculi','temporalis','risorius','special');hand=M.w('finger','wrist','metacarpal');fuss=M.w('toe','foot');arm=M.w('upperarm','lowerarm');
    n1=fbm(P,3.,3,s);n2=fbm(P,11,3,s+4);d=(n1-.5)*.012*(1-.7*kopf)
    grob=lambda f,k,an=(1,1,1):(fbm(P*np.array(an),f,2,s+k)-.5)
    if fein:
        f=np.abs(grob(34,7,(1,1,1.8)));fa=np.exp(-(f/.06)**2)*T['falten']*sm(.42,.62,fbm(P,4,2,s+50));d-=fa*.0016*(1-.5*kopf);d+=grob(75,9)*.0022
        ad=np.exp(-(np.abs(grob(5.5,13,(1,1,.45)))/.022)**2)*np.clip(arm+.5*M.w('upperleg','lowerleg')+.35*M.w('spine02','spine01'),0,1)*T['adern'];d+=ad*.0045
    else:fa=ad=0*n1
    ey=(JP['l-eye']+JP['r-eye'])/2;y=R[:,1]-ey[1];x=np.abs(R[:,0]);z=R[:,2]-ey[2]
    if fein:
        st=np.exp(-((y-.62)/.34)**2)*(z>-.6)*kopf;d-=st*np.exp(-(np.abs(np.sin(y*15+np.cos(R[:,0]*3)*.8))/.35)**2)*.0045*T['falten']   # Stirnfalten
        zo=np.exp(-((y-.16)/.20)**2-((x-.085)/.045)**2)*(z>-.2);d-=zo*.010*T['falten']
        au=np.exp(-(((np.hypot((x-abs(JP['l-eye'][0]))/1.1,y+.17)-.30)/.055)**2))*(y<-.06)*(z>-.5);d-=au*.006*T['falten']
    c=np.tile(np.array(T['ton'],float),(len(P),1))*(.72+.56*n1)[:,None]
    ruec=np.clip(-M.N[:,0]*.6+M.N[:,2]*.4,0,1) if hasattr(M,'N') else 0*n1;c=misch(c,ruec*.45,T['dunkel'])
    ge=np.clip(np.exp(-((y+.55)/.22)**2-(x/.24)**2)*(z>.1)+.8*M.maske('ears')*kopf+.7*np.clip(M.w('finger')*(n2>.45),0,1)+.55*np.exp(-((y+.45)/.35)**2-((x-.45)/.22)**2)*kopf+.5*M.w('toe'),0,1);knie=sum(np.exp(-(np.linalg.norm(R-JP[j],axis=1)/.55)**2) for j in('l-knee','r-knee','l-elbow','r-elbow'));c=misch(c,np.clip(ge+.7*knie,0,1)*.55,T['rot'])
    c=misch(c,np.clip(M.maske('lips'),0,1)*.75,T.get('lippe',np.array(T['rot'])*.7));c=misch(c,sm(.50,.78,n2)*.28,T['rot']);c=misch(c,sm(.50,.80,fbm(P,4,3,s+21))*.4,T['dunkel']);c=misch(c,ad*.22,T.get('ader',(.10,.12,.14)))
    gr=np.exp(-(((np.hypot((x-abs(JP['l-eye'][0])),(y+.02)*1.3))/.30)**2))*(z>-.5)*kopf;c=misch(c,gr*.62,np.array(T['dunkel'])*.55)
    c*=(1-.16*fa)[:,None];nag=np.clip(M.maske('fingernails')+M.maske('toenails'),0,1);c=misch(c,nag*.8,(.10,.075,.045))
    if fein:
        for i in range(T.get('narben',0)):
            r=np.random.RandomState(40+i+s);a=P[r.randint(len(P))];ri=r.randn(3);ri/=np.linalg.norm(ri);t=np.clip((P-a)@ri,-.16,.16);q=np.linalg.norm(P-a-t[:,None]*ri,axis=1);m=np.exp(-(q/.008)**2);d-=m*.006;c=misch(c,np.exp(-(q/.013)**2)*.7,np.array(T['rot'])*1.25+.06)
        w=np.zeros(len(P));r=np.random.RandomState(7+s)
        if T.get('warzen'):
            K=P[r.choice(len(P),T['warzen'])];g=.006+.014*r.rand(len(K))**2;dd,ii=cKDTree(K).query(P);w=np.clip(1-(dd/g[ii])**2,0,1)**.5*g[ii]*.6*(1-hand);d+=w;c=misch(c,np.clip(w*90,0,1)*.4,T['rot'])
    ro=.56-.12*kopf+.16*n2;sch=sm(.9,.1,P[:,2])*(.35+.65*n1);c=misch(c,sch*.6,(.075,.058,.040));return d,c,np.stack([0*ro,ro,0*ro],1),dict(kopf=kopf,hand=hand,fuss=fuss,arm=arm,x=x,y=y,z=z,n1=n1,n2=n2)
def leder(M,d,c,e,m,dick,farbe,fein,falt=.010,seed=3,naht=None):
    """ Kleidung: Fläche nach außen schieben, Falten, eigene Farbe """
    P=M.P;f=fbm(P*np.array([1.5,1.5,.8]),5,3,seed)-.5;g=np.abs(fbm(P*np.array([1,1,2.]),8,2,seed+3)-.5);k=sm(.35,.65,m);r=np.exp(-((m-.5)/.13)**2);dn=dick+f*falt*2-np.exp(-(g/.06)**2)*falt*.55*(1 if fein else .4)+r*.006
    d=d*(1-k)+dn*k;n=fbm(P,26,3,seed+5);cf=np.array(farbe)*(.55+.9*n)[:,None]*(1+2.2*f)[:,None];cf=misch(cf,np.exp(-(g/.05)**2)*.45,np.array(farbe)*.3);cf=misch(cf,sm(.62,.8,n)*.3,np.array(farbe)*2.2);cf=misch(cf,sm(.9,.05,P[:,2])*.5,(.07,.055,.04));cf*=(1-.55*np.exp(-((m-.5)/.10)**2))[:,None]
    return d,misch(c,k,cf),e*(1-k[:,None])+np.array([0,.78,0])*k[:,None]
def auge_bau(iris,weiss=(.62,.52,.36),r0=.48,schlitz=0,glut=.35):
    def f(w,q,r):
        t=np.clip(w/r0,0,1);n=fbm(q/r,14,2,3);a=np.arctan2(q[:,2],q[:,1]);str_=.6+.4*np.sin(a*26+n*9);ir=np.array(iris)*(.35+.9*str_*t*(1-.3*t))[:,None]*(1-.75*sm(.82,1,t))[:,None]
        c=np.tile(np.array(weiss,float),(len(w),1));ad=np.exp(-(np.abs(fbm(q/r*np.array([1,.5,2]),6,2,9)-.5)/.03)**2)*sm(.5,1.3,w);c=misch(c,ad*.7,(.45,.05,.03));c=misch(c,sm(.7,1.4,w)*.5,(.35,.10,.06));i=w<r0;c=np.where(i[:,None],ir,c)
        p=(np.hypot(q[:,1]/r*3.4,q[:,2]/r*.95)<.36*r0/.48) if schlitz else w<r0*.36;c=np.where((p&(w<1.2))[:,None],.004,c);g=np.where(i&~p,glut,0);return c,np.stack([g,np.full(len(w),.07),0*w],1)
    return f
def stand(H,arm=32,bein=4,krumm=(8,12,10),kopf=-24,ell=22):
    # Arme senken, Rücken beugen, Knie leicht beugen
    H.paar('clavicle',(0,0,1),-4);H.paar('upperarm01',(0,0,1),-arm);H.dreh('spine04',(1,0,0),krumm[0]);H.dreh('spine02',(1,0,0),krumm[1]);H.dreh('neck01',(1,0,0),krumm[2]);H.dreh('head',(1,0,0),kopf);H.paar('lowerarm01',(1,0,0),-ell);H.paar('upperleg01',(1,0,0),-12);H.paar('lowerleg01',(1,0,0),20);H.paar('foot',(1,0,0),-8);H.paar('upperleg01',(0,0,1),bein)
STARK={'torso/torso-vshape-incr':1,'torso/torso-muscle-pectoral-incr':1,'torso/torso-muscle-dorsi-incr':1,'torso/torso-scale-horiz-incr':.8,'arms/*-upperarm-muscle-incr':1,'arms/*-lowerarm-muscle-incr':1,'arms/*-upperarm-shoulder-muscle-incr':1,'hands/*-hand-scale-incr':1,'legs/*-upperleg-muscle-incr':.8,'legs/*-lowerleg-muscle-incr':.8}
def normal_an(M,N):M.N=N
def h_ork(M,fein):
    d,c,e,K=haut_allg(M,fein,dict(ton=(.150,.160,.085),rot=(.22,.105,.065),dunkel=(.060,.075,.045),lippe=(.10,.055,.045),falten=1.,adern=1.,warzen=60,narben=9,seed=2))
    y=K['y'];P=M.P;kr=(np.exp(-((y-.02)/.19)**2)*K['kopf']*(K['z']>-1.2)*sm(.42,.58,fbm(P*np.array([1,1,.35]),12,3,5)+.16));c=misch(c,np.clip(kr,0,1)*.8,(.018,.014,.012))   # Kriegsbemalung
    s=M.R[:,1];zz=fbm(P,7,3,77)-.5;hose=sm(1.95,1.80,s+zz*.15)*sm(-4.1,-3.85,s+zz*.5)*(1-K['hand'])*(1-K['arm'])*(1-M.w('wrist'));d,c,e=leder(M,d,c,e,hose,.022,(.060,.042,.028),fein)
    st=np.clip(M.w('foot','toe')+sm(-5.1,-5.5,s),0,1)*sm(-4.9,-5.3,s);d,c,e=leder(M,d,c,e,st,.030,(.040,.028,.020),fein,.006,9)
    ua=np.clip(M.w('lowerarm02'),0,1);l=np.array([np.linalg.norm(M.R-JP[q],axis=1) for q in('l-hand','r-hand')]).min(0);ba=(ua>.35)*sm(2.1,1.9,l)*sm(.25,.45,l);d,c,e=leder(M,d,c,e,ba*1.,.016,(.055,.036,.022),fein,.004,15)
    return d,c,e
KOPF_ORK={'head/head-square':.8,'chin/chin-width-incr':1.,'chin/chin-prognathism-incr':1.3,'chin/chin-jaw-drop-incr':.7,'chin/chin-height-incr':.5,'nose/nose-width3-incr':1,'nose/nose-width2-incr':1,'nose/nose-flaring-incr':1,'nose/nose-compression-compress':.9,'nose/nose-point-up':.6,'ears/*-ear-shape-pointed':1.5,'ears/*-ear-scale-incr':.9,'ears/*-ear-wing-incr':.8,'eyebrows/eyebrows-trans-forward':1.3,'eyebrows/eyebrows-trans-down':.8,'eyebrows/eyebrows-angle-down':1,'forehead/forehead-trans-backward':.8,'cheek/*-cheek-bones-incr':1.2,'mouth/mouth-scale-horiz-incr':1.,'mouth/mouth-lowerlip-volume-incr':.8,U_+'eyebrows-*-down':.8,U_+'mouth-open':.22,U_+'nose-*-elevation':.7,'mouth/mouth-laugh-lines-in':1}
def hl_ork(H):
    stand(H,30,5,(9,12,8),-25,26);faust(H,'.L');faust(H,'.R')
_t=open('/home/claude/src/bl/troll.py').read();exec(_t[_t.index('def zellen'):_t.index('def brocken')])
def schurz(M,d,c,e,K,fein,y0=-.6,f=(.060,.042,.028),dick=.02,y1=1.9):
    s=M.R[:,1];zz=fbm(M.P,7,3,77)-.5;h=sm(y1+.1,y1-.1,s+zz*.15)*sm(y0-.2,y0+.1,s+zz*.6)*(1-K['hand'])*(1-K['arm'])*(1-M.w('wrist'));return leder(M,d,c,e,h,dick,f,fein)
def h_brocken(M,fein):
    d,c,e,K=haut_allg(M,fein,dict(ton=(.205,.225,.190),rot=(.235,.165,.140),dunkel=(.100,.118,.100),lippe=(.13,.10,.095),ader=(.16,.14,.17),falten=1.3,adern=.5,warzen=150,narben=7,seed=5))
    d,c,e=schurz(M,d,c,e,K,fein);l=np.array([np.linalg.norm(M.R-JP[q],axis=1) for q in('l-hand','r-hand')]).min(0);ba=(M.w('lowerarm')>.5)*sm(1.5,1.3,l)*sm(.35,.5,l);d,c,e=leder(M,d,c,e,ba*1.,.014,(.16,.13,.09),fein,.007,15)
    ba=M.w('lowerleg')*sm(-7.3,-7.1,M.R[:,1])*sm(-5.6,-5.9,M.R[:,1]);d,c,e=leder(M,d,c,e,ba,.014,(.15,.12,.085),fein,.007,19);return d,c,e
def h_stein(M,fein):
    d,c,e,K=haut_allg(M,fein,dict(ton=(.150,.145,.138),rot=(.135,.110,.090),dunkel=(.060,.062,.060),lippe=(.09,.08,.075),falten=1.,adern=0,narben=0,seed=9))
    P=M.P;ge=1-.72*K['kopf']-.6*K['hand'];w=fbm(P,3,3,5)[:,None]*.25;_,k1,r1=zellen(P+w,5.2,5);_,k2,r2=zellen(P+w*.5,15.,7);a=np.exp(-(k1/.055)**2);b=np.exp(-(k2/.09)**2);d+=((r1-.5)*.030-a*.026+(r2-.5)*.008-b*.006)*ge
    c*=(.62+.75*r1)[:,None]*(.85+.3*r2)[:,None];c*=(1-.72*a*ge-.35*b*ge)[:,None];mo=sm(.48,.66,fbm(P,4,4,61))*np.clip(M.N[:,2]*1.2+.25,0,1);c=misch(c,mo*.8,(.050,.062,.022));d+=mo*.008*(fbm(P,40,2,3) if fein else .5)
    gl=np.exp(-(k1/.030)**2)*sm(.50,.62,fbm(P,2.2,2,31))*ge;c=misch(c,gl,(.5,.11,.02));e[:,0]=gl*.9;e[:,1]=.86;d,c,e=schurz(M,d,c,e,K,fein,-1.2,(.055,.045,.034));return d,c,e
def h_horn(M,fein):
    d,c,e,K=haut_allg(M,fein,dict(ton=(.082,.024,.019),rot=(.17,.030,.018),dunkel=(.018,.010,.011),lippe=(.06,.014,.014),ader=(.04,.01,.01),falten=1.,adern=1.3,warzen=40,narben=8,seed=13))
    P=M.P;_,k1,r1=zellen(P,24.,4);ru=np.clip(-M.N[:,0]+.2,0,1)+np.clip(K['arm']*.7+M.w('lowerleg','foot'),0,1);ru=np.clip(ru,0,1)*(1-K['kopf']*.7);d+=(r1-.3)*.006*ru-np.exp(-(k1/.1)**2)*.004*ru;c*=(1-.45*np.exp(-(k1/.1)**2)*ru)[:,None];c=misch(c,np.clip(K['hand']+M.w('foot','toe')+.5*M.w('lowerarm02','lowerleg02'),0,1)*.75,(.022,.014,.014));y=K['y'];c=misch(c,np.exp(-((y+.05)/.14)**2)*K['kopf']*(K['z']>-.6)*.7,(.015,.008,.008))
    return schurz(M,d,c,e,K,fein,-3.6,(.030,.024,.022))
def hl_brocken(H):stand(H,26,7,(6,10,10),-22,24);faust(H,'.L',.45);faust(H,'.R',.45)
def hl_stein(H):stand(H,30,6,(6,10,8),-20,20);faust(H,'.L',.7);faust(H,'.R',.7)
def hl_horn(H):stand(H,26,4,(10,14,12),-30,34);faust(H,'.L',.38);faust(H,'.R',.38)
ARTEN={'ork':dict(h=2.60,form={**GRUND('max','average',.25),**STARK,**KOPF_ORK,'neck/neck-scale-horiz-incr':1,'neck/neck-scale-depth-incr':.8,'neck/neck-scale-vert-decr':.5},haltung=hl_ork,haut=h_ork,stiefel=1,auge=auge_bau((.75,.30,.03)),muskel=1.1,zubehoer=lambda:z_ork()),
'brocken':dict(h=2.60,form={**GRUND('max','max',.45),**STARK,'torso/torso-vshape-incr':-.3,'stomach/stomach-pregnant-incr':1.15,'stomach/stomach-tone-decr':1,'head/head-fat-incr':1,'head/head-age-incr':.8,'neck/neck-double-incr':1.1,'neck/neck-scale-horiz-incr':1,'neck/neck-scale-vert-decr':1,'nose/nose-scale-horiz-incr':1.2,'nose/nose-volume-incr':1.2,'nose/nose-scale-vert-incr':.7,'nose/nose-flaring-incr':1,'nose/nose-hump-incr':.8,'nose/nose-point-down':.7,'chin/chin-jaw-drop-incr':1,'chin/chin-width-incr':1,'chin/chin-prognathism-incr':.9,'mouth/mouth-lowerlip-volume-incr':1,'mouth/mouth-scale-horiz-incr':1.2,'ears/*-ear-scale-incr':1.3,'ears/*-ear-wing-incr':1.,'ears/*-ear-lobe-incr':1,'eyebrows/eyebrows-trans-forward':1.2,'eyebrows/eyebrows-trans-down':.7,'forehead/forehead-trans-backward':.9,'eyes/*-eye-bag-incr':1,'eyes/*-eye-scale-decr':.5,U_+'eyebrows-*-down':.7,U_+'mouth-open':.35,U_+'nose-*-elevation':.5,'legs/*-lowerleg-scale-vert-decr':.6},haltung=hl_brocken,haut=h_brocken,auge=auge_bau((.20,.22,.16),glut=.1),muskel=.8,zubehoer=lambda:z_brocken()),
'stein':dict(h=2.88,form={**GRUND('max','average',.5),**STARK,'torso/torso-scale-horiz-incr':1.2,'head/head-square':1,'head/head-rectangular':.5,'chin/chin-width-incr':1.2,'chin/chin-height-incr':.8,'chin/chin-bones-incr':1,'nose/nose-width1-incr':1,'nose/nose-hump-incr':.6,'eyebrows/eyebrows-trans-forward':1.5,'eyebrows/eyebrows-trans-down':.8,'cheek/*-cheek-bones-incr':1.3,'neck/neck-scale-horiz-incr':1.2,'neck/neck-scale-depth-incr':1,'neck/neck-scale-vert-decr':.6,U_+'eyebrows-*-down':.9,U_+'mouth-open':.12},haltung=hl_stein,haut=h_stein,auge=auge_bau((.9,.35,.05),(.10,.08,.07),glut=.55),muskel=1.5,kopfweich=.3,poren=1.6,zubehoer=lambda:z_stein()),
'horn':dict(h=2.55,form={**GRUND('max','average',.5),**STARK,'head/head-age-incr':1,'head/head-fat-decr':1,'head/head-triangular':.6,'head/head-scale-vert-incr':.6,'chin/chin-prominent-incr':1,'chin/chin-triangle':.8,'chin/chin-height-incr':.6,'nose/nose-flaring-incr':1,'nose/nose-compression-compress':.8,'nose/nose-width2-decr':.6,'nose/nose-hump-incr':.9,'ears/*-ear-shape-pointed':1.8,'ears/*-ear-scale-incr':1.2,'cheek/*-cheek-bones-incr':1.5,'cheek/*-cheek-volume-decr':1.2,'eyebrows/eyebrows-trans-forward':1.3,'eyebrows/eyebrows-angle-down':1.5,'eyes/*-eye-corner2-up':1,U_+'eyebrows-*-down':1,U_+'mouth-open':.55,U_+'nose-*-elevation':1,U_+'mouth-upward-retraction':.7,'hands/*-hand-fingers-length-incr':1,'mouth/mouth-laugh-lines-in':1},haltung=hl_horn,haut=h_horn,auge=auge_bau((1.,.42,.03),(.16,.03,.02),.62,1,.6),muskel=1.25,zubehoer=lambda:z_horn())}
