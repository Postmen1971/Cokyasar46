# Zusammenfügen, auspacken, von fein nach grob backen, Gewichte mitgeben
import base64
N_=C.get('tex',2048);ZT=C.get('ziel',7600)
# grober Körper: Gesicht und Hände behalten mehr Punkte
vg=bo.vertex_groups.new(name='g');gew=np.clip(1-.75*wb('head','jaw','oris','levator','orbi','oculi','special','temporalis','risorius')-.25*wb('finger','metacarpal','wrist'),.1,1)
zunge=wb('tongue')
for i,g in enumerate(gew):vg.add([i],float(g),'REPLACE')
an(bo);m=bo.modifiers.new('d','DECIMATE');m.ratio=ZT/(2*len(F));m.use_collapse_triangulate=True;m.vertex_group='g';m.vertex_group_factor=1.;m.use_symmetry=False;bpy.ops.object.modifier_apply(modifier='d')
for p in bo.data.polygons:p.use_smooth=True
print('Körper',len(bo.data.polygons))
KN=dict(becken=['root','pelvis','spine05','spine04'],brust=['spine03','spine02','spine01','clavicle','shoulder','breast'],kopf=['neck02','neck03','head','jaw','oris','levator','orbi','oculi','temporalis','risorius','special','tongue','eye'])
for a,b in(('.R','L'),('.L','R')):KN.update({'oarm'+b:['upperarm'+a],'uarm'+b:['lowerarm'+a,'wrist'+a,'finger'+a,'metacarpal'+a],'osch'+b:['upperleg'+a],'usch'+b:['lowerleg'+a],'fuss'+b:['foot'+a,'toe'+a]})
NA=list(KN);GW=np.zeros((n,len(NA)))
for j,nm_ in enumerate(na):
    if nm_=='neck01':GW[:,NA.index('kopf')]+=W[:,j]*.5;GW[:,NA.index('brust')]+=W[:,j]*.5;continue
    ok=0
    for k,pr in KN.items():
        for q in pr:
            st,se=(q[:-2],q[-2:]) if q[-2:] in('.L','.R') else (q,'')
            if nm_.startswith(st) and (not se or nm_.endswith(se)) and not ok:GW[:,NA.index(k)]+=W[:,j];ok=1
    if not ok:print('ohne Knochen',nm_)
GW/=np.maximum(1e-6,GW.sum(1,keepdims=True));KT=cKDTree(XE)
def gewicht(o,starr=None):
    q=np.array([v.co for v in o.data.vertices]);d,i=KT.query(q,4);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True);g=(GW[i]*w[...,None]).sum(1)
    if starr:g[:]=0;g[:,NA.index(starr)]=1
    return q,g
GP=[];
for o,s in [(bo,None)]+[(o,'kopf') for o,_ in GZ]+[(o,STARR.get(o.name)) for o in ZU]:GP.append(gewicht(o,s))
# UV: Körper behält seine saubere Abwicklung oben, Zubehör kommt in den Streifen darunter
st=C.get('streifen',.24)
def uvs(o):u=np.empty(len(o.data.loops)*2,'f4');o.data.uv_layers.active.data.foreach_get('uv',u);return u.reshape(-1,2)
def setuv(o,u):o.data.uv_layers.active.data.foreach_set('uv',u.astype('f4').ravel())
u=uvs(bo);print('UV',u.min(0),u.max(0));u[:,1]=st+u[:,1]*(1-st);setuv(bo,u)
def fuge(L,nm):
    an(L[0])
    for q in L:q.select_set(True)
    bpy.ops.object.join();L[0].name=nm;return L[0]
hoch=[];nied=[]
for o in ZU+[a for a,_ in GZ]:
    if o in ZU:hi=o.copy();hi.data=o.data.copy();bpy.context.scene.collection.objects.link(hi);hoch.append(hi)
    nied.append(o)
z=fuge(nied,'z');an(z);t=z.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');uv(z,.006,66);u=uvs(z);u=(u-u.min(0))/(u.max(0)-u.min(0)).max();print('Zub',u.max(0),len(z.data.polygons))
# quadratische Packung in zwei Hälften des Streifens umlegen: hohe Inseln bleiben, Anordnung wird gestaucht
u[:,1]*=(st-.006)/max(1e-6,u[:,1].max());setuv(z,u)
H_=fuge([ho]+[h for _,h in GZ]+hoch,'H');T__=fuge([bo,z],'T')
for o in list(bpy.data.objects):
    if o not in(H_,T__) and o.type=='MESH':bpy.data.objects.remove(o)
s=bpy.context.scene;s.render.engine='CYCLES'
mL=bpy.data.materials.new('L');mL.use_nodes=True;T__.data.materials.clear();T__.data.materials.append(mL);im=bpy.data.images.new('t',N_,N_,float_buffer=True,alpha=True);im.colorspace_settings.name='Non-Color';ti=mL.node_tree.nodes.new('ShaderNodeTexImage');ti.image=im;mL.node_tree.nodes.active=ti
mH=bpy.data.materials.new('H');mH.use_nodes=True;H_.data.materials.clear();H_.data.materials.append(mH);Nn=mH.node_tree.nodes;Lk=mH.node_tree.links
for o in(H_,T__):
    o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),'i4'))
aus=[q for q in Nn if q.type=='OUTPUT_MATERIAL'][0];em=Nn.new('ShaderNodeEmission');R={}
def back(k,art,sock=None,sm=1):
    if sock is not None:
        for l in list(em.inputs[0].links):Lk.remove(l)
        Lk.new(sock,em.inputs[0]);Lk.new(em.outputs[0],aus.inputs[0])
    s.cycles.samples=sm;im.pixels.foreach_set(np.zeros(N_*N_*4,'f4'));an(H_);T__.select_set(True);bpy.context.view_layer.objects.active=T__;b=s.render.bake;b.use_selected_to_active=True;b.cage_extrusion=.016;b.max_ray_distance=.045;b.margin=10;b.normal_space='TANGENT';bpy.ops.object.bake(type=art,use_selected_to_active=True,cage_extrusion=.016,max_ray_distance=.045,margin=10);a=np.empty(N_*N_*4,'f4');im.pixels.foreach_get(a);R[k]=a.reshape(N_,N_,4)[::-1].copy()
at=Nn.new('ShaderNodeAttribute');at.attribute_name='col';back('col','EMIT',at.outputs[0]);a2=Nn.new('ShaderNodeAttribute');a2.attribute_name='eig';back('eig','EMIT',a2.outputs[0]);ge=Nn.new('ShaderNodeNewGeometry');back('pos','EMIT',ge.outputs['Position'])
ao=Nn.new('ShaderNodeAmbientOcclusion');ao.samples=8;ao.inputs['Distance'].default_value=.28;back('ao','EMIT',ao.outputs['AO'],10);ao.inputs['Distance'].default_value=.02;back('ri','EMIT',ao.outputs['AO'],10)
b=[q for q in Nn if q.type=='BSDF_PRINCIPLED'][0];Lk.new(b.outputs[0],aus.inputs[0]);back('nor','NORMAL',None,4)
c=R['col'][...,:3];P=R['pos'][...,:3];A_=cv2.GaussianBlur(np.clip(R['ao'][...,0],0,1),(0,0),1.5);ri=cv2.GaussianBlur(np.clip(R['ri'][...,0],0,1),(0,0),.8);e=R['eig'][...,:3]
haut_=((e[...,2]<.05)&(e[...,1]<.74)).astype('f4')
# Poren und feine Haut: aus der Lage im Bild, damit es keine Nähte gibt
def streif(a,b):
    o=np.zeros(P.shape[:2],'f4')
    for i in range(0,N_,256):o[i:i+256]=fbm(P[i:i+256].astype('f8'),a,2,b)
    return o
po=streif(150.,3);p2=streif(52.,8);hh=cv2.GaussianBlur(po-.5,(0,0),.7)*1.1+(p2-.5)*1.3;gx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/8
nn=R['nor'][...,:3]*2-1;k=C.get('poren',1.)*N_/2048*2.2;nn[...,0]-=gx*k;nn[...,1]+=gy*k;leer_m=np.linalg.norm(R['nor'][...,:3],axis=-1)<.05;nn[leer_m]=(0,0,1);nn/=np.maximum(1e-6,np.linalg.norm(nn,axis=-1,keepdims=True))
# Schatten in der Haut werden rötlich statt schwarz
q=.34+.66*A_[...,None]**1.1;qr=q**np.array([.72,1.06,1.12]);c=c*(qr*haut_[...,None]+q*(1-haut_[...,None]));c=c*(.45+.55*ri[...,None])*(1+(po-.5)*.42+(p2-.5)*.34)[...,None];ro=np.clip(e[...,1]+(po-.5)*.22-(ri-.8)*.12,.04,1)
bild(TX+'t_'+ART_+'.webp',srgb(np.clip(c*C.get('hell',1.),0,1)),88);bild(TX+'t_'+ART_+'_r.webp',np.stack([np.clip(e[...,0],0,1),ro,np.clip(e[...,2],0,1)],-1),82,N_//2);bild(TX+'t_'+ART_+'_n.webp',nn*.5+.5,90)
GP=(np.concatenate([a for a,_ in GP]),np.concatenate([b for _,b in GP]))
d=roh({'k':T__})
# Gewichte in der Reihenfolge der ausgegebenen Punkte
v=d['k']['v'];Qp=v[:,:3]/65535*d['k']['S']+np.array(d['k']['lo']);Qp=np.stack([Qp[:,0],-Qp[:,2],Qp[:,1]],1);_,i=cKDTree(GP[0]).query(Qp);g=GP[1][i];o=np.argsort(-g,1)[:,:3];w=np.take_along_axis(g,o,1);w/=w.sum(1,keepdims=True);by=np.concatenate([o,np.rint(w[:,:2]*255)],1).astype('u1')
def pk(p):return [round(float(p[0]),3),round(float(p[2]),3),round(float(-p[1]),3)]
def Kn(a,b,r,e):return dict(e=e,a=pk(a),b=pk(b),r=r)
M={'becken':Kn(PO['spine05'][0],PO['spine04'][1],.3,None),'brust':Kn(PO['spine03'][0],PO['neck01'][0],.38,'becken'),'kopf':Kn(PO['neck01'][0],PO['head'][0]*.4+PO['head'][1]*.6,.17,'brust')}
for a,b in(('.R','L'),('.L','R')):
    M['oarm'+b]=Kn(PO['upperarm01'+a][0],PO['lowerarm01'+a][0],C.get('rarm',.15),'brust');M['uarm'+b]=Kn(PO['lowerarm01'+a][0],hand(a)[0],.10,'oarm'+b);M['osch'+b]=Kn(PO['upperleg01'+a][0],PO['lowerleg01'+a][0],.18,'becken');M['usch'+b]=Kn(PO['lowerleg01'+a][0],PO['foot'+a][0],.12,'osch'+b);M['fuss'+b]=Kn(PO['foot'+a][0],PO['foot'+a][1],.09,'usch'+b)
assert list(M)!=[];M['_w']=dict(n=NA,d=base64.b64encode(by.tobytes()).decode(),kopf=pk(PO['head'][0]));schreiben(OM+'t_'+ART_+'.bin',d,M);print('fertig',ART_,len(T__.data.polygons),os.path.getsize(OM+'t_'+ART_+'.bin')//1024,'KB')
