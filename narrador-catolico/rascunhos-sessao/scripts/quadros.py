"""Folha de conferência de um clipe: N quadros lado a lado, com o tempo de cada um."""
import subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont
clipe, saida, n = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6
dur = float(json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",clipe],capture_output=True,text=True).stdout)["format"]["duration"])
fo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
ims = []
for i in range(n):
    t = dur * (i + 0.5) / n
    png = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",clipe,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    import io
    im = Image.open(io.BytesIO(png)).convert("RGB"); im = im.resize((int(im.width*640/im.height), 640))
    ImageDraw.Draw(im).text((8,8), f"{t:.1f}s", fill="yellow", font=fo); ims.append(im)
F = Image.new("RGB", (sum(i.width for i in ims) + 6*n, 640), "black"); x = 0
for i in ims: F.paste(i, (x, 0)); x += i.width + 6
F.save(saida, quality=82); print(f"{clipe}: {dur:.2f}s")
