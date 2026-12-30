# Waffenschau: alle Teile zusammen, zwei Ansichten
from edel import *
def lade(pf,teil):
    d=open(pf,'rb').read();l=int.from_bytes(d[:4],'little');k=json.loads(d[4:4+l]);t=k['teile'][teil];o=4+l+t['o'];n=t['n'];P=np.frombuffer(d,'<u2',n*3,o).reshape(-1,3)/65535*t['S']+t['lo'];o+=n*6;o+=-(n*6)%4;o+=n*3+(-(n*3)%4);U=np.frombuffer(d,'<u2',n*2,o).reshape(-1,2)/65535;o+=n*4;I=np.frombuffer(d,'<u4' if t['big'] else '<u2',t['i'],o).reshape(-1,3);return P,U,I
L=sys.argv[1:];leer();s=bpy.context.scene;s.render.resolution_x=1500;s.render.resolution_y=250*len(L);s.cycles.samples=20;w=s.world;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.95,1)
from PIL import Image
for r,k in enumerate(L):
    m=bpy.data.materials.new('m');m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;b=N['Principled BSDF']
    for x in('','_r'):Image.open(f'/home/claude/sniper/assets/tex/g_{k}{x}.webp').convert('RGB').save(f'/tmp/t/tx{k}{x}.png')
    t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/tmp/t/tx{k}.png');K.new(t.outputs[0],b.inputs['Base Color']);q=N.new('ShaderNodeTexImage');q.image=bpy.data.images.load(f'/tmp/t/tx{k}_r.png');q.image.colorspace_settings.name='Non-Color';sp=N.new('ShaderNodeSeparateColor');K.new(q.outputs[0],sp.inputs[0]);K.new(sp.outputs[1],b.inputs['Roughness']);K.new(sp.outputs[2],b.inputs['Metallic'])
    for v in(0,1):
        for teil in('koerper','mag','bolt'):
            P,U,I=lade(f'/home/claude/sniper/assets/models/g_{k}.bin',teil);P=np.stack([P[:,0],-P[:,2],P[:,1]],1);me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],I.tolist());uv_=me.uv_layers.new();uv_.data.foreach_set('uv',U[I.ravel()].astype('f4').ravel())
            for p in me.polygons:p.use_smooth=True
            o=bpy.data.objects.new('o',me);s.collection.objects.link(o);me.materials.append(m);o.rotation_euler=(0,0,math.radians(90)) if v==0 else (math.radians(14),0,math.radians(-52));o.rotation_mode='XYZ'
            o.location=((-.72 if v==0 else .72),0,-r*.42)
            if v==0:o.rotation_euler=(0,0,math.radians(-90))
l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.05;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.7,.3,.4);s.collection.objects.link(lo);c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2.9;co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;co.location=(.02,-6,-(len(L)-1)*.21);co.rotation_euler=(math.radians(90),0,0);s.render.filepath='/tmp/t/s.jpg';s.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
