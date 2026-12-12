import glob, sys
from PIL import Image
pasta = sys.argv[1]
fs = sorted(glob.glob(pasta + '/q*.png'))
ims = [Image.open(f) for f in fs]
w = sum(i.width for i in ims) + 10 * len(ims)
h = max(i.height for i in ims)
c = Image.new('RGB', (w, h), '#14111C')
x = 0
for i in ims:
    c.paste(i, (x, 0))
    x += i.width + 10
c.save(pasta + '/folha.png')
print(fs, c.size)
