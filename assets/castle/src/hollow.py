"""Second-half attack poses: his smoke head put onto the helmeted poses, plus the Helmet icon. Run from assets/castle."""
from PIL import Image,ImageDraw,ImageFilter,ImageChops
sm=Image.open("black_knight_smoke_b.png").convert("RGBA");head=sm.crop((325,0,535,212))
m=Image.new("L",head.size,0);ImageDraw.Draw(m).polygon([(0,0),(210,0),(210,150),(150,188),(105,204),(60,188),(0,150)],fill=255)
m=m.filter(ImageFilter.GaussianBlur(5));head.putalpha(ImageChops.multiply(head.getchannel("A"),m))
# pose: (face centre x, y; height of the head; tilt; the old helmet to clear)
P={"slash":(203,53,104,-6,[(158,0),(230,0),(228,40),(216,84),(196,82),(178,62),(160,40)]),
   "staff":(163,71,84,0,[(130,34),(196,34),(194,70),(182,90),(165,97),(148,90),(134,70)]),
   "bow":(152,76,88,0,[(118,38),(190,38),(188,66),(172,84),(152,88),(136,88),(122,70)])}
for k,(cx,cy,h,r,poly) in P.items():
    i=Image.open(f"black_knight_{k}.png").convert("RGBA")
    q=Image.new("L",i.size,255);ImageDraw.Draw(q).polygon(poly,fill=0);q=q.filter(ImageFilter.GaussianBlur(1.2))
    i.putalpha(ImageChops.multiply(i.getchannel("A"),q))
    s=head.resize((round(210*h/212),h),Image.LANCZOS).rotate(r,Image.BICUBIC,expand=True)
    L=Image.new("RGBA",i.size);L.paste(s,(round(cx-s.width/2),round(cy-s.height*.62)));Image.alpha_composite(i,L).save(f"hollow_{k}.png",optimize=True)
# the powered-up pose faces us, so a bad fit shows: the whole helmet goes (wings, horns and all), the glow behind it is filled
# in from around it, and the head goes in at full size with its neck down inside the collar
import numpy as np
i=Image.open("black_knight_overdrive.png").convert("RGBA");q=Image.new("L",i.size,0)
ImageDraw.Draw(q).polygon([(181,40),(191,4),(248,4),(258,40),(257,68),(248,80),(242,92),(239,99),(219,114),(199,99),(196,92),(188,82),(180,68)],fill=255)
a=np.asarray(i).astype(float);gone=np.asarray(q)>0;body=np.zeros(gone.shape,bool);body[96:,:]=1
al=a[...,3:]/255;k=(~gone&~(a[...,:3].max(2)<70))[...,None].astype(float);pre=np.dstack([a[...,:3]*al,al])*k
K=np.exp(-(np.arange(-27,28)/9)**2/2);K/=K.sum();conv=lambda v:np.convolve(v,K,"same")
blur=lambda x:np.apply_along_axis(conv,1,np.apply_along_axis(conv,0,x))
f=blur(pre)/np.maximum(blur(k),1e-3);soft=np.asarray(q.filter(ImageFilter.GaussianBlur(1))).astype(float)[...,None]/255
base=np.dstack([a[...,:3]*al,al]);out=base*(1-soft)+f*soft;A=np.maximum(out[...,3:],1e-4)
bg=Image.fromarray(np.dstack([np.clip(out[...,:3]/A,0,255),out[...,3]*255]).round().astype("uint8"),"RGBA")
h2=sm.crop((310,0,520,240));m=Image.new("L",h2.size,0)
ImageDraw.Draw(m).polygon([(8,0),(205,0),(205,120),(180,150),(135,166),(126,190),(116,212),(80,224),(60,208),(66,182),(52,164),(24,150),(4,110)],fill=255)
h2.putalpha(ImageChops.multiply(h2.getchannel("A"),m.filter(ImageFilter.GaussianBlur(3))))
Z=.5;L=Image.new("RGBA",i.size);L.paste(h2.resize((round(210*Z),round(240*Z)),Image.LANCZOS),(round(219-95*Z),round(82-157*Z)))
c=Image.new("L",i.size,0);ImageDraw.Draw(c).polygon([(0,380),(0,101),(196,101),(203,106),(219,114),(235,106),(242,101),(434,101),(434,380)],fill=255)
L.putalpha(ImageChops.multiply(L.getchannel("A"),ImageChops.invert(c.filter(ImageFilter.GaussianBlur(.7)))))
Image.alpha_composite(bg,L).save("hollow_overdrive.png",optimize=True)
hm=Image.open("black_knight_helmet.png").convert("RGBA").crop((335,0,525,205));q=Image.new("L",hm.size,0)
ImageDraw.Draw(q).polygon([(0,0),(190,0),(190,120),(150,160),(128,185),(95,200),(62,185),(40,160),(0,120)],fill=255);hm.putalpha(ImageChops.multiply(hm.getchannel("A"),q.filter(ImageFilter.GaussianBlur(1))))
hm=hm.crop(hm.getchannel("A").getbbox());hm.save("helm.png");print(hm.size)
