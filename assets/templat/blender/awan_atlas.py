# Rakit web/aset/tekstur/awan.webp (4 bentuk x 3 sudut pandang: baris atas samping, tengah serong 40 derajat, bawah dari atas).
# RGBA alpha lurus, bukan warna: R/G/B = akar cahaya matahari-kiri / matahari-kanan / langit.  python blender/awan_atlas.py
import os,sys; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2, numpy as np
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); U=512; A=np.zeros((U*3,U*4,4),'f')
for i in range(4):
    for j in range(3):
        a=cv2.imread(f'{D}/hasil/awan-{i}-{j}.exr',cv2.IMREAD_UNCHANGED).astype('f')[...,[2,1,0,3]]
        if a.shape[0]!=U: a=cv2.resize(a,(U,U),interpolation=cv2.INTER_AREA)
        al=np.clip(a[...,3],0,1); c=a[...,:3]; w=al[...,None].copy(); isi=np.zeros_like(c); sudah=np.zeros((U,U,1),'f')
        for s in (0,3,9,27,81):    # isi warna ke luar tepi supaya tidak ada garis gelap
            p,q=(c,w) if not s else (cv2.GaussianBlur(c,(0,0),s),cv2.GaussianBlur(w,(0,0),s)[...,None])
            k=np.clip(q*4,0,1)*(1-sudah); isi+=k*p/np.maximum(q,1e-4); sudah+=k
        isi/=np.maximum(sudah,1e-4); y=np.arange(U); b=np.clip(np.minimum(y,U-1-y)/14,0,1); al=al*b[:,None]*b[None]
        A[j*U:(j+1)*U,i*U:(i+1)*U]=np.dstack([isi,al])
m=A[...,3]>.6; mx=[np.percentile(A[...,k][m],99.5) for k in range(3)]; print('puncak',mx,'median',[np.median(A[...,k][m]) for k in range(3)])
for k in range(3): A[...,k]=np.sqrt(np.clip(A[...,k]/(mx[k]*1.02),0,1))
im=Image.fromarray((A*255+.5).astype('u1'),'RGBA'); o=f'{D}/../web/aset/tekstur/awan.webp'
for q in (90,86,82,76,70,60):
    im.save(o,quality=q,alpha_quality=min(q+5,95),method=6,exact=True)
    if os.path.getsize(o)<430e3: break
print('KB',os.path.getsize(o)//1024,'q',q)
L=A[...,0]**2*.75+A[...,2]**2*.4; al=A[...,3]; bg=np.array([.36,.55,.8]); Image.fromarray((np.clip(L[...,None]*al[...,None]+bg*(1-al[...,None]),0,1)*255).astype('u1')).save(f'{D}/../bukti/awan-atlas.png')
