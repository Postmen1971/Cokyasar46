import cv2,numpy as np,json,glob,base64
D=glob.glob('/tmp/claude-tool-results/*/')[0]
f=lambda s:cv2.imread(glob.glob(D+'*'+s+'*')[0])
S=.5081
sh={'A1':(f('jbs4ia'),37.05394,37.5234),'B1':(f('xhiejl'),37.0577,37.5234),'A2':(f('bmpp1i'),37.05394,37.5201),'B2':(f('g7jqz8'),37.0577,37.5201)}
z16=f('sujzof')
def W(k,x,y):
    if k=='Z': return ((x-652.5)*2.0325,-(y-487)*2.0325)
    _,lo,la=sh[k]; return ((lo-37.054)*88322+(x-652.5)*S,(la-37.5211)*110990-(y-487)*S)
# mosaic .4 m/px ; x -420..760, y -330..520
R=.4;X0,X1,Y0,Y1=-430,620,-330,500
w,h=int((X1-X0)/R),int((Y1-Y0)/R)
mos=np.zeros((h,w,3),np.uint8);
for k,(im,lo,la) in sh.items():
    m=im.copy(); m[:54]=0; m[:455,:330]=0; m[50:392,1262:]=0; m[902:,890:]=0; m[882:,:70]=0
    x0,y0=W(k,0,0)
    M=np.float32([[S/R,0,(x0-X0)/R],[0,S/R,(Y1-y0)/R]])
    o=cv2.warpAffine(m,M,(w,h),flags=cv2.INTER_CUBIC,borderValue=0)
    ok=o.sum(2)>200; ok=cv2.erode(ok.astype(np.uint8),np.ones((5,5)))>0
    mos[ok&(mos.sum(2)==0)]=o[ok&(mos.sum(2)==0)]
cv2.imwrite('/tmp/mos.png',mos)
c=np.array([201,208,217]) # bgr
d=np.abs(mos.astype(int)-c).max(2)
mask=((d<9)).astype(np.uint8)
mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,ce=cv2.connectedComponentsWithStats(mask,connectivity=4)
sat=f('zk12cl')
B=[]
for i in range(1,n):
    if st[i,4]*R*R<10: continue
    m=(lab==i).astype(np.uint8)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    (cx,cy),(bw,bh),an=cv2.minAreaRect(max(cs,key=len))
    # rotate & decompose
    M=cv2.getRotationMatrix2D((cx,cy),an,1); P=int(max(bw,bh))+12
    M[0,2]+=P-cx;M[1,2]+=P-cy
    r=(cv2.warpAffine(m*255,M,(2*P,2*P))>127).astype(np.uint8)
    rects=[];tot=r.sum()
    for _ in range(3):
        # largest rectangle in binary
        best=(0,);H=np.zeros(r.shape[1],int)
        for yy in range(r.shape[0]):
            H=np.where(r[yy],H+1,0);sk=[]
            for xx in range(len(H)+1):
                hh=H[xx] if xx<len(H) else 0;s0=xx
                while sk and sk[-1][1]>=hh:
                    s0,hp=sk.pop();a=hp*(xx-s0)
                    if a>best[0]: best=(a,s0,xx,yy-hp+1,yy+1)
                sk.append((s0,hh))
        a=best[0]
        if a*R*R<(7 if rects else 5) or (rects and a<.07*tot): break
        _,xa,xb,ya,yb=best
        rects.append((xa,xb,ya,yb)); r[max(0,ya-1):yb+1,max(0,xa-1):xb+1]=0
    Mi=cv2.invertAffineTransform(M);out=[]
    for xa,xb,ya,yb in rects:
        px,py=Mi@np.array([(xa+xb)/2,(ya+yb)/2,1])
        out.append([round(X0+px*R,1),round(Y1-py*R,1),round((xb-xa)*R+.7,1),round((yb-ya)*R+.7,1)])
    if not out: continue
    # roof tone from the overview: 1 = red tiles, 0 = grey/other
    gx=int(775+(out[0][0]-252.6)*.9916);gy=int(318-(out[0][1]-191.8));red=1
    if 0<gx<1300 and 0<gy<900 and not(gx<450 and gy<150):
        p=sat[max(0,gy-5):gy+6,max(0,gx-5):gx+6].reshape(-1,3).astype(int)
        red=int(((p[:,2]-p[:,1]>38)&(p[:,2]>110)).mean()>.18)
    B.append([round(float(an),1),red]+out)
rm=sat.astype(int);rm=((rm[:,:,2]-rm[:,:,1]>38)&(rm[:,:,2]>110)).astype(np.float32);rs=cv2.blur(rm,(9,9))
C=np.array([b[2][:2] for b in B]);best=(-1,)
for sx in np.arange(.94,1.04,.01):
  for sy in np.arange(.94,1.06,.01):
    for ox in range(-14,15,2):
      for oy in range(-14,15,2):
        gx=(775+ox+(C[:,0]-252.6)*sx).astype(int);gy=(318+oy-(C[:,1]-191.8)*sy).astype(int)
        k=(gx>5)&(gx<1255)&(gy>150)&(gy<900);sc=rs[gy[k],gx[k]].sum()
        if sc>best[0]: best=(sc,sx,sy,ox,oy)
print('align',best);_,sx,sy,ox,oy=best
for b in B:
    gx=int(775+ox+(b[2][0]-252.6)*sx);gy=int(318+oy-(b[2][1]-191.8)*sy)
    b[1]=int(rs[gy,gx]>.25) if 5<gx<1255 and (gy>150 or gx>460) and gy>4 else 1
print(len(B),'houses',sum(b[1] for b in B),'red',sum(len(b)-2 for b in B),'parts')
Rd={ # name:(width,type,[(sheet,x,y)...])  type 0 asphalt 1 lane 2 dirt
'hwyW':(8,0,[('Z',150,352),('Z',326,322),('Z',390,316),('Z',415,318),('Z',480,335)]),
'hwyE':(8,0,[('Z',480,335),('Z',605,245),('Z',630,222),('Z',700,175),('Z',860,50)]),
'main':(6.5,0,[('Z',480,335),('A1',40,452),('A1',212,618),('A1',323,719),('A1',380,775),('A1',460,870),('A2',460,150),('A2',515,208),('A2',580,278),('A2',665,370),('A2',700,422),('A2',738,447),('A2',795,460),('A2',855,471),('A2',890,487),('A2',928,505),('A2',960,528),('A2',993,568),('A2',1030,597),('A2',1080,589),('A2',1110,602)]),
'r1':(5,1,[('A1',380,775),('A1',405,752),('A1',470,717),('A1',498,704),('A1',565,707),('A1',615,702),('A1',725,702),('A1',748,720),('A1',775,768),('A1',792,804)]),
'r2':(5,1,[('A1',565,707),('A1',600,725),('A1',622,732),('A1',668,736),('A1',700,755),('A1',745,783),('A1',765,812),('A1',768,828),('A1',760,860),('A2',752,150),('A2',747,190),('A2',746,237),('A2',758,254),('A2',782,251),('A2',810,254),('A2',828,268)]),
'r3':(5,1,[('A1',765,812),('A1',792,804),('A1',820,798),('A1',880,770),('A1',902,745),('A1',930,722),('A1',972,742),('A1',988,747),('A1',1060,690),('A1',1160,612)]),
'r3b':(4.5,1,[('A1',930,722),('A1',943,692),('A1',980,658)]),
'r4':(5,1,[('A1',1160,612),('A1',1177,570),('A1',1197,480),('A1',1203,415),('B1',660,412)]),
'r5':(3.6,2,[('A1',1177,574),('B1',600,567),('B1',653,567),('B1',755,512)]),
'r6':(5,1,[('A1',1160,612),('B1',577,752),('B1',610,780),('B1',642,833),('B2',646,186)]),
'r7':(5,1,[('B1',577,752),('B1',523,800),('B1',437,819),('A2',1003,170)]),
'r7b':(3.6,1,[('A1',880,770),('A1',903,825),('A1',918,840),('A1',990,888),('A2',1003,170)]),
'r8':(5,1,[('A2',1003,170),('A2',1017,203),('A2',1050,252),('A2',1093,290),('A2',1030,352),('A2',1018,395),('A2',990,420),('A2',945,443),('A2',875,460),('A2',855,471)]),
'r9':(5,1,[('A2',660,365),('A2',700,338),('A2',752,303),('A2',795,280),('A2',828,268),('A2',887,291),('A2',933,280),('A2',1017,203)]),
'r9b':(4.5,1,[('A2',933,280),('A2',963,312)]),
'r10':(5,1,[('A2',1093,290),('B2',520,247),('B2',567,210),('B2',646,186),('B2',670,188),('B2',740,155),('B2',800,140),('B2',840,125),('B2',935,115)]),
'r10b':(4.5,1,[('B2',670,188),('B2',740,228),('B2',758,247)]),
'r11':(5,1,[('B2',840,125),('B1',845,780),('B1',835,722),('B1',857,645),('B1',870,625),('B1',845,470),('B1',828,405),('B1',850,395),('B1',893,386),('B1',910,378),('B1',902,265),('B1',912,187)]),
'r12':(4.5,1,[('B1',857,645),('B1',823,558),('B1',823,540),('B1',811,487)]),
'r13':(4.8,1,[('A2',515,208),('A2',470,280),('A2',464,318),('A2',475,375),('A2',487,395),('A2',530,350),('A2',563,310),('A2',580,278)]),
'r14':(5,1,[('A2',928,505),('A2',985,480),('A2',1045,462),('A2',1115,450),('A2',1210,472)]),
'r14t':(3.4,2,[('B2',557,472),('B2',605,473),('B2',655,466),('B2',700,472),('B2',735,487),('B2',790,505),('B2',825,520),('B2',862,550),('B2',930,575),('B2',985,605),('B2',1015,632),('B2',1015,660),('B2',990,705),('B2',975,755),('B2',905,800),('B2',892,828)]+[('Z',760+a/2.4,520+b/2.4) for a,b in [(290,295),(325,375),(350,440),(362,478),(330,478),(300,470),(275,500),(277,560),(320,630),(395,640),(430,680),(485,687)]]),
'r15':(3.6,1,[('A2',700,422),('A2',748,400)]),
'r15b':(3.4,1,[('A2',714,432),('A2',714,455),('A2',725,477)]),
'r16t':(3.4,2,[('B2',935,115),('B2',1080,175),('B2',1138,194),('B2',1195,191),('B2',1280,172)])}
roads=[[k,a,t,[[round(v,1) for v in W(*p)] for p in ps]] for k,(a,t,ps) in Rd.items()]
# forest mask 10 m from overview: x -700..900 , y -700..560
fw,fh=160,126;bits=[]
hsv=z16.astype(int)
g=((np.abs(hsv-np.array([160,209,173])).max(2)<14)).astype(np.uint8);g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7)))
for j in range(fh):
    for i in range(fw):
        x=-700+i*10+5;y=560-j*10-5;px=int(652.5+x/2.0325);py=int(487-y/2.0325)
        v=0
        if 0<=px<1262 and 55<py<905:
            v=int(g[py,px]) if not(px<326 and py<452) else 0
        elif py>=905 or px>=1262: v=1
        bits.append(v)
b=np.packbits(np.array(bits,np.uint8)).tobytes()
near=[661,704,728,744,781,816,797,786,816,812,686,689,698,728,738,770,764,772,773,786,667,656,676,704,705,718,722,746,735,751,642,673,686,676,679,690,731,744,714,737,638,648,662,663,687,690,699,708,693,717,626,632,644,665,679,671,678,689,682,700,632,644,655,655,655,662,671,685,674,679,639,649,646,641,644,654,660,669,657,673,632,632,629,626,630,632,635,637,643,649,617,614,622,622,629,638,644,651,656,651]
far=[769,646,585,579,595,613,655,682,711,729,738,791,734,614,609,632,693,747,774,781,620,652,630,641,729,742,720,783,873,895,633,577,570,600,714,793,813,841,928,1015,570,550,574,586,656,728,743,934,992,1171,544,557,580,596,611,658,689,810,982,1088,544,569,592,612,622,736,778,751,783,905,561,583,598,621,623,650,683,715,776,839,583,607,634,645,675,686,726,722,816,868,615,655,690,740,779,804,804,887,787,813]
assert len(near)==len(far)==100
js='''// Karte von Çokyaşar. Koordinaten in Metern: x nach Osten, y nach Norden, Nullpunkt 37.5211 N, 37.0540 E.
// Straßen, Häuser und Wald: © OpenStreetMap-Mitwirkende (ODbL). Höhen: SRTM (NASA), über Open Topo Data.
window.MAP={
// Häuser: [Drehung in Grad, rotes Ziegeldach 1/0, [Mitte x, Mitte y, Breite, Tiefe], ...]
houses:[
'''+',\n'.join(json.dumps(b,separators=(',',':')) for b in B)+'''],
// Straßen: [Name, Breite, Art (0 Asphalt, 1 Dorfstraße, 2 Feldweg), Punkte]
roads:[
'''+',\n'.join(json.dumps(r,separators=(',',':')) for r in roads)+'''],
// Wald, 160 x 126 Felder zu 10 m, ab x=-700, y=560
forest:"'''+base64.b64encode(b).decode()+'''",
// Höhen in m, 10 x 10 Punkte, Süd nach Nord: nah (37.5145-37.5280, 37.0460-37.0630) und weit (37.470-37.578, 36.985-37.121)
near:'''+json.dumps(near)+',\nfar:'+json.dumps(far)+'\n};\n'
open('map.js','w').write(js);print(len(js))
v=mos.copy()
to=lambda x,y:(int((x-X0)/R),int((Y1-y)/R))
for b in B:
    for x,y,a,bb in b[2:]:
        q=cv2.boxPoints((to(x,y),(a/R,bb/R),b[0])).astype(int);cv2.polylines(v,[q],1,(0,0,255) if b[1] else (255,0,0),2)
for r in roads: cv2.polylines(v,[np.array([to(*p) for p in r[3]])],0,(0,160,0),2)
cv2.imwrite('/tmp/v.png',cv2.resize(v,None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA))
