from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageEnhance
import numpy as np,random,math,sys
from fontTools.ttLib import TTFont
for n in('anton','permanent-marker'):
    f=TTFont(f'/tmp/f/fontsource-{n}-{"6.0.2" if n=="anton" else "6.0.0"}/package/files/{n}-latin-400-normal.woff2');f.flavor=None;f.save(f'/tmp/f/{n}.ttf')
rng=np.random.default_rng(4);random.seed(4)
def noise(w,h,s):a=Image.fromarray((rng.random((max(2,h//s),max(2,w//s)))*255).astype('uint8')).resize((w,h),Image.BICUBIC);return np.asarray(a).astype('f4')/255
# Schriftzug
S=2;W,H=1560*S,860*S;m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);f=ImageFont.truetype('/tmp/f/anton.ttf',400*S)
x=60*S
for c in'INVASION':d.text((x,20*S),c,font=f,fill=255);x+=d.textlength(c,font=f)+9*S
bb=m.getbbox();print(bb)
n=.55*noise(W,H,5)+.3*noise(W,H,18)+.15*noise(W,H,60);k=np.asarray(m).astype('f4')/255;ab=np.clip((n-.205)*11,0,1);k=k*(.15+.85*ab)
# Kratzer
kr=Image.new('L',(W,H),255);kd=ImageDraw.Draw(kr)
for _ in range(90):
    a,b=random.random()*W,random.random()*H;l=random.uniform(60,420)*S;w=math.radians(random.uniform(-24,-12));kd.line([a,b,a+l*math.cos(w),b+l*math.sin(w)],fill=random.randint(0,120),width=random.choice([1,1,2,3]))
k*=np.asarray(kr.filter(ImageFilter.GaussianBlur(.7)))/255.
yy=np.linspace(0,1,H)[:,None];top=np.array([246,243,234.]);bot=np.array([176,170,158.]);t=np.clip((yy*H-60*S)/(480*S),0,1)[...,None];rgb=(top*(1-t)+bot*t)*np.ones((H,W,1))*(.86+.28*noise(W,H,30)[...,None])
A=np.dstack([rgb.clip(0,255),k*255]).astype('uint8');T=Image.fromarray(A)
# Bodenfeld schräg darüber gepinselt
P=Image.new('L',(W,H),0);pd=ImageDraw.Draw(P);g=ImageFont.truetype('/tmp/f/permanent-marker.ttf',205*S);pd.text((0,0),'Bodenfeld',font=g,fill=255);P=P.crop(P.getbbox());R=Image.new('L',(P.width+240*S,P.height+160*S),0);R.paste(P,(120*S,60*S));rd=ImageDraw.Draw(R)
for i in range(46):
    y0=P.height+60*S+random.uniform(8,40)*S;a=random.uniform(110,220)*S;b=P.width+random.uniform(20,200)*S;rd.line([a,y0+random.uniform(-3,3)*S,(a+b)/2,y0-random.uniform(4,12)*S,b,y0-random.uniform(2,14)*S],fill=random.randint(90,255),width=random.choice([1,2,3,5])*S)
rn=np.asarray(R).astype('f4')/255*np.clip((.6*noise(R.width,R.height,4)+.4*noise(R.width,R.height,26)-.15)*9,.1,1);R=Image.fromarray((rn*255).astype('uint8')).rotate(9,Image.BICUBIC,expand=True)
pos=(250*S,318*S);full=Image.new('L',(W,H),0);full.paste(R,pos)
out=Image.new('RGBA',(W,H),(0,0,0,0));sh=ImageChops.lighter(T.split()[3],full).filter(ImageFilter.GaussianBlur(16*S)).point(lambda v:min(255,int(v*1.5)));out.paste((0,0,0,255),(0,0),sh);out.alpha_composite(T);sc=full.filter(ImageFilter.GaussianBlur(3*S)).point(lambda v:min(255,int(v*1.2)));out.paste((20,4,2,255),(4*S,6*S),sc)
rot=Image.new('RGBA',(W,H),(214,38,22,255));rot.putalpha(full);out.alpha_composite(rot);out=out.crop(out.getbbox()).resize([v//S for v in out.crop(out.getbbox()).size],Image.LANCZOS);print(out.size);out.save('/tmp/t/titel.png');
q=out.resize((1100,int(out.height*1100/out.width)),Image.LANCZOS);q.save('/home/claude/sniper/assets/titel.webp',quality=84,alpha_quality=90,method=6)
z=Image.new('RGB',out.size,(70,45,35));z.paste(out,(0,0),out);z.save('/tmp/t/s.jpg')
