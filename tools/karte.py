import cv2,numpy as np,json,math
MP=156543.034*math.cos(math.radians(48.695))/2**18/(1527/1920);CX,CY=763.5,416;DY=(48.69580-48.69330)*111200;OZ=120
def w(img,x,y):return ((x-CX)*MP,(y-CY)*MP+(DY if img=='s' else 0)-OZ)
B=[]
for f in'ns':
    im=cv2.imread(f+'.jpg').astype(int);t=np.array([0xc9,0xd0,0xd9]);m=(np.abs(im-t).max(-1)<9).astype('uint8');m[:44]=0;m[:387,:280]=0;m[:340,1490:]=0
    txt=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3)));n,l,st,_=cv2.connectedComponentsWithStats(txt,connectivity=4)
    for i in range(1,n):
        if st[i,4]<28:continue
        c=(l==i).astype('uint8');cs,_=cv2.findContours(c,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c0=max(cs,key=cv2.contourArea);(x,y),(a,b),r=cv2.minAreaRect(c0);a+=1.6;b+=1.6;fill=cv2.contourArea(c0)/max(1,(a-1.6)*(b-1.6))
        if min(a,b)*MP<2.4:continue
        X,Z=w(f,x,y);A=math.radians(r)
        if a<b:a,b=b,a;A+=math.pi/2
        if f=='n' and Z>25 or f=='s' and Z<=25:continue
        q=math.sqrt(min(1,fill+.06));B.append([round(X,1),round(Z,1),round(((A+math.pi/2)%math.pi)-math.pi/2,3),round(a*MP*(q if fill<.8 else 1),1),round(b*MP*(q if fill<.8 else 1),1)])
# Schule, Kirchen, Spielplatz weglassen
ex=[('n',160,640,335,789),('s',0,43,350,345),('n',495,565,575,645),('s',1100,380,1305,520),('s',495,43,570,80)]
def out(b):
    for f,x0,y0,x1,y1 in ex:
        p=w(f,x0,y0);q=w(f,x1,y1)
        if p[0]<b[0]<q[0] and p[1]<b[1]<q[1]:return True
    return abs(b[0])>306 or abs(b[1])>306
B=[b for b in B if not out(b)]
R={'KSS':[('n',278,170),('n',330,188),('n',420,222),('n',540,262),('n',610,290),('n',655,330),('n',703,382),('n',725,420),('n',738,450),('n',750,500),('n',757,560),('n',765,590),('n',772,630),('s',780,110),('s',800,190),('s',812,222),('s',850,290),('s',900,360),('s',957,432),('s',1000,490),('s',1019,540),('s',1020,575)],
'Fuchseck':[('n',296,43),('n',285,330),('n',283,480),('n',268,638)],'Heine':[('n',290,330),('n',400,375),('n',520,420),('n',600,443),('n',670,450),('n',735,444)],
'Hauff':[('n',283,480),('n',400,515),('n',560,562),('n',576,580),('n',660,580),('n',762,580)],'Kinkel':[('n',576,580),('n',585,660),('s',598,190),('s',606,290),('s',585,400),('s',555,505)],
'Froebel':[('n',268,638),('n',395,668),('n',490,658),('n',585,660)],'Staebler':[('n',395,668),('s',388,165),('s',375,260),('s',362,355)],'Bossler':[('s',390,163),('s',598,190)],'Kornberg':[('s',382,232),('s',603,268)],'Sielen':[('s',370,290),('s',598,345)],
'Keck':[('s',245,365),('s',362,355),('s',480,390),('s',590,425),('s',700,450),('s',807,462),('s',890,455),('s',957,432)],'Holz':[('s',110,410),('s',240,440),('s',560,507),('s',850,587),('s',1020,575),('s',1405,555)],
'Hart':[('s',762,19),('s',900,99),('s',1040,170),('s',1200,252),('s',1245,320),('s',1303,450)],'Damaschke':[('n',703,382),('n',750,364),('n',880,388),('n',970,408)],'Kolbe':[('n',780,43),('n',840,130),('n',905,290),('n',970,408)],'Gruenen':[('n',610,268),('n',910,295)],'Wasser':[('n',615,43),('n',611,290)],'Scharf':[('n',615,130),('n',840,155)],
'Reut':[('n',985,43),('n',990,270),('n',1075,445),('n',1140,575),('n',1240,789)],'Bahn':[('n',845,43),('n',930,230),('n',1045,480),('n',1130,650),('n',1215,800),('s',1290,360),('s',1380,540)],'B10':[('s',60,668),('s',700,632),('s',1410,604)]}
P={k:[[round(v,1) for v in w(*p)] for p in l] for k,l in R.items()}
json.dump({'b':B,'r':P},open('gp.json','w'),separators=(',',':'));print(len(B))
im=np.full((1300,1300,3),225,'uint8');T=lambda x,z:(int(x*2+650),int(z*2+650))
for k,l in P.items():cv2.polylines(im,[np.array([T(*p) for p in l])],0,(0,120,255) if k=='KSS' else (255,255,255),12);
for b in B:cv2.fillPoly(im,[cv2.boxPoints((T(b[0],b[1]),(b[3]*2,b[4]*2),math.degrees(b[2]))).astype(int)],(110,120,150))
cv2.imwrite('/tmp/t/s.jpg',im)
