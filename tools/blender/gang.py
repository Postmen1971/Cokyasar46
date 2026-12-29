# Gangarten mit Gewehr: Rocketbox-Bewegungen, Becken tiefer, Beine per IK, Oberkörper vorgebeugt
import sys,pickle;sys.path.insert(0,'/home/claude/src/bl')
from skel import *
sk=Sk();cl=clips()
def rx(a,ax):
    a=np.radians(a);c,s=np.cos(a),np.sin(a);return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
O=lambda m:m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0)
def setw(R,T,n,w):
    W=sk.fk(R,T);R[n]=mq(O(W[sk.n[sk.par[sk.ix[n]]]]).T@w);return sk.fk(R,T)
def ik(R,T,s,ziel,fussw,pol):
    A,B,F=[f'Bip01_{s}_{x}' for x in('Thigh','Calf','Foot')];W=sk.fk(R,T);p=W[A][:3,3];a=np.linalg.norm(W[B][:3,3]-p);b=np.linalg.norm(W[F][:3,3]-W[B][:3,3]);d=ziel-p;L=min(np.linalg.norm(d),(a+b)*.998);u=d/np.linalg.norm(d);k=(a*a-b*b+L*L)/(2*L);h=np.sqrt(max(0,a*a-k*k));v=pol-u*(pol@u);v/=np.linalg.norm(v);knie=p+u*k+v*h;fu=p+u*L
    def al(n,c,t):
        W=sk.fk(R,T);x=W[c][:3,3]-W[n][:3,3];y=t-W[n][:3,3];x/=np.linalg.norm(x);y/=np.linalg.norm(y);cr=np.cross(x,y);co=x@y;K=np.array([[0,-cr[2],cr[1]],[cr[2],0,-cr[0]],[-cr[1],cr[0],0]]);M=np.eye(3)+K+K@K/(1+co);setw(R,T,n,M@O(W[n]))
    al(A,B,knie);al(B,F,fu);setw(R,T,F,fussw)
def bau(clip,tief,vor,kopf,schritt=1,hub=1,breit=0,becken=0,fps=30,wipp=1,drehK=1):
    c=cl[clip];D=max(x[-1] for x,_ in c.values());n=int(round(D*fps));tr={};pos=[];m=np.array([sample(c,D*k/n)[1]['Bip01'] for k in range(n)]);my=m.mean(0)
    for k in range(n+1):
        R,T=sample(c,D*(k%n)/n);W=sk.fk(R,T);F={s:(W[f'Bip01_{s}_Foot'][:3,3].copy(),O(W[f'Bip01_{s}_Foot'])) for s in'LR'}
        T=dict(T);b=T['Bip01'].copy();b=my+(b-my)*np.array([1,wipp,1]);b[0]-=my[0];b[2]=0 if True else 0;b[1]-=tief;b[2]=-tief*.10;T['Bip01']=b
        w=O(W['Bip01']);R['Bip01']=mq(rx(becken,'x')@w) if becken else R['Bip01']
        for bn,f in(('Bip01_Spine',.3),('Bip01_Spine1',.4),('Bip01_Spine2',.3)):
            W=sk.fk(R,T);W=setw(R,T,bn,rx(vor*f,'x')@O(W[bn]))
        W=sk.fk(R,T);setw(R,T,'Bip01_Neck',rx(-(vor+becken)*.35,'x')@O(W['Bip01_Neck']));W=sk.fk(R,T);setw(R,T,'Bip01_Head',rx(-(vor+becken)*.55+kopf,'x')@O(W['Bip01_Head']))
        for s in'LR':
            z,fw=F[s];z=z.copy();z[2]-=m[k%n][2]-0*my[2];z[0]-=m[k%n][0]*0+my[0];z[2]*=schritt;z[1]=10.5+(z[1]-10.5)*hub;z[0]+=breit*(1 if s=='L' else -1);W=sk.fk(R,T)
            ik(R,T,s,z,fw,np.array([.12*(1 if s=='L' else -1),0,1.]))
        for bn in sk.n:
            if (bn,'rotation') in c or bn in R:tr.setdefault(bn,[]).append(R[bn] if not tr.get(bn) or R[bn]@tr[bn][-1]>=0 else -R[bn])
        pos.append(T['Bip01'])
    return tr,pos,R,T,fps
G={'Gehen':bau('Walk',3.5,7,-2,hub=1.0,breit=1),'Rennen':bau('Run',5,13,2,hub=1.0),'Schleichen':bau('Walk',26,26,0,schritt=.85,breit=4,becken=6,wipp=.6)}
# Stand mit leicht gebeugten Knien
def stand(t0,tief,vor,vs,dreh,dauer=4,clip='Idle'):
    c=cl[clip];n=int(dauer*15);tr={};pos=[];R0,T0=sample(c,t0);W0=sk.fk(R0,T0);F0={s:(W0[f'Bip01_{s}_Foot'][:3,3].copy(),O(W0[f'Bip01_{s}_Foot'])) for s in'LR'}
    for k in range(n+1):
        a=2*np.pi*k/n;R=dict(R0);T=dict(T0);b=T['Bip01'].copy();b=np.array([.7*np.sin(a),b[1]-tief-.35*np.cos(a),-tief*.12+.4*np.sin(a+1)]);T['Bip01']=b;W=sk.fk(R,T);R['Bip01']=mq(rx(dreh,'y')@O(W['Bip01']))
        for bn,f in(('Bip01_Spine',.3),('Bip01_Spine1',.4),('Bip01_Spine2',.3)):
            W=sk.fk(R,T);setw(R,T,bn,rx(-dreh*f*.5,'y')@rx(vor*f+.5*f*np.cos(a),'x')@O(W[bn]))
        W=sk.fk(R,T);setw(R,T,'Bip01_Neck',rx(-vor*.35,'x')@O(W['Bip01_Neck']));W=sk.fk(R,T);setw(R,T,'Bip01_Head',rx(-dreh*.5,'y')@rx(-vor*.5,'x')@O(W['Bip01_Head']))
        for s,z in(('L',np.array([13,10.5,vs*.55])),('R',np.array([-13,10.5+(.0),-vs*.45]))):
            fw=rx(12 if s=='L' else -38,'y')@F0[s][1];ik(R,T,s,z,fw,np.array([.25 if s=='L' else -.55,0,1.]))
        for bn in R:tr.setdefault(bn,[]).append(R[bn] if not tr.get(bn) or R[bn]@tr[bn][-1]>=0 else -R[bn])
        pos.append(T['Bip01'])
    return tr,pos,R,T,15
G['Zielen']=stand(0,8,9,46,-24)
G['Hocke']=stand(0,33,14,58,-20)
pickle.dump(G,open('gang.pkl','wb'))
for k,(tr,pos,*_) in G.items():print(k,len(pos),np.round(pos[0],1))
