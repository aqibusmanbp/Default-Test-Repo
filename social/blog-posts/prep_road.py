import sys,numpy as np
from PIL import Image
src,out=sys.argv[1:3]
for n in ['horse','inside','motor','bus39','rear','officials']:
    m=np.array(Image.open(f'{src}/{n}.png').convert('RGBA'));a=m[...,3].astype(int);a[a<40]=0;a[a>235]=255;m[...,3]=a
    ys,xs=np.where(a>120);im=Image.fromarray(m).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));im.save(f'{out}/road_{n}.png');print(n,im.size)
for i in (1,2,3):
    m=np.array(Image.open(f'{src}/bg{i}.png').convert('RGB')).astype(float);sky=np.median(m[:600].reshape(-1,3),0)
    m=np.clip(m*(np.array([253,241,219])/sky),0,255);m[:640]=[253,241,219];Image.fromarray(m.astype('uint8')).save(f'{out}/road_bg{i}.png')
