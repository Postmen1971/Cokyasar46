# Blender-Werkstatt: Kanten runden, UV, Schatten/Kanten/Position backen, Farbe malen, ausgeben
import sys;sys.path.insert(0,'/home/claude/src/bl')
import bpy,bmesh,json,math,os,numpy as np
from mathutils import Vector
import cv2
MAT=['paint','steel','rubber','glass','cloth','wood','lack','licht','metal','innen']
def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.render.bake.margin=8;s.world=bpy.data.worlds.new('w');return s
def netz(name,V,F,mid,col=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    a=me.attributes.new('mid','INT','FACE');a.data.foreach_set('value',np.asarray(mid,'i4'));c=me.color_attributes.new('col','FLOAT_COLOR','CORNER');k=np.ones((len(me.loops),4),'f4')
    if col is not None:
        li=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',li);k[:,:3]=np.asarray(col)[li]
    c.data.foreach_set('color',k.ravel());return o
def aus_js(name,teile,skal=1):
    V=[];F=[];M=[];C=[];n=0
    for t in teile:
        P=np.array(t['P']).reshape(-1,3)*skal;P=np.stack([P[:,0],-P[:,2],P[:,1]],1);I=np.array(t['I'] if t['I'] else range(len(P))).reshape(-1,3)+n;V.append(P);F.append(I);M+= [MAT.index(t['m'])]*len(I);C.append(np.array(t['C']).reshape(-1,3) if t['C'] else np.ones((len(P),3)));n+=len(P)
    return netz(name,np.concatenate(V),np.concatenate(F),M,np.concatenate(C))
def an(o):
    for q in bpy.context.selected_objects:q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o
def kanten(o,w,seg=2,winkel=32,dist=1e-4,limit=True):
    an(o);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=dist);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=dist);bmesh.ops.dissolve_limit(b,angle_limit=math.radians(1.2),verts=b.verts,edges=b.edges,delimit={'MATERIAL','SEAM'});b.to_mesh(o.data);b.free()
    m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(winkel);m.use_clamp_overlap=True;m.harden_normals=True;m.miter_outer='MITER_ARC'
    for p in o.data.polygons:p.use_smooth=True
    t=o.modifiers.new('t','TRIANGULATE');t.keep_custom_normals=True
    bpy.ops.object.modifier_apply(modifier='b');bpy.ops.object.modifier_apply(modifier='t')
def uv(o,rand=.004,winkel=60):
    an(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(winkel),island_margin=rand,area_weight=.6,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT')
    try:bpy.ops.uv.pack_islands(margin=rand,rotate=True)
    except Exception as e:print('pack',e)
    bpy.ops.object.mode_set(mode='OBJECT')
def backen(o,n,ecke=.02,ao=.6,sicht=True):
    s=bpy.context.scene;m=bpy.data.materials.new('bk');m.use_nodes=True;o.data.materials.clear();o.data.materials.append(m)
    for p in o.data.polygons:p.material_index=0
    N=m.node_tree.nodes;L=m.node_tree.links;N.clear();out=N.new('ShaderNodeOutputMaterial');em=N.new('ShaderNodeEmission');L.new(em.outputs[0],out.inputs[0]);im=bpy.data.images.new('t',n,n,float_buffer=True,alpha=True);im.colorspace_settings.name='Non-Color';ti=N.new('ShaderNodeTexImage');ti.image=im;N.active=ti;an(o);R={}
    def go(k,sm):
        s.cycles.samples=sm;im.pixels.foreach_set(np.zeros(n*n*4,'f4'));bpy.ops.object.bake(type='EMIT',margin=6);a=np.empty(n*n*4,'f4');im.pixels.foreach_get(a);R[k]=a.reshape(n,n,4)[::-1].copy()
    def verb(sock):
        for l in list(em.inputs[0].links):L.remove(l)
        L.new(sock,em.inputs[0])
    ge=N.new('ShaderNodeNewGeometry');verb(ge.outputs['Position']);go('pos',1)
    at=N.new('ShaderNodeAttribute');at.attribute_name='col';verb(at.outputs['Color']);go('col',1)
    a2=N.new('ShaderNodeAttribute');a2.attribute_name='mid';ma=N.new('ShaderNodeMath');ma.operation='MULTIPLY';ma.inputs[1].default_value=.1;L.new(a2.outputs['Fac'],ma.inputs[0]);verb(ma.outputs[0]);go('mid',1)
    be=N.new('ShaderNodeBevel');be.samples=8;be.inputs['Radius'].default_value=ecke;dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L.new(be.outputs[0],dt.inputs[0]);L.new(ge.outputs['True Normal'],dt.inputs[1]);iv=N.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;L.new(dt.outputs['Value'],iv.inputs[1]);verb(iv.outputs[0]);go('ecke',16)
    A=N.new('ShaderNodeAmbientOcclusion');A.samples=16;A.inputs['Distance'].default_value=ao;verb(A.outputs['AO']);go('ao',24)
    verb(ge.outputs['Normal']);go('nor',1);return R
def rausch(P,f,seed=0):
    P=P*f+seed*17.3;i=np.floor(P).astype('i8');u=P-i;u=u*u*(3-2*u);r=0
    def h(a,b,c):return ((np.sin(a*127.1+b*311.7+c*74.7+seed)*43758.5453)%1)
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):r=r+h(i[...,0]+dx,i[...,1]+dy,i[...,2]+dz)*(u[...,0] if dx else 1-u[...,0])*(u[...,1] if dy else 1-u[...,1])*(u[...,2] if dz else 1-u[...,2])
    return r
def fbm(P,f,o=4,seed=0):return sum(rausch(P,f*2**k,seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def malen(R,skal=1,staub=.5,ab=1.,boden=(.42,.35,.26),extra=None):
    """ liefert RGB (sRGB 0..1), AO, Rauheit, Metall, Maske Lackfarbe """
    P=R['pos'][...,:3]/skal;X,Y,Z=P[...,0],-P[...,1],P[...,2];mid=np.rint(R['mid'][...,0]*10).astype(int);ao=np.clip(R['ao'][...,0],0,1);ek=np.clip(R['ecke'][...,0]*3.2,0,1);c=np.clip(R['col'][...,:3],0,1);n1=fbm(P,2.2,5);n2=fbm(P,9,4,3);n3=fbm(P,42,3,7);nz=R['nor'][...,2]
    ro=np.full(ao.shape,.6);me=np.zeros(ao.shape);mk=np.zeros(ao.shape);G=lambda k:(mid==MAT.index(k))
    for k,(r,m) in dict(paint=(.62,.05),steel=(.48,.55),rubber=(.92,0),glass=(.12,.35),cloth=(.96,0),wood=(.85,0),lack=(.26,.25),licht=(.12,.1),metal=(.35,.85),innen=(.9,0)).items():ro[G(k)]=r;me[G(k)]=m
    mk[G('lack')]=1;c=c*(1+(n1-.5)*.18+(n2-.5)*.16)[...,None]
    c=np.where(G('glass')[...,None],np.array([.012,.016,.018]),c)
    if extra:c,ro,me,mk=extra(X,Y,Z,mid,c,ro,me,mk,(n1,n2,n3),ao,ek)
    fest=G('paint')|G('steel')|G('metal')
    wear=sm(.10,.42,ek*(ao>.62)*(.45+n2*.95)*ab)*fest;c=c*(1-wear[...,None])+np.array([.42,.41,.38])*wear[...,None]*np.where(G('steel')|G('metal'),1.1,1)[...,None];ro=ro*(1-wear)+.42*wear;me=me*(1-wear)+.75*wear
    kr=sm(.80,.86,fbm(P*np.array([1,1,7]),16,3,11))*sm(.5,.62,n1)*fest*ab*.6;c=c*(1-kr[...,None])+np.array([.36,.35,.32])*kr[...,None]
    d=staub*(sm(1.25,.15,Z)*(.25+.75*n1)+.35*sm(.3,.9,nz)*n2+.5*sm(.75,.35,ao)*n1);d=np.clip(d*.75,0,.8)*np.where(G('glass')|G('licht'),.28,1)*np.where(G('lack'),.55,1);c=c*(1-d[...,None])+np.array(boden)*(.75+.5*n3)[...,None]*d[...,None];ro=ro*(1-d)+.95*d;me=me*(1-d);mk=mk*(1-d)
    c=c*(.42+.58*ao**1.1)[...,None];return np.clip(c,0,1),ao,np.clip(ro,.05,1),np.clip(me,0,1),np.clip(mk,0,1)
def bild(p,c,q=86,groesse=None,alpha=None):
    a=(np.clip(c,0,1)*255).round().astype('uint8')
    if a.shape[-1]==3:a=a[...,::-1]
    if alpha is not None:a=np.dstack([a,(alpha*255).round().astype('uint8')])
    if groesse:a=cv2.resize(a,(groesse,groesse),interpolation=cv2.INTER_AREA)
    from PIL import Image;(Image.fromarray(a[...,[2,1,0]+([3] if alpha is not None else [])])).save(p,quality=q,method=6,exact=True)
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-6,None)**(1/2.4)-.055)
def roh(objs,skal=1):
    """Dreiecksnetz als kompakte Zahlen: Position, Normale, UV"""
    o_={}
    for name,o in objs.items():
        me=o.data;me.calc_loop_triangles();nl=len(me.loops);vi=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)[vi]/skal;no=np.empty(nl*3,'f4');me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3);u=np.empty(nl*2,'f4');me.uv_layers.active.data.foreach_get('uv',u);u=u.reshape(-1,2);tr=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',tr)
        P=np.stack([co[:,0],co[:,2],-co[:,1]],1);N=np.stack([no[:,0],no[:,2],-no[:,1]],1);lo=P.min(0);hi=P.max(0);S=float((hi-lo).max()) or 1;Q=np.concatenate([np.rint((P-lo)/S*65535),np.rint(N*127)+128,np.rint(u*65535)],1).astype('i4');U,inv=np.unique(Q,axis=0,return_inverse=True);inv=inv.ravel();ix=inv[tr];o_[name]=dict(lo=lo.tolist(),S=S,v=U,i=ix);print('  ',name,len(ix)//3,'Dreiecke',len(U),'Punkte')
    return o_
def schreiben(pfad,D,meta={}):
    """Kopf als JSON, danach Zahlenblöcke"""
    kopf={'meta':meta,'teile':{}};bl=b''
    for n,d in D.items():
        v=d['v'];big=len(v)>65535;a=v[:,:3].astype('<u2').tobytes();a+=b'\0'*(-len(a)%4);b=v[:,3:6].astype('u1').tobytes();b+=b'\0'*(-len(b)%4);c=v[:,6:8].astype('<u2').tobytes();e=d['i'].astype('<u4' if big else '<u2').tobytes();e+=b'\0'*(-len(e)%4);kopf['teile'][n]=dict(lo=[round(x,5) for x in d['lo']],S=round(d['S'],6),n=len(v),i=len(d['i']),big=int(big),o=len(bl));bl+=a+b+c+e
    k=json.dumps(kopf,separators=(',',':')).encode();k+=b' '*(-len(k)%4);open(pfad,'wb').write(len(k).to_bytes(4,'little')+k+bl)
