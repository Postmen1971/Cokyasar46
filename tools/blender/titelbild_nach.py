from PIL import Image,ImageFilter,ImageDraw
import numpy as np,random,math
random.seed(7);rng=np.random.default_rng(3);im=Image.open('/tmp/t/cover_gross.png').convert('RGB');W,H=im.size;a=np.asarray(im).astype('f4')/255
gl=np.asarray(Image.fromarray((np.clip(a-.62,0,1)*255*1.6).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(34))).astype('f4')/255;a=1-(1-a)*(1-gl*.55)
f=Image.new('RGB',(W,H));d=ImageDraw.Draw(f)
for i in range(170):
    x,y=random.random()*W,random.random()**.8*H;r=random.choice([1,1,1,2,2,3]);l=random.uniform(2,10)*r;w=random.uniform(-1.1,-.3);c=random.choice([(255,150,50),(255,110,30),(255,200,110)]);k=random.uniform(.35,1);d.line([x,y,x+l*math.cos(w),y+l*math.sin(w)],fill=tuple(int(q*k) for q in c),width=r)
s=np.asarray(f).astype('f4')/255;s2=np.asarray(f.filter(ImageFilter.GaussianBlur(5))).astype('f4')/255;a=1-(1-a)*(1-s)*(1-s2*.9)
l=a@np.array([.2126,.7152,.0722]);a=a*(1-.10)+l[...,None]*.10;sh=np.clip(1-l*2.2,0,1)[...,None];a=a*(1-sh*.12)+np.array([.03,.075,.10])*sh*.35+0;a=a+(a*a*(3-2*a)-a)*.38
y,x=np.mgrid[0:H,0:W];v=np.hypot((x/W-.55)*1.0,(y/H-.5)*1.05);a*=(1-.55*np.clip((v-.32)/.5,0,1)**1.5)[...,None];a+=(rng.random((H,W))-.5)[...,None]*.028
o=Image.fromarray((a.clip(0,1)*255).astype('uint8'));o=o.filter(ImageFilter.UnsharpMask(1.4,70,2));o.save('/tmp/t/cover_fertig.png');o.save('/home/claude/sniper/assets/cover.webp',quality=80,method=6)
# Symbol: Kopf des Helden
import sys
cx,cy,r=(float(v) for v in(sys.argv[1:4] or (.742,.21,.17)));q=o.crop((int(cx*W-r*H),int(cy*H-r*H),int(cx*W+r*H),int(cy*H+r*H)))
for n,z in(('icon-180',180),('icon-192',192),('icon-512',512)):q.resize((z,z),Image.LANCZOS).save(f'/home/claude/sniper/assets/{n}.png')
