# Ungeheuer auf echtem Menschenkörper: Grundkörper formen, Muskeln überzeichnen, Haut und Kleidung modellieren, backen
import sys;ART_=sys.argv[1];OPT=sys.argv[2:]
from zeig import *
from PIL import Image
from scipy.spatial import cKDTree
import scipy.sparse as sp
TX='/home/claude/sniper/assets/tex/';OM='/home/claude/sniper/assets/models/';exec(open('/home/claude/src/mensch/arten.py').read())
C=ARTEN[ART_];leer()
V=form(C['form']);H=Haltung(V);C['haltung'](H)
X=zu(H.rechne());bo,ids=netz('b',X,['body']);X=X[ids];R0=V[ids];W=H.w[ids];na=H.na;lo=X[:,2].min();SK=C['h']/(X[:,2].max()-lo);ver=np.array([0,0,lo]);X=(X-ver)*SK;PO={b:[(zu(q)-ver)*SK for q in p] for b,p in H.P.items()}
wb=lambda *p:sum(W[:,j] for j,n in enumerate(na) if any(n.startswith(q) for q in p))
fein=np.clip(wb('finger','toe','metacarpal')+wb('head','jaw','oris','levator','orbi','oculi','temporalis','risorius','special','tongue')*C.get('kopfweich',.55),0,1)
# Muskeln überzeichnen: Abstand zur geglätteten Fläche verstärken
F=[list(p.vertices) for p in bo.data.polygons];n=len(X);I=[];J=[]
for f in F:
    for a,b in zip(f,f[1:]+f[:1]):I+=[a,b];J+=[b,a]
A=sp.csr_matrix((np.ones(len(I)),(I,J)),(n,n));A.data[:]=1;A=sp.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
def glatt(X,k):
    for _ in range(k):X=.5*X+.5*(A@X)
    return X
def nrm(X,F4):
    N=np.zeros_like(X);a,b,c,d=(X[F4[:,i]] for i in range(4));f=np.cross(c-a,d-b)
    for i in range(4):np.add.at(N,F4[:,i],f)
    return N/np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True))
F4=np.array(F);N=nrm(X,F4);k=C.get('muskel',1.)
d1=((X-glatt(X,10))*N).sum(1);d2=((X-glatt(X,40))*N).sum(1);X=X+N*((np.clip(d1,-.03,.03)*.9+np.clip(d2,-.05,.05)*.45)*k*(1-fein))[:,None]
fs_=np.clip(wb('toe')+wb('foot')*.6,0,1)*C.get('stiefel',0);X=X*(1-fs_[:,None])+glatt(X,40)*fs_[:,None];X=X+nrm(X,F4)*(fs_*.02)[:,None]
def setze(o,X):o.data.vertices.foreach_set('co',X.astype('f4').ravel());o.data.update()
setze(bo,X)
# feines Netz
ho=bo.copy();ho.data=bo.data.copy();bpy.context.scene.collection.objects.link(ho);an(ho);m=ho.modifiers.new('s','SUBSURF');m.levels=m.render_levels=2;bpy.ops.object.modifier_apply(modifier='s');nv=len(ho.data.vertices);P=np.empty(nv*3,'f4');ho.data.vertices.foreach_get('co',P);P=P.reshape(-1,3).astype(float)
FH=np.empty(len(ho.data.loops),'i4');ho.data.loops.foreach_get('vertex_index',FH);FH=FH.reshape(-1,4);uvh=np.empty(len(FH)*8,'f4');ho.data.uv_layers.active.data.foreach_get('uv',uvh);UH=np.zeros((nv,2));UH[FH.ravel()]=uvh.reshape(-1,2)
def merkmale(P,uv):
    t=cKDTree(X);d,i=t.query(P,4);w=1/(d+1e-5)**2;w/=w.sum(1,keepdims=True);M=type('M',(),{})();M.P=P;M.R=(R0[i]*w[...,None]).sum(1);M.W=np.einsum('ijk,ij->ik',W[i],w);M.uv=uv
    M.w=lambda *p:np.clip(sum(M.W[:,j] for j,n in enumerate(na) if any(n.startswith(q) for q in p)),0,1)
    def maske(n):
        a=np.array(Image.open(D+'textures/mpfb_'+n+'.jpg').convert('L')).astype(float)/255;h,w=a.shape;return a[np.clip(((1-uv[:,1])*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
    M.maske=maske;M.T=(M.R-np.array([0,0,0]));return M
UB=np.zeros((n,2));lb=np.empty(len(bo.data.loops),'i4');bo.data.loops.foreach_get('vertex_index',lb);ub=np.empty(len(lb)*2,'f4');bo.data.uv_layers.active.data.foreach_get('uv',ub);UB[lb]=ub.reshape(-1,2)
MH=merkmale(P,UH);ML=merkmale(X,UB)
JP={k:V[v].mean(0) for k,v in JO.items()}
MH.N=nrm(P,FH);ML.N=nrm(X,F4)
dH,farb,ei=C['haut'](MH,True);dL,_,_=C['haut'](ML,False);NH=nrm(P,FH);P2=P+NH*dH[:,None];setze(ho,P2);setze(bo,X+nrm(X,F4)*dL[:,None])
def attr(o,c,e):
    for nme,v in(('col',c),('eig',e)):
        if nme in o.data.attributes:o.data.attributes.remove(o.data.attributes[nme])
        a=o.data.attributes.new(nme,'FLOAT_COLOR','POINT');k=np.ones((len(o.data.vertices),4),'f4');k[:,:3]=v;a.data.foreach_set('color',k.ravel())
# Vertiefungen dunkler
tb=NH;dv=((P2-P)*NH).sum(1);attr(ho,farb,ei)
# Augen und Zähne
GZ=[]
for g,nm in(('helper-l-eye','auge'),('helper-r-eye','auge'),('helper-upper-teeth','zahn'),('helper-lower-teeth','zahn')):
    o,i=netz(g,(zu(H.X)-ver)*SK,[g]);p=(zu(H.X)[i]-ver)*SK
    if nm=='auge':
        an(o);mm=o.modifiers.new('s','SUBSURF');mm.levels=2;hi=o.copy();hi.data=o.data.copy();bpy.context.scene.collection.objects.link(hi);an(hi);bpy.ops.object.modifier_apply(modifier='s');o.modifiers.clear();q=np.array([v.co for v in hi.data.vertices]);c=(q.max(0)+q.min(0))/2;r=(q.max(0)-q.min(0)).max()/2;vo=np.array(C.get('blick',(1,0,-.08)));s=1 if c[1]>0 else -1;vo=vo+np.array([0,-s*.05,0]);vo/=np.linalg.norm(vo);cs=((q-c)/np.maximum(1e-6,np.linalg.norm(q-c,axis=1,keepdims=True)))@vo;w=np.arccos(np.clip(cs,-1,1));cc,ee=C['auge'](w,q-c,r);attr(hi,cc,ee);attr(o,np.zeros((len(o.data.vertices),3)),np.zeros((len(o.data.vertices),3)));GZ.append((o,hi))
    else:
        f=fbm(p,30,3);z=np.array([.42,.33,.17])*(.45+.8*f)[:,None];attr(o,z,np.tile([0,.35,0],(len(p),1)));hi=o.copy();hi.data=o.data.copy();bpy.context.scene.collection.objects.link(hi);GZ.append((o,hi))
# Zubehör
ZU=[]
def dazu(o,f,glatt_=True):
    me=o.data;q=np.array([v.co for v in me.vertices]);c,e=f(q);attr(o,np.broadcast_to(c,(len(q),3)),np.broadcast_to(e,(len(q),3)))
    for p in me.polygons:p.use_smooth=glatt_
    if not me.uv_layers:me.uv_layers.new(name='u')
    me.uv_layers[0].name='u';ZU.append(o);return o
exec(open('/home/claude/src/mensch/zubehoer.py').read());C.get('zubehoer',lambda:0)()
if 'schau' in OPT:
    bo.hide_render=True
    for o,hi in GZ:o.hide_render=True
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render:continue
        m=bpy.data.materials.new('v');m.use_nodes=True;Nn=m.node_tree.nodes;b=Nn['Principled BSDF'];a=Nn.new('ShaderNodeAttribute');a.attribute_name='col';m.node_tree.links.new(a.outputs[0],b.inputs['Base Color']);a=Nn.new('ShaderNodeAttribute');a.attribute_name='eig';s=Nn.new('ShaderNodeSeparateColor');m.node_tree.links.new(a.outputs[0],s.inputs[0]);m.node_tree.links.new(s.outputs[1],b.inputs['Roughness']);m.node_tree.links.new(s.outputs[2],b.inputs['Metallic']);o.data.materials.clear();o.data.materials.append(m)
        for p in o.data.polygons:p.material_index=0
    kz=PO['head'][0][2];foto('/tmp/t/m0'+ART_+'.png',(6.2,2.6,1.9),(0,0,C['h']*.49),62);kx=PO['head'][0][0];foto('/tmp/t/m1'+ART_+'.png',(kx+1.7,.75,kz+.12),(kx+.06,0,kz+.0),70);b=Image.new('RGB',(1800,900));[b.paste(Image.open(f'/tmp/t/m{i}{ART_}.png').convert('RGB'),(i*900,0)) for i in(0,1)];b.save('/tmp/t/s_'+ART_+'.jpg',quality=90);sys.exit()
exec(open('/home/claude/src/mensch/fertig.py').read())
