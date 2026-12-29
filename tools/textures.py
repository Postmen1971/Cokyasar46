# Packt Texturen (WebP) und Fernansichten der Bäume. Quellen siehe README.
import cv2,numpy as np,pickle,json,os
from PIL import Image
S='/home/claude/src/';Z=S+'zad/binaries/data/mods/public/art/textures/terrain/types/';B='/tmp/bk/';O='/home/claude/sniper/assets/'
def rd(p): return np.array(Image.open(p).convert('RGB'))[:,:,::-1].astype(np.float32)
def save(a,n,q=80): Image.fromarray(np.clip(a,0,255).astype(np.uint8)[:,:,[2,1,0]+([3] if a.shape[2]==4 else [])]).save(O+'tex/'+n+'.webp',quality=q,method=6)
def nor(a,k=2.2):
    g=cv2.cvtColor(a.astype(np.float32),cv2.COLOR_BGR2GRAY);g=np.pad(g,16,'wrap');h=(g-cv2.GaussianBlur(g,(0,0),12))/255+.6*cv2.GaussianBlur(g,(0,0),1.5)/255
    dx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*k;dy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*k;n=np.dstack([-dx,dy,np.ones_like(dx)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    n=n[16:-16,16:-16];return (n*127.5+127.5)[:,:,::-1]
def tone(a,sat=1,mul=1,tint=(1,1,1)):
    g=a.mean(2,keepdims=True);return (g+(a-g)*sat)*mul*np.array(tint[::-1],np.float32)
L={'rock':(Z+'alpine_arctic/cliff_02.png',.6,1.35),'rockwarm':(Z+'india/cliff_02.png',.75,1.1),'granite':(Z+'cliff_granite.dds',.6,1.1),'forest':(Z+'alpine_arctic/forestfloor_01.png',.75,.85),'gravel':(Z+'alpine_arctic/gravel_dirt_01.png',.7,1.1),
 'snow':(Z+'alpine_arctic/snow_02.png',.7,1.05),'sand':(Z+'aegean_anatolia/sand_01.png',.85,.92),'dune':(Z+'desert_sand_dunes_50.dds',.75,.88),'desert':(Z+'desert_dirt_rocks_1.dds',.7,.85),'mud':(Z+'india/mud_01.png',.75,.8),'dirt':(Z+'aegean_anatolia/dirt_rocks_01.png',.8,.95),
 'concrete':(Z+'aegean_anatolia/dirt_01.png',.25,1.05),'asphalt':(Z+'aegean_anatolia/rocks_dirt_01.png',.2,.5),'metal':(Z+'african_savanna/cliff_01.png',.7,1.15),'scrub':(Z+'aegean_anatolia/rocks_grass_01_dry.png',.8,.9),'grass':(Z+'alpine_arctic/grass_01.png',.62,.95),'brick':(S+'brick_diffuse.jpg',.8,.95)}
for n,(p,s,m) in L.items():
    a=rd(p);a=cv2.resize(a,(1024,1024),interpolation=cv2.INTER_AREA if a.shape[0]>1024 else cv2.INTER_CUBIC);a=tone(a,s,m)
    save(a,n,78);save(cv2.resize(nor(a,{'snow':5,'sand':6,'rock':3,'rockwarm':3}.get(n,2.2)),(512,512),interpolation=cv2.INTER_AREA),n+'_n',84)
for a,b in {'pine_twig_PBR':'twig','pine_bark_PBR':'bark','pine_trunk_01_PBR':'trunk','fir_twig_PBR':'firtwig','grass_medium_01_PBR':'grassblade','fern_02_PBR':'fern','dead_tree_PBR':'log','tree_trunk_PBR':'stump','montaigle_ruins_03_PBR':'ruinA','montaigle_ruins_02_PBR':'ruinB'}.items():
    m=cv2.imread(B+a+'_map.png',-1).astype(np.float32);al=m[:,:,3:]
    if al.min()<250: # Farbe unter den durchsichtigen Rand ziehen
        w=(al>128).astype(np.float32);acc=m[:,:,:3]*w;ww=w[:,:,0].copy();c=acc.copy();s=ww.copy()
        for k in(3,9,27,81): 
            bl=cv2.GaussianBlur(acc,(0,0),k);bw=cv2.GaussianBlur(ww,(0,0),k)[:,:,None];f=(s[:,:,None]<.5)&(bw>1e-3);c=np.where(f,bl/np.maximum(bw,1e-3),c);s=np.where(f[:,:,0],1,s)
        save(np.dstack([c,al]),b,86)
    else: save(m[:,:,:3],b,82)
    n=cv2.imread(B+a+'_normalMap.png',-1);save(n[:,:,:3].astype(np.float32),b+'_n',82)
C=pickle.load(open(B+'cells.pkl','rb'));W,H=400,1000;at=np.zeros((2*H,5*W,4),np.float32);meta=[]
for i,(n,half,top,im) in enumerate(C):
    im=im.astype(np.float32);a=im[:,:,3:]/255;p=cv2.resize(im[:,:,:3]*a,(W,H),interpolation=cv2.INTER_AREA);al=cv2.resize(a[:,:,0],(W,H),interpolation=cv2.INTER_AREA)
    c=p/np.maximum(al[:,:,None],1e-3);w=(al>.05).astype(np.float32);
    for k in(2,6,18,54): b=cv2.GaussianBlur(p,(0,0),k)/np.maximum(cv2.GaussianBlur(al,(0,0),k)[:,:,None],1e-3);c=np.where((w[:,:,None]<.5)&(cv2.GaussianBlur(al,(0,0),k)[:,:,None]>1e-3),b,c);w=np.maximum(w,(cv2.GaussianBlur(al,(0,0),k)>1e-3))
    al=np.clip(al*1.75,0,1);t=i//2;v=i%2;at[v*H:(v+1)*H,t*W:(t+1)*W]=np.dstack([c[:,:,::-1],al*255])
    if v==0: meta.append([half,top])
save(at,'impostor',84);print(meta);cv2.imwrite('/tmp/imp.jpg',cv2.resize(at[:,:,:3]*(at[:,:,3:]/255)+150*(1-at[:,:,3:]/255),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
