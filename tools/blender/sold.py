from edel import *
from skel import *
def koerper(n):
    j,acc=load(n);m=[x for x in j['nodes'] if x.get('name')=='nah'][0];p=j['meshes'][m['mesh']]['primitives'][0];A=p['attributes'];P=acc(A['POSITION']);U=acc(A['TEXCOORD_0']);I=acc(p['indices']).astype(int).reshape(-1,3);J=acc(A['JOINTS_0']).astype(int);W=acc(A['WEIGHTS_0']);sk=j['skins'][m['skin']];ib=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);na=[j['nodes'][k]['name'] for k in sk['joints']]
    return P,U,I,J,W,ib,na,A,m
if __name__=='__main__':
    P,U,I,J,W,ib,na,A,m=koerper('sm002');print(P.min(0),P.max(0),U.min(0),U.max(0),list(A),{k:v for k,v in m.items() if k!='name'})
    B=np.linalg.inv(ib);sb={n:B[i] for i,n in enumerate(na)}
    for n in('Bip01_Head','Bip01_Spine2','Bip01_L_Calf','Bip01_R_Thigh','Bip01_L_Foot','Bip01_L_Hand'):print(n,sb[n][:3,3].round(3))
    s=Sk('sm002').fk();print('rest',s['Bip01_Head'][:3,3].round(2),s['Bip01_L_Hand'][:3,3].round(2))
