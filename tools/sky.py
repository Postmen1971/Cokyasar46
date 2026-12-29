import cv2,numpy as np,math,json
from PIL import Image
S='/home/claude/src/';O='assets/sky/';M={};T=[]
def rgbe(a,p): # flach geschriebene Radiance-Datei
    h,w,_=a.shape;m=a.max(2);e=np.where(m>1e-32,np.ceil(np.log2(np.maximum(m,1e-32))),-128);e=np.where(np.ldexp(1.0,e.astype(int))<=m,e+1,e);s=256/np.exp2(e);o=np.zeros((h,w,4),np.uint8);o[:,:,:3]=np.clip(a*s[:,:,None],0,255);o[:,:,3]=np.clip(e+128,0,255)
    open(p,'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n'%(h,w)+o.tobytes())
for n,f in dict(clear='evening_road_01_puresky_1k',day='quarry_01_1k',dawn='spruit_sunrise_1k',overcast='winter_lake_01_1k',dusk='umhlanga_sunrise_1k',night='moonless_golf_1k').items():
    a=cv2.imread(S+f+'.hdr',-1)[:,:,::-1];h,w,_=a.shape;l=a.mean(2);b=cv2.GaussianBlur(l,(0,0),3);b[h//2-4:]=0;y,x=np.unravel_index(b.argmax(),b.shape)
    up=l[:h//2].mean();k=(.55 if n!='night' else .16)/np.percentile(l[:h//2],70);a=a*k
    rgbe(cv2.resize(a,(256,128),interpolation=cv2.INTER_AREA).astype(np.float64),O+n+'.hdr')
    t=a/(1+a*.35);t=np.clip(t,0,1)**(1/2.2);t=cv2.resize(t.astype(np.float32),(2048,1024),interpolation=cv2.INTER_CUBIC);Image.fromarray((np.clip(t,0,1)*255).astype(np.uint8)).save(O+n+'.webp',quality=97,method=6)
    M[n]=dict(az=round((x+.5)/w,4),el=round((.5-(y+.5)/h)*180,1),peak=float(round(b.max()*k,1)),hor=[round(float(v),3) for v in np.clip(t[int(1024*.47):int(1024*.495)].mean((0,1)),0,1)]);T.append(cv2.resize((t*255).astype(np.uint8)[:,:,::-1],(900,450)))
json.dump(M,open(O+'sky.json','w'));print(json.dumps(M));cv2.imwrite('/tmp/sky.jpg',np.vstack([np.hstack(T[i:i+2]) for i in(0,2,4)]))
