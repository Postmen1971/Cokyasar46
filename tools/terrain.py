import cv2,numpy as np,glob,base64,math
D=glob.glob('/tmp/claude-tool-results/*/')[0]
def tile(s): return cv2.imread(glob.glob(D+'*'+s+'*')[0])[222:478,384:640]
el=lambda s:(lambda t:t[:,:,2].astype(float)*256+t[:,:,1]+t[:,:,0]/256-32768)(tile(s))
e13,e12,e10=el('1ero5i'),el('47qy2n'),el('6t9cju')
for e in(e13,e12,e10):print(e.min(),e.max())
LA,LO=37.5211,37.054
def T(la,lo,z): s=math.radians(la);return (lo+180)/360*2**z,(1-math.log(math.tan(s)+1/math.cos(s))/math.pi)/2*2**z
def info(z,tx,ty): # metres of pixel centre 0 and metres per pixel
    cx,cy=T(LA,LO,z);m=40075016.7*math.cos(math.radians(LA))/2**z/256
    return ((tx-cx)*256+.5)*m,((ty-cy)*256+.5)*m,m  # x east, z south
out=[]
def put(name,e,z,tx,ty,sig,step,crop=None):
    x0,z0,m=info(z,tx,ty);e=cv2.GaussianBlur(e,(0,0),sig) if sig else e
    if crop:
        i1=min(256,int((crop[1]-x0)/m)+2);j0=max(0,int((crop[2]-z0)/m)-1);j1=min(256,int((crop[3]-z0)/m)+2);e=e[j0:j1,:i1];z0+=j0*m
    e=e[::step,::step];h,w=e.shape;b=base64.b64encode(np.round(e*10).astype('<u2').tobytes()).decode()
    out.append(f'{name}:{{x:{x0:.1f},z:{z0:.1f},m:{m*step:.4f},w:{w},h:{h},d:"{b}"}}');print(name,x0,z0,m*step,w,h,len(b))
put('near',e13,13,4939,3173,2.0,1,(0,900,-900,900));put('mid',e12,12,2469,1586,1.0,2);put('far',e10,10,617,396,.7,2)
# ground colours: field structure from Sentinel-2, tuned to april green as seen on site
def spring(img):
    f=img.astype(np.float32)[:,:,::-1]/255;f=np.clip(f*1.25,0,1);r,g,b=f[...,0],f[...,1],f[...,2];l=(r+g+b)/3;warm=(r-b)/(l+.05)
    sm=lambda a,b_,v:np.clip((v-a)/(b_-a),0,1)[...,None]
    field=sm(.34,.52,warm)*sm(.3,.42,l);dark=1-sm(.2,.34,l);pale=sm(.52,.68,l)*(1-sm(.3,.45,warm))
    wheat=np.array([.34,.56,.20]);hill=np.array([.56,.54,.35]);wood=np.array([.27,.34,.20]);lime=np.array([.72,.68,.56])
    c=hill*(.72+.75*l[...,None]);c=c*(1-field)+wheat*(.7+.62*l[...,None])*field;c=c*(1-dark)+wood*dark;c=c*(1-pale)+lime*pale
    return (np.clip(c,0,1)[:,:,::-1]*255).astype(np.uint8),np.maximum(dark[...,0]*1.0,0)
n=np.vstack([tile('jehy12'),tile('epwr4f')]);x0,z0,m=info(14,9878,6346)
X0,X1,Z0,Z1=-740,840,-800,790;w=int((X1-X0)/m);h=int((Z1-Z0)/m)
A=np.float32([[1,0,(x0-X0)/m],[0,1,(z0-Z0)/m]]);r=cv2.warpAffine(n,A,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);c,dk=spring(r)
def uri(im,q=88):return 'data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',im,[1,q])[1]).decode()
out.append(f'ground:{{x:{X0},z:{Z0},m:{m:.4f},src:"{uri(c)}"}}')
for nm,s,z,tx,ty in(('groundMid','94qh0x',12,2469,1586),('groundFar','nr4at6',10,617,396)):
    c2,_=spring(cv2.GaussianBlur(tile(s),(0,0),.8));x0,z0,m=info(z,tx,ty);out.append(f'{nm}:{{x:{x0:.1f},z:{z0:.1f},m:{m:.4f},src:"{uri(c2)}"}}')
open('terrain.js','w').write('''// Gelände: Höhen (Dezimeter, uint16) aus den freien Terrain Tiles (SRTM u. a., Mapzen/AWS),
// Bodenflächen aus Sentinel-2 cloudless 2016 (EOX, CC BY 4.0; enthält veränderte Copernicus-Sentinel-Daten), auf Frühling umgefärbt.
// x nach Osten, z nach Süden, m = Meter je Bildpunkt.
window.TERRAIN={
'''+',\n'.join(out)+'\n};\n')
cv2.imwrite('/tmp/g.png',np.hstack([cv2.resize(r,(700,700)),cv2.resize(c,(700,700))]))
