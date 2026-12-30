# Fenster, Türen und Dach als echte Modelle in Blender, gerendert als Bildtafeln (Farbe, Relief, Glasmaske)
import sys;sys.path.insert(0,'/home/claude/src/bl')
import bpy,bmesh,math,random,numpy as np,cv2
from mathutils import Vector
from PIL import Image
T_='/home/claude/sniper/assets/tex/'
def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1;s.view_settings.view_transform='Standard';return s
MT={}
def mat(c,r=.6,name=None):
    k=(tuple(c),r)
    m=MT.get(k)
    try:
        if m and m.name:return m
    except ReferenceError:pass
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Specular IOR Level'].default_value=.2;MT[k]=m;return m
def box(x0,x1,y0,y1,z0,z1,c,bev=.004,r=.6):
    """x rechts, y hoch, z nach außen"""
    me=bpy.data.meshes.new('b');b=bmesh.new();bmesh.ops.create_cube(b,size=1)
    for v in b.verts:v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),-((z0+z1)/2+v.co.y*(z1-z0)),(y0+y1)/2+v.co.z*(y1-y0)))
    if bev:bmesh.ops.bevel(b,geom=b.edges[:],offset=min(bev,abs(x1-x0)*.45,abs(y1-y0)*.45,abs(z1-z0)*.45),segments=2,affect='EDGES',profile=.6)
    b.to_mesh(me);b.free();o=bpy.data.objects.new('b',me);me.materials.append(mat(c,r));bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=False
    return o
def netz(V,F,c,r=.8,glatt=True):
    me=bpy.data.meshes.new('n');me.from_pydata(V,[],F);me.materials.append(mat(c,r) if not hasattr(c,'name') else c);o=bpy.data.objects.new('n',me);bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=glatt
    return o
def vorhang(x0,x1,y0,y1,z,c,falten=9,amp=.03,durch=.0,rng=random):
    n=falten*10;ph=[rng.uniform(-.6,.6) for _ in range(falten+2)];V=[];F=[]
    for j in range(9):
        t=j/8
        for i in range(n+1):
            u=i/n;k=u*falten;a=math.sin(k*2*math.pi+ph[int(k)]*(1-t)+t*.4)*amp*(.6+.5*t);V.append((x0+(x1-x0)*u+math.sin(k*4)*.004,-(z+a),y1+(y0-y1)*t))
            if i and j:p=j*(n+1)+i;F.append((p-n-2,p-n-1,p,p-1))
    m=mat(c,.95)
    if durch:
        m=bpy.data.materials.new('g');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);t=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=1-durch;L.new(t.outputs[0],mx.inputs[1]);L.new(b.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0])
    return netz(V,F,m)
WEISS=(.80,.80,.77);DICHT=(.02,.02,.02);RAUM=[(.55,.50,.42),(.50,.53,.50),(.60,.55,.46),(.42,.46,.52)]
def zimmer(w,h,rng,licht=.55):
    c=rng.choice(RAUM);d=2.6;box(-w*1.2,w*1.2,-1.1,h+.35,-d-.05,-d,c,0);box(-w*1.2-.05,-w*1.2,-1.1,h+.35,-d,-.16,c,0);box(w*1.2,w*1.2+.05,-1.1,h+.35,-d,-.16,c,0);box(-w*1.2,w*1.2,h+.35,h+.4,-d,-.16,(.7,.7,.66),0);box(-w*1.2,w*1.2,-1.15,-1.1,-d,-.16,(.20,.13,.08),0)
    x=rng.uniform(-.7,.2)*w;box(x,x+.8,-1.1,.75,-d,-d+.45,(.24,.15,.09),.01)
    for k in range(4):box(x+.05+k*.18,x+.19+k*.18,.77,.77+rng.uniform(.12,.3),-d+.05,-d+.3,(rng.random()*.5,rng.random()*.4,rng.random()*.4),.004)
    X=-x-.3;box(X-.28,X+.28,.55,1.0,-d+.01,-d+.04,(.5,.42,.28),.01);box(X-.24,X+.24,.59,.96,-d+.03,-d+.045,(.18+rng.random()*.3,.25,.3),0)
def rahmen(x0,x1,y0,y1,c=WEISS,b=.062,z0=-.07,z1=.0,griff=0,kipp=0):
    """ein Flügel mit profiliertem Rahmen, Dichtung und Griff"""
    O=[]
    for a in((x0,x0+b,y0,y1),(x1-b,x1,y0,y1),(x0+b*.98,x1-b*.98,y0,y0+b),(x0+b*.98,x1-b*.98,y1-b,y1)):O.append(box(*a,z0,z1,c,.007,.35))
    i=b
    for a in((x0+i,x0+i+.012,y0+i,y1-i),(x1-i-.012,x1-i,y0+i,y1-i),(x0+i,x1-i,y0+i,y0+i+.012),(x0+i,x1-i,y1-i-.012,y1-i)):O.append(box(*a,z0+.01,z1-.012,DICHT,.002))
    g=box(x0+i,x1-i,y0+i,y1-i,z0+.028,z0+.032,(1,1,1),0);g.name='GLAS';O.append(g)
    if griff:
        X=x1-b/2 if griff>0 else x0+b/2;Y=(y0+y1)/2;O.append(box(X-.014,X+.014,Y-.035,Y+.035,z1-.12,z1-.075,(.7,.7,.7),.004))
    if kipp:
        for o in O:
            for v in o.data.vertices:v.co.y+=(v.co.z-y0)*kipp
    return O
def blend(w,h,c=WEISS,b=.055):
    for a in((-w/2,-w/2+b,0,h),(w/2-b,w/2,0,h),(-w/2,w/2,0,b*.8),(-w/2,w/2,h-b,h)):box(*a,-.12,-.045,c,.006,.35)
def rolladen(w,h,t,c,rng,dz=.0):
    y=h;n=int(h*t/.047);dz=.022;box(-w/2+.02,w/2-.02,h-n*.047,h,.014,.018,tuple(x*.55 for x in c),0)
    box(-w/2,-w/2+.035,0,h,-.03,.035,(.62,.62,.6),.004);box(w/2-.035,w/2,0,h,-.03,.035,(.62,.62,.6),.004)
    for i in range(n):
        V=[];F=[];Y=h-(i+1)*.047
        P=[(0,.0),(.004,.007),(.014,.0125),(.024,.0135),(.034,.011),(.041,.004),(.043,-.002)]
        for a,z in P:V+=[(-w/2+.03,-(z+dz),Y+a),(w/2-.03,-(z+dz),Y+a)]
        for k in range(len(P)-1):F.append((2*k,2*k+1,2*k+3,2*k+2))
        f=rng.uniform(.95,1.03);netz(V,F,tuple(round(x*f,3) for x in c),.5)
    if t<.98:Y=h-n*.047;box(-w/2+.03,w/2-.03,Y-.03,Y+.004,-.012+dz,.018+dz,tuple(x*.8 for x in c),.003)
    else:box(-w/2+.03,w/2-.03,0,.03,-.012+dz,.018+dz,tuple(x*.8 for x in c),.003)
def pflanze(x,y,z,rng,s=.2):
    bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=s*.33,radius2=s*.45,depth=s*.75,location=(x,-z,y+s*.375));bpy.context.object.data.materials.append(mat((.42,.17,.09),.8));V=[];F=[]
    for i in range(46):
        a=rng.uniform(0,6.28);e=rng.uniform(.25,1.3);l=s*rng.uniform(.7,1.7);d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));q=d.cross(Vector((0,0,1))).normalized()*s*.13;p=Vector((x,-z,y+s*.7));m=p+d*l*.55+Vector((0,0,s*.12));e_=p+d*l-Vector((0,0,s*.16));k=len(V);V+=[p,m+q,e_,m-q];F.append((k,k+1,k+2,k+3))
    netz([tuple(v) for v in V],F,(.05,.13+rng.random()*.05,.03),.6,False)
def zwei(w,h,g=1,kipp=0,mitte=0):
    b=.055;blend(w,h);rahmen(-w/2+b-.015,mitte+.012,b*.8-.012,h-b+.012,griff=0);rahmen(mitte-.012,w/2-b+.015,b*.8-.012,h-b+.012,griff=0,kipp=kipp);box(mitte-.035,mitte+.035,b*.8,h-b,-.01,.012,WEISS,.008,.35)
def eins(w,h,kipp=0):
    b=.055;blend(w,h);rahmen(-w/2+b-.015,w/2-b+.015,b*.8-.012,h-b+.012,kipp=kipp)
def szene(k):
    rng=random.Random(k*7+3);w,h=1.35,1.36;S=[(.60,.60,.55),(.52,.50,.44),(.66,.66,.63)][k%3]
    if k in(12,13):w,h=1.9,2.2
    if k in(10,11):w,h=.85,1.36
    if k in(7,14):w,h=1.1,2.3
    if k!=7:zimmer(w,h,rng)
    if k==0:zwei(w,h);vorhang(-w/2,-w*.22,-.1,h,-.24,(.72,.68,.58),5,rng=rng);vorhang(w*.26,w/2,-.1,h,-.24,(.72,.68,.58),5,rng=rng)
    if k==1:zwei(w,h);vorhang(-w/2,-w*.30,-.1,h,-.25,(.66,.60,.50),4,rng=rng);box(-w/2,w/2,.0,.045,-.36,-.10,(.7,.7,.68),.006);pflanze(-.18,.045,-.2,rng,.24);pflanze(.30,.045,-.22,rng,.19)
    if k==2:zwei(w,h);vorhang(-w/2,w/2,.02,h,-.2,(.86,.86,.83),17,.018,durch=.32,rng=rng)
    if k==3:zwei(w,h);vorhang(-w/2,w/2,-.05,h,-.24,(.45,.27,.18),13,rng=rng);rolladen(w,h,.36,S,rng)
    if k==4:rolladen(w,h,1,S,rng)
    if k==6:zwei(w,h);rolladen(w,h,.70,S,rng);vorhang(-w/2,w/2,-.05,h,-.24,(.8,.8,.76),15,.018,durch=.2,rng=rng)
    if k==8:zwei(w,h,kipp=.09);vorhang(-w/2,w/2,.02,h,-.32,(.84,.84,.80),15,.018,durch=.4,rng=rng)
    if k==9:
        zwei(w,h)
        for i in range(24):y=h-.05-i*.052;box(-w/2+.05,w/2-.05,y,y+.004,-.19,-.145,(.75,.75,.72),0)
    if k==10:eins(w,h);vorhang(-w/2,w/2,h*.0,h*.62,-.18,(.85,.85,.82),9,.015,durch=.25,rng=rng);box(-w/2,w/2,.02,.05,-.3,-.12,(.7,.7,.68),.004);pflanze(.1,.05,-.14,rng,.15)
    if k==11:eins(w,h);rolladen(w,h,.5,S,rng)
    if k in(12,13):
        b=.055;blend(w,h);m=.12;rahmen(-w/2+b-.015,m,b*.8-.012,h-b+.012,b=.075);rahmen(m,w/2-b+.015,b*.8-.012,h-b+.012,b=.075)
        if k==12:vorhang(-w/2,-w*.28,-.1,h,-.24,(.60,.56,.48),5,rng=rng);vorhang(-w*.3,w/2,-.02,h,-.2,(.85,.85,.82),20,.018,durch=.42,rng=rng)
        else:rolladen(w,h,.28,S,rng);vorhang(w*.2,w/2,-.1,h,-.24,(.30,.36,.42),6,rng=rng)
    if k==5: # zerstört
        blend(w,h,(.42,.40,.36));box(-.035,.035,.05,h*.72,-.1,-.05,(.42,.40,.36),.006);rngs=rng
        for i in range(17):
            a=rng.uniform(0,6.28);x=max(-w/2+.06,min(w/2-.06,math.cos(a)*w));y=max(.05,min(h-.06,h/2+math.sin(a)*h));d=Vector((-x,h/2-y,0)).normalized();q=Vector((-d.y,d.x,0))*rng.uniform(.05,.16);l=rng.uniform(.10,.34);p=[(x+q.x,y+q.y),(x-q.x,y-q.y),(x+d.x*l,y+d.y*l)];o=netz([(a_,.07,b_) for a_,b_ in p],[(0,1,2)],(.30,.36,.37),.1,False);o.name='GLAS'
        for o in[o for o in bpy.data.objects if o.name.startswith('b')][:9]:o.data.materials[0]=mat((.045,.042,.038),.9)
    if k==7:
        H=(.13,.062,.03);box(-w/2,w/2,0,h,-.14,-.10,H,0)
        for a in((-w/2,-w/2+.07,0,h),(w/2-.07,w/2,0,h),(-w/2,w/2,h-.07,h)):box(*a,-.12,-.02,(.10,.048,.024),.008,.45)
        n=8
        for i in range(n):
            x0=-w/2+.075+i*(w-.15)/n;f=rng.uniform(.8,1.15);box(x0+.002,x0+(w-.15)/n-.002,.03,h-.075,-.10,-.065,tuple(c*f for c in H),.005,.4)
        box(-.22,.22,1.12,1.98,-.075,-.045,(.09,.043,.02),.008,.4);g=box(-.17,.17,1.17,1.93,-.05,-.044,(.28,.30,.28),0);g.name='GLAS'
        for i in range(3):box(-.17,.17,1.36+i*.19,1.375+i*.19,-.05,-.036,(.09,.043,.02),.003)
        box(w/2-.19,w/2-.13,.92,1.18,-.07,-.052,(.55,.53,.48),.006,.3);box(w/2-.27,w/2-.145,1.06,1.082,-.03,-.008,(.6,.58,.53),.008,.25);box(-w/2+.07,w/2-.07,.02,.22,-.07,-.058,(.35,.33,.29),.003,.35);box(-.13,.13,.98,1.03,-.07,-.055,(.5,.48,.43),.004,.3)
    if k==14:
        A=(.62,.62,.62)
        for a in((-w/2,-w/2+.055,0,h),(w/2-.055,w/2,0,h),(-w/2,w/2,h-.055,h)):box(*a,-.12,-.03,A,.005,.3)
        rahmen(-w/2+.05,w/2-.05,.02,h-.05,A,.095,-.09,-.03);box(-w/2+.14,w/2-.14,.80,.88,-.085,-.035,A,.005,.3);box(w/2-.115,w/2-.085,.85,1.75,-.02,.012,(.85,.85,.85),.012,.2)
        for y in(.95,1.65):box(w/2-.11,w/2-.09,y-.012,y+.012,-.04,.0,(.7,.7,.7),.004)
        for i in range(8):box(-w/2+.16,w/2-.16,-.02+.0*i,.0,-.6-i*.3,-.35-i*.3,(.4,.4,.38),0)
    if k==15: # Kellerfenster mit Gitter
        w,h=.9,.5;eins(w,h)
        for i in range(8):x=-w/2+.05+i*(w-.1)/7;box(x-.006,x+.006,0,h,.0,.012,(.10,.10,.10),.003,.5)
        for y in(.12,.38):box(-w/2,w/2,y-.008,y+.008,-.002,.012,(.10,.10,.10),.003,.5)
    return w,h
def aufnahme(w,h,n=512,cx=0):
    s=bpy.context.scene;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(w,h);c.sensor_fit='HORIZONTAL';c.ortho_scale=w;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=(cx,-6,h/2);o.rotation_euler=(math.pi/2,0,0);s.camera=o;s.render.resolution_x=n;s.render.resolution_y=n;s.render.pixel_aspect_x=1;s.render.pixel_aspect_y=1
    # anisotrop: Höhe auf Breite stauchen über Pixelseitenverhältnis
    if h>w:s.render.pixel_aspect_y=h/w
    else:s.render.pixel_aspect_x=w/h;c.ortho_scale=w
    G=[q for q in bpy.data.objects if q.name.startswith('GLAS')];out={}
    def r(name,sm,vt,filt=1.5):
        s.cycles.samples=sm;s.view_settings.view_transform=vt;s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=filt;s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8';s.render.filepath='/tmp/t/r.png';bpy.ops.render.render(write_still=True);out[name]=np.array(Image.open('/tmp/t/r.png').convert('RGB')).astype(float)/255
    for g in G:g.hide_render=True
    s.cycles.use_denoising=True;r('farbe',48,'Standard')
    for g in G:g.hide_render=False
    s.cycles.use_denoising=False;m=bpy.data.materials.new('ov');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();e=N.new('ShaderNodeEmission');u=N.new('ShaderNodeOutputMaterial');L.new(e.outputs[0],u.inputs[0]);ge=N.new('ShaderNodeNewGeometry');vm=N.new('ShaderNodeVectorTransform');vm.vector_type='NORMAL';vm.convert_from='WORLD';vm.convert_to='CAMERA';L.new(ge.outputs['Normal'],vm.inputs[0]);ma=N.new('ShaderNodeVectorMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=(.5,.5,-.5);ma.inputs[2].default_value=(.5,.5,.5);L.new(vm.outputs[0],ma.inputs[0]);L.new(ma.outputs[0],e.inputs[0]);s.view_layers[0].material_override=m;bg=s.world.node_tree.nodes['Background'].inputs[1].default_value;r('norm',12,'Raw')
    s.view_layers[0].material_override=None;s.world.node_tree.nodes['Background'].inputs[1].default_value=0;we=bpy.data.materials.new('we');we.use_nodes=True;we.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1);we.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1;sw=bpy.data.materials.new('sw');sw.use_nodes=True;sw.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1);sw.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
    for q in bpy.data.objects:
        if q.type=='MESH':
            q.data.materials.clear();q.data.materials.append(we if q.name.startswith('GLAS') else sw)
    r('glas',8,'Raw');s.world.node_tree.nodes['Background'].inputs[1].default_value=bg;return out
def dach():
    # Falzziegel 6 x 4 auf 1,82 m, kachelbar
    leer();P=1/.55;c,r=6,4;tw,th=P/c,P/r;rng=random.Random(8);col={(i,j):(rng.uniform(.72,1.18),rng.uniform(-1,1),rng.uniform(-.010,.010),rng.uniform(-.006,.006)) for i in range(c) for j in range(r)}
    for j in range(-1,r+2):
        for i in range(-1,c+1):
            f,g,k,dz=col[(i%c,j%r)];V=[];F=[];nx,ny=22,8;C=(max(.02,.36*f+.02*g),max(.02,.105*f-.008*g),.045*f)
            for b in range(ny+1):
                for a in range(nx+1):
                    u=a/nx;v=b/ny;x=(i+u*1.035-.017)*tw;y=(j+v*1.12-.10)*th;s=.020*math.exp(-((u-.20)/.13)**2)+.030*math.exp(-((u-.80)/.17)**2)-.006*math.exp(-((u-.5)/.12)**2);z=s+.030*(1-v)+dz+k*(u-.5)+(-.006 if b==0 else 0)-(.005 if a in(0,nx) else 0);V.append((x-P/2,-z,y-0))
                    if a and b:p=b*(nx+1)+a;F.append((p-nx-2,p-nx-1,p,p-1))
            q=len(V)
            for a in range(nx+1):x,mz,y=V[a];V.append((x,mz+.028,y))
            for a in range(nx):F.append((a,q+a,q+a+1,a+1))
            netz(V,F,C,.8)
    A=aufnahme(P,P,1024);A['farbe']=np.array(A['farbe']);np.savez_compressed('dach.npz',**A)
if __name__=='__main__':
    if 'dach' in sys.argv:dach()
    if 'fenster' in sys.argv or len(sys.argv)<2:
        n=512;F=np.zeros((4*n,4*n,3));N=F.copy();G=F.copy()
        W=[int(q) for q in sys.argv if q.isdigit()] or range(16)
        if len(W)<16:d=np.load('fenster.npz');F,N,G=d['F'],d['N'],d['G']
        for k in W:
            leer();w,h=szene(k);a=aufnahme(w,h,n);y,x=k//4*n,k%4*n;F[y:y+n,x:x+n]=a['farbe'];N[y:y+n,x:x+n]=a['norm'];G[y:y+n,x:x+n]=a['glas'];print('Fenster',k,flush=True)
        np.savez_compressed('fenster.npz',F=F,N=N,G=G)
