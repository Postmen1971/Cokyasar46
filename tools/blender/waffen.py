from edel import *
J=json.load(open('in/roh.json'));TX='/home/claude/sniper/assets/tex/';OM='/home/claude/sniper/assets/models/'
for k in(sys.argv[1:] or ['falke','habicht','adler','titan','sturm']):
    leer();ob={};teile={}
    for t in J[k]:teile.setdefault(t['teil'] or 'koerper',[]).append(t)
    if k=='sturm':teile={'koerper':J[k]}
    for n,l in teile.items():
        a=[t for t in l if t['m']!='glass'];g=[t for t in l if t['m']=='glass'];o=aus_js(n,a,10);kanten(o,.010 if k!='sturm' else .012,2 if k!='sturm' else 1,35,1e-3);ob[n]=o
        if g:q=aus_js(n+'g',g,10);an(o);q.select_set(True);bpy.ops.object.join()
    if k!='sturm': # Schalldämpfer als eigenes Teil
        L=-J[k+'_tip'][2]-.08;u=1.25 if k=='titan' else 1;p=[(L-.045,.0152),(L-.04,.019),(L-.032,.0212*u),(L+.03,.0212*u),(L+.033,.0198*u),(L+.038,.0198*u),(L+.041,.0212*u),(L+.13,.0212*u),(L+.133,.0198*u),(L+.138,.0198*u),(L+.141,.0212*u),(L+.172,.0212*u),(L+.18,.0185),(L+.18,.006),(L+.15,.005)];V=[];F=[];S=28
        for i in range(S):
            a=i/S*2*math.pi
            for y,r in p:V.append((r*math.cos(a)*10,y*10,(.014+r*math.sin(a))*10))
        n=len(p)
        for i in range(S):
            for j in range(n-1):A=i*n+j;B=((i+1)%S)*n+j;F.append((A,B,B+1,A+1))
        o=netz('sd',V,F,[MAT.index('steel')]*len(F),np.full((len(V),3),.012));kanten(o,.006,1,40,1e-3);ob['sd']=o
    # gemeinsame UV: zusammenfügen, abwickeln, backen, trennen
    for n,o in ob.items():
        a=o.data.attributes.new('tl','INT','FACE');a.data.foreach_set('value',np.full(len(o.data.polygons),list(ob).index(n),'i4'))
    if 'sd' in ob:ob['sd'].location.x=6 # beim Backen getrennt halten
    for n in('bolt','mag'):
        if n in ob:ob[n].location.x=-3 if n=='bolt' else 3
    namen=list(ob);a=ob['koerper'];an(a)
    for n,o in ob.items():o.select_set(True)
    bpy.ops.object.join();uv(a,.003,50);n=1024 if k!='sturm' else 512;R=backen(a,n,.035,.45)
    def ex(X,Y,Z,mid,c,ro,me,mk,ns,ao,ek):
        P=R['pos'][...,:3];p=mid==MAT.index('paint')
        if k!='sturm':
            c=c*np.where(p,.78,1)[...,None];f=sm(.50,.56,fbm(P*np.array([1,.55,1]),.9,3,5));g=sm(.58,.63,fbm(P*np.array([1,.55,1]),1.1,3,15));z=(f*.62*p)[...,None];c=c*(1-z)+np.array([.040,.043,.027])*z;z=(g*.55*p)[...,None];c=c*(1-z)+np.array([.105,.082,.052])*z
        korn=fbm(P,26,2,9);ro=np.where(p,.60+.22*korn,ro);s=mid==MAT.index('steel');c=np.where(s[...,None],c*1.15+.004,c);ro=np.where(s,.36+.22*korn,ro);me=np.where(s,.75,me);return c,ro,me,mk
    c,ao,ro,me,mk=malen(R,1,staub=0,ab=.62,extra=ex);bild(TX+f'g_{k}.webp',srgb(c),88);bild(TX+f'g_{k}_r.webp',np.dstack([ao,ro,me]),82,512 if n==1024 else 256)
    tl=np.empty(len(a.data.polygons),'i4');a.data.attributes['tl'].data.foreach_get('value',tl);D={}
    off={'sd':6,'bolt':-3,'mag':3}
    for i,nn in enumerate(namen):
        o=a.copy();o.data=a.data.copy();bpy.context.scene.collection.objects.link(o);b=bmesh.new();b.from_mesh(o.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[f for f,q in zip(b.faces,tl) if q!=i],context='FACES')
        no=[v for v in b.verts if not v.link_faces];bmesh.ops.delete(b,geom=no,context='VERTS')
        for v in b.verts:v.co.x-=off.get(nn,0)
        b.to_mesh(o.data);b.free()
        for p in o.data.polygons:p.use_smooth=True
        an(o);m=o.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=80;bpy.ops.object.modifier_apply(modifier='w');D[nn]=o
    schreiben(OM+f'g_{k}.bin',roh(D,10));print(k,os.path.getsize(OM+f'g_{k}.bin')//1024,'KB')
