import cv2,numpy as np,json
from cut import T,cut
import cut2
NEW=list(cut2.T2)
G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
# half outlines (left side), traced
TOP=dict(
 misc=[(378,262),(378,267),(371,279),(366,289),(355,280),(340,280),(325,289),(310,292),(303,285),(297,287),(297,293),(301,299),(250,299),(231,293),(230,306),(222,300),(213,303),(205,316),(196,319),(195,327),(183,333),(167,333),(160,327),(85,327)],
 skills=[(378,331),(366,341),(356,341),(350,336),(335,343),(260,343),(250,339),(241,364),(232,350),(214,374),(206,374),(206,361),(176,361),(176,366),(157,366),(161,358),(85,358)],
 witch=[(377,277),(366,292),(361,305),(350,296),(333,296),(311,297),(303,311),(296,303),(288,304),(287,310),(292,318),(253,318),(243,308),(224,333),(221,333),(203,352),(197,341),(192,339),(194,333),(88,333)])
#  left edge: corner x, rail x, corner top y, bracket ends, bottom bracket starts, bottom y, bracket end x, rail bottom
SIDE=dict(games=(106,112,328,424,430,938,944,1030,186,176,1025),witch=(88,97,333,435,443,943,948,1050,193,200,1045),misc=(87,94,327,400,409,996,1003,1074,152,160,1069),church=(90,94,310,394,404,967,973,1053,173,178,1050),acc=(88,89,371,470,471,900,901,1010,190,191,1008),map=(88,91,392,470,480,910,918,996,170,178,988))
PAPERY=dict()
meta={}
def mirror(k,im,al):
    x0,y0,x1,y1=T[k]['o'];w=im.shape[1]
    t=T[k]['tab'][1] if T[k]['tab'] else T[k]['pa'][1]
    h=t-y0-2
    if k=='games':
        c=66;hh=388-y0;im[:hh,w-c:]=im[:hh,:c][:,::-1];al[:hh,w-c:]=al[:hh,:c][:,::-1]
    else:
        c=w//2;im[:h,w-c:]=im[:h,:c][:,::-1]
        if k in NEW:al[:h,w-c:]=al[:h,:c][:,::-1]
    if k!='games' and k not in NEW:al[:,w-w//2:]=al[:,:w//2][:,::-1] if k not in('weapons','rest','armor','skills') else al[:,w-w//2:]
    if k in('weapons','rest','armor','skills'):al[:h+40,w-w//2:]=al[:h+40,:w//2][:,::-1]
    return im,al
def outline(k,al):
    x0,y0,x1,y1=T[k]['o'];S=8;H,W=al.shape
    def fill(p):
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array([[int((x-x0)*S),int((y-y0)*S)] for x,y in p],np.int32)],255,cv2.LINE_AA,3);return m
    if k in SIDE:
        L,R,Ty,a,b,c,d,B,e,f,RB=SIDE[k];cx=(x0+x1)/2
        m=fill([(cx,y0-5),(L,y0-5),(L,a),(R,b),(R,c+5),(L,c-3),(L,B),(e,B),(f,RB),(cx+4,RB),(cx+4,y0-5)]);al=np.minimum(al,m) if k not in('witch',) else m.astype(np.float32)
    if k in TOP:
        cx=TOP[k][0][0];yy=(SIDE[k][3] if k in SIDE else 372);m=fill(TOP[k]+[(85,yy),(cx+4,yy),(cx+4,TOP[k][0][1])]).astype(np.float32);n=yy-y0
        al[:n]=np.minimum(m[:n],255) if k not in SIDE else np.where(np.arange(W)<(x1-x0)/2,m[:n],al[:n])
    return al
def ncfill(im,mask,s):
    m=mask.astype(np.float32);w=G(m,s)+1e-4;return np.dstack([G(im[...,c]*m,s)/w for c in range(3)])
def save(n,im,al=None,q=86):
    if al is not None: im=np.dstack([im,al])
    im=np.clip(im,0,255).astype(np.uint8);cv2.imwrite(f'out/{n}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
rng=np.random.default_rng(3)
def paper(k):
    x0,y0,x1,y1=T[k]['pa'];im=cv2.imread(k+'.png');c=im[y0-6:y1+6,x0-6:x1+6].astype(np.float32);H,W=c.shape[:2]
    lum=c.mean(2);med=np.median(lum[40:-40,30:-30])
    ref=np.percentile(lum[60:-60,40:-40],dict(armor=93,skills=88,gen=90,theater=90,forest=93,castle=30,volcano=88).get(k,62));pc=np.median(c[(abs(lum-ref)<8)],0)
    d=np.abs(c-pc).sum(2);good=(d<60)&(lum>ref-22)
    good=cv2.erode(good.astype(np.uint8),np.ones((5,5)))
    f=ncfill(c,good,38)
    # one clean edge from the art, turned to all four sides
    e=dict(skills=0).get(k,0)
    # alpha: how paper-like, joined from outside
    isp=((lum>ref*.62)&(d<190)).astype(np.uint8)
    return c,f,isp,ref,pc
def clean_paper(k,W=300,H=300):
    c,f,isp,ref,pc=paper(k);h,w=f.shape[:2]
    big=cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA)
    # torn outline: noise along the rim, with a couple of nicks, tileable enough for a nine slice
    def rim(n,seed,amp=2.6):
        r=np.random.default_rng(seed);v=r.normal(0,1,n);v=np.convolve(np.r_[v,v,v],np.ones(9)/9,'same')[n:2*n]*amp*1.6+np.convolve(np.r_[v,v,v],np.ones(31)/31,'same')[n:2*n]*amp*4
        for _ in range(4):
            p=r.integers(24,n-24);q=np.abs(np.arange(n)-p);v+=np.clip(5-q*r.uniform(.5,1.1),0,None)
        return v+4
    S=3;Y,X=np.mgrid[0:H*S,0:W*S]/S
    t,b,l,r=[np.interp(np.arange(n*S)/S,np.arange(n),rim(n,i+7)) for i,n in((1,W),(2,W),(3,H),(4,H))]
    dist=np.minimum.reduce([Y-t[None,:],H-1-Y-b[None,:],X-l[:,None],W-1-X-r[:,None]])
    dist=np.minimum(dist,(X+Y)*.707-6);dist=np.minimum(dist,(W-1-X+Y)*.707-6);dist=np.minimum(dist,(X+H-1-Y)*.707-6);dist=np.minimum(dist,(W-1-X+H-1-Y)*.707-6)
    dist=cv2.resize(dist.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    al=np.clip(dist*1.2+.5,0,1)*255
    n=G(rng.normal(0,1,(H,W)),.8)*2.4+G(rng.normal(0,1,(H,W)),9)*26
    p=big+n[...,None]
    ed=np.exp(-np.clip(dist,0,None)/9)[...,None];p=p*(1-.16*ed)-ed*np.array([16,8,2])
    ln=np.clip(1-np.abs(dist-.6)/1.3,0,1)[...,None];p=p*(1-ln*.62)
    hi=np.clip(1-np.abs(dist-3)/1.1,0,1)[...,None];p=p+hi*16
    if k=='forest':p=p*1.1+np.array([14,20,24])
    if k=='castle':p=p*.92+np.array([10,6,4])
    if k=='witch':p=p*.62+np.array([236,216,232])*.38
    return p,al
def frame(k):
    im,al=(cut2.soft if k in NEW else cut)(k);im=im.copy();x0,y0,x1,y1=T[k]['o'];al=outline(k,al)
    if k=='castle':
        m=np.zeros(al.shape,np.uint8);cv2.fillPoly(m,[np.array([[x-x0,y-y0] for x,y in[(296,300),(302,290),(328,270),(352,262),(365,262),(378,245),(391,262),(404,262),(428,270),(454,290),(460,300)]],np.int32)],255,cv2.LINE_AA);al=np.maximum(al,m)
    if k=='forest':
        q=cv2.imread('forest.png')[460:524,232:524];q=cv2.resize(q,None,fx=1.24,fy=1.24,interpolation=cv2.INTER_CUBIC);h,w=q.shape[:2];S=1.24
        pm=np.zeros((h,w),np.uint8);cv2.fillPoly(pm,[np.array([[int((x-232)*S*8),int((y-460)*S*8)] for x,y in[(236,491),(248,480),(262,487),(276,470),(370,470),(378,461),(386,470),(480,470),(494,487),(508,480),(521,491),(508,503),(494,496),(480,514),(386,514),(378,522),(370,514),(276,514),(262,496),(248,503)]],np.int32)],255,cv2.LINE_AA,3)
        X=(im.shape[1]-w)//2;Y=346-y0-h//2;a=pm[...,None]/255.;sh=G(pm,5)[...,None]/255*.6;reg=im[Y+4:Y+4+h,X:X+w];im[Y+4:Y+4+h,X:X+w]=(reg*(1-sh)).astype(np.uint8);im[Y:Y+h,X:X+w]=(im[Y:Y+h,X:X+w]*(1-a)+q*a).astype(np.uint8)
    im,al=mirror(k,im,al)
    if k in SIDE:
        w=al.shape[1];al[:,w-w//2:]=al[:,:w//2][:,::-1]
    t=T[k];H,W=im.shape[:2];f=im.astype(np.float32)
    if t['tab']:
        a,b,c,d=t['tab'];a-=x0+4;c-=x0-4;b-=y0+4;d=max(t['pa'][1]-y0+16,d-y0 if k=='skills' else 0)
        a=min(a,W-c);c=W-a
        m=np.ones((H,W));m[b:d,a:c]=0;pp=t['pa'];m[pp[1]-y0-3:pp[3]-y0+3,pp[0]-x0-3:pp[2]-x0+3]=0;m[al<250]=0
        s=ncfill(f,m,9);s2=ncfill(f,m,45)
        g=G(rng.normal(0,1,(H,W)),1.2)*4
        if k in('games','map','rest'):g=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=26,sigmaY=.9)*38
        w=G(m,9);w=np.clip(w*3,0,1)[...,None];s=s*w+s2*(1-w)+g[...,None]
        q=np.zeros((H,W),np.float32);q[b:d,a:c]=1;q=np.clip(G(q,2.2)*1.15,0,1)[...,None];f=f*(1-q)+s*q
    if k=='games':
        bx=(222-x0,944-y0,538-x0,1002-y0);m=np.ones((H,W));m[bx[1]:bx[3],bx[0]:bx[2]]=0;m[:962-y0]=0;m[1006-y0:]=0
        row=f[974-y0:1000-y0,190-x0:216-x0].mean(1);yy=np.linspace(0,25,bx[3]-bx[1]);s=np.stack([np.interp(yy,np.arange(26),row[:,c]) for c in range(3)],1)[:,None]*np.ones((1,W,1))
        s=np.vstack([np.zeros((bx[1],W,3)),s,np.zeros((H-bx[3],W,3))])+cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=26,sigmaY=.9)[...,None]*34
        q=np.zeros((H,W),np.float32);q[bx[1]:bx[3],bx[0]:bx[2]]=1;q=np.clip(G(q,1.6)*1.1,0,1)[...,None];f=f*(1-q)+s*q
    sc=600/W;f=cv2.resize(f,(600,round(H*sc)),interpolation=cv2.INTER_LANCZOS4);al=cv2.resize(al,(600,round(H*sc)),interpolation=cv2.INTER_AREA)
    # soft drop shadow is CSS; rim colours under the soft edge come from inside
    u=lambda y:round((y-y0)*sc);v=lambda x:round((x-x0)*sc)
    p=t['pa'];pl=t['pl'];cutT=dict(acc=475,church=520,misc=475,witch=470,skills=500,weapons=520,map=520,armor=470,games=470,rest=480,gen=372,theater=486,castle=512,forest=560,volcano=492)[k];cutB=dict(acc=895,church=960,misc=900,witch=930,skills=905,weapons=965,map=905,armor=955,games=925,rest=925,gen=1042,theater=895,castle=1026,forest=930,volcano=952)[k]
    meta[k]=dict(h=f.shape[0],t=u(cutT),b=f.shape[0]-u(cutB),px=min(v(p[0]),600-v(p[2])),pt=u(p[1]),pb=f.shape[0]-u(p[3]),ty=u((pl[1]+pl[3])/2),tt=u(t['tab'][1]) if t['tab'] else u(p[1]),xc=[round((dict(games=628,church=642,weapons=664,witch=643,acc=645,misc=643,rest=659,map=644,armor=635,skills=647,gen=686,theater=655,castle=661,forest=669,volcano=648)[k]-x0)*sc),u(dict(games=364,church=337,weapons=349,witch=355,acc=393,misc=353,rest=369,map=417,armor=337,skills=382,gen=264,theater=384,castle=321,forest=345,volcano=333)[k])],pl=[v(pl[0]),u(pl[1]),v(pl[2]),u(pl[3])])
    # squeeze the plain middle so the file stays small: keep it, art needs its texture
    save('f_'+k,f,al)
def piece(n,k,b,poly=None,flat=False,rad=0):
    im=cv2.imread(k+'.png')[b[1]:b[3],b[0]:b[2]].astype(np.float32);al=np.full(im.shape[:2],255,np.float32)
    if poly:
        al[:]=0;S=8;m=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([[int((x-b[0])*S),int((y-b[1])*S)] for x,y in poly],np.int32)],255,cv2.LINE_AA,3);al=m.astype(np.float32)
    save(n,im,al,90)
def ink(n,k,b):
    im=cv2.imread(k+'.png')[b[1]:b[3],b[0]:b[2]].astype(np.float32);lum=im.mean(2);bg=np.percentile(lum,80)
    bgm=ncfill(im,(lum>bg-10),14);a=np.clip((bgm.mean(2)-lum-9)/62,0,1);col=np.median(im[a>.8],0) if (a>.8).any() else np.array([40,60,90])
    a=np.vstack([np.hstack([a,a[:,::-1]]),np.hstack([a,a[:,::-1]])[::-1]]);o=np.zeros(a.shape+(3,),np.float32);o[:]=col*.8
    save(n,o,a*235,92)
if __name__=='__main__':
    for k in T:
        frame(k);p,a=clean_paper(k);save('p_'+k,p,a,82)
    def ch(b,c):
        x0,y0,x1,y1=b;return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
    for k,b in dict(games=(604,341,652,387),church=(617,311,667,363),weapons=(644,331,684,367),witch=(622,336,665,375),acc=(621,369,670,417),misc=(619,332,667,375),rest=(631,341,688,398),gen=(663,241,708,287),theater=(634,364,676,406),castle=(638,298,684,344),forest=(647,322,692,368),volcano=(624,309,672,357)).items(): piece('x_'+k,k,b,ch(b,4))
    for k,b in dict(misc=(146,407,294,450),acc=(150,451,295,492),weapons=(136,413,292,462),armor=(153,392,298,434),map=(145,472,255,512)).items():
        x0,y0,x1,y1=b;piece('t_'+k,k,b,[(x0+8,y0),(x1-8,y0),(x1,y0+8),(x1,y1+2),(x0,y1+2),(x0,y0+8)])
    for k,b,c in(('weapons',(126,485,239,598),7),('armor',(152,492,226,566),2),('acc',(150,859,221,930),3),('skills',(153,873,221,941),6),('gen',(119,635,198,714),3),('castle',(143,489,213,559),2),('volcano',(155,477,258,579),3)): piece('s_'+k,k,b,ch(b,c))
    piece('btn','games',(230,952,372,998),[(231,975),(243,953.5),(359,953.5),(371,975),(359,996.5),(243,996.5)])
    for k,b in dict(games=(176,487,222,533),church=(146,515,194,563),witch=(152,500,196,544),rest=(129,486,173,530),misc=(139,870,187,918),gen=(98,602,146,650)).items(): ink('b_'+k,k,b)
    json.dump(meta,open('out/meta.json','w'))
    print(json.dumps(meta))
