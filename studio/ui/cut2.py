import cut,sys,cv2,numpy as np
from PIL import Image
U='/root/.claude/uploads/a42b8143-2102-55d1-b4d9-8f166cc50d9b/'
N=dict(gen='6c7f7302',theater='086554eb',castle='95606e5c',forest='90acabe5',volcano='db4dd39a')
for k,v in N.items(): Image.open(U+v+'-image.jpg').convert('RGB').save(k+'.png')
T2=dict(
 gen=dict(o=(44,190,712,1144),b=(54,250,702,1134),pl=(114,192,642,302),tab=(102,306,654,360),pa=(82,356,674,1108)),
 theater=dict(o=(66,306,690,1030),b=(82,360,674,1018),pl=(222,308,534,430),tab=(142,436,536,478),pa=(124,474,634,972)),
 castle=dict(o=(54,242,702,1118),b=(80,304,676,1076),pl=(196,244,560,362),tab=(144,416,612,466),pa=(122,470,634,1030)),
 forest=dict(o=(34,210,722,1146),b=(70,326,686,1124),pl=(224,212,532,372),tab=(134,392,500,444),pa=(118,444,638,1066)),
 volcano=dict(o=(56,200,700,1128),b=(88,300,668,1102),pl=(194,202,562,384),tab=(152,396,604,450),pa=(128,446,628,1052)))
cut.T.update(T2)
def soft(k):
    # same cut, but the sides may wander (vines, spikes, gems)
    t=T2[k];im=cv2.imread(k+'.png');H,W=im.shape[:2];x0,y0,x1,y1=t['o'];bx0,by0,bx1,by1=t['b'];p=t['pl']
    m=np.full((H,W),cv2.GC_BGD,np.uint8);m[y0:y1,x0:x1]=cv2.GC_PR_BGD;m[by0-8:by1+8,bx0-8:bx1+8]=cv2.GC_PR_FGD;m[p[1]:p[3],p[0]:p[2]]=cv2.GC_PR_FGD
    m[by0+12:by1-10,bx0+10:bx1-10]=cv2.GC_FGD
    if k=='forest':m[214:318,224:532]=cv2.GC_PR_BGD;cv2.ellipse(m,(378,350),(134,118),0,180,360,int(cv2.GC_PR_FGD),30);cv2.ellipse(m,(378,350),(134,118),0,195,345,int(cv2.GC_FGD),8)
    a0,a1=y0-30,y1+30;g=m[a0:a1,x0-30:x1+30].copy();r=im[a0:a1,x0-30:x1+30].copy()
    cv2.grabCut(r,g,None,np.zeros((1,65)),np.zeros((1,65)),7,cv2.GC_INIT_WITH_MASK)
    a=((g==1)|(g==3)).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(a);a=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
    return im[y0:y1,x0:x1],cv2.GaussianBlur((a*255).astype(np.float32),(3,3),0)[30:-30,30:-30]
if __name__=='__main__':
    ts=[]
    for k in T2:
        im,al=soft(k);bg=np.zeros_like(im);bg[:]=(200,60,200);c=(im*(al[...,None]/255)+bg*(1-al[...,None]/255)).astype(np.uint8);ts.append(cv2.copyMakeBorder(c,0,960-c.shape[0],0,700-c.shape[1],cv2.BORDER_CONSTANT))
    cv2.imwrite('cut2.jpg',cv2.resize(np.hstack(ts),None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
