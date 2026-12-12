import glob, sys
from PIL import Image
pasta, saida, ini, fim = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
fs = sorted(glob.glob(pasta + '/p-*.png'))[ini:fim]
ims = [Image.open(f) for f in fs]
w, h = ims[0].size
cols = 10
rows = (len(ims) + cols - 1) // cols
c = Image.new('RGB', (cols * (w + 6), rows * (h + 6)), '#888888')
for i, im in enumerate(ims):
    c.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
c.save(saida)
print(len(ims), c.size)
