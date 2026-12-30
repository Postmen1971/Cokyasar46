
import numpy as np,cv2
from scipy import ndimage as nd
T=[]
def inbox(x,z,m):
    for e in out+new:
        if math.hypot(x-e[0],z-e[1])>e[3]/2+e[4]/2+m:continue
        dx,dz=x-e[0],z-e[1];c2,s2=math.cos(e[2]),math.sin(e[2])
        if abs(dx*c2+dz*s2)<e[3]/2+m and abs(-dx*s2+dz*c2)<e[4]/2+m:return True
    return False
BR=dict(KSS=3.6,Holz=3.7,Reut=3.6,Ulmer=9,Bahn=2.5)
def strasse(x,z,m):
    for k,p in R.items():
        w=BR.get(k,2.9)+m
        for a,b2 in zip(p,p[1:]):
            L=math.hypot(b2[0]-a[0],b2[1]-a[1]) or 1;t=max(0,min(1,((x-a[0])*(b2[0]-a[0])+(z-a[1])*(b2[1]-a[1]))/L/L))
            if math.hypot(x-a[0]-t*(b2[0]-a[0]),z-a[1]-t*(b2[1]-a[1]))<w:return True
    return False
for i in(1,3,2,4,5,6,7):
    A=np.asarray(IM[i]).astype(float);A=cv2.GaussianBlur(A,(0,0),1.6);r_,g_,b_=A[...,0],A[...,1],A[...,2];lum=A.mean(2)
    det=cv2.GaussianBlur(np.abs(np.asarray(IM[i].convert('L')).astype(np.float32)-cv2.GaussianBlur(np.asarray(IM[i].convert('L')).astype(np.float32),(0,0),4)),(0,0),4)
    m=(((g_>r_+5)&(g_-(r_+b_)/2<27)&(g_>b_-14)&(lum<106))|(lum<66))&(det>5.5)
    m=nd.binary_opening(nd.binary_closing(m,iterations=2),iterations=5);m[:66]=0;m[:165,:445]=0;m[:, :68]=0;m[795:]=0;m[690:,1310:]=0;m[725:805,80:160]=0
    d=nd.distance_transform_edt(m)
    for _ in range(260):
        y,x=np.unravel_index(d.argmax(),d.shape);rr=d[y,x]
        if rr<7.5:break
        rr=min(rr,23);X,Z=W(i,x,y);cv2.circle(d,(int(x),int(y)),int(rr*1.45),0,-1);rm=rr/S
        if inbox(X,Z,.8) or strasse(X,Z,.9) or any(math.hypot(X-t[0],Z-t[1])<(rm+t[2])*.72 for t in T):continue
        if X>200 or (X<-440):continue
        T.append([round(X,1),round(Z,1),round(rm*1.12,1)])
# altes, von Hand vermessenes Stück behält seine Bäume
T=[t for t in T if not(-216<t[0]<20 and -262<t[1]<-100)]
# Wiese zwischen Karl-Schurz- und Fuchseckstraße: nur die Büsche am Rand
T=[t for t in T if not(-330<t[0]<-236 and -372<t[1]<-280 and t[0]*.5+t[1]>-300*1.0-150)]
K['t']=T;print('Bäume',len(T),sum(t[2]>3 for t in T))
