# Drehbuch mit festen Sprechern aufnehmen: je Sprecher ein Paket
import json,sys,subprocess
from bau import *
j=json.loads(subprocess.check_output(['node','--input-type=module','-e',f'import("{G}js/drehbuch.js").then(m=>console.log(JSON.stringify(m)))']))
L={}
def rein(g):
    for s,t in g:L.setdefault(s,[]).append(t)
for k in j['KAPITEL']:
    rein(k['auf']);rein(k['end']);[rein(q) for q in k['m']]
for q in j['RUHE']:rein(q)
for v in j['RUF'].values():
    for q in v:rein(q)
L['V']=j['VOSS'];L['X']=L['Y']=[t for v in j['FEIND'].values() for t in v]
SP={'W':('wolf',6,1.10),'B':('baer',9,1.08),'F':('falke',4,1.10),'L':('luchs',8,1.14),'K':('kdo',2,1.06),'V':('voss',7,.94),'X':('feind1',5,1.2),'Y':('feind2',7,1.22)}
if __name__=='__main__':
    for s in sys.argv[1]:
        n,sid,sp=SP[s];ix={};B=b''
        try:ix=json.load(open(A+n+'.json'));B=open(A+n+'.bin','rb').read()
        except Exception:pass
        for t in dict.fromkeys(L[s]):
            if t in ix:continue
            q,x,r=nimm(t,sid,sp);m=mp3(x,r,'40k');ix[t]=[len(B),len(m)];B+=m
            if q<.9:print('schwach',n,round(q,2),t,flush=True)
        open(A+n+'.bin','wb').write(B);json.dump(ix,open(A+n+'.json','w'),ensure_ascii=False,separators=(',',':'));print(n,len(ix),len(B)//1024,'KB',flush=True)
