"""文字を大きな濃淡画像(raw)にする: しっぽり明朝"""
import sys, struct, numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
src, out = sys.argv[1], sys.argv[2]; W, H = 3840, 2160
def font(wt, size):
    p = f'{out}/shippori{wt}.ttf'
    try: return ImageFont.truetype(p, size)
    except OSError: f = TTFont(f'{src}/shippori-mincho-japanese-{wt}-normal.woff2'); f.flavor = None; f.save(p); return ImageFont.truetype(p, size)
def save(name, im): a = np.asarray(im); open(f'{out}/{name}.raw', 'wb').write(struct.pack('ii', a.shape[1], a.shape[0]) + a.tobytes())
def line(name, s, wt, size, sp, cy):
    f = font(wt, size); w = [f.getlength(c) for c in s]; tot = sum(w) + sp * (len(s) - 1); im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); x = (W - tot) / 2 + (f.getlength('。') * .28 if s.endswith('。') else 0)
    for c, k in zip(s, w): d.text((x, cy), c, 255, f, anchor='lm'); x += k + sp
    save(name, im); im.resize((960, 540)).save(f'{out}/{name}.png')
line('t1', 'それは、ひとではなかった。', '500', 92, 34, H * .5); line('t2', 'それは、ひとでできていた。', '500', 92, 34, H * .5)
# 題字: 人 外 を同じ組み位置で別々に
f = font('500', 520); sp = 150; a, b = f.getlength('人'), f.getlength('外'); x0 = (W - a - b - sp) / 2
for n, c, x in (('jin', '人', x0), ('gai', '外', x0 + a + sp)): im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((x, H * .46), c, 255, f, anchor='lm'); save(n, im); bb = im.getbbox(); print(n, [round(v, 4) for v in (bb[0] / W, bb[1] / H, bb[2] / W, bb[3] / H)]); im.resize((960, 540)).save(f'{out}/{n}.png')
