import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as gf,zoom
O='/home/claude/sniper/assets/tex/';R=np.random.default_rng(5)
def noise(n,s):return gf(R.standard_normal((n,n)),s,mode='wrap')*s*3.5
def nrm(h,k,n,sz):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;v=np.dstack([-gx,gy,np.ones_like(h)]);v/=np.linalg.norm(v,axis=-1,keepdims=True);Image.fromarray(((v*.5+.5)*255).astype('uint8')).resize((sz,sz),Image.LANCZOS).save(O+n+'_n.webp',quality=90)
def sv(a,n,q=86):Image.fromarray(a.clip(0,255).astype('uint8')).save(O+n+'.webp',quality=q,exact=True)
n=1024;Y,X=np.mgrid[0:n,0:n]/n
# Dachziegel 6 x 4
c,r=6,4;row=np.floor(Y*r);v=(Y*r)%1;u=(X*c)%1;col=np.floor(X*c)
h=.32*np.sin(u*np.pi*2-.6)+.12*np.sin(u*np.pi*4)+.55*v;h=np.where(v<.05,h-.5*(1-v/.05),h);idr=R.random((r,c))[row.astype(int),col.astype(int)];id2=R.random((r,c))[row.astype(int),col.astype(int)]
h+=idr*.12+noise(n,2)*.02;hh=gf(h,1.2,mode='wrap')
base=np.array([142,74,52])[None,None]*(.78+.34*idr[...,None])+np.array([14,-4,-10])*(id2[...,None]-.5)*2
sh=np.clip(.62+.38*np.clip(v/.16,0,1),0,1)*(.86+.18*np.sin(u*np.pi*2-.6));mo=np.clip(noise(n,40)*1.2+noise(n,5)*.5-.2,0,1)
a=base*sh[...,None]*(1+noise(n,1.2)*.05)[...,None];a=a*(1-.5*mo[...,None])+np.array([92,92,72])*.5*mo[...,None];sv(a,'dach');nrm(hh,5,'dach',1024)
# Rauputz
g=noise(n,1.6)*.6+noise(n,3.5)*.7;h=np.maximum(g,-.4);d=noise(n,60);a=np.array([226,221,208])[None,None]*(.93+.05*gf(h,1)+.035*d+.02*noise(n,.8))[...,None];sv(a,'fein');nrm(gf(h,.8,mode='wrap'),1.6,'fein',512)
# Gehwegplatten
c=6;u=(X*c)%1;off=(np.floor(X*c)%2)*.5;v=(Y*c+off)%1;e=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v));j=np.clip(e/.03,0,1);iy=(np.floor(Y*c+off)%c).astype(int);ix=np.floor(X*c).astype(int);t=R.random((c,c))[iy,ix];a=np.array([150,147,140])[None,None]*((.82+.2*t)*(1+noise(n,1.2)*.06+noise(n,30)*.06))[...,None];a=a*(.42+.58*j)[...,None]+np.array([60,68,42])*.35*(1-j)[...,None];sv(a,'gehweg');nrm(gf(j*.6+t*.12+noise(n,1.5)*.03,1),4,'gehweg',512)
# Fensteratlas 4x2, Alpha = Glas
W,H=512,512;A=np.zeros((1024,2048,4),float);HH=np.zeros((1024,2048))
def win(kind,s):
    im=Image.new('RGB',(W,H),(28,30,30));d=ImageDraw.Draw(im);gl=Image.new('L',(W,H),255);gd=ImageDraw.Draw(gl);q=np.random.default_rng(s)
    # Raum dahinter
    for y in range(H):
        k=1-y/H;d.line((0,y,W,y),fill=(int(26+20*k),int(28+20*k),int(28+19*k)))
    if kind in(0,1,3):
        for sd in(0,1):# Vorhänge
            w0=int(q.integers(70,150));xs=np.arange(w0)
            for x in xs:
                f=.62+.38*np.sin(x*.21+q.random()*.2)**2;X0=x if sd==0 else W-1-x;d.line((X0,0,X0,H),fill=tuple(int(c*f*.62) for c in((205,200,186) if kind!=3 else (150,120,96))))
        if kind==1:
            d.rectangle((150,360,360,400),fill=(92,80,60));d.ellipse((200,270,290,365),fill=(44,66,34));d.ellipse((240,250,320,350),fill=(56,80,40))
    if kind==2:
        for x in range(W):
            f=.7+.3*np.sin(x*.13)**2;d.line((x,0,x,H),fill=tuple(int(c*f*.72) for c in(214,212,204)))
    if kind==5:# Scherben
        d.rectangle((0,0,W,H),fill=(14,14,14));gd.rectangle((0,0,W,H),fill=0)
        for i in range(12):
            a=q.random()*6.28;cx,cy=256+np.cos(a)*250,256+np.sin(a)*250;p=[(cx+q.integers(-90,90),cy+q.integers(-90,90)),(cx+q.integers(-60,60),cy+q.integers(-60,60)),(256+np.cos(a)*q.integers(90,170),256+np.sin(a)*q.integers(90,170))];d.polygon(p,fill=(60,70,72));gd.polygon(p,fill=255)
    sh=0
    if kind in(3,4,6):
        sh={3:.35,4:1,6:.7}[kind];y1=int(H*sh)
        for y in range(0,y1):
            f=.80+.2*np.sin((y%22)/22*np.pi)-(.35 if y%22<3 else 0);d.line((0,y,W,y),fill=tuple(int(c*f*.86) for c in(196,192,180)))
        gd.rectangle((0,0,W,y1),fill=0);d.line((0,y1,W,y1),fill=(80,78,72),width=6)
    fr=(222,221,214);b=26
    if kind==7:# Haustür
        im=Image.new('RGB',(W,H),(74,58,44));d=ImageDraw.Draw(im);gl=Image.new('L',(W,H),0);gd=ImageDraw.Draw(gl)
        for x in range(W):
            f=.9+.1*np.sin(x*.9)+.05*q.standard_normal();d.line((x,0,x,H),fill=tuple(int(c*f) for c in(92,66,46)))
        d.rectangle((150,60,362,300),fill=(40,46,46),outline=(54,40,28),width=10);gd.rectangle((160,70,352,290),fill=255)
        for y in(110,150,190,230):d.line((150,y,362,y),fill=(54,40,28),width=4)
        d.rectangle((420,250,440,330),fill=(176,174,166));b=20;fr=(66,48,34)
    for r_ in((0,0,b,H),(W-b,0,W,H),(0,0,W,b),(0,H-b,W,H)):
        if kind==4 :continue
        d.rectangle(r_,fill=fr);gd.rectangle(r_,fill=0)
    if kind not in(4,7):
        y0=int(H*sh);d.rectangle((W//2-20,y0,W//2+20,H),fill=fr);gd.rectangle((W//2-20,y0,W//2+20,H),fill=0)
        for x in(b,W//2-20,W//2+20,W-b):d.line((x,y0,x,H-b),fill=(120,120,114),width=4)
        d.line((b,H-b,W-b,H-b),fill=(130,130,124),width=4)
    im=im.filter(ImageFilter.GaussianBlur(.8));a=np.asarray(im).astype(float)*(1+R.standard_normal((H,W,1))*.015);return np.dstack([a,128+np.asarray(gl)/255*127])
for i in range(8):
    x,y=(i%4)*512,(i//4)*512;A[y:y+512,x:x+512]=win(i,i+2)
sv(A,'fenster',88)
# Garagentor
u=(Y*8)%1;h=np.clip(np.minimum(u,1-u)/.08,0,1);a=np.array([206,203,192])[None,None]*((.7+.3*h)*(1+noise(n,30)*.05+noise(n,2)*.02))[...,None];sv(a,'tor');nrm(gf(h,1.5),4,'tor',512)
b=Image.new('RGB',(1500,1000));
for i,(f,s) in enumerate([('dach',500),('fein',500),('gehweg',500)]):b.paste(Image.open(O+f+'.webp').convert('RGB').resize((500,500)),(i*500,0))
b.paste(Image.open(O+'fenster.webp').convert('RGB').resize((1000,500)),(0,500));b.paste(Image.open(O+'tor.webp').convert('RGB').resize((500,500)),(1000,500));b.save('/tmp/t/s.png')
