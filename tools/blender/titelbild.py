# Titelbild: Szene aus dem Spiel (Karl-Schurz-Straße, Team, Gegner) in Cycles beleuchtet
import bpy,json,math,sys,os,numpy as np
from mathutils import Vector
from PIL import Image
TX='/home/claude/sniper/assets/tex/';W_,H_,SP=(int(x) for x in sys.argv[1:4]);AUS=sys.argv[4]
h=json.load(open('/tmp/t/cov.json'));B=np.fromfile('/tmp/t/cov.bin','<f4');yaw=h['yaw'];y0=h['h']
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=24;S.render.resolution_x=W_;S.render.resolution_y=H_
D=Vector((math.cos(yaw),-math.sin(yaw),0));R=Vector((D.y,-D.x,0))  # vorn, rechts
at=lambda d,o,z:D*d+R*o+Vector((0,0,z+y0))
def png(n,tint=None):
    f='/tmp/t/x_'+n+('' if tint is None else '_%d'%(sum(tint)*1000))+'.png'
    if os.path.exists(f):return f
    a=np.array(Image.open(TX+n).convert('RGBA')).astype('f4')/255
    if tint is not None:
        r=np.where(a[...,:3]<=.04045,a[...,:3]/12.92,((a[...,:3]+.055)/1.055)**2.4);m=np.clip((a[...,3:]-.5)*2.1,0,1);L=r.mean(-1,keepdims=True);r=r*.92*(1-m)+((L*.75+r*.25)*1.15+L*L*.6)*np.array(tint)*m;r=np.clip(r,0,1);a[...,:3]=np.where(r<=.0031308,r*12.92,1.055*r**(1/2.4)-.055);a[...,3]=1
    Image.fromarray((a*255).astype('uint8')).save(f);return f
def mat(k,m):
    M=bpy.data.materials.new(k);M.use_nodes=True;N=M.node_tree.nodes;L=M.node_tree.links;P=N['Principled BSDF'];vc=N.new('ShaderNodeVertexColor');vc.layer_name='col';t=m['tex'];ok=t and os.path.exists(TX+t)
    mm=N.new('ShaderNodeMix');mm.data_type='RGBA';mm.blend_type='MULTIPLY';mm.inputs[0].default_value=1;mm.clamp_result=False;L.new(vc.outputs[0],mm.inputs[7]);mm.inputs[6].default_value=(1,1,1,1)
    if ok:
        T=N.new('ShaderNodeTexImage');T.image=bpy.data.images.load(png(t,m.get('tint')));L.new(T.outputs[0],mm.inputs[6]);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.35 if m.get('sold') else .5;b.inputs['Distance'].default_value=.01;L.new(T.outputs[0],b.inputs['Height']);n=t.replace('.webp','_n.webp')
        if os.path.exists(TX+n):
            I=N.new('ShaderNodeTexImage');I.image=bpy.data.images.load(png(n));I.image.colorspace_settings.name='Non-Color';q=N.new('ShaderNodeNormalMap');L.new(I.outputs[0],q.inputs[1]);L.new(q.outputs[0],P.inputs['Normal'])
        else:L.new(b.outputs[0],P.inputs['Normal'])
        r=t.replace('.webp','_r.webp')
        if os.path.exists(TX+r):
            I=N.new('ShaderNodeTexImage');I.image=bpy.data.images.load(png(r));I.image.colorspace_settings.name='Non-Color';s=N.new('ShaderNodeSeparateColor');L.new(I.outputs[0],s.inputs[0]);L.new(s.outputs[1],P.inputs['Roughness']);L.new(s.outputs[2],P.inputs['Metallic'])
        elif 'rough' in m:P.inputs['Roughness'].default_value=m['rough'];P.inputs['Metallic'].default_value=m['metal']
        if m.get('alpha') or 'fahne' in t:L.new(T.outputs[1],P.inputs['Alpha'])
        if m.get('rep') and 'canvas' not in t:pass
    else:
        P.inputs['Roughness'].default_value=m.get('rough',.8);P.inputs['Metallic'].default_value=m.get('metal',0)
    c2=N.new('ShaderNodeMix');c2.data_type='RGBA';c2.blend_type='MULTIPLY';c2.inputs[0].default_value=1;c2.inputs[7].default_value=(*[min(1.6,x) for x in m.get('col',[1,1,1])],1);L.new(mm.outputs[2],c2.inputs[6]);L.new(c2.outputs[2],P.inputs['Base Color'])
    if 'laub' in t or 'twig' in t:P.inputs['Roughness'].default_value=.6
    if 'asphalt' in t:P.inputs['Roughness'].default_value=.38
    return M
o=0
for k,m,n in h['l']:
    p=B[o:o+3*n].reshape(-1,3);o+=3*n;u=B[o:o+2*n].reshape(-1,2);o+=2*n;c=B[o:o+3*n].reshape(-1,3);o+=3*n
    if m['tex']=='halm.webp':continue
    v=np.stack([p[:,0],-p[:,2],p[:,1]],1);uq,inv=np.unique(np.round(v,4),axis=0,return_inverse=True);F=inv.reshape(-1,3);g=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F=F[g];gi=np.repeat(g,3)
    me=bpy.data.meshes.new(k[:40]);me.from_pydata(uq.tolist(),[],F.tolist());uu=u[gi].copy()
    if m.get('sold'):uu[:,1]=uu[:,1] if not m['tex'].startswith('sm') else 1-uu[:,1]
    l=me.uv_layers.new(name='u');l.data.foreach_set('uv',uu.astype('f4').ravel());a=me.color_attributes.new('col','FLOAT_COLOR','CORNER');cc=np.ones((len(uu),4),'f4');cc[:,:3]=c[gi];a.data.foreach_set('color',cc.ravel())
    ob=bpy.data.objects.new(k[:40],me);S.collection.objects.link(ob);me.materials.append(mat(k,m))
    if m.get('sold') or k.startswith('Wa_') or 'laub' in k:
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(48))
# Kamera
cam=bpy.data.cameras.new('c');cam.lens=31;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;co.location=at(0,-.25,.72);co.rotation_euler=(at(12,-.55,2.45)-co.location).to_track_quat('-Z','Y').to_euler();cam.dof.use_dof=True;cam.dof.focus_distance=4.1;cam.dof.aperture_fstop=3.2
# Himmel: Glut am Horizont, dunkle Wolken
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sx.inputs[0]);cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=0;e[0].color=(1.0,.36,.08,1);e[1].position=.62;e[1].color=(.035,.052,.085,1)
for p,c in((.10,(.95,.30,.07,1)),(.22,(.42,.15,.075,1)),(.38,(.11,.088,.105,1))):x=e.new(p);x.color=c
mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,1.6,5.5);L.new(tc.outputs['Generated'],mp.inputs[0]);ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.4;ns.inputs['Detail'].default_value=9;ns.inputs['Roughness'].default_value=.62;ns.inputs['Distortion'].default_value=.5;L.new(mp.outputs[0],ns.inputs['Vector']);r2=N.new('ShaderNodeValToRGB');r2.color_ramp.elements[0].position=.40;r2.color_ramp.elements[0].color=(.16,.13,.13,1);r2.color_ramp.elements[1].position=.66;r2.color_ramp.elements[1].color=(1.7,1.5,1.35,1);L.new(ns.outputs[0],r2.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.92;L.new(sx.outputs[2],cr.inputs[0]);L.new(cr.outputs[0],mx.inputs[6]);L.new(r2.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=1.0
def licht(t,p,z,en,c,gr=1,**k):
    l=bpy.data.lights.new('l',t);l.energy=en;l.color=c
    if t=='AREA':l.size=gr
    elif t=='POINT':l.shadow_soft_size=gr
    elif t=='SUN':l.angle=.03
    q=bpy.data.objects.new('l',l);S.collection.objects.link(q);q.location=p;q.rotation_euler=(z-p).to_track_quat('-Z','Y').to_euler();return q
licht('SUN',at(40,-16,13),at(0,0,1),4.6,(1,.52,.24));licht('AREA',at(.6,-4.2,3.4),at(3.4,.5,1.7),620,(.70,.80,1),2.6);licht('AREA',at(5.2,5.6,3.0),at(4,1,1.3),320,(1,.42,.16),1.6)
def netz(n,V,F,m):me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);q=bpy.data.objects.new(n,me);S.collection.objects.link(q);me.materials.append(m);return q
def karte(p,b,hh,m):# Fläche zur Kamera mit UV
    z=(co.location-p);z.z=0;z.normalize();x=Vector((-z.y,z.x,0));V=[p-x*b/2,p+x*b/2,p+x*b/2+Vector((0,0,hh)),p-x*b/2+Vector((0,0,hh))];q=netz('k',V,[(0,1,2,3)],m);u=q.data.uv_layers.new(name='u');u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);q.visible_shadow=False;return q
def rauch(seed,c0,c1,dichte=1,feuer=0):
    M=bpy.data.materials.new('r');M.use_nodes=True;N=M.node_tree.nodes;L=M.node_tree.links;N.remove(N['Principled BSDF']);out=N['Material Output'];tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['UV'],sp.inputs[0]);ma=N.new('ShaderNodeMapping');ma.inputs['Location'].default_value=(seed*3.7,seed*1.3,0);ma.inputs['Scale'].default_value=(1.6,1.5 if not feuer else 1.1,1);L.new(tc.outputs['UV'],ma.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.3 if not feuer else 3.4;n.inputs['Detail'].default_value=11;n.inputs['Roughness'].default_value=.62;n.inputs['Distortion'].default_value=.9;L.new(ma.outputs[0],n.inputs['Vector'])
    def mth(op,a,b=None,cl=False):
        q=N.new('ShaderNodeMath');q.operation=op;q.use_clamp=cl
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L.new(v,q.inputs[i])
        return q.outputs[0]
    X,Y=sp.outputs[0],sp.outputs[1];zx=mth('ABSOLUTE',mth('SUBTRACT',X,mth('ADD',.5,mth('MULTIPLY',Y,.10 if not feuer else 0))));br=mth('ADD',.16,mth('MULTIPLY',Y,.26)) if not feuer else mth('SUBTRACT',.42,mth('MULTIPLY',Y,.36));k=mth('SUBTRACT',1,mth('DIVIDE',zx,br));k=mth('MULTIPLY',mth('MAXIMUM',k,0),mth('MINIMUM',mth('MULTIPLY',mth('SUBTRACT',1,Y),3.0 if not feuer else 1.6),1));al=mth('MULTIPLY',mth('SUBTRACT',mth('ADD',mth('MULTIPLY',k,1.25),n.outputs[0]),.82),3.0*dichte,True);al=mth('MULTIPLY',al,mth('MINIMUM',mth('MULTIPLY',k,4),1),True)
    em=N.new('ShaderNodeEmission');cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*c0,1);cr.color_ramp.elements[1].color=(*c1,1)
    if feuer:cr.color_ramp.elements[0].position=.45;cr.color_ramp.elements[1].position=.9;L.new(mth('SUBTRACT',mth('ADD',n.outputs[0],mth('MULTIPLY',k,.5)),mth('MULTIPLY',Y,.25)),cr.inputs[0]);em.inputs[1].default_value=feuer
    else:cr.color_ramp.elements[0].position=.02;cr.color_ramp.elements[1].position=.75;L.new(mth('ADD',mth('MULTIPLY',Y,.8),mth('MULTIPLY',mth('SUBTRACT',n.outputs[0],.5),.9)),cr.inputs[0])
    L.new(cr.outputs[0],em.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');mi=N.new('ShaderNodeMixShader');L.new(al,mi.inputs[0]);L.new(tr.outputs[0],mi.inputs[1]);L.new(em.outputs[0],mi.inputs[2]);L.new(mi.outputs[0],out.inputs[0]);return M
G=(1.0,.30,.05);DK=(.014,.013,.015)
for i,(d,o_,b,hh,di) in enumerate(((95,-22,60,62,1),(78,20,46,58,1),(60,-15,24,40,.9),(48,11,18,30,.9),(120,4,70,46,.8))):karte(at(d,o_,-1),b,hh,rauch(i+1,(.17,.045,.016),DK,di))
for i,(d,o_,b,hh) in enumerate(((58,-13.5,9,9),(46,10.5,7,7.5),(33,-6.5,4.2,4.6),(76,16,11,12),(30,7.2,3.2,3.4))):karte(at(d,o_,-.2),b,hh,rauch(i+9,(1,.12,.01),(1,.72,.25),1.25,14));licht('POINT',at(d-1.5,o_,2),at(0,0,0),900 if d<40 else 2600,(1,.38,.10),.8)
for i,(d,o_,b,hh) in enumerate(((20,-3,18,3.2),(27,5,20,4.0),(38,0,34,6))):karte(at(d,o_,-.3),b,hh,rauch(i+20,(.55,.20,.07),(.30,.16,.09),.42))
# Hubschrauber, eigener Entwurf
dm=bpy.data.materials.new('hel');dm.use_nodes=True;dm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.021,.022,1);dm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35
def heli(p,rot,s):
    e=bpy.data.objects.new('H',None);S.collection.objects.link(e);T=[]
    def ell(l,g):bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=l);q=bpy.context.object;q.scale=g;T.append(q)
    def box(l,g,r=(0,0,0)):bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=r);q=bpy.context.object;q.scale=g;T.append(q)
    ell((0,0,0),(3.6,1.15,1.15));ell((2.4,0,-.25),(1.7,.95,.85));box((-.4,0,-.2),(4.4,2.1,1.7));box((-5.2,0,.45),(6.2,.42,.55),(0,.07,0));box((-8.2,0,1.3),(1.0,.16,2.4),(0,-.45,0));box((-7.8,0,.5),(.9,3.2,.12));ell((-.3,0,1.3),(1.9,.6,.45));box((-.2,0,1.75),(.22,.22,.6));box((.3,0,-.25),(.7,5.6,.14))
    for s_ in(1,-1):box((.3,s_*2.6,-.55),(2.0,.42,.42));box((.5,s_*.95,-1.35),(3.6,.10,.10))
    for a in(.3,.3+math.pi/2):box((-.2,0,2.08),(15.2,.34,.05),(0,0,a))
    for q in T:
        q.data.materials.append(dm);q.parent=e
        for f in q.data.polygons:f.use_smooth=len(q.data.polygons)>20
    e.location=p;e.rotation_euler=rot;e.scale=(s,)*3;licht('POINT',p+Vector((0,0,-2.2)),p,60,(1,.05,.03),.1)
hd=math.atan2(-D.y,-D.x);heli(at(46,-11.5,19.5),(.16,.10,hd+.35),1.0);heli(at(78,13,29),(-.12,.08,hd-.3),1.0)
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.35;S.render.image_settings.file_format='PNG';S.render.filepath=AUS;bpy.ops.render.render(write_still=True)
