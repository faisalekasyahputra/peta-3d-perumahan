# Tahap 2 (python biasa): lebarkan warna ke luar tepi alfa lalu simpan webp. Arg: atlas | jauh
import sys,os,numpy as np; from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); H=D+'/hasil/'; T=os.path.dirname(D)+'/web/aset/tekstur/'
def lebar(rgb,a):
    """Isi piksel kosong dari rata-rata tetangga beralfa (piramida tarik-dorong), semua dalam ruang linear."""
    if min(a.shape)<=1 : return rgb/np.maximum(a,1e-6)[...,None] if a.max()>0 else rgb
    f=lambda q:(q[::2,::2]+q[1::2,::2]+q[::2,1::2]+q[1::2,1::2])/4
    k=lebar(f(rgb),f(a)); k=k.repeat(2,0).repeat(2,1); w=np.clip(a,0,1)[...,None]
    return np.where(w>0,rgb/np.maximum(w,1e-6),0)*w+k*(1-w)
def muat(p): return np.asarray(Image.open(p).convert('RGBA')).astype('f')/255
def olah(sumber,hasil,q,aq,ukuran=None):
    i=muat(sumber); a=i[...,3]; c=lebar(i[...,:3]**2.2*a[...,None],a)**(1/2.2)
    # tepi semi transparan: ambil warna dari dalam supaya tidak gelap
    o=Image.fromarray((np.clip(np.dstack([c,a]),0,1)*255+.5).astype('u1'),'RGBA')
    if ukuran: o=o.resize(ukuran,Image.LANCZOS)
    o.save(T+hasil,quality=q,alpha_quality=aq,exact=True,method=6); print(hasil,o.size,os.path.getsize(T+hasil)//1024,'KB')
if sys.argv[1]=='atlas':
    # kotak ketat tiap petak (simetris terhadap pangkal ranting) supaya kartu tidak membawa bidang kosong
    sys.path.insert(0,D); from tumbuhan_petak import PETAK; import json; A=muat(H+'atlas-warna.png')[...,3]; J={}
    for n,p in PETAK.items():
        x,y,w,h=[v*256 for v in p['sel']]; t=A[y:y+h,x:x+w]>.05; kx=np.where(t.any(0))[0]; ky=np.where(t.any(1))[0]; g=min(w/2-4,max(w/2-kx[0],kx[-1]-w/2)+6)
        J[n]=[x+w/2-g,max(y+4,y+ky[0]-6),x+w/2+g,y+h-4]
    json.dump(J,open(H+'kotak-daun.json','w'),default=float)
    olah(H+'atlas-warna.png','daun-warna.webp',80,70)
    i=muat(H+'atlas-normal.png'); a=i[...,3:]; n=(i[...,:3]*a+np.array([.5,.5,1.])*(1-a)); n=n*2-1; n[...,:2]*=.8; n/=np.linalg.norm(n,axis=-1,keepdims=True); o=Image.fromarray(((n*.5+.5)*255+.5).astype('u1')).resize((1024,1024),Image.LANCZOS); o.save(T+'daun-normal.webp',quality=78,method=6); print('normal',os.path.getsize(T+'daun-normal.webp')//1024,'KB')
else: olah(H+'pohon-jauh.png','pohon-jauh.webp',80,80)
