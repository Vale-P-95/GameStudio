import sys
from PIL import Image
n=sys.argv[1]; I=[Image.open(f'f_{n}{i}.png').convert('RGB') for i in range(4)]; w,h=I[0].size
S=Image.new('RGB',(w*4,h) if h>w else (w*2,h*2))
for i,q in enumerate(I): S.paste(q,(w*i,0) if h>w else (w*(i%2),h*(i//2)))
S.save(f'f_{n}.jpg',quality=90)
