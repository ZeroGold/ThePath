import numpy as np, sys, os
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
V=lambda *a:np.array(a,float)
def rot(ax,ay,az):
    c,s=np.cos,np.sin
    X=np.array([[1,0,0],[0,c(ax),-s(ax)],[0,s(ax),c(ax)]]);Y=np.array([[c(ay),0,s(ay)],[0,1,0],[-s(ay),0,c(ay)]]);Z=np.array([[c(az),-s(az),0],[s(az),c(az),0],[0,0,1]])
    return Z@Y@X
ln=lambda v:np.sqrt((v*v).sum(-1))
def box(p,b,r=.04):
    q=np.abs(p)-(np.array(b)-r);return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def cham(p,b,c):  # box with cut corners
    q=np.abs(p)-np.array(b);d=q.max(-1)
    for i,j in((0,1),(1,2),(0,2)):d=np.maximum(d,(q[...,i]+q[...,j]+c)*.7071)
    return d
def cyl(p,r,h,ax=1,rr=.02):
    o=[i for i in range(3) if i!=ax];a=np.sqrt(p[...,o[0]]**2+p[...,o[1]]**2)-r+rr;b=np.abs(p[...,ax])-h+rr
    return np.minimum(np.maximum(a,b),0)+np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2)-rr
sph=lambda p,r:ln(p)-r
def cone(p,h,r): # tip at +y h, base y=0 square-ish leaf blade (flat in z)
    y=p[...,1];w=np.clip(1-y/h,0,1)*r;return np.maximum(np.maximum(np.abs(p[...,0])+np.abs(p[...,2])*2.2-w,-y),y-h)*.6
def noise(p,f,seed=1):
    r=np.random.RandomState(seed);o=0
    for k in range(5):
        d=r.normal(size=3);d/=np.linalg.norm(d);o=o+np.sin((p@d)*f*(1+.45*k)+r.rand()*6.3)
    return o/5
RAMP=dict(iron=["#15131f","#2a2838","#444256","#666478","#8d8ca0","#b9b9c8","#ecedf5"],gold=["#2c1608","#5e3410","#96601c","#c8913a","#ecc267","#fbe9ae","#fffbe6"],wood=["#1a0e0a","#35200f","#553418","#7a4e26","#a06f3a","#c69658","#e6c48c"],leather=["#160a0a","#2e1512","#4b231b","#6c3626","#8c4d34","#ac6c4a","#cf9870"],steel=["#1a1c2c","#363c54","#5b6480","#8893b0","#b5c0d8","#dfe7f5","#ffffff"],
 feather=["#2a2634","#565066","#8a849c","#b8b2c8","#dcd8e6","#f3f0f8","#ffffff"],red=["#24060a","#4e0c12","#841a1c","#b8302a","#dc5a44","#f4937a","#ffd0bc"],ice=["#123050","#1f5a8c","#3a8cc4","#6cbce6","#a4def6","#d8f5ff","#ffffff"],rock=["#120a0c","#28181a","#432a28","#63433a","#875f4e","#ab8468","#d2ae8a"],lava=["#5c1002","#a82a06","#e65410","#ff8c24","#ffbe4c","#ffe68e","#fffbe0"],bone=["#3a2c28","#6e5a4c","#a48e74","#cdbb9c","#e6dac0","#f6f0e0","#ffffff"],pip=["#0a080c"]*7,glass=["#14281c","#205038","#2f8050","#52b070","#8cdc98","#c8f8cc","#ffffff"],blue=["#101634","#1c2a5c","#2c448c","#4468b8","#6c94dc","#a4c4f4","#e0f0ff"])
def fletch(p,y0,y1,w,turn=.0):
    d=None
    for i in range(3):
        a=i*2*np.pi/3+turn;u=p[...,0]*np.cos(a)+p[...,2]*np.sin(a);v=-p[...,0]*np.sin(a)+p[...,2]*np.cos(a);y=p[...,1]
        k=np.clip((y-y0)/(y1-y0),0,1);W=w*np.minimum(1,(1-k)*1.5)*(.75+.25*np.minimum(1,k*6))
        q=np.maximum(np.maximum(np.abs(v)-.012,np.maximum(-u,u-W)),np.maximum(y0-y,y-y1))*.7
        d=q if d is None else np.minimum(d,q)
    return d
def hammer(p):
    head=p-V(0,1.55,0);n=noise(p,9)*.008
    L=[("iron",cham(head,(.98,.42,.42),.15)+n)]
    L.append(("iron",np.minimum(cham(head-V(.92,0,0),(.2,.5,.5),.17),cham(head+V(.92,0,0),(.2,.5,.5),.17))+n))
    L.append(("gold",np.minimum(cham(head-V(.52,0,0),(.09,.465,.465),.16),cham(head+V(.52,0,0),(.09,.465,.465),.16))))
    L.append(("gold",cyl(head,.2,.47,2)));L.append(("red",sph(head*V(1,1,1)-V(0,0,.44),.115)));L.append(("red",sph(head+V(0,0,.44),.115)))
    L.append(("wood",cyl(p-V(0,0,0),.105,1.75)+noise(p*V(1,.12,1),22)*.006))
    y=p[...,1];wrap=.018*np.abs(np.sin(y*19+np.arctan2(p[...,2],p[...,0])*.5));L.append(("leather",cyl(p+V(0,.95,0),.135,.62)-wrap+.01))
    L.append(("gold",np.minimum(cyl(p+V(0,1.62,0),.19,.1),cyl(p-V(0,1.05,0),.165,.08))));L.append(("gold",sph(p-V(0,2.06,0),.13)));return L
def arrow(p,head=True):
    y=p[...,1];L=[("wood",cyl(p,.036,1.72))]
    if head:L+= [("steel",cone(p-V(0,1.66,0),.46,.17)),("steel",cone((p-V(0,1.7,0))*V(1,-1,1),.16,.17)),("red",cyl(p-V(0,1.56,0),.055,.08))]
    L+=[("feather",fletch(p,-1.58,-.86,.26,.5)),("red",np.minimum(cyl(p+V(0,.82,0),.05,.05),cyl(p+V(0,1.62,0),.05,.05))),("bone",cyl(p+V(0,1.73,0),.056,.06))];return L
def stuck(p):return arrow(p,False)
def knife(p):
    y=p[...,1];bl=np.maximum(np.maximum(np.abs(p[...,0])*1+np.abs(p[...,2])*3.4-.155*np.minimum(1,(1.5-y)*2.0),-y+.0),y-1.5)*.26
    return[("steel",bl),("gold",cham(p,(.3,.06,.1),.04)),("leather",cyl(p+V(0,.42,0),.075,.38)-.012*np.abs(np.sin(y*26))),("gold",sph(p+V(0,.86,0),.11))]
def sword(p):
    y=p[...,1];x=np.abs(p[...,0]);z=np.abs(p[...,2]);w=.17*np.minimum(1,(2.35-y)*1.9)
    bl=np.maximum(np.maximum(x+z*2.6-w,-y),y-2.35)*.33;fu=np.maximum(np.maximum(x-.035,y-1.5),.045-z)
    return[("steel",np.maximum(bl,-fu)),("gold",np.minimum(cham(p,(.46,.075,.1),.05),np.minimum(sph(p-V(.47,0,0),.105),sph(p+V(.47,0,0),.105)))),("red",sph((p-V(0,0,.1))*V(1,1,1),.075)),("leather",cyl(p+V(0,.4,0),.075,.36)-.012*np.abs(np.sin(y*24))),("gold",sph(p+V(0,.84,0),.135))]
def rapier(p):
    y=p[...,1];x=np.abs(p[...,0]);z=np.abs(p[...,2]);w=.085*np.clip((3.3-y)*.9,0,1)+.0
    bl=np.maximum(np.maximum(x+z*1.7-w,-y),y-3.3)*.4;r=np.sqrt(p[...,0]**2+p[...,2]**2)
    cup=np.maximum(np.abs(np.sqrt(r**2+((y+.12)*1.15)**2)-.33)-.03,y+.1)*.8
    knuck=np.maximum(np.sqrt((np.sqrt((p[...,0]*1.25)**2+(y+.62)**2)-.43)**2+p[...,2]**2)-.04,p[...,0])*.75
    return[("steel",bl),("gold",np.minimum(cup,cyl(p+V(0,.05,0),.12,.05))),("gold",np.minimum(cyl((p-V(0,.05,0))@rot(0,0,np.pi/2),.04,.44),np.minimum(sph(p-V(.46,.05,0),.075),sph(p-V(-.46,.05,0),.075)))),("gold",knuck),("leather",cyl(p+V(0,.62,0),.075,.38)-.012*np.abs(np.sin(y*26))),("red",sph(p+V(0,1.08,0),.1))]
def lance(p):
    y=p[...,1];q=p-V(0,1.35,0);yy=q[...,1];w=.2*np.clip((1.05-yy)*1.5,0,1)*np.clip((yy+.05)*5,.1,1);bl=np.maximum(np.maximum(np.abs(q[...,0])+np.abs(q[...,2])*2.4-w,-yy),yy-1.05)*.36
    return[("steel",bl),("gold",np.minimum(cyl(q+V(0,.06,0),.085,.14),cyl(q+V(0,.24,0),.1,.04))),("wood",cyl(p+V(0,.4,0),.058,1.8)),("red",cyl(q+V(0,.42,0),.075,.1)),("leather",cyl(p+V(0,.7,0),.075,.4)-.01*np.abs(np.sin(y*24)))]
def staff(p):
    y=p[...,1];L=[("wood",cyl(p+V(.03,0,0)*np.sin(y*3)[...,None],.075,1.8)+noise(p*V(1,.2,1),14)*.02),("blue",sph(p-V(0,2.12,0),.27)),("gold",np.minimum(cyl(p-V(0,1.74,0),.13,.08),cyl(p+V(0,1.75,0),.1,.09)))]
    for i in range(3):
        a=i*2.094+.4;c=V(np.cos(a),0,np.sin(a));q=p-V(0,2.08,0);u=q@c;v=np.abs(q@V(-np.sin(a),0,np.cos(a)));yy=q[...,1];L.append(("gold",np.maximum(np.sqrt((np.sqrt(np.maximum(u,0)**2+yy**2)-.34)**2+v*v)-.05,np.maximum(-u,yy-.26))*.8))
    return L
def spear(p):
    y=p[...,1];a=np.arctan2(p[...,2],p[...,0]);r=np.sqrt(p[...,0]**2+p[...,2]**2);fac=np.cos((a+y*.25)%(np.pi/3)-np.pi/6)
    w=.3*np.clip((1.9-y)/1.7,0,1)*np.clip((y+1.7)/1.2,0,1)**.7;L=[("ice",np.maximum(r*fac-w,np.abs(y-.1)-1.85)*.6)]
    for i in range(4):
        q=p-V(0,-.75-.12*i,0);q=q@rot(0,i*1.7,0);q=q@rot(0,0,-.75);yy=q[...,1];L.append(("ice",np.maximum((np.abs(q[...,0])+np.abs(q[...,2]))-.17*np.clip(1-yy/.75,0,1),-yy)*.55))
    return L
def meteor(p):
    n=noise(p,3.1,4)*.16+noise(p,7,5)*.06;d=sph(p,1)+n;cr=np.abs(noise(p,4.2,9));return[("rock",np.where(cr<.07,9,d)*.7),("lava",(d+.03)*.7)]
def boulder(p):
    n=noise(p,2.6,14)*.2+noise(p,6,15)*.05;return[("rock",np.maximum(sph(p,1)+n,cham(p,(.92,.9,.92),.35))*.7)]
def shield(p):
    r=np.sqrt(p[...,0]**2+p[...,1]**2);bow=p[...,2]+.28*r*r;L=[("blue",np.maximum(np.abs(bow)-.05,r-.98)*.8)]
    c=np.minimum(np.abs(p[...,0]),np.abs(p[...,1]));L.append(("steel",np.maximum(np.maximum(np.abs(bow-.03)-.05,r-.98),c-.1)*.8));L.append(("steel",(np.sqrt((r-1)**2+(p[...,2]+.28)**2)-.1)));L.append(("gold",ln((p-V(0,0,.02))*V(1,1,1.4))-.27))
    for i in range(8):
        a=i*np.pi/4+.39;L.append(("gold",sph(p-V(np.cos(a)*1,np.sin(a)*1,-.2),.06)))
    return L
def die(p):
    d=np.maximum(box(p,(.8,.8,.8),.12),sph(p,1.16));L=[("bone",d)];q=[];h=.4
    F={(0,1):[(0,0)],(0,-1):[(h,h),(-h,-h),(h,-h),(-h,h),(h,0),(-h,0)],(1,1):[(h,h),(-h,-h),(0,0)],(1,-1):[(h,h),(-h,-h),(h,-h),(-h,h)],(2,1):[(h,h),(-h,-h),(h,-h),(-h,h),(0,0)],(2,-1):[(h,h),(-h,-h)]}
    for(ax,s),pts in F.items():
        o=[i for i in range(3) if i!=ax]
        for u,v in pts:
            c=np.zeros(3);c[ax]=s*.8;c[o[0]]=u;c[o[1]]=v;q.append(sph(p-c,.15))
    pp=np.min(q,0);return[("bone",np.maximum(d,-pp)),("pip",np.maximum(d+.05,pp-.02))]
def flask(p):
    y=p[...,1];return[("glass",np.minimum(sph(p,.72),cyl(p-V(0,.85,0),.24,.35))),("glass",cyl(p-V(0,1.2,0),.32,.06)),("wood",cyl(p-V(0,1.36,0),.2,.14)),("leather",cyl(p-V(0,.72,0),.27,.06))]
def coin(p):
    r=np.sqrt(p[...,0]**2+p[...,1]**2);return[("gold",cyl(p,1,.11,2)),("gold",np.maximum(np.abs(p[...,2])-.17,np.abs(r-.88)-.1)),("gold",np.maximum(np.abs(p[...,2])-.17,np.abs(p[...,0])+np.abs(p[...,1])*.7-.4))]
def axe(p):
    q=p-V(0,1.3,0);x=q[...,0];y=q[...,1];r=np.sqrt((x+.35)**2+y*y);bl=np.maximum(np.maximum(r-1.25,-(np.sqrt((x-.55)**2+(y-1.35)**2)-1.0)),np.maximum(-(np.sqrt((x-.55)**2+(y+1.35)**2)-1.0),-x));bl=np.maximum(bl,np.abs(q[...,2])-.13*np.clip(1.02-x,.05,1))
    return[("iron",bl*.7),("steel",np.maximum(bl*.7-.005,.72-r)),("iron",cham(q,(.2,.32,.17),.06)),("wood",cyl(p,.09,1.8)),("leather",cyl(p+V(0,1.1,0),.12,.5)-.014*np.abs(np.sin(p[...,1]*21))),("gold",np.minimum(cyl(p+V(0,1.7,0),.16,.09),cyl(q-V(0,.42,0),.13,.08)))]
def pan(p):
    r=np.sqrt(p[...,0]**2+p[...,1]**2);b=np.maximum(np.abs(p[...,2])-.16,r-.95);h=np.maximum(-(p[...,2]-.0),r-.82);return[("iron",np.maximum(b,-np.maximum(r-.82,-(p[...,2]+.03)))),("iron",box(p+V(0,1.7,0),(.11,.85,.07))),("leather",box(p+V(0,2.2,0),(.13,.42,.1)))]
def render(name,f,size,R,cam=9.,fov=None,scale=60,off=(0,0),persp=0.,outline=1):
    W,H=size;xs=(np.arange(W)+.5-W/2-off[0])/scale;ys=-(np.arange(H)+.5-H/2-off[1])/scale;X,Y=np.meshgrid(xs,ys)
    if persp:
        o=np.broadcast_to(V(0,0,persp),(H,W,3)).copy();d=np.stack([X,Y,np.full_like(X,-persp)],-1);d/=ln(d)[...,None]
    else:o=np.stack([X,Y,np.full_like(X,cam)],-1);d=np.broadcast_to(V(0,0,-1),(H,W,3)).copy()
    Ri=np.linalg.inv(R);mp=lambda q:f(q@Ri.T)
    t=np.zeros((H,W));D=None
    for _ in range(130):
        D=np.min([x[1] for x in mp(o+d*t[...,None])],0);t+=np.where(t<30,np.clip(D,-.1,1),0)*.85
    P=o+d*t[...,None];M=mp(P);dd=np.stack([x[1] for x in M],-1);hit=dd.min(-1)<.012;idx=dd.argmin(-1);e=.004
    g=lambda q:np.min([x[1] for x in mp(q)],0)
    N=np.stack([g(P+V(e,0,0))-g(P-V(e,0,0)),g(P+V(0,e,0))-g(P-V(0,e,0)),g(P+V(0,0,e))-g(P-V(0,0,e))],-1);N/=np.maximum(ln(N),1e-9)[...,None]
    Lt=V(-.55,.72,.55);Lt/=np.linalg.norm(Lt);dif=np.clip(N@Lt,0,1)
    s=np.ones((H,W));tt=np.full((H,W),.05)
    for _ in range(26):
        q=g(P+N*.02+Lt*tt[...,None]);s=np.minimum(s,np.clip(9*q/tt,0,1));tt+=np.clip(q,.02,.25)
    ao=np.clip(sum(g(P+N*k)/k for k in(.06,.14,.3))/3,0,1);hv=Lt-d;hv/=ln(hv)[...,None];sp=np.clip((N*hv).sum(-1),0,1);rim=np.clip((1+(N*d).sum(-1)),0,1)**2.4*np.clip(N@V(.75,-.1,-.3)+.35,0,1)
    out=np.zeros((H,W,4),np.uint8);bay=np.array([[0,2],[3,1]])/4-.375;by=np.tile(bay,(H//2+1,W//2+1))[:H,:W]
    for i,(m,_) in enumerate(M):
        k={"iron":(26,.75),"steel":(34,.95),"gold":(22,.8),"ice":(30,.9),"glass":(30,.9),"red":(30,.8),"feather":(4,.1)}.get(m,(8,.18))
        v=.13+.62*dif*s*(.5+.5*ao)+.2*ao*(.5+.5*N[...,1])+k[1]*sp**k[0]*s+.42*rim
        if m=="lava":v=.62+.3*np.sin(P[...,0]*5)*np.cos(P[...,1]*4)
        if m=="ice":v=v*.75+.24
        c=np.array([[int(h[j:j+2],16) for j in(1,3,5)] for h in RAMP[m]]);n=np.clip(np.round(np.clip(v,0,1)*6+by*.55),0,6).astype(int);mk=hit&(idx==i);out[mk,:3]=c[n[mk]];out[mk,3]=255
    if outline:
        a=out[...,3]>0;p=np.pad(a,1);nb=p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:];ed=nb&~a;out[ed]=(14,9,16,255)
        # inner lines where depth jumps
        z=np.where(hit,t,99);j=np.zeros_like(a)
        for ax,sg in((0,1),(0,-1),(1,1),(1,-1)):j|=(z-np.roll(z,sg,ax))>.16
        k=j&a&hit;out[k,:3]=(out[k,:3]*.45).astype(np.uint8)
    im=Image.fromarray(out);im.info={};bb=im.getbbox();im=im.crop(bb);im.save(f"{name}.png");return name,im.size
J=[("hammer",hammer,(300,330),rot(.2,-.62,0),dict(scale=66)),("arrow",arrow,(90,360),rot(0,.5,0),dict(scale=84)),("arrow_back",arrow,(170,330),rot(-1.0,0,0)@rot(0,.35,0),dict(scale=80,persp=3.6)),("arrow_stuck",stuck,(170,300),rot(-.78,0,0)@rot(0,.35,0),dict(scale=66,persp=4)),("sword",sword,(110,380),rot(.08,.5,0),dict(scale=76,off=(0,45))),("lance",lance,(80,360),rot(.05,.45,0),dict(scale=72)),("rapier",rapier,(110,420),rot(.06,.4,0),dict(scale=74,off=(0,75))),("staff",staff,(100,330),rot(.12,.3,0),dict(scale=68,off=(0,0))),("knife",knife,(80,220),rot(.1,.55,0),dict(scale=66)),("ice_spear",spear,(150,330),rot(.1,.5,0),dict(scale=78)),("meteor",meteor,(200,200),rot(.3,.4,.2),dict(scale=72)),("boulder",boulder,(160,160),rot(.4,.7,.1),dict(scale=54)),("shield",shield,(210,210),rot(.1,-.42,0),dict(scale=84)),("die",die,(110,110),rot(.6,.7,.15),dict(scale=34)),("flask",flask,(110,150),rot(.25,.3,.0),dict(scale=46)),("axe",axe,(240,320),rot(.12,-.38,0),dict(scale=72)),("pan",pan,(200,330),rot(-.15,.42,0),dict(scale=72))]+[(f"coin{i}",coin,(60,60),rot(.15,a,.1),dict(scale=17)) for i,a in enumerate((0.05,.75,1.25,1.95,2.5))]
def go(j):return render(*j[:4],**j[4])
if __name__=="__main__":
    J=[j for j in J if len(sys.argv)<2 or j[0] in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go,J):print(*r)
    ims=[Image.open(j[0]+".png") for j in J];W=sum(i.width+14 for i in ims);S=Image.new("RGB",(W,max(i.height for i in ims)+20),"#2a2c4a");x=7
    for i in ims:S.paste(i,(x,10),i);x+=i.width+14
    S.save("sheet.png");print(S.size)
