"""Cut the boss art into sprites: python3 src/cut.py (run from assets/castle; needs pillow, numpy, scipy)."""
from PIL import Image
import numpy as np
from scipy import ndimage as nd
PANELS={"idle":(0,80,408,450),"overdrive":(408,72,864,472),"slash":(0,518,434,815),"staff":(440,512,864,812),"bow":(262,800,705,1145)}
TEXT=[(100,855,345,900),(500,470,770,514),(100,470,330,514)]
# white that belongs to the drawing: faces, the mirror, the glow on his chest
KEEP=[(140,130,195,195),(210,120,275,210),(590,120,665,215),(600,205,655,250),(195,540,270,640),(585,545,650,625),(390,845,470,915)]
def key(path):
    im=np.asarray(Image.open(path).convert("RGB")).astype(float);lo=im.min(2)
    for x0,y0,x1,y1 in TEXT: im[y0:y1,x0:x1]=255;lo[y0:y1,x0:x1]=255
    lab,n=nd.label(lo>=240);paper=lab==lab[2,2]
    # paper seen through a gap (bow string, bent arm): big and flat pure white
    ids=np.arange(1,n+1);size=nd.sum(lo>0,lab,ids);mean=nd.mean(lo,lab,ids);mid=nd.center_of_mass(lo>0,lab,ids)
    for i,s,m,(y,x) in zip(ids,size,mean,mid):
        if s>=70 and m>=245.5 and not any(a<=x<=c and b<=y<=d for a,b,c,d in KEEP): paper|=lab==i
    a=1-lo/255                                   # how much ink sits on the white paper
    d=nd.distance_transform_edt(~paper)
    solid=np.clip((d-3)/12,0,1)                  # deep inside the drawing: opaque
    al=np.clip(np.maximum(a*1.05,solid),0,1);al[paper]=0
    col=np.where(al[...,None]>.02,(im-255*(1-al[...,None]))/np.maximum(al[...,None],.02),0)
    out=np.dstack([np.clip(col,0,255),al*255]).round().astype("uint8")
    lb,k=nd.label(out[...,3]>20);sz=nd.sum(out[...,3]>20,lb,np.arange(1,k+1))   # jpeg crumbs
    out[np.isin(lb,np.where(sz<12)[0]+1)]=0;out[out[...,3]<10]=0
    return Image.fromarray(out)
def save(im,name):
    im=im.crop(im.getchannel("A").point(lambda v:255*(v>12)).getbbox());im.save(name+".png",optimize=True);print(name,im.size)
for who in("jester","black_knight"):
    s=key(f"src/{who}_sheet.jpg")
    for n,b in PANELS.items(): 
        p=s.crop(b)
        if n=="bow": p.paste((0,0,0,0),(330,0,p.width,16))   # tips of the staff panel's flames
        save(p,f"{who}_{n}")
for n in("helmet","smoke_a","smoke_b"):
    a=np.array(Image.open(f"src/black_knight_{n}.png").convert("RGBA"));al=a[...,3]
    lb,k=nd.label(al>40);sz=nd.sum(al>40,lb,np.arange(1,k+1));main=np.isin(lb,np.where(sz>25)[0]+1)
    al[~nd.binary_dilation(main,iterations=4)]=0;al[al<14]=0;a[al==0]=0
    # one frame for all three, so the head can change without the body moving
    im=Image.fromarray(a).crop((0,110,864,1020));im=im.resize((691,728),Image.LANCZOS);im.save(f"black_knight_{n}.png",optimize=True);print(n,im.size)
