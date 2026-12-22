#!/bin/bash
# contact sheet of out/s*.ppm: ./sheet.sh cols width
python3 - "$1" "$2" <<'P'
import sys,glob
from PIL import Image
c,w=int(sys.argv[1]),int(sys.argv[2]);f=sorted(glob.glob('out/s*.ppm'));im=[Image.open(x) for x in f];h=im[0].height*w//im[0].width
s=Image.new('RGB',(c*w,-(-len(im)//c)*h))
for i,m in enumerate(im):s.paste(m.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
s.save('out/sheet.jpg',quality=88);print(s.size,[x[5:-4] for x in f])
P
