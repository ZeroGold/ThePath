import cv2,numpy as np
from PIL import Image
# x0,y0,x1,y1 outer box · body rails bx0,bx1 · top rail y, bottom rail y · plaque box · tabs box · paper box · corner size
T=dict(
 games =dict(o=(103,322,655,1033),b=(113,352,643,1020),pl=(192,325,564,408),tab=(186,414,574,462),pa=(155,460,604,967),btn=[(232,950,526,1000)]),
 church=dict(o=(84,266,672,1058),b=(97,318,660,1048),pl=(196,268,558,372),tab=(150,445,606,497),pa=(136,497,620,1014)),
 misc  =dict(o=(82,262,674,1080),b=(98,336,658,1066),pl=(186,264,572,402),tab=(140,404,616,456),pa=(122,454,634,1036)),
 skills=dict(o=(80,326,676,1016),b=(98,372,658,1004),pl=(212,328,546,418),tab=(128,446,628,505),pa=(128,447,628,966)),
 weapons=dict(o=(62,286,694,1048),b=(78,330,680,1036),pl=(166,288,590,382),tab=(132,408,624,466),pa=(108,464,648,990)),
 witch =dict(o=(84,270,674,1058),b=(102,346,656,1046),pl=(196,272,560,424),tab=(156,434,602,486),pa=(134,482,622,1002)),
 rest  =dict(o=(64,312,692,1020),b=(80,350,676,1008),pl=(196,314,560,416),tab=(144,418,612,466),pa=(114,460,642,968)),
 acc   =dict(o=(82,326,674,1018),b=(94,384,664,1006),pl=(194,328,560,446),tab=(148,448,606,498),pa=(124,494,632,964)),
 armor =dict(o=(90,274,666,1064),b=(106,326,652,1050),pl=(186,276,568,382),tab=(150,390,606,442),pa=(126,436,630,1030)),
 map   =dict(o=(82,344,674,1002),b=(96,402,660,992),pl=(186,346,566,464),tab=(140,468,616,514),pa=(120,510,636,956)))
def cut(k):
    t=T[k];im=cv2.imread(k+'.png');H,W=im.shape[:2];x0,y0,x1,y1=t['o'];bx0,by0,bx1,by1=t['b'];p=t['pl']
    m=np.full((H,W),cv2.GC_BGD,np.uint8)
    m[y0:y1,x0:x1]=cv2.GC_PR_BGD
    m[by0-8:by1+6,bx0-6:bx1+6]=cv2.GC_PR_FGD
    m[p[1]:p[3],p[0]:p[2]]=cv2.GC_PR_FGD
    for cx in(x0,x1-60):
        for cy in(by0-10,y1-75): m[cy:cy+75,cx:cx+60]=np.where(m[cy:cy+75,cx:cx+60]==cv2.GC_PR_BGD,cv2.GC_PR_FGD,m[cy:cy+75,cx:cx+60])
    m[by0+8:by1-6,bx0+6:bx1-6]=cv2.GC_FGD
    m[p[1]+30:p[3]-10,p[0]+45:p[2]-45]=cv2.GC_FGD
    g=m[y0-30:y1+30,x0-30:x1+30].copy();r=im[y0-30:y1+30,x0-30:x1+30].copy()
    cv2.grabCut(r,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    a=((g==1)|(g==3)).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(a);a=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
    # the long rails are straight: never let the mask wander there
    ox,oy=x0-30,y0-30;ys=slice(by0+110-oy,by1-90-oy);a[ys,:]=0;a[ys,bx0-ox:bx1-ox]=1
    al=cv2.GaussianBlur((a*255).astype(np.float32),(3,3),0)
    al=al[30:-30,30:-30]
    return im[y0:y1,x0:x1],al
if __name__=='__main__':
    tiles=[]
    for k in T:
        im,al=cut(k);np.save(k+'_a.npy',al);bg=np.zeros_like(im);bg[:]=(200,60,200)
        c=(im*(al[...,None]/255)+bg*(1-al[...,None]/255)).astype(np.uint8);h=np.vstack([c[:190],np.zeros((6,c.shape[1],3),np.uint8),c[-130:]])
        tiles.append(cv2.copyMakeBorder(h,0,6,0,640-h.shape[1],cv2.BORDER_CONSTANT))
    cv2.imwrite('cut.jpg',np.vstack([np.hstack(tiles[i:i+2]) for i in range(0,10,2)]))
