from edel import *
J=json.load(open('in/roh.json'));W=sys.argv[1:] or ['truck','jeep','panzer'];n=1024
for k in [w for w in W if w!='rad']:
    leer();rund=[t for t in J[k] if t['m'] in('paint','steel','wood')];rest=[t for t in J[k] if t['m'] not in('paint','steel','wood')]
    a=aus_js('a',rund);kanten(a,.013,1,34);b=aus_js('b',rest);kanten(b,.004,1,75);an(a);b.select_set(True);bpy.ops.object.join();print(k,len(a.data.polygons));uv(a,.0025,55);R=backen(a,n,.03,.55)
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):
        p=mid==MAT.index('paint');f=sm(.47,.53,fbm(R['pos'][...,:3]*np.array([1,1,1.2]),.62,3,21));g=sm(.56,.60,fbm(R['pos'][...,:3],.8,3,33));z=(f*.9)[...,None]*p[...,None];c=c*(1-z)+np.array([.062,.075,.040])*z;z=(g*.85)[...,None]*p[...,None];c=c*(1-z)+np.array([.095,.066,.040])*z;return c,ro,me,mk
    c,ao,ro,me,mk=malen(R,extra=ex);O='/home/claude/sniper/assets/models/';T='/home/claude/sniper/assets/tex/'
    bild(T+f'f_{k}.webp',srgb(c));bild(T+f'f_{k}_r.webp',np.dstack([ao,ro,me]),80,512);D=roh({'k':a});schreiben(O+f'f_{k}.bin',D);print(k,os.path.getsize(O+f'f_{k}.bin')//1024,'KB',os.path.getsize(T+f'f_{k}.webp')//1024,'KB')

if 'rad' in W:
    # Geländereifen mit Stollen und tiefer Felge, einmal modelliert und überall benutzt (Radius 1, Breite 1)
    leer();V=[];F=[];M=[]
    def dreh(p,seg,m,zu=False):
        n0=len(V);
        for i in range(seg):
            a=i/seg*2*math.pi
            for r,y in p:V.append((r*math.cos(a),y,r*math.sin(a)))
        L=len(p)
        for i in range(seg):
            for j in range(L-1):
                A=n0+i*L+j;B=n0+((i+1)%seg)*L+j;F.append((A,B,B+1,A+1));M.append(MAT.index(m))
    B=.5*.66 # halbe Breite bezogen auf Radius
    dreh([(.60,-B*.72),(.66,-B*.93),(.80,-B),(.90,-B*.97),(.955,-B*.86),(.96,B*.86),(.90,B*.97),(.80,B),(.66,B*.93),(.60,B*.72)],40,'rubber')
    dreh([(.60,B*.72),(.625,B*.86),(.60,B*.90),(.575,B*.80),(.55,B*.30),(.40,B*.18),(.27,B*.22),(.25,B*.62),(.20,B*.70),(.001,B*.70)],32,'paint')
    dreh([(.60,-B*.72),(.55,-B*.6),(.52,-B*.2),(.001,-B*.2)][::-1],24,'steel')
    a=netz('w',V,F,M);kanten(a,.012,1,40);bpy.context.view_layer.objects.active=a
    V=[];F=[];M=[]
    def kasten(mitte,ax,ay,az,h,m):
        n0=len(V);
        for i in(-1,1):
            for j in(-1,1):
                for k in(-1,1):V.append(tuple(np.array(mitte)+np.array(ax)*h[0]*i+np.array(ay)*h[1]*j+np.array(az)*h[2]*k))
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):F.append(tuple(n0+q for q in f));M.append(MAT.index(m))
    N=18
    for i in range(N):
        for e in(-1,1):
            w=(i+(.5 if e>0 else 0))/N*2*math.pi;r=np.array([math.cos(w),0,math.sin(w)]);t=np.array([-math.sin(w),0,math.cos(w)]);y=np.array([0,1.,0]);d=(y*.93+t*.36*e);d/=np.linalg.norm(d);q=np.cross(d,r);kasten(r*.955+y*e*B*.47,r,d,q,(.030,B*.45,.058),'rubber');kasten(r*.915+y*e*B*.90,r,y,t,(.040,B*.06,.050),'rubber')
    for i in range(8):
        w=i/8*2*math.pi;kasten((.41*math.cos(w),B*.24,.41*math.sin(w)),(math.cos(w),0,math.sin(w)),(0,1,0),(-math.sin(w),0,math.cos(w)),(.026,.035,.026),'steel')
    b=netz('s',V,F,M);kanten(b,.008,1,40);
    c=b.data.color_attributes['col'];
    an(a);b.select_set(True);bpy.ops.object.join();me=a.data;mid=np.empty(len(me.polygons),'i4');me.attributes['mid'].data.foreach_get('value',mid);k=np.ones((len(me.loops),4),'f4');fa={MAT.index('rubber'):(.030,.029,.027),MAT.index('paint'):(.135,.15,.085),MAT.index('steel'):(.16,.16,.15)}
    for p in me.polygons:k[p.loop_start:p.loop_start+p.loop_total,:3]=fa[mid[p.index]]
    me.color_attributes['col'].data.foreach_set('color',k.ravel());uv(a,.003,50);R=backen(a,1024,.03,.35)
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):
        d=(.35+.5*ns[1])*sm(.80,.97,np.hypot(X,Z))*.75;c=c*(1-d[...,None])+np.array([.17,.135,.09])*d[...,None];return c,ro,me,mk
    c,ao,ro,me,mk=malen(R,staub=.0,extra=ex);T='/home/claude/sniper/assets/tex/';bild(T+'f_rad.webp',srgb(c),84,512);bild(T+'f_rad_r.webp',np.dstack([ao,ro,me]),80,256);schreiben('/home/claude/sniper/assets/models/f_rad.bin',roh({'k':a}))
