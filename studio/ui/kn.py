import cv2,numpy as np
from PIL import Image
U='/root/.claude/uploads/a42b8143-2102-55d1-b4d9-8f166cc50d9b/'
for f,n in(('66ceaa51','plain'),('972fabb6','plume')):
    im=Image.open(U+f+'-image.png');a=np.array(im);print(n,(a[...,3]==0).mean(),(a[...,3]==255).mean(),im.getbbox())
    im=im.crop(Image.fromarray(((a[...,3]>40)*255).astype(np.uint8)).getbbox());im.save('k_'+n+'.png');print(im.size)
im=cv2.imread(U+'617ca69c-image.png').astype(np.int32);mx=im.max(2);mn=im.min(2);bg=((mn>150)&(mx-mn<16)).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(bg,connectivity=4);k=np.zeros_like(bg)
H,W=bg.shape
for i in range(1,n):
    x,y,w,h,a=s[i];px=im[l==i];
    if x==0 or y==0 or x+w==W or y+h==H or (a>60 and (px[:,0]-px[:,2]).mean()<5): k[l==i]=1
k=cv2.dilate(k,np.ones((3,3),np.uint8));a=(1-k);n,l,s,_=cv2.connectedComponentsWithStats(a);big=sorted([i for i in range(1,n) if s[i,4]>8000],key=lambda i:s[i,0]);print([list(s[i]) for i in big])
fr=[]
for j,i in enumerate(big):
    x,y,w,h,_=s[i];m=((l==i)*255).astype(np.uint8)[y:y+h,x:x+w];c=np.dstack([im[y:y+h,x:x+w].astype(np.uint8),m]);sc=231/h
    p=c.astype(np.float32);al=p[...,3:]/255;p[...,:3]*=al;p=cv2.resize(p,(round(w*sc),231),interpolation=cv2.INTER_AREA);aa=p[...,3:]/255;p[...,:3]=np.where(aa>.02,p[...,:3]/np.maximum(aa,.02),0);p[...,3]=np.where(p[...,3]>110,255,0)
    cv2.imwrite(f'knight_start_{j}.png',np.clip(p,0,255).astype(np.uint8));fr.append(f'knight_start_{j}.png')
o=Image.new('RGB',(1300,860),(70,90,120));x=0
for f in fr:
    q=Image.open(f);o.paste(q,(x,0),q);x+=q.width+8
x=0
for j in range(4):
    q=Image.open(f'/home/user/ThePath/assets/sprites/knight_walk_{j}.png');o.paste(q,(x,240),q);x+=q.width+8
for j,f in enumerate(('k_plain.png','k_plume.png')):
    q=Image.open(f).convert('RGBA');q=q.resize((q.width*380//q.height,380));o.paste(q,(j*380,475),q)
o.save('zz.jpg')
