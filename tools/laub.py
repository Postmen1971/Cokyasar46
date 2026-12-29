import numpy as np,random
from PIL import Image,ImageEnhance
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as dt
P='package/src/lib/assets/';O='/home/claude/sniper/assets/tex/';random.seed(4)
def L(n):
    a=Image.open(P+f'leaves/{n}_color.png').convert('RGBA');return a.crop(a.getbbox())
oak,ash,asp,pine=map(L,['oak','ash','aspen','pine'])
def col(im,sat,br,tint=(1,1,1)):
    a=np.asarray(im).astype(float);l=a[...,:3].mean(-1,keepdims=True);a[...,:3]=np.clip((l+(a[...,:3]-l)*sat)*br*np.array(tint),0,255);return Image.fromarray(a.astype('uint8'),'RGBA')
def paste(T,im,x,y,s,ang,br,cut=0):
    w,h=im.size
    if cut:im=im.crop((0,0,w,int(h*cut)));h=im.size[1]
    k=s/h;im=im.resize((max(1,int(w*k)),int(s)),Image.LANCZOS)
    c=Image.new('RGBA',(int(s*2.2),)*2);m=c.size[0]//2;c.paste(im,(m-im.size[0]//2,m-int(s)));c=c.rotate(ang,Image.BICUBIC);T.alpha_composite(col(c,1,br),(int(x-m),int(y-m))) if x-m>=0 and y-m>=0 else T.paste(Image.alpha_composite(T.crop((int(x-m),int(y-m),int(x-m)+c.size[0],int(y-m)+c.size[1])),col(c,1,br)),(int(x-m),int(y-m)))
def cluster(srcs,n=34,S=1024,sc=.36):
    T=Image.new('RGBA',(S*2,S*2));
    for i in range(n):
        f=i/n;a=random.uniform(0,360);r=(1-f)**.5*S*.27*random.uniform(.45,1);th=np.radians(a);x=S-np.sin(th)*r;y=S-np.cos(th)*r;paste(T,random.choice(srcs),x,y,S*sc*random.uniform(.75,1.15),a+random.uniform(-45,45),.5+.55*f+random.uniform(-.06,.06),.8)
    return T.crop((S//2,S//2,S//2+S,S//2+S))
def fir(S=1024):
    T=Image.new('RGBA',(S*2,S*2));B=pine;x=S;
    for lay,br in((0,.6),(1,1)):
        for i in range(8):
            t=i/8;y=S*1.47-t*S*.86;l=S*(.40*(1-t)**.75+.09)
            for s in(-1,1):paste(T,B,x+s*4,y+random.uniform(-14,14),l*random.uniform(.8,1.1),s*-random.uniform(38,60),br*random.uniform(.9,1.08))
        paste(T,B,x,S*.72,S*.22,random.uniform(-8,8),br)
    return T.crop((S//2,S//2,S//2+S,S//2+S))
g1=col(oak,.66,1.0,(.94,.96,.80));g2=col(ash,.66,1.1,(.95,.97,.78));g3=col(asp,.6,.8,(.68,.97,.62))
A=Image.new('RGBA',(2048,2048));A.paste(cluster([g1,g1,g2],26,sc=.30),(0,0));A.paste(cluster([g3,g2,g2],26,sc=.29),(1024,0));A.paste(col(fir(),.72,1.0,(.86,.96,.88)),(0,1024));A.paste(cluster([g2,g3],40,sc=.21),(1024,1024))
a=np.asarray(A).astype(float);al=a[...,3]/255
# Rand weiterziehen, damit keine hellen Säume entstehen
_,ix=dt(al<.5,return_indices=True);rgb=a[...,:3][ix[0],ix[1]];rgb=np.where((al>.5)[...,None],a[...,:3],rgb*.92)
Image.fromarray(np.dstack([rgb,al*255]).clip(0,255).astype('uint8'),'RGBA').save(O+'laub.webp',quality=86,exact=True)
h=gf(rgb.mean(-1),1.5)*.05;gy,gx=np.gradient(h);n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=-1,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype('uint8')).resize((1024,1024)).save(O+'laub_n.webp',quality=84)
for s,d in(('oak','rinde'),('birch','birke')):
    Image.open(P+f'bark/{s}_color_1k.jpg').convert('RGB').resize((512,512)).save(O+d+'.webp',quality=84);Image.open(P+f'bark/{s}_normal_1k.jpg').convert('RGB').resize((512,512)).save(O+d+'_n.webp',quality=84)
b=Image.new('RGBA',(1400,1400),(150,165,185,255));b.alpha_composite(Image.open(O+'laub.webp').convert('RGBA').resize((1400,1400)));b.convert('RGB').save('/tmp/t/s.png')
