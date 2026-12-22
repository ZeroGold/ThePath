"""Clean the castle monsters: python3 src/cut_monsters.py (run from assets/castle; needs pillow, numpy, scipy)."""
from PIL import Image
import numpy as np
from scipy import ndimage as nd
for n in("shade","wraith","archer","soldier","bulwark","twinshield","elite"):
    a=np.array(Image.open(f"src/{n}.png").convert("RGBA"));al=a[...,3]
    lb,k=nd.label(al>40);sz=nd.sum(al>40,lb,np.arange(1,k+1));main=np.isin(lb,np.where(sz>25)[0]+1)
    al[~nd.binary_dilation(main,iterations=4)]=0;al[al<14]=0;a[al==0]=0
    im=Image.fromarray(a);im=im.crop(im.getchannel("A").point(lambda v:255*(v>20)).getbbox())
    h=720;im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS);im.save(n+".png",optimize=True);print(n,im.size)
