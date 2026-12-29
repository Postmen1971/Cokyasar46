import json,struct,numpy as np
A='/home/claude/sniper/assets/models/'
def load(n):
    d=open(A+n+'.glb','rb').read();l=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+l]);b=d[28+l:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16,'VEC2':2}[a['type']];t={5126:'f4',5123:'u2',5122:'i2',5121:'u1',5120:'i1',5125:'u4'}[a['componentType']];s=v.get('byteStride')
        if s and s!=c*int(t[1]):
            r=np.stack([np.frombuffer(b,'<'+t,c,o+k*s) for k in range(a['count'])])
        else:r=np.frombuffer(b,'<'+t,a['count']*c,o).reshape(-1,c)
        r=r.astype(float)
        if a.get('normalized'):r=r/{'u2':65535,'i2':32767,'u1':255,'i1':127}[t]
        return r
    return j,acc
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mq(m):
    t=np.trace(m)
    if t>0:s=2*np.sqrt(t+1);q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(m)));k,l=(i+1)%3,(i+2)%3;s=2*np.sqrt(1+m[i,i]-m[k,k]-m[l,l]);q=[0]*4;q[i]=s/4;q[3]=(m[l,k]-m[k,l])/s;q[k]=(m[k,i]+m[i,k])/s;q[l]=(m[l,i]+m[i,l])/s
    q=np.array(q);return q/np.linalg.norm(q)
def slerp(a,b,t):
    d=a@b
    if d<0:b=-b;d=-d
    if d>.9995:r=a+(b-a)*t;return r/np.linalg.norm(r)
    h=np.arccos(d);return (np.sin((1-t)*h)*a+np.sin(t*h)*b)/np.sin(h)
class Sk:
    def __init__(s,n='sm002'):
        j,acc=load(n);s.n=[x.get('name','') for x in j['nodes']];N=j['nodes'];s.par=[-1]*len(N)
        for i,x in enumerate(N):
            for c in x.get('children',[]):s.par[c]=i
        s.T=[np.array(x.get('translation',[0,0,0]),float) for x in N];s.R=[np.array(x.get('rotation',[0,0,0,1]),float) for x in N];s.S=[np.array(x.get('scale',[1,1,1]),float) for x in N]
        s.ix={k:i for i,k in enumerate(s.n)};s.order=[];
        def w(i):
            s.order.append(i);[w(c) for c in N[i].get('children',[])]
        for i in range(len(N)):
            if s.par[i]<0:w(i)
    def fk(s,R=None,T=None):
        R=R or {};T=T or {};W={}
        for i in s.order:
            m=np.eye(4);m[:3,:3]=qm(R.get(s.n[i],s.R[i]))*s.S[i];m[:3,3]=T.get(s.n[i],s.T[i]);W[i]=m if s.par[i]<0 else W[s.par[i]]@m
        return {s.n[i]:W[i] for i in s.order}
def clips():
    j,acc=load('anim');o={}
    for a in j['animations']:
        o[a['name'] if 'name' in a else '?']={(j['nodes'][c['target']['node']]['name'],c['target']['path']):(acc(a['samplers'][c['sampler']]['input'])[:,0],acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']}
    return o
def sample(c,t):
    R,T={},{}
    for (n,p),(x,y) in c.items():
        t2=t%x[-1] if x[-1]>0 else 0;k=int(np.clip(np.searchsorted(x,t2)-1,0,max(0,len(x)-2)))
        if len(x)==1:v=y[0]
        else:
            f=(t2-x[k])/(x[k+1]-x[k]);v=slerp(y[k],y[k+1],f) if p=='rotation' else y[k]*(1-f)+y[k+1]*f
        (R if p=='rotation' else T)[n]=v
    return R,T
