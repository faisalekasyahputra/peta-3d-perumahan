# Lembar periksa: python blender/lembar_warga.py keluar.jpg kolom a.png b.png ...
import sys
from PIL import Image
o,k,F=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; I=[Image.open(f).convert('RGB') for f in F]; w=max(i.width for i in I); h=max(i.height for i in I); b=(len(I)+k-1)//k
L=Image.new('RGB',(w*k,h*b),'white')
for n,i in enumerate(I): L.paste(i,(n%k*w,n//k*h))
L.thumbnail((2000,2000)); L.save(o,quality=90)
