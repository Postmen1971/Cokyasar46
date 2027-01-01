# Echte Menschen als Grundlage: MakeHuman-Grundkörper (CC0) laden, formen, in Haltung bringen
import sys,os,gzip,json,math
import numpy as np
D='/home/claude/src/mh2/mp/src/mpfb/data/';T_=D+'targets/'
def _obj():
    V=[];U=[];G={};g=None
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':U.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':G.setdefault(g,[]).append([[int(a)-1 for a in q.split('/')[:2]] for q in p[1:]])
    return np.array(V),np.array(U),G
V0,UV,GR=_obj()
JO={k[6:]:sorted({a for f in v for a,_ in f}) for k,v in GR.items() if k.startswith('joint-')}
RIG=json.load(open(D+'rigs/standard/rig.default.json'));RIG=RIG.get('bones',RIG);WE=json.load(open(D+'rigs/standard/weights.default.json'))['weights']
def ziel(V,n,k):
    f=T_+n+'.target.gz'
    for l in gzip.open(f,'rt'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#':V[int(p[0])]+=k*np.array([float(x) for x in p[1:]])
def form(d):
    """ d: {ziel:stärke}, 'lr/…' gilt für beide Seiten """
    V=V0.copy()
    for n,k in d.items():
        if '/*-' in n:ziel(V,n.replace('/*-','/l-'),k);ziel(V,n.replace('/*-','/r-'),k)
        elif '*' in n:ziel(V,n.replace('*','left'),k);ziel(V,n.replace('*','right'),k)
        else:ziel(V,n,k)
    return V
class Haltung:
    def __init__(s,V):
        s.V=V;s.K={}
        for b,r in RIG.items():
            h,t=[s.ort(V,r[q]) for q in('head','tail')];s.K[b]=[h,t,r['parent']]
        s.R={b:np.eye(3) for b in RIG}
    def ort(s,V,q):
        n=q.get('cube_name')
        if n:return V[JO[n[6:]]].mean(0)
        if 'vertex_indices' in q:return V[q['vertex_indices']].mean(0)
        if 'vertex_index' in q:return V[q['vertex_index']]
        raise Exception(q)
    def dreh(s,b,ax,g):# Achse in Modellkoordinaten: x links, y oben, z vorn
        a=np.array(ax,float);a/=np.linalg.norm(a);g=math.radians(g);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);s.R[b]=(np.eye(3)+math.sin(g)*K+(1-math.cos(g))*K@K)@s.R[b]
    def paar(s,b,ax,g):s.dreh(b+'.L',ax,g);s.dreh(b+'.R',(ax[0],-ax[1],-ax[2]),g)
    def rechne(s):
        M={}
        def m(b):
            if b in M:return M[b]
            h,t,p=s.K[b];A=np.eye(4);A[:3,:3]=s.R[b];A[:3,3]=h-s.R[b]@h;M[b]=(m(p) if p else np.eye(4))@A;return M[b]
        n=len(s.V);W=np.zeros(n);X=np.zeros((n,3));Vh=np.c_[s.V,np.ones(n)]
        for b in s.K:m(b)
        s.w=np.zeros((n,len(s.K)),'f4');s.na=list(s.K)
        for j,b in enumerate(s.na):
            if b in WE and WE[b]:a=np.array(WE[b]);i=a[:,0].astype(int);g=np.isin(i,np.arange(n));s.w[i[g],j]+=a[g,1]
        su=s.w.sum(1);s.w[su>0]/=su[su>0][:,None];
        for j,b in enumerate(s.na):
            i=s.w[:,j]>0
            if i.any():X[i]+=s.w[i,j][:,None]*(Vh[i]@M[b].T)[:,:3]
        X[su==0]=s.V[su==0];s.X=X;s.P={b:((M[b]@np.r_[s.K[b][0],1])[:3],(M[b]@np.r_[s.K[b][1],1])[:3]) for b in s.K};return X
zu=lambda X:np.stack([X[...,2],X[...,0],X[...,1]],-1)  # vorn x, links y, oben z
GRUND=lambda m='max',w='average',old=0:{k:v for k,v in {'macrodetails/caucasian-male-young':1-old,'macrodetails/caucasian-male-old':old,f'macrodetails/universal-male-young-{m}muscle-{w}weight':1-old,f'macrodetails/universal-male-old-{m}muscle-{w}weight':old,f'macrodetails/proportions/male-young-{m}muscle-{w}weight-idealproportions':.7}.items() if v}
