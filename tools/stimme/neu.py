import json
from bau import *
for name,sid in(('w',6),('l',8)):
    ix=json.load(open(A+name+'.json'));B=open(A+name+'.bin','rb').read();D=B
    for t in ['Achtung, Hubschrauber! Der setzt Verstärkung ab!','Vorsicht, Wachhunde!','Hubschrauber abgeschossen! Sauber, Ali!']:
        q,x,r=nimm(t,sid,1.1);m=mp3(x,r,'48k');ix[t]=[len(D),len(m)];D+=m;print(name,round(q,2),t)
    open(A+name+'.bin','wb').write(D);json.dump(ix,open(A+name+'.json','w'),ensure_ascii=False,separators=(',',':'))
