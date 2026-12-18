import sys, glob
from PIL import Image
d, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(d + '/*.jpg'))
w, h = 270, 480
cols = min(len(fs), int(sys.argv[3]) if len(sys.argv) > 3 else 8)
rows = (len(fs) + cols - 1) // cols
im = Image.new('RGB', (cols * w, rows * h), (60, 60, 60))
for i, f in enumerate(fs):
    im.paste(Image.open(f).resize((w, h)), ((i % cols) * w, (i // cols) * h))
im.save(out, quality=85)
