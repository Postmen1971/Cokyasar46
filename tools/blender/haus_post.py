import numpy as np,cv2
from PIL import Image
T='/home/claude/sniper/assets/tex/';d=np.load('fenster.npz');F,N,G=d['F'],d['N'],d['G'][...,0]
rng=np.random.default_rng(3);n=2048;ns=lambda s:cv2.GaussianBlur(rng.standard_normal((n,n)).astype('f4'),(0,0),s)*s*3.5
lin=np.where(F<=.04045,F/12.92,((F+.055)/1.055)**2.4);g=cv2.GaussianBlur((G>.5).astype('f4'),(0,0),.6)[...,None]
lum=lin.mean(-1,keepdims=True);inn=(lum+(lin-lum)*.62)*.34;lin=lin*(1-g)+inn*g
rah=1-g;sch=np.clip(.5+ns(30)*.4+ns(4)*.15,0,1)[...,None];lin=lin*(1-rah*(.10+.16*sch));lin*=(1+ns(.8)*.012)[...,None]
s=np.where(lin<=.0031308,lin*12.92,1.055*np.clip(lin,1e-6,None)**(1/2.4)-.055)
A=np.dstack([s*255,128+np.where(G>.5,127,0)]).clip(0,255).astype('uint8');Image.fromarray(A).save(T+'fenster.webp',quality=88,exact=True,method=6)
N=cv2.resize(N,(1024,1024),interpolation=cv2.INTER_AREA);Image.fromarray((N*255).round().clip(0,255).astype('uint8')).save(T+'fenster_n.webp',quality=88,method=6)
d=np.load('dach.npz');F,N=d['farbe'],d['norm'];n=1024
def kn(s):
    a=rng.standard_normal((n,n)).astype('f4');a=np.pad(a,int(s*4)+1,mode='wrap');a=cv2.GaussianBlur(a,(0,0),s);k=int(s*4)+1;return a[k:-k,k:-k]*s*3.5
v0=N*2-1;F=F*(np.clip(v0[...,2:],.2,1)**1.1)*(1-.22*np.clip(v0[...,:1],0,1));mo=.75*np.clip(kn(38)*1.1+kn(7)*.55-.62,0,1)[...,None];st=np.clip(kn(60)*.6+.5,0,1)[...,None];F=F*(1+kn(1.1)*.05+kn(3)*.03)[...,None];F=F*(1-.16*st)+np.array([.36,.33,.29])*.16*st;F=F*(1-.55*mo)+np.array([.30,.31,.22])*.55*mo
Image.fromarray((F*255).clip(0,255).astype('uint8')).save(T+'dach.webp',quality=88,method=6);v=N*2-1;h=np.dstack([kn(1.4)*.05,kn(1.4)*.05,np.zeros((n,n))]);v=v+h;v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).clip(0,255).astype('uint8')).save(T+'dach_n.webp',quality=88,method=6)
# Schmutzfahnen: links Sockelschmutz (u 0..0.5), rechts Ablauf unter Fensterbänken
w,h=512,512;yy,xx=np.mgrid[0:h,0:w]/512;r2=np.random.default_rng(9);z=lambda sx,sy:cv2.GaussianBlur(r2.standard_normal((h,w)).astype('f4'),(0,0),sigmaX=sx,sigmaY=sy);nz=lambda a:(a-a.min())/(a.max()-a.min())
a1=np.clip((yy-.25)/.75,0,1)**2.2*(.35+.9*nz(z(14,7)))+.30*np.clip((yy-.8)/.2,0,1);st=nz(z(3.5,60));u=(xx-.5)*2;a2=np.clip(1-yy*1.05,0,1)**1.3*np.clip((st-.42)*2.6,0,1)*np.clip((1-np.abs(u*1.0-.5+0)*2)*6,0,1)*.9
al=np.where(xx<.5,a1*.75,a2);Image.fromarray(np.dstack([np.full((h,w),62),np.full((h,w),56),np.full((h,w),44),(al*255).clip(0,255)]).astype('uint8')).save(T+'fahne.webp',quality=80,exact=True)
b=np.hstack([cv2.resize(np.array(Image.open(T+f+'.webp').convert('RGB'))[...,::-1],(700,700)) for f in('fenster','dach','dach_n')]);cv2.imwrite('/tmp/t/s.jpg',b)
