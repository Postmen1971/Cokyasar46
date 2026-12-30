import sys;sys.path.insert(0,'/home/claude/src/bl')
from haus_bl import *
from scipy.ndimage import distance_transform_edt as dt
P='/home/claude/src/ez/package/src/lib/assets/leaves/';TX='/home/claude/sniper/assets/tex/'
def blattmat(n,sat,br,tint):
    a=Image.open(P+n+'_color.png').convert('RGBA');a=a.crop(a.getbbox());q=np.asarray(a).astype(float);al=q[...,3]>128;_,ix=dt(~al,return_indices=True);rgb=q[...,:3][ix[0],ix[1]];l=rgb.mean(-1,keepdims=True);rgb=((l+(rgb-l)*sat)*br*np.array(tint)).clip(0,255);f=f'/tmp/t/bl_{n}.png';Image.fromarray(np.dstack([rgb,q[...,3]]).astype('uint8')).save(f)
    M=[]
    for v in(.80,.94,1.08,1.22):
        m=bpy.data.materials.new('blatt');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f,check_existing=True);h=N.new('ShaderNodeMix');h.data_type='RGBA';h.blend_type='MULTIPLY';h.inputs['Factor'].default_value=1;L.new(t.outputs[0],h.inputs['A']);h.inputs['B'].default_value=(v,v,v*.95,1);L.new(h.outputs['Result'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5;L.new(t.outputs[1],g.inputs[0]);L.new(g.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(b.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0]);m['bild']=f;M.append(m)
    return M,a.size[0]/a.size[1]
def blatt(p,d,n,s,asp,m,rng,cut=1):
    d=d.normalized();q=d.cross(n).normalized();n=q.cross(d);V=[];F=[];UV=[];k=5;bie=rng.uniform(.10,.38);fal=rng.uniform(.05,.22)
    for j in range(k+1):
        t=j/k
        for i in(-1,0,1):V.append(p+d*(s*t)+q*(i*s*asp*.5)-n*(bie*s*t*t)+n*(abs(i)*fal*s*asp*.5));UV.append(((i+1)/2,t))
    for j in range(k):
        for i in range(2):a=j*3+i;F.append((a,a+1,a+4,a+3))
    o=netz([tuple(v) for v in V],F,m);u=o.data.uv_layers.new()
    for l in o.data.loops:u.data[l.index].uv=UV[l.vertex_index]
def zweig(p,d,l,r,rng,sorten,sb,abst,tiefe):
    n=max(3,int(l/.05));c=(.10,.075,.05);P_=[p.copy()]
    for i in range(n):d=(d+Vector((rng.uniform(-.14,.14),rng.uniform(-.08,.08),rng.uniform(-.14,.14)))).normalized();P_.append(P_[-1]+d*(l/n))
    V=[];F=[]
    for i,q in enumerate(P_):
        rr=r*(1-.75*i/n)
        for k in range(5):a=k/5*6.283;V.append(tuple(q+Vector((math.cos(a)*rr,math.sin(a)*rr*.8,math.sin(a+1)*rr))))
    for i in range(n):
        for k in range(5):A=i*5+k;B=i*5+(k+1)%5;F.append((A,B,B+5,A+5))
    netz(V,F,c)
    for i in range(1,n+1):
        dd=(P_[i]-P_[i-1]).normalized()
        if tiefe and rng.random()<.62:
            s=rng.choice((-1,1));a=s*rng.uniform(.5,1.05);nd=Vector((dd.x*math.cos(a)-dd.z*math.sin(a),dd.y+rng.uniform(-.35,.35),dd.x*math.sin(a)+dd.z*math.cos(a)));zweig(P_[i],nd,l*rng.uniform(.35,.6)*(1-.4*i/n),r*.55,rng,sorten,sb,abst,tiefe-1)
        for s in(-1,1):
            if rng.random()<abst:
                M,asp=rng.choice(sorten);a=s*rng.uniform(.45,1.2);nd=Vector((dd.x*math.cos(a)-dd.z*math.sin(a),dd.y*.5+rng.uniform(-.55,.25),dd.x*math.sin(a)+dd.z*math.cos(a)));blatt(P_[i]+Vector((0,rng.uniform(-.03,.05),0)),nd,Vector((rng.uniform(-.5,.5),-1,rng.uniform(-.2,.7))),sb*rng.uniform(.7,1.2),asp,rng.choice(M),rng)
    M,asp=rng.choice(sorten);blatt(P_[-1],dd,Vector((0,-1,.3)),sb,asp,rng.choice(M),rng)
def karte(k):
    leer();rng=random.Random(40+k);eiche=blattmat('oak',.70,1.05,(.94,.97,.80));esche=blattmat('ash',.70,1.12,(.95,.98,.78));espe=blattmat('aspen',.62,.86,(.70,.98,.63));S={0:([eiche,eiche,esche],.155,5,.44,.85),1:([espe,esche,esche],.155,5,.43,.85),3:([esche,espe],.10,8,.40,.9)}[k]
    for i in range(S[2]):
        a=i/S[2]*6.283+rng.uniform(-.4,.4);zweig(Vector((0,.02,0)),Vector((math.cos(a),rng.uniform(-.5,.1),math.sin(a))),S[3],.0075,rng,S[0],S[1],S[4],1)
    s=bpy.context.scene;s.render.film_transparent=True;s.cycles.transparent_max_bounces=40;bg=s.world.node_tree.nodes['Background'];bg.inputs[1].default_value=.75;l=bpy.data.lights.new('s','SUN');l.energy=1.5;l.angle=.5;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.75,0,.3);s.collection.objects.link(lo)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=[1.34,1.30,1,1.06][k];o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=(0,-5,0);o.rotation_euler=(math.pi/2,0,0);s.camera=o;s.render.resolution_x=s.render.resolution_y=1024;s.render.image_settings.color_mode='RGBA'
    def r(vt,sm,dn):s.cycles.samples=sm;s.cycles.use_denoising=dn;s.view_settings.view_transform=vt;s.render.filepath='/tmp/t/r.png';bpy.ops.render.render(write_still=True);return np.array(Image.open('/tmp/t/r.png').convert('RGBA')).astype(float)
    F=r('Standard',64,False)
    for m in bpy.data.materials: # Relief: Normale statt Farbe, Umriss bleibt
        N=m.node_tree.nodes;L=m.node_tree.links;ge=N.new('ShaderNodeNewGeometry');vm=N.new('ShaderNodeVectorTransform');vm.vector_type='NORMAL';vm.convert_from='WORLD';vm.convert_to='CAMERA';L.new(ge.outputs['Normal'],vm.inputs[0]);ma=N.new('ShaderNodeVectorMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=(.5,.5,-.5);ma.inputs[2].default_value=(.5,.5,.5);L.new(vm.outputs[0],ma.inputs[0]);e=N.new('ShaderNodeEmission');L.new(ma.outputs[0],e.inputs[0]);mx=[x for x in N if x.type=='MIX_SHADER']
        L.new(e.outputs[0],mx[0].inputs[2] if mx else N['Material Output'].inputs[0])
    bg.inputs[1].default_value=0;lo.hide_render=True;return F,r('Raw',16,False)
q='/home/claude/src/bl/orig_laub.webp'
import os,shutil
if not os.path.exists(q):shutil.copy(TX+'laub.webp',q);shutil.copy(TX+'laub_n.webp',q.replace('laub','laub_n'))
A=np.array(Image.open(q).convert('RGBA')).astype(float);B=np.array(Image.open(q.replace('laub','laub_n')).convert('RGB').resize((2048,2048))).astype(float)
for k in(0,1,3):
    F,N=karte(k);y,x=k//2*1024,k%2*1024;al=F[...,3]/255;_,ix=dt(al<.5,return_indices=True);rgb=F[...,:3][ix[0],ix[1]];A[y:y+1024,x:x+1024]=np.dstack([rgb,F[...,3]]);n=N[...,:3][ix[0],ix[1]];B[y:y+1024,x:x+1024]=n;print('Zweig',k,round(al.mean(),2),flush=True)
print('alte Deckung',[round(np.array(Image.open(q).convert('RGBA'))[y:y+1024,x:x+1024,3].mean()/255,2) for y,x in((0,0),(0,1024),(1024,0),(1024,1024))])
Image.fromarray(A.clip(0,255).astype('uint8')).save(TX+'laub.webp',quality=86,exact=True,method=6);Image.fromarray(B.clip(0,255).astype('uint8')).resize((1024,1024),Image.LANCZOS).save(TX+'laub_n.webp',quality=84)
b=Image.new('RGBA',(2048,2048),(150,165,185,255));b.alpha_composite(Image.open(TX+'laub.webp').convert('RGBA'));b=b.convert('RGB').resize((1000,1000));c=Image.new('RGB',(2000,1000));c.paste(b,(0,0));c.paste(Image.open(TX+'laub_n.webp').convert('RGB').resize((1000,1000)),(1000,0));c.save('/tmp/t/s.jpg')
