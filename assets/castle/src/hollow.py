"""Second-half attack poses: his smoke head put onto the helmeted poses, plus the Helmet icon. Run from assets/castle."""
from PIL import Image,ImageDraw,ImageFilter,ImageChops
sm=Image.open("black_knight_smoke_b.png").convert("RGBA");head=sm.crop((325,0,535,212))
m=Image.new("L",head.size,0);ImageDraw.Draw(m).polygon([(0,0),(210,0),(210,150),(150,188),(105,204),(60,188),(0,150)],fill=255)
m=m.filter(ImageFilter.GaussianBlur(5));head.putalpha(ImageChops.multiply(head.getchannel("A"),m))
# pose: (face centre x, y; height of the head; tilt; the old helmet to clear)
P={"overdrive":(214,77,86,0,[(180,14),(248,14),(244,72),(232,99),(214,106),(196,99),(184,72)]),
   "slash":(203,53,104,-6,[(158,0),(230,0),(228,40),(216,84),(196,82),(178,62),(160,40)]),
   "staff":(163,71,84,0,[(130,34),(196,34),(194,70),(182,90),(165,97),(148,90),(134,70)]),
   "bow":(152,76,88,0,[(118,38),(190,38),(188,66),(172,84),(152,88),(136,88),(122,70)])}
for k,(cx,cy,h,r,poly) in P.items():
    i=Image.open(f"black_knight_{k}.png").convert("RGBA")
    q=Image.new("L",i.size,255);ImageDraw.Draw(q).polygon(poly,fill=0);q=q.filter(ImageFilter.GaussianBlur(1.2))
    i.putalpha(ImageChops.multiply(i.getchannel("A"),q))
    s=head.resize((round(210*h/212),h),Image.LANCZOS).rotate(r,Image.BICUBIC,expand=True)
    L=Image.new("RGBA",i.size);L.paste(s,(round(cx-s.width/2),round(cy-s.height*.62)));Image.alpha_composite(i,L).save(f"hollow_{k}.png",optimize=True)
hm=Image.open("black_knight_helmet.png").convert("RGBA").crop((335,0,525,205));q=Image.new("L",hm.size,0)
ImageDraw.Draw(q).polygon([(0,0),(190,0),(190,120),(150,160),(128,185),(95,200),(62,185),(40,160),(0,120)],fill=255);hm.putalpha(ImageChops.multiply(hm.getchannel("A"),q.filter(ImageFilter.GaussianBlur(1))))
hm=hm.crop(hm.getchannel("A").getbbox());hm.save("helm.png");print(hm.size)
