# entfernt großflächige Helligkeitsflecken, damit Kacheln nicht als Muster auffallen
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
S,D=sys.argv[1:3]
for n,hp,sat,con,gain in [('forest',.8,.9,1,1),('gravel',.9,.7,.9,.85),('grass',.85,.62,.95,.9),('dirt',.85,1,.9,1),('mud',.8,1,1,1),('concrete',.92,.5,.55,1.12),('asphalt',.9,.6,.8,1),('desert',.8,1,1,1),('dune',.85,1,1,1),('scrub',.7,.85,1,1),('snow',.9,1,1,1),('sand',.8,1,1,1),('metal',.6,.8,.9,1),('granite',.7,.8,1,.8),('rock',.7,.85,1,.85)]:
    a=np.asarray(Image.open(f'{S}/{n}.webp').convert('RGB')).astype(float);m=a.mean((0,1));b=np.stack([gf(a[...,i],a.shape[0]*.09,mode='wrap') for i in range(3)],-1);a=a-(b-m)*hp
    l=a.mean(-1,keepdims=True);a=l+(a-l)*sat;a=(m.mean()+(m-m.mean())*sat+(a-(m.mean()+(m-m.mean())*sat))*con)*gain
    print(n,m.round(),a.mean((0,1)).round());Image.fromarray(a.clip(0,255).astype('uint8')).save(f'{D}/{n}.webp',quality=84)
