import json,re
from bau import *
import bau
from pr import hoer
b0=bau.rede
def rede2(t):
    t=t.replace('Das nächste Sprengziel ist','Das nächste Ziel ist');t=re.sub(r'^A ist sicher','Punkt A ist sicher',t);t=re.sub(r'^([B-F]) ist sicher',r'Punkt \1 ist sicher',t);return b0(t)
bau.rede=rede2
for name,sid in(('w',6),('l',8)):
    ix=json.load(open(A+name+'.json'));B=open(A+name+'.bin','rb').read();C={k:B[o:o+n] for k,(o,n) in ix.items()}
    for t in ix:
        if re.search('Sprengziel|ist sicher|Gegner liegt|Granate rein|direkt vor dir$|Kontakt',t):
            q,x,r=nimm(t,sid,1.02);C[t]=mp3(x,r,'48k');print(name,round(q,2),t,'|',hoer(x,r),flush=True)
    O={};D=b''
    for k,v in C.items():O[k]=[len(D),len(v)];D+=v
    open(A+name+'.bin','wb').write(D);json.dump(O,open(A+name+'.json','w'),ensure_ascii=False,separators=(',',':'))
i=36;q,x,r=nimm(js[0][36],2,1.03);open(A+'b36.bin','wb').write(mp3(x,r,'48k'));print('b36',q,hoer(x,r))
