"""Cut the castle stage art: python3 src/cut_tiles.py (run from assets/castle; needs pillow, numpy, scipy)."""
from PIL import Image
import numpy as np
from scipy import ndimage as nd
src=Image.open("src/tileset.jpg").convert("RGB");W=src.width/1344
BACK={"sky_castle":(12,6,311,196),"castle_far":(325,6,769,196),"ruins_mid":(12,206,311,400),"hall":(325,206,769,400)}
PROPS={"arch":(782,4,1080,226),"wall_broken":(1084,40,1230,214),"tower":(1234,26,1340,208),"gargoyle":(784,234,852,320),"statue":(856,234,920,334),"pillar_fallen":(918,238,1036,326),"rock_a":(1030,282,1124,340),
"signpost":(788,326,848,406),"rock_b":(846,340,966,406),"grass_a":(978,352,1030,406),"dead_tree":(1134,226,1320,414),"window":(1284,298,1330,382),
"ground_strip":(8,414,356,524),"ground_end":(358,414,484,524),"ground_block":(490,416,616,524),"ground_steps":(624,416,770,534),"ledge_a":(736,416,904,500),"ledge_b":(802,500,904,586),
"throne":(912,416,1004,530),"lantern":(1002,414,1078,530),"brazier":(1096,434,1162,530),"tent":(1172,422,1332,522),"fence":(938,532,1106,602),"cart":(1108,554,1218,662),"barrel":(1217,534,1265,592),"banner":(1280,532,1334,656),"crate":(950,608,1012,664),"chest":(1022,610,1096,660),
"flowers_a":(78,668,146,742),"flowers_b":(150,682,204,742),"grass_b":(8,664,72,742),"gargoyle_head":(340,668,408,742),"obelisk":(474,644,532,748),"pillar_a":(534,670,584,748),"pillar_b":(584,670,630,748),"thorns":(626,662,770,744),"candles":(796,660,838,742),"rock_c":(834,678,924,742),"crystal":(1264,664,1328,750)}
im=np.asarray(src).astype(float);lo=im.min(2)
lab,n=nd.label(lo>=236);ids=np.arange(1,n+1);sz=nd.sum(lo>0,lab,ids);m=nd.mean(lo,lab,ids)
paper=np.isin(lab,ids[(sz>=5)&(m>=241)])
d=nd.distance_transform_edt(~paper);a=np.clip(np.maximum((1-lo/255)*1.05,np.clip((d-1.5)/3,0,1)),0,1);a[paper]=0
col=np.where(a[...,None]>.02,(im-255*(1-a[...,None]))/np.maximum(a[...,None],.02),0)
rgba=np.dstack([np.clip(col,0,255),a*255]).round().astype("uint8");rgba[rgba[...,3]<12]=0
S=lambda b:tuple(round(v*W) for v in b)
for k,b in BACK.items(): src.crop(S(b)).save(k+".png",optimize=True)
for k,b in PROPS.items():
    c=rgba[S(b)[1]:S(b)[3],S(b)[0]:S(b)[2]].copy()
    if k=="dead_tree": c[round((296-226)*W):,round((1283-1134)*W):]=0   # the window beside it
    l,q=nd.label(c[...,3]>60)
    # drop slivers of a neighbour: anything small that touches the edge of the crop
    s=nd.sum(c[...,3]>60,l,np.arange(1,q+1));edge=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1])
    for i in edge-{0}:
        if s[i-1]<s.max()*.25: c[nd.binary_dilation(l==i,iterations=2)]=0
    o=Image.fromarray(c);o=o.crop(o.getchannel("A").point(lambda v:255*(v>20)).getbbox());o.save(k+".png",optimize=True);print(k,o.size)
