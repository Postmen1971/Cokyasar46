import sys;sys.path.insert(0,'/home/claude/src/bl')
from skel import *
import pickle,base64,json
F=pickle.load(open('fall.pkl','rb'));G=pickle.load(open('gang.pkl','rb'));o={}
for loop,S in((0,F),(1,G)):
    for n,(tr,pos,R,T,fps) in S.items():
        b=[k for k in tr if tr[k]];L=len(pos);q=np.array([[tr[k][i] for k in b] for i in range(L)]);p=np.array(pos)-(np.array([pos[0][0],0,pos[0][2]]) if not loop else 0)
        o[n]={'fps':fps,'n':L,'loop':loop,'b':b,'q':base64.b64encode((np.clip(q,-1,1)*32767).round().astype('<i2').tobytes()).decode(),'p':base64.b64encode((p*50).round().astype('<i2').tobytes()).decode()}
open('/home/claude/sniper/assets/models/bewegung.json','w').write(json.dumps(o,separators=(',',':')))
