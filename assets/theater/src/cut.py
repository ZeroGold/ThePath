"""Cut the Jester's theater: python3 src/cut.py (run from assets/theater; needs pillow, numpy, scipy)."""
from PIL import Image
import numpy as np
from scipy import ndimage as nd
Image.open("src/stage_tall.jpg").convert("RGB").save("stage_tall.jpg",quality=90)
src=Image.open("src/tileset.jpg").convert("RGB");W=src.width/1344
BACK={"stage_wide":(12,12,329,185),"forest_mirror":(12,199,329,371),"volcano_mirror":(12,385,329,558),"castle_mirror":(12,571,329,744)}
PROPS={"curtains":(344,14,676,244),"curtain_red":(420,84,602,240),"arch_curtain":(686,12,860,156),"balustrade":(688,164,860,232),"column":(866,12,956,232),"pillar_a":(938,144,990,232),"pillar_fallen":(1000,162,1108,236),"pillar_b":(1112,150,1178,234),"mirror":(1192,14,1330,248),
"floor_long":(344,248,674,330),"floor_mid":(684,248,838,330),"floor_float":(842,248,978,328),"floor_a":(344,340,568,418),"floor_b":(582,340,710,418),"footlight":(772,338,812,426),"footlight_out":(858,368,892,418),"brazier":(1160,252,1228,358),"lantern":(1234,268,1332,410),"lantern_small":(1202,372,1234,446),"rope":(1238,392,1322,608),
"card_joker":(904,330,960,400),"card_fan":(970,332,1072,402),"seat":(346,430,430,548),"seats":(442,430,618,546),"seat_broken":(630,436,764,548),"mask_sad":(706,444,752,502),"mask_weep":(762,458,816,526),"box":(832,468,914,548),"jack_in_box":(912,402,1032,550),"shard_a":(1044,418,1106,518),"shard_b":(1120,412,1184,480),"shard_c":(1114,494,1162,534),"shard_d":(1202,478,1228,526),"shard_e":(1222,534,1254,594),
"candles":(1144,532,1206,642),"mask_1":(350,654,424,744),"mask_2":(426,654,500,744),"mask_3":(504,654,576,744),"mask_4":(580,654,654,744),"mask_5":(658,654,726,744),"tickets":(740,664,828,742),"hand_mirror":(840,654,902,744),"glass":(904,668,992,740),"chest":(998,670,1076,742),"crystals":(1084,668,1142,742),"crystal":(1218,622,1262,682)}
SOLID=("mask","card","seat","tickets","jack","box","hand_mirror","shard","glass","mirror","floor","candles")   # drawn white inside: only paper reached from outside goes
im=np.asarray(src).astype(float);lo=im.min(2)
lab,n=nd.label(lo>=236);ids=np.arange(1,n+1);sz=nd.sum(lo>0,lab,ids);m=nd.mean(lo,lab,ids)
outer=lab==lab[2,2];gaps=np.isin(lab,ids[(sz>=5)&(m>=241)])|outer
def cut(paper):
    d=nd.distance_transform_edt(~paper);a=np.clip(np.maximum((1-lo/255)*1.05,np.clip((d-1.5)/3,0,1)),0,1);a[paper]=0
    col=np.where(a[...,None]>.02,(im-255*(1-a[...,None]))/np.maximum(a[...,None],.02),0)
    o=np.dstack([np.clip(col,0,255),a*255]).round().astype("uint8");o[o[...,3]<12]=0;return o
A,B=cut(gaps),cut(outer);S=lambda b:tuple(round(v*W) for v in b)
for k,b in BACK.items(): src.crop(S(b)).save(k+".png",optimize=True)
for k,b in PROPS.items():
    b=S(b);c=(B if k.startswith(SOLID) else A)[b[1]:b[3],b[0]:b[2]].copy()
    if k=="curtains": c[S((0,72,0,0))[1]:,round(74*W):round(262*W)]=0      # the red curtain drawn inside it
    l,q=nd.label(c[...,3]>60);s=nd.sum(c[...,3]>60,l,np.arange(1,q+1));edge=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1])
    for i in edge-{0}:
        if s[i-1]<s.max()*.25: c[nd.binary_dilation(l==i,iterations=2)]=0
    o=Image.fromarray(c);o=o.crop(o.getchannel("A").point(lambda v:255*(v>20)).getbbox());o.save(k+".png",optimize=True)
