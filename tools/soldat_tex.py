import numpy as np,cv2
from PIL import Image
S='/tmp/rb/m/';O='/home/claude/src/sol/out/'
def rd(n):return np.asarray(Image.open(S+n+'.tga').convert('RGB')).astype(np.float32)
def cp(a,r,s,f=14):
    k=a.shape[0]/1000;x0,y0,x1,y1=[int(v*k) for v in r];sx,sy=int(s[0]*k),int(s[1]*k);w,h=x1-x0,y1-y0;m=np.zeros((h,w),np.float32);m[f:-f,f:-f]=1;m=cv2.GaussianBlur(m,(0,0),f/2.5)[...,None];src=a[sy:sy+h,sx:sx+w].copy();d=a[y0:y1,x0:x1];a[y0:y1,x0:x1]=d*(1-m)+src*m
L=(125,515,215,640);Rr=(785,515,880,645)
FIX={'sm002':[(L,(125,645)),(Rr,(785,650)),((460,350,540,382),(460,318)),((456,565,488,645),(420,565)),((520,910,600,970),(410,905))],
'sm005':[(L,(125,645)),(Rr,(785,650)),((460,350,540,382),(460,318)),((600,600,665,700),(520,600)),((520,910,600,970),(410,905))],
'sm004':[((115,485,220,605),(20,85)),((780,485,885,600),(760,80)),((460,350,540,382),(460,318)),((520,910,600,970),(410,905))],
'sm022':[((120,500,215,615),(20,290)),((785,500,880,615),(745,290)),((390,540,480,570),(390,575)),((530,540,615,570),(530,480)),((475,580,530,622),(420,630))]}
def mask(c):
    mx,mn=c.max(-1),c.min(-1);sat=(mx-mn)/np.maximum(mx,1);g=c[...,1]-c[...,0];m=np.clip((.30-sat)/.12,0,1)*np.clip((g+22)/14,0,1)*np.clip((mx-45)/30,0,1);return cv2.GaussianBlur(m,(0,0),2)
for s in FIX:
    b=rd(s+'_body_color_acu')
    for r,q in FIX[s]:cp(b,r,q)
    he=rd(s+('_head_color_acu' if s=='sm022' else '_head_color'));T=[b,he];N=[rd(s+'_body_normal'),rd(s+'_head_normal')];
    if s!='sm022':
        hm=rd(s+'_helmet_color_acu');cp(hm,(600,555,680,592),(600,520),6);T+=[hm,rd(s+'_equipment_color_acu')];N+=[rd(s+'_helmet_normal'),rd(s+'_equipment_normal')]
    else:cp(he,(850,570,940,610),(760,640),6);T+=[b*0+60,b*0+60];N+=[b*0+[128,128,255]]*2
    A=np.zeros((2048,2048,4),np.float32);M=np.zeros((1024,1024,3),np.float32)
    for i in range(4):
        x,y=(i%2)*1024,(i//2)*1024;c=cv2.resize(T[i],(1024,1024),interpolation=cv2.INTER_AREA);A[y:y+1024,x:x+1024,:3]=c;mk=mask(c)
        if i==1 and s!='sm022':mk*=0
        if i==1 and s=='sm022':mk[:560]=0
        A[y:y+1024,x:x+1024,3]=128+127*mk;M[y//2:y//2+512,x//2:x//2+512]=cv2.resize(N[i],(512,512),interpolation=cv2.INTER_AREA)
    Image.fromarray(A.clip(0,255).astype('uint8')).save(O+s+'.webp',quality=86,exact=True);Image.fromarray(M.clip(0,255).astype('uint8')).save(O+s+'_n.webp',quality=88)
    if s=='sm002':
        k=np.concatenate([b,(128+127*mask(b))[...,None]],-1);Image.fromarray(k.clip(0,255).astype('uint8')).save(O+'arme.webp',quality=86,exact=True);Image.fromarray(N[0].astype('uint8')).resize((1024,1024)).save(O+'arme_n.webp',quality=88)
    Image.fromarray(A[...,:3].clip(0,255).astype('uint8')).resize((900,900)).save('/tmp/rb/'+s+'.jpg')
