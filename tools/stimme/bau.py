# Nimmt alle Funksprüche des Spiels mit natürlichen Stimmen auf (Supertonic 3) und prüft sie durch Zurückhören
import json,subprocess,re,io,os,sys,difflib,numpy as np
from probe import sag
from pr import hoer
from scipy.signal import resample_poly
G='/home/claude/sniper/';A=G+'assets/stimme/';os.makedirs(A,exist_ok=True)
js=json.loads(subprocess.check_output(['node','--input-type=module','-e',f'import("{G}js/data.js").then(m=>console.log(JSON.stringify([m.MISSIONS.map(q=>q.brief),m.RADIO])))']))
K=[t for v in js[1].values() for t in v]+['Ali, Motorengeräusche. Der Konvoi kommt.','Ali, die Artillerie ist feuerbereit. Zeig uns das Ziel!','Artillerie feuert! Köpfe runter!','Getroffen, aber er steht noch.','Lautlos ausgeschaltet.']
RI=['direkt vor dir','vorne rechts','vorne links','rechts von dir','links von dir','hinter dir'];P='ABCDEF'
M=['ganz nah']+[f'{d} Meter' for d in list(range(10,151,10))+list(range(200,651,50))]
T=['Ali ist getroffen! Gebt ihm Deckung!','Alle bereit? Wir stürmen! Los geht es, Ali!','Deckt Ali! Er nimmt den Punkt ein!','Los, los, los! Nicht stehen bleiben!','Mir nach! Wir stürmen!','Ich gebe Feuerschutz!','Lade nach!','Granate rein und vor!','Weiter, die haben wir gleich!',
'Wolf getroffen! Ich brauche Hilfe, Ali!','Luchs getroffen! Ich brauche Hilfe, Ali!','Mich hat es erwischt. Hilf mir hoch, Ali!','Danke, Ali. Weiter geht es.','Danke. Ich bin wieder dabei.','Verstanden, wir bleiben bei dir.','Wir holen die Unterlagen. Gib uns Deckung, Ali!','Wir befreien den Gefangenen. Schütz uns, Ali!','Wir bringen die Sprengladung an. Gib uns Deckung!','Wir sprengen den Schaltkasten. Gib uns Deckung!','Wir klären auf. Halt die Augen offen, Ali.','Wir sichern den Abholpunkt. Komm nach, Ali!','Wir halten die Stellung.','Wir greifen den Konvoi an!','Wir rücken vor. Gib uns Deckung, Ali!','Verband sitzt. Ich mache weiter.','Einer markiert, Ali.','Ich habe die Unterlagen!','Der Gefangene ist frei!','Ladung sitzt. Weg hier!','Einer weniger.','Hab ihn.','Gegner liegt.','Der steht nicht mehr auf.','Du blutest, Ali! Zieh dich zurück, wir decken dich.','Wenn du runter willst: Das Seil ist an der Dachkante.','Sollen wir das übernehmen, Ali? Dann gib uns Deckung.']
T+=[f'Halt Punkt {p}! Gleich haben wir ihn!' for p in P]+[f'Vorwärts! Punkt {p} liegt vor uns!' for p in P]
for a,b in zip(P,P[1:]):T+=[f'Punkt {a} gehört uns! Weiter zu {b}!',f'{a} ist sicher. Alle Mann vor zu {b}!',f'Sehr gut, Ali! Auf zu Punkt {b}!']
for r in RI:T+=[f'{p} {r}' for p in['Gegner','Kontakt','Ich sehe einen','Ali, Gegner','Die Unterlagen liegen','Der Gefangene ist','Das nächste Sprengziel ist','Der Sendemast steht','Der Abholpunkt ist']]+[f'Scharfschütze {r}! Geh in Deckung!',f'Vorsicht, {r} schaut einer zu dir. Runter!',f'Wir warten auf dich, Ali. Wir sind {r}.']
T+=M
Z={1:'ein',10:'zehn',20:'zwanzig',30:'dreißig',40:'vierzig',50:'fünfzig',60:'sechzig',70:'siebzig',80:'achtzig',90:'neunzig',100:'hundert'}
def zahl(n):
    if n in Z:return Z[n]
    if n<20:return'zehn'
    h,r=divmod(n,100);return(['','','zwei','drei','vier','fünf','sechs'][h] if h>1 else'')+'hundert'+(Z[r] if r else'')
def rede(t):
    t=re.sub(r'(\d+) Meter',lambda m:zahl(int(m[1]))+' Meter',t);t=re.sub(r'\b([B-F])\b(?=[ !.,]|$)',lambda m:{'B':'Beh','C':'Zeh','D':'Deh','E':'Eh','F':'Eff'}[m[1]],t);t=re.sub(r'^A ist sicher','Ah ist sicher',t).replace('Punkt A ','Punkt Ah ').replace('Punkt A!','Punkt Ah!');t=t.replace('1840','')
    return t if t[-1] in'.!?' else t+'.'
norm=lambda t:re.sub(r'[^a-zäöüß ]','',re.sub(r'(\d+) Meter',lambda m:zahl(int(m[1]))+' Meter',t).lower()).split()
def nimm(t,sid,sp,pruef=1):
    b=None
    for k in range(4 if pruef else 1):
        x,r=sag(rede(t),sid,sp,[16,20,12,24][k]);lau=np.abs(x);i=np.where(lau>.012)[0];x=x[max(0,i[0]-900):i[-1]+2600];q=difflib.SequenceMatcher(None,''.join(norm(rede(t))),''.join(norm(hoer(x,r)))).ratio() if pruef else 1
        if b is None or q>b[0]:b=(q,x)
        if q>.93:break
    x=b[1];x=x/max(.05,np.sqrt((x[np.abs(x)>.02]**2).mean()))*.17;return b[0],np.tanh(x*1.1)/1.0,r
def mp3(x,r,br):
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(r),'-ac','1','-i','-','-af','highpass=f=140,lowpass=f=9000,equalizer=f=2600:t=q:w=1:g=2','-ar','24000','-b:a',br,'-f','mp3','-map_metadata','-1','-write_xing','0','-'],input=x.astype(np.float32).tobytes(),capture_output=True);return p.stdout
def pack(name,L,sid,sp):
    ix={};B=b''
    for t in dict.fromkeys(L):
        q,x,r=nimm(t,sid,sp,not re.search(r'Meter$|nah$',t));m=mp3(x,r,'48k');ix[t]=[len(B),len(m)];B+=m
        if q<.88:print('schwach',name,round(q,2),t,flush=True)
    open(A+name+'.bin','wb').write(B);json.dump(ix,open(A+name+'.json','w'),ensure_ascii=False,separators=(',',':'));print(name,len(ix),len(B),flush=True)
if __name__=='__main__':
    w=sys.argv[1]
    if 'k' in w:pack('k',K,2,1.05)
    if 'b' in w:
        for i,t in enumerate(js[0]):
            q,x,r=nimm(t,2,1.03);m=mp3(x,r,'48k');open(A+f'b{i}.bin','wb').write(m)
            if q<.93:print('schwach b',i,round(q,2),flush=True)
        print('briefe fertig',flush=True)
    if 'w' in w:pack('w',T,6,1.12)
    if 'l' in w:pack('l',T,8,1.12)
