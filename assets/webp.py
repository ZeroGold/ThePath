"""Light copies of the castle and theater art for the game: python3 webp.py (run from assets/)."""
from PIL import Image
import glob,os
BIG={"shade","wraith","archer","soldier","bulwark","twinshield","elite","black_knight_helmet","black_knight_smoke_a","black_knight_smoke_b"}
t=0
for d in("castle","theater"):
    os.makedirs(f"{d}/web",exist_ok=True)
    for f in glob.glob(d+"/*.png")+glob.glob(d+"/*.jpg"):
        n=os.path.basename(f).rsplit(".",1)[0];i=Image.open(f);i=i.convert("RGBA" if i.mode in("RGBA","P") else "RGB")
        if n in BIG: i=i.resize((round(i.width*600/i.height),600),Image.LANCZOS)
        i.save(f"{d}/web/{n}.webp",quality=86,method=6);t+=os.path.getsize(f"{d}/web/{n}.webp")
print(t//1024,"KB")
