"""Quadros ampliados de um trecho do clipe: zoom.py clipe saida 'x0,y0,x1,y1' (frações) t1 t2 ..."""
import subprocess, sys, io
from PIL import Image, ImageDraw, ImageFont
clipe, saida, caixa = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(",")]
ts = [float(t) for t in sys.argv[4:]]
fo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
ims = []
for t in ts:
    png = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",clipe,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB"); W,H = im.size
    im = im.crop((int(caixa[0]*W),int(caixa[1]*H),int(caixa[2]*W),int(caixa[3]*H)))
    im = im.resize((int(im.width*700/im.height),700)); ImageDraw.Draw(im).text((8,8),f"{t:.1f}s",fill="yellow",font=fo); ims.append(im)
F = Image.new("RGB",(sum(i.width for i in ims)+6*len(ims),700),"black"); x=0
for i in ims: F.paste(i,(x,0)); x+=i.width+6
F.save(saida,quality=85)
