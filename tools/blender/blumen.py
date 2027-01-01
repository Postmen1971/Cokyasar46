# Blumen für Fensterkästen, Beete und blühende Büsche: in Blender gebaut und als Bildkarte aufgenommen
from edel import *
import random
R=random.Random(4);leer();s=bpy.context.scene;s.render.film_transparent=True;s.cycles.samples=40;s.view_settings.view_transform='Standard';s.cycles.use_denoising=False
w=s.world;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.85,.93,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
def mat(n,c,c2=None,tr=.35,ro=.5):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=ro;oi=N.new('ShaderNodeObjectInfo');x=N.new('ShaderNodeMix');x.data_type='RGBA';L.new(oi.outputs['Random'],x.inputs[0]);x.inputs[6].default_value=(*c,1);x.inputs[7].default_value=(*(c2 or [k*.7 for k in c]),1);L.new(x.outputs[2],b.inputs['Base Color'])
    t=N.new('ShaderNodeBsdfTranslucent');L.new(x.outputs[2],t.inputs[0]);mi=N.new('ShaderNodeMixShader');mi.inputs[0].default_value=tr;L.new(b.outputs[0],mi.inputs[1]);L.new(t.outputs[0],mi.inputs[2]);L.new(mi.outputs[0],N['Material Output'].inputs[0]);return m
def blatt(n,l,b,bie,m,zack=0,seg=6):
    V=[];F=[]
    for i in range(seg+1):
        t=i/seg;wd=b*math.sin(math.pi*min(1,t*.93+.05))**.75*(1+zack*(i%2));z=-bie*t*t*l;V+=[(-wd,t*l,z+wd*.25),(0,t*l,z),(wd,t*l,z+wd*.25)]
    for i in range(seg):
        for j in(0,1):A=i*3+j;F.append((A,A+1,A+4,A+3))
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return me
def bluete(n,k,l,b,auf,m,mm=None,rm=.0):
    """k Blütenblätter im Kreis, auf = Öffnung nach oben"""
    V=[];F=[];M=[]
    for i in range(k):
        a=i/k*6.283+R.uniform(-.06,.06);c,d=math.cos(a),math.sin(a);o=len(V)
        for t,wd in((0,.25),(.45,1),(.85,.85),(1,.3)):
            r=l*t;z=auf*l*t**1.5
            for q in(-1,0,1):x=r;y=q*wd*b;V.append((c*x-d*y,d*x+c*y,z+abs(q)*b*.3))
        for u in range(3):
            for j in(0,1):A=o+u*3+j;F.append((A,A+1,A+4,A+3));M.append(0)
    if mm:
        o=len(V);V.append((0,0,rm*.8))
        for i in range(10):V.append((math.cos(i*.628)*rm,math.sin(i*.628)*rm,rm*.25))
        for i in range(10):F.append((o,o+1+i,o+1+(i+1)%10));M.append(1)
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m)
    if mm:me.materials.append(mm)
    for p,q in zip(me.polygons,M):p.material_index=q;p.use_smooth=True
    return me
alle=[]
def setze(me,p,rich,sc=1,dreh=None):
    o=bpy.data.objects.new('o',me);s.collection.objects.link(o);q=Vector(rich).to_track_quat('Z','Y');o.rotation_mode='QUATERNION';from mathutils import Quaternion
    o.rotation_quaternion=q@Quaternion((0,0,1),dreh if dreh is not None else R.uniform(0,6.28));o.location=p;o.scale=(sc,)*3;alle.append(o);return o
def stiel(a,b,r,m):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;sp=c.splines.new('POLY');sp.points.add(3);a=Vector(a);b=Vector(b)
    for i in range(4):t=i/3;p=a.lerp(b,t);p.x+=math.sin(t*3)*.01;sp.points[i].co=(*p,1)
    c.materials.append(m);o=bpy.data.objects.new('s',c);s.collection.objects.link(o);alle.append(o)
g1=mat('gruen',(.055,.17,.025),(.13,.30,.05),.4,.45);g2=mat('grau',(.16,.24,.14),(.22,.32,.19),.4);g3=mat('dunkel',(.02,.085,.02),(.05,.16,.03),.3,.35);gelb=mat('gelb',(.85,.50,.02),(.55,.28,.02),.1);br=mat('braun',(.07,.03,.01),(.12,.05,.02),.05)
def F_(n,c,c2=None):return mat(n,c,c2,.45,.45)
rot,pink,weiss,lila,blau,rosa,ora,son=[F_(*a) for a in(('rot',(.80,.02,.03),(.95,.08,.05)),('pink',(.90,.10,.35),(.95,.32,.52)),('weiss',(.92,.92,.88),(.85,.87,.80)),('lila',(.30,.05,.62),(.50,.12,.75)),('blau',(.20,.30,.85),(.45,.42,.92)),('rosa',(.92,.50,.62),(.95,.68,.74)),('ora',(.95,.30,.03),(.98,.55,.08)),('son',(.98,.62,.02),(.95,.48,.01)))]
bl_r=blatt('bl',.085,.040,.5,g1,.12);bl_d=blatt('bd',.075,.026,.3,g3);bl_g=blatt('bg',.16,.008,.6,g2);bl_h=blatt('bh',.15,.055,.4,g1,.1);gras=blatt('gr',.55,.008,.7,g1,0,9)
def dolde(p,n,r,fl,sc,rich=(0,0,1)):
    d=Vector(rich).normalized()
    for i in range(n):
        u=1-2*(i+.5)/n*.72;a=i*2.39996;q=math.sqrt(max(0,1-u*u));v=Vector((q*math.cos(a),q*math.sin(a),u));v=d.to_track_quat('Z','Y')@v;setze(fl,Vector(p)+v*r,v+Vector((R.uniform(-.2,.2),)*3),sc*R.uniform(.85,1.1))
def laub(n,me,bx,by,bz,off,sc=(.8,1.3),hang=0):
    for i in range(n):
        p=Vector((R.uniform(-bx,bx),R.uniform(-by,by),R.uniform(-1,1)*bz+off));v=Vector((p.x*.6/max(bx,.01)+R.uniform(-.7,.7),-R.uniform(.2,1.3),R.uniform(-.3,1)-hang));setze(me,p,v,R.uniform(*sc))
def leeren():
    for o in alle:bpy.data.objects.remove(o)
    alle.clear()
l=bpy.data.lights.new('s','SUN');l.energy=3.0;l.angle=.12;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.75,.35,.25);s.collection.objects.link(lo)
c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;co.rotation_euler=(math.pi/2-.10,0,0)
def auf(i,br_,mz,px=512):
    c.ortho_scale=br_;co.location=(0,-6,mz+.6);s.render.resolution_x=s.render.resolution_y=px;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=f'/tmp/t/bl{i}.png';bpy.ops.render.render(write_still=True);leeren();print('blume',i)
def kasten(i,farben,hang):
    b5=[bluete('f%d'%k,5,.022,.011,.25,m,gelb,.004) for k,m in enumerate(farben)]
    laub(430,bl_r,.5,.10,.11,.02,(.6,1.15),.2)
    for k in range(64 if not hang else 84):
        x=R.uniform(-.48,.48);z=R.uniform(.02,.24) if not hang else R.uniform(-.24,.20);y=-.10-R.uniform(0,.07);stiel((x*.9,0,-.05),(x,y,z),.0022,g1);dolde((x,y,z),17,.034,b5[k%len(b5)],R.uniform(.9,1.25),(R.uniform(-.3,.3),-1,.8))
    auf(i,1.06,0)
kasten(0,[rot],0);kasten(1,[pink,weiss,rosa],0)
# hängende Petunien
pe=[bluete('pe%d'%k,5,.040,.030,.35,m,gelb,.006) for k,m in enumerate((lila,pink,weiss))];laub(560,bl_r,.49,.10,.22,-.10,(.5,.9),.9)
for k in range(150):x=R.uniform(-.48,.48);z=.16-abs(R.gauss(0,.24));z=max(z,-.40);setze(pe[(0,0,0,1,2)[k%5]],(x,-.13-R.uniform(0,.06),z),(R.uniform(-.5,.5),-1,R.uniform(-.2,.7)),R.uniform(.75,1.15))
auf(2,1.06,-.12)
# Staudenbeet gemischt
ma=bluete('ma',14,.050,.010,.05,weiss,gelb,.016);ec=bluete('ec',13,.055,.013,-.35,pink,br,.020);mo=bluete('mo',6,.055,.035,.5,rot,br,.010);ta=bluete('ta',16,.032,.016,.6,ora,ora,.012);lv=bluete('lv',5,.012,.006,.6,lila)
def halm(x,h,y=0):x2=x+R.uniform(-.06,.06);stiel((x,y,0),(x2,y-.03,h),.0035,g1);return(x2,y-.03,h)
def lavendel(x,h,y=0):
    p=halm(x,h,y)
    for j in range(15):a=j*2.4;z=p[2]-j*.009;setze(lv,(p[0]+math.cos(a)*.007,p[1]+math.sin(a)*.007,z),(math.cos(a),math.sin(a)-.3,.6),1.0)
for k in range(150):x=R.uniform(-.5,.5);setze(gras,(x,R.uniform(-.05,.15),0),(R.uniform(-.25,.25),-1,.0),R.uniform(.5,.95),0).rotation_euler
laub(360,bl_h,.48,.10,.12,.12,(.5,1.0))
for k in range(84):
    x=R.uniform(-.47,.47);y=R.uniform(-.16,.05);a=k%7
    if a<2:setze(ma,halm(x,R.uniform(.30,.56),y),(R.uniform(-.4,.4),-1,.7),R.uniform(.8,1.1))
    elif a==2:setze(ec,halm(x,R.uniform(.42,.74),y),(R.uniform(-.3,.3),-.7,1),R.uniform(.8,1.15))
    elif a==3:setze(mo,halm(x,R.uniform(.34,.62),y),(R.uniform(-.4,.4),-1,.5),R.uniform(.8,1.1))
    elif a==4:setze(ta,halm(x,R.uniform(.16,.28),-.16),(R.uniform(-.4,.4),-1,.8),1.1)
    else:lavendel(x,R.uniform(.38,.66),y)
auf(3,1.06,.45)
def strauch(i,farben,n,rb,fl,dol=0,lf=bl_h):
    for k in range(1500):
        u=R.uniform(-.25,1);a=R.uniform(0,6.28);q=math.sqrt(1-u*u)*(.92+.12*math.sin(a*3));r=R.uniform(.72,1.0);p=Vector((q*math.cos(a)*.47*r,q*math.sin(a)*.42*r-.0,.34+u*.44*r));
        if p.z<.02 or p.y>.12:continue
        v=Vector((p.x,p.y*1.2-.1,p.z-.25))+Vector((R.uniform(-.25,.25),R.uniform(-.3,.1),R.uniform(-.2,.4)));setze(lf,p,v,R.uniform(.5,1.0))
    for k in range(n):
        u=R.uniform(-.1,.97);a=R.uniform(-3.0,-.14);q=math.sqrt(1-u*u);p=Vector((q*math.cos(a)*.47,q*math.sin(a)*.44,.34+u*.45))
        if p.z<.07:continue
        v=Vector((p.x,p.y-.2,p.z-.2))
        if dol:dolde(p,34,rb,fl[k%len(fl)],1.15,v)
        else:
            for e,(sc,_) in enumerate(((1,0),(.72,0),(.45,0))):setze(fl[k%len(fl)+e*0],p+v.normalized()*.008*e,v,sc*R.uniform(.9,1.1))
    auf(i,1.06,.42)
ro=[bluete('ro%d'%k,7,.042,.030,.45,m) for k,m in enumerate((rot,pink,rot))];strauch(4,None,58,0,ro,0,bl_d)
hy=[bluete('hy%d'%k,4,.020,.014,.15,m) for k,m in enumerate((blau,rosa,lila))];strauch(5,None,26,.066,hy,1)
# Lavendel
for k in range(260):setze(bl_g,(R.uniform(-.48,.48),R.uniform(-.1,.1),R.uniform(0,.24)),(R.uniform(-.6,.6),-1,R.uniform(-.1,.4)),R.uniform(.7,1.2),R.uniform(-.5,.5))
for k in range(150):lavendel(R.uniform(-.48,.48),R.uniform(.34,.60),R.uniform(-.15,.1))
auf(6,1.06,.45)
# Sonnenblumen und hohe Stauden
su=bluete('su',20,.085,.014,.12,son,br,.045)
for k in range(16):
    x=-.45+k/15*.9+R.uniform(-.03,.03);p=halm(x,R.uniform(.50,.90),R.uniform(-.1,.1));setze(su,p,(R.uniform(-.5,.5),-1,.25),R.uniform(.8,1.05))
    for j in range(5):z=p[2]*(.25+j*.14);setze(bl_h,(x,p[1],z),(R.uniform(-1,1),-1,.2),R.uniform(.8,1.3))
laub(260,bl_h,.48,.08,.14,.14,(.6,1.1))
for k in range(26):setze(ma,halm(R.uniform(-.47,.47),R.uniform(.2,.4),-.15),(R.uniform(-.4,.4),-1,.7),1)
auf(7,1.06,.45)
from PIL import Image
A=np.zeros((1024,2048,4),'f4')
for i in range(8):
    a=np.asarray(Image.open(f'/tmp/t/bl{i}.png')).astype('f4')/255;al=a[...,3:];rgb=a[...,:3]
    # Farbe über den Rand hinaus ziehen, sonst entstehen dunkle Säume
    k=(al>.5).astype('f4');f=rgb*k;ww=k.copy()
    for r in(3,7,15,31,63):b=cv2.blur(f,(r,r));v=cv2.blur(ww[...,0],(r,r))[...,None];n=(ww<.5)&(v>.01);f=np.where(n,b/np.maximum(v,1e-4),f);ww=np.where(n,1,ww)
    A[(i//4)*512:(i//4)*512+512,(i%4)*512:(i%4)*512+512]=np.concatenate([f,al],-1)
Image.fromarray((A*255).clip(0,255).astype('uint8')).save(TX if False else '/home/claude/sniper/assets/tex/blumen.webp',quality=86,method=6,exact=True)
B=A[...,:3]*A[...,3:]+np.array([.55,.6,.65])*(1-A[...,3:]);Image.fromarray((B*255).clip(0,255).astype('uint8')).save('/tmp/t/blumen.jpg')
