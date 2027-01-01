import sys;sys.argv=[sys.argv[0],'nix']
sys.path[:0]=['/home/claude/src/mensch','/home/claude/src/bl']
from edel import *
from kern import *
netz_alt=netz
def netz(n,X,gr,uvs=True,col=None):
    if gr and isinstance(gr[0],(tuple,list)):return netz_alt(n,X,gr,uvs,col)
    fs=[f for g in gr for f in GR.get(g,[])];me=bpy.data.meshes.new(n);ids=sorted({a for f in fs for a,_ in f});mp={a:i for i,a in enumerate(ids)};me.from_pydata(X[ids].tolist(),[],[[mp[a] for a,_ in f] for f in fs]);u=me.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([UV[t] for f in fs for _,t in f],'f4').ravel());o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    return o,np.array(ids)
def ton(o,c,r=.6):
    m=bpy.data.materials.new('t');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;o.data.materials.clear();o.data.materials.append(m)
def foto(p,von,auf,lens=50,w=900,h=900,sm=24):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=sm;s.cycles.use_denoising=True;s.render.resolution_x=w;s.render.resolution_y=h
    import mathutils
    if 'KAM' not in bpy.data.objects:
        wo=s.world or bpy.data.worlds.new('w');s.world=wo;wo.use_nodes=True;wo.node_tree.nodes['Background'].inputs[0].default_value=(.5,.56,.66,1);wo.node_tree.nodes['Background'].inputs[1].default_value=.5
        l=bpy.data.lights.new('s','SUN');l.energy=3.8;l.angle=.05;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.75,.25,.9);s.collection.objects.link(lo);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('KAM',c);s.collection.objects.link(co);s.camera=co
    co=bpy.data.objects['KAM'];co.data.lens=lens;co.location=von;co.rotation_euler=(mathutils.Vector(auf)-mathutils.Vector(von)).to_track_quat('-Z','Y').to_euler();s.render.filepath=p;bpy.ops.render.render(write_still=True)
