# Gerbang, tembok, mushola, perabot jalan. Pakai: bash blender/gpu.sh -b -P blender/sarana.py -- gerbang mushola ... [cek]
# "cek" = tanpa panggang dan ekspor, hanya render bukti. Atlas logo dan jejak huruf: python blender/sarana.py papan
PAPAN={'perumahan-contoh-original.png':(8,8,988,1000),'apri-tegak-original.png':(1010,8,713,1000),'apri-datar-original.png':(8,1018,1118,510)} # berkas logo: x,y,lebar,tinggi di atlas 2048x1536
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if 'papan' in sys.argv:
    # Logo resmi hanya diperkecil dan disusun di satu atlas (lambang | APRI tegak / APRI datar). Huruf dinding nama dijiplak dari wordmark resmi supaya bisa ditebalkan.
    from PIL import Image; import numpy as np,cv2,json; Image.MAX_IMAGE_PIXELS=None
    A=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L=os.path.join(A,'..','logos'); W=np.zeros((1536,2048,4),'f')
    def buka(n): a=np.asarray(Image.open(os.path.join(L,n)).convert('RGBA')).astype('f')/255; a[...,:3]*=a[...,3:]; return a
    for n,(x,y,w,h) in PAPAN.items(): W[y:y+h,x:x+w]=cv2.resize(buka(n),(w,h),interpolation=cv2.INTER_AREA)
    W[...,:3]/=np.maximum(W[...,3:],1e-4); T=W[...,3]<.02; u=cv2.blur(W[...,:3]*~T[...,None],(9,9))/np.maximum(cv2.blur((~T).astype('f'),(9,9)),1e-3)[...,None]; W[...,:3]=np.where(T[...,None],u,W[...,:3])
    Image.fromarray((W.clip(0,1)*255+.5).astype('uint8'),'RGBA').save(os.path.join(A,'web','aset','tekstur','papan-nama.webp'),quality=92,method=6,exact=True)
    def jejak(m,eps):
        c,h=cv2.findContours((m>.5).astype('uint8'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); O=[]
        for i,q in enumerate(c):
            if h[0][i][3]<0 and len(q)>20: O.append([cv2.approxPolyDP(k,eps,True)[:,0].tolist() for k in [q]+[c[j] for j in range(len(c)) if h[0][j][3]==i and len(c[j])>20]])
        X=[p for g in O for k in g for p in k]; x0,y0=np.min(X,0); x1,y1=np.max(X,0); return [[[[round((x-x0)/(x1-x0),5),round((y1-y)/(x1-x0),5)] for x,y in k] for k in g] for g in O]
    a=buka('perumahan-contoh-lockup-horizontal-original.png')[...,3]; a=a[:,2150:]; baris=np.where(a.max(1)<.1)[0]; a=a[:baris[baris>600][0]]
    b=np.asarray(Image.open(os.path.join(A,'..','..','logo header.png')).convert('RGBA')).astype('f')[302:352,100:580,3]/255; b=cv2.GaussianBlur(cv2.resize(b,None,fx=12,fy=12,interpolation=cv2.INTER_CUBIC),(0,0),5)
    H={'nama':jejak(a,3),'tempat':jejak(b,2.5)}; json.dump(H,open(os.path.join(A,'blender','papan-huruf.json'),'w')); print({k:(len(v),sum(len(r) for g in v for r in g)) for k,v in H.items()},a.shape,b.shape); sys.exit()
from dasar import *
import json,math,mathutils; WARNA['papan_nama']=(.97,.97,.96,.5,0); WARNA['papan_blok']=(.06,.30,.22,.5,0)
B=[]; d=True   # B: benda aset yang sedang dibuat; d: tingkat dekat (L0)
def taruh(o): B.append(o); return o
def k(x0,x1,y0,y1,z0,z1,m,t=.012): return taruh(kotak('b',x0,x1,y0,y1,z0,z1,m,t if d else 0))
def p(P,a,b,m,s='y',t=.012): return taruh(prisma('p',P,a,b,m,s,t if d else 0))
def tb(T,r,m,s=8,s1=4): return taruh(tabung('t',T,r,m,s if d else s1))
def bidang(x0,x1,y,z0,z1,m,balik=False):
    """Bidang bertekstur UV 0..1, menghadap -y (balik: +y)."""
    v=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]
    if balik: v=[(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)]
    o=jala('bidang',v,[(0,1,2,3)],m); u=o.data.uv_layers.new(name='UVMap')
    for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.data[i].uv=q
    UV.append(taruh(o)); return o
UV=[]
def rata(s,u0,u1,a,b,z0,z1,m,t=0):
    """Kotak pada dinding sejajar x (s='x') atau sejajar y (s='y')."""
    return k(u0,u1,a,b,z0,z1,m,t) if s=='x' else k(a,b,u0,u1,z0,z1,m,t)
def dinding(s,u0,u1,a,b,z0,z1,m,lubang=()):
    for q0,q1,h0,h1 in lubang if d else ():   # L1: dinding utuh, kaca ditonjolkan
        if q0>u0: rata(s,u0,q0,a,b,z0,z1,m)
        if h0>z0: rata(s,q0,q1,a,b,z0,h0,m)
        if h1<z1: rata(s,q0,q1,a,b,h1,z1,m)
        u0=q1
    if u1>u0: rata(s,u0,u1,a,b,z0,z1,m)
def jendela(s,u0,u1,c,z0,z1,tegak=0,datar=0,m='alu_hitam'):
    """Kusen + kaca + kisi, berpusat di kedalaman c."""
    rata(s,u0,u1,c-(.006 if d else .09),c+(.006 if d else .09),z0,z1,'kaca'); w=.05; e=.035
    if not d: return
    for q in ((u0,u1,z0,z0+w),(u0,u1,z1-w,z1),(u0,u0+w,z0+w,z1-w),(u1-w,u1,z0+w,z1-w)): rata(s,q[0],q[1],c-e,c+e,q[2],q[3],m,.004)
    for i in range(1,tegak+1): x=u0+(u1-u0)*i/(tegak+1); rata(s,x-.014,x+.014,c-.02,c+.02,z0+w,z1-w,m)
    for i in range(1,datar+1): z=z0+(z1-z0)*i/(datar+1); rata(s,u0+w,u1-w,c-.019,c+.019,z-.014,z+.014,m)
def lentera(x,y,z):
    """Lampu dinding kotak hitam seperti Amarilis, menempel di bidang y, menghadap -y."""
    if not d: k(x-.07,x+.07,y-.2,y,z-.16,z+.16,'alu_hitam'); return
    k(x-.05,x+.05,y-.02,y,z-.1,z+.2,'alu_hitam',.005); k(x-.012,x+.012,y-.13,y,z+.17,z+.195,'alu_hitam',0)
    taruh(jala('tudung',[(x-.1,y-.23,z+.09),(x+.1,y-.23,z+.09),(x+.1,y-.03,z+.09),(x-.1,y-.03,z+.09),(x,y-.13,z+.18)],[(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'alu_hitam'))
    k(x-.055,x+.055,y-.185,y-.075,z-.14,z+.09,'lampu',0); k(x-.075,x+.075,y-.205,y-.055,z-.17,z-.14,'alu_hitam',0)
    for a in(-1,1):
        for b in(-1,1): k(x+a*.062-.008,x+a*.062+.008,y-.13+b*.062-.008,y-.13+b*.062+.008,z-.14,z+.09,'alu_hitam',0)

def logo(n,o,u,w,tebal=.03):
    """Logo dari atlas. o: sudut kiri bawah, u: arah kanan logo, w: lebar. Beberapa lapis rapat supaya punya tebal."""
    x,y,pw,ph=PAPAN[n]; o,u=V(o),V(u); t=u.cross(V((0,0,1))); h=w*ph/pw
    for i in range(4 if d else 1):
        c=o+t*(tebal*i/3); q=jala('logo',[c,c+u*w,c+u*w+V((0,0,h)),c+V((0,0,h))],[(0,1,2,3)],'papan_nama'); L=q.data.uv_layers.new(name='UVMap')
        for j,(a,b) in enumerate([(x,y+ph),(x+pw,y+ph),(x+pw,y),(x,y)]): L.data[j].uv=(a/2048,1-b/1536)
        UV.append(taruh(q))
def huruf(G,o,u,w,tebal,m):
    """Huruf timbul dari jejak garis luar (blender/papan-huruf.json) atau teks. Permukaan depan ke arah u x atas."""
    o,u=V(o),V(u); z=V((0,0,1)); t=u.cross(z); c=bpy.data.curves.new('h','CURVE' if not isinstance(G,str) else 'FONT'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=tebal/2
    if isinstance(G,str): c.body=G; c.font=bpy.data.fonts.load('C:/Windows/Fonts/segoeuib.ttf'); c.size=w; c.resolution_u=2
    else:
        for g in G:
            for r in g:
                q=c.splines.new('POLY'); q.points.add(len(r)-1); q.use_cyclic_u=True
                for i,(x,y) in enumerate(r): q.points[i].co=(x*w,y*w,0,1)
    q=bpy.data.objects.new('h',c); bpy.context.scene.collection.objects.link(q); bpy.context.view_layer.update(); e=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
    M=mathutils.Matrix((u,z,t)).transposed().to_4x4(); M.translation=o+t*tebal/2; e.transform(M); e.materials.clear(); return taruh(benda('huruf',e,m))
def rosterx(x0,x1,y0,y1,z0,z1,ny,nz,m,g=.013,silang=True):
    """Dinding roster setebal x0..x1, berlubang tembus. silang: tiap lubang kedua punya sirip bersilang, sisanya bilah miring."""
    if not d: k(x0,x1,y0,y1,z0,z1,m); return
    a=(y1-y0)/ny; b=(z1-z0)/nz
    for i in range(ny+1): c=min(max(y0+a*i,y0+g),y1-g); k(x0,x1,c-g,c+g,z0,z1,m,0)
    for j in range(nz+1): c=min(max(z0+b*j,z0+g),z1-g); k(x0+.002,x1-.002,y0,y1,c-g,c+g,m,0)
    if silang:
        for i in range(ny):
            for j in range(nz):
                p0,q0,p1,q1=y0+a*i+g,z0+b*j+g,y0+a*(i+1)-g,z0+b*(j+1)-g; cy,cz=(p0+p1)/2,(q0+q1)/2
                if (i+j)%2: k(x0+.015,x1-.015,cy-.009,cy+.009,q0,q1,m,0); k(x0+.017,x1-.017,p0,p1,cz-.009,cz+.009,m,0)
                else: s=1 if (i//2+j)%2 else -1; p([(x0+.01,cy-s*a*.36),(x0+.028,cy-s*a*.36),(x1-.01,cy+s*a*.36),(x1-.028,cy+s*a*.36)][::1],q0,q1,m,'z',0)
def atap(sumbu,c,l,e,p0,p1,ze,miring,m='seng_hitam'):
    """Atap pelana seng: bubungan sejajar sumbu di c, setengah lebar l+e, dari p0 ke p1, tinggi lisplang bawah ze."""
    w=l+e; zr=ze+w*miring; s=sumbu; t=.07
    for a in(-1,1):
        o=prisma('atap',[(c+a*w,ze),(c,zr),(c,zr+t),(c+a*w,ze+t)],p0,p1,m,s)
        if s=='y': # gelombang seng harus turun mengikuti kemiringan
            L=o.data.uv_layers.new(name='UVMap'); me=o.data
            for q in me.polygons:
                for i in q.loop_indices: v=me.vertices[me.loops[i].vertex_index].co; L.data[i].uv=(v.y,v.x)
            UV.append(o)
        taruh(o)
        for r in(p0,p1): p([(c+a*(w+.02),ze-.1),(c,zr-.1),(c,zr+t+.015),(c+a*(w+.02),ze+t+.015)],r-.03,r+.03,'cat_putih',s,0)
        q=(c+a*w-.03,c+a*w+.03); k(*((p0,p1)+q if s=='x' else q+(p0,p1)),ze-.1,ze+t+.005,'cat_putih',0)
    if s=='x': k(p0,p1,c-.14,c+.14,zr+t-.03,zr+t+.03,m,0)
    else: k(c-.14,c+.14,p0,p1,zr+t-.03,zr+t+.03,m,0)
def kursi(x,y,a):
    """Kursi kayu dan rangka, menghadap sudut a."""
    n=len(B)
    for i in(-1,1):
        for j in(-1,1): tb([(i*.2,j*.2,0),(i*.17,j*.17,.44)],.014,'kayu_oranye',5)
    k(-.21,.21,-.21,.21,.43,.46,'kayu_oranye',0); k(-.2,.2,.19,.215,.66,.8,'kayu_oranye',0)
    for i in(-1,1): tb([(i*.18,.2,.45),(i*.18,.205,.78)],.012,'kayu_oranye',5)
    M=mathutils.Matrix.Translation((x,y,.15))@mathutils.Matrix.Rotation(a,4,'Z')
    for o in B[n:]: o.data.transform(M)
def gerbang():
    # Acuan: 2024/BAHAN/new design 1.jpg, 2.jpg, 3.jpg (render 6 September 2024, ditunjuk pengguna 25 Desember 2026). Mulut jalan terbuka, tanpa portal.
    # --- kiri: dinding nama roster terakota menghadap jalan utama
    k(-7.03,-6.78,6.35,6.6,-.3,1.66,'cat_putih'); k(-7.0,-6.81,6.6,13.6,-.3,.13,'cat_putih'); rosterx(-6.96,-6.85,6.6,13.6,.13,1.55,35,7,'roster_oranye')
    x=-6.835; f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'papan-huruf.json'); J=json.load(open(f)) if os.path.exists(f) else None   # tanpa jejak logo resmi: nama ditulis dengan huruf biasa
    logo('perumahan-contoh-original.png',(x,6.85,.3),(0,1,0),1.08); logo('apri-datar-original.png',(x,12.5,.72),(0,1,0),.95)
    if d and not J: huruf('Perumahan Contoh',(x,8.15,.86),(0,1,0),.52,.06,'cat_putih'); huruf('Kecamatan, Kabupaten',(x,8.9,.4),(0,1,0),.24,.035,'cat_putih')
    if d and J: huruf(J['nama'],(x,8.15,.74),(0,1,0),4.1,.06,'cat_putih'); huruf(J['tempat'],(x,8.9,.35),(0,1,0),2.6,.035,'cat_putih')
    # --- kanan: Marketing Gallery. Badan sejajar x, sayap ke jalan desa, teras di ujung jalan utama
    X0,X1,Y0,Y1=5.3,16.3,9.2,14.8; S0,S1,Z=12.3,16.3,7.0; H=lambda y:2.75+(3.35-abs(y-12))*.62-.02; HS=lambda x:2.75+(2.5-abs(x-14.3))*.62-.02
    k(X0,X1,Y0,Y1,-.3,.15,'beton_carport'); k(S0,S1,Z,Y0,-.3,.15,'cat_hitam'); k(5.7,9.3,8.45,9.2,-.3,.07,'cat_hitam',.008)
    atap('x',12,2.8,.55,4.65,16.9,2.75,.62); atap('y',14.3,2,.5,6.35,12,2.75,.62)
    p([(Y0,2.42),(Y1,2.42),(Y1,H(Y1)),(12,H(12)),(Y0,H(Y0))],X0+.02,X0+.12,'seng_hitam','x',0)            # sopi-sopi teras
    p([(Y0,0),(Y1,0),(Y1,H(Y1)),(12,H(12)),(Y0,H(Y0))],X1-.12,X1,'seng_biru','x',0)
    p([(Y0+.1,.15),(Y1-.1,.15),(Y1-.1,H(Y1)),(12,H(12)),(Y0+.1,H(Y0))],8.8,8.92,'cat_putih','x',0)          # dinding putih di belakang teras
    k(X0,8.92,Y1-.1,Y1,0,H(Y1),'cat_hitam',0); k(8.92,X1-.12,Y1-.1,Y1,0,H(Y1),'seng_biru',0); k(8.8,S0,Y0,Y0+.1,.0,H(Y0),'seng_biru',0)
    p([(S0,0),(S1,0),(S1,HS(S1)),(14.3,HS(14.3)),(S0,HS(S0))],Z,Z+.1,'seng_biru','y',0); k(S0,S0+.1,Z+.1,Y0,0,HS(S0),'seng_biru',0); k(S1-.1,S1,Z+.1,Y0,0,HS(S1),'seng_biru',0)
    # teras: pagar hitam bermeja kayu, tiang sudut, sayap rendah
    k(X0,X0+.12,9.95,Y1-.1,0,1.02,'cat_hitam'); k(X0-.1,X0+.24,9.98,Y1-.1,1.02,1.08,'kayu_oranye',.006); k(X0,X0+.2,9.75,9.95,0,2.6,'cat_hitam'); k(X0,X0+.12,Y0,9.75,0,.98,'cat_hitam'); k(X0,8.8,Y0+.02,Y0+.16,2.45,2.72,'cat_hitam',0)
    jendela('y',10.7,12.5,8.76,.95,2.15,3,1); jendela('y',9.55,10.4,8.76,.17,2.3,1,3); jendela('x',10.2,11.5,Y0-.04,.95,2.15,2,1); jendela('y',7.55,8.75,S0-.04,.95,2.15,2,1)
    if d:
        huruf('Marketing',(12.85,Z-.005,1.55),(1,0,0),.56,.05,'cat_putih'); huruf('Gallery',(12.85,Z-.005,1.08),(1,0,0),.42,.05,'cat_putih')
        for a,b in((7.15,10.75),(7.0,12.9)):
            tb([(a,b,.86),(a,b,.89)],.42,'kayu_oranye',16); tb([(a,b,.15),(a,b,.86)],.03,'alu_hitam',8); tb([(a,b,.15),(a,b,.17)],.24,'alu_hitam',12)
            for i in range(3): t=.5+i*2.1; kursi(a+.62*math.cos(t),b+.62*math.sin(t),t-math.pi/2)
        for i in range(3): k(6+i*1.1,6.12+i*1.1,11.9,12.02,3.9,3.93,'lampu',0)
    else: k(6.7,7.5,10.4,13.2,.15,.89,'kayu_oranye')
    k(4.35,X0,15.2,15.32,-.3,1.05,'cat_hitam'); k(17.1,17.22,-.9,15.5,-.3,1.5,'cat_hitam')
    # --- menara roster APRI di tepi jalan desa, muka logo ke mulut jalan
    a,b,Y,U_,T=15.3,16.6,.5,3.5,3.35
    k(a-.06,b,Y-.02,U_,-.3,.2,'kanstin'); k(a-.03,a+.2,Y,Y+.32,.2,T,'kanstin'); k(b-.32,b,Y,U_,.2,T,'kanstin'); k(a,b,U_-.1,U_,.2,T,'kanstin'); k(a-.06,b+.03,Y-.03,U_+.03,T,T+.07,'cat_hitam',.006)
    rosterx(a,a+.09,Y+.32,U_-.1,.2,T,15,19,'beton_carport',.022,False)
    if d:
        for i in range(7): x=a+.2+(b-.32-a-.2)*i/6; k(x-.018,x+.018,Y+.02,Y+.1,.2,T,'beton_carport',0)
        for j in range(20): z=.2+(T-.2)*j/19; k(a+.2,b-.32,Y+.022,Y+.098,z-.018,z+.018,'beton_carport',0)
        k(a-.045,a-.02,Y+.3,Y+.36,.2,T,'cat_hitam',0)
    k(a+.45,a+.5,Y+.15,U_-.12,.2,T,'cat_hitam',0); k(b,b+.05,Y-.05,Y+.02,-.1,T+.02,'kuning_apri',0); logo('apri-tegak-original.png',(a-.05,2.5,1.65),(0,-1,0),1.0,.06)
    # --- bak lampu melengkung di sudut parkir
    q=[(5+.95*math.cos(t),1.35+.8*math.sin(t)) for t in [math.pi+math.pi*i/(12 if d else 5) for i in range(13 if d else 6)]]; p(q,-.2,.5,'cat_hitam','z',0); p([(5+(x-5)*.9,1.33+(y-1.35)*.9) for x,y in q],.49,.505,'tanah','z',0)

def tembok():
    k(.3,3,-.06,.06,-.3,1.7,'cat_putih'); k(.3,3,-.1,.1,1.7,1.8,'cat_abu'); k(.3,3,-.08,.08,-.3,.22,'cat_abu')
    k(0,.3,-.14,.14,-.3,1.85,'cat_putih'); k(-.03,.33,-.17,.17,1.85,1.95,'cat_abu',.02); k(-.015,.315,-.155,.155,-.3,.22,'cat_abu')
    if d:
        for z in(.72,1.21): k(.3,3,-.063,.063,z-.007,z+.007,'alu_hitam',0)

def mushola():
    G,L=.3,.555; R=.75; X,Z=.9,6.45     # lantai, kemiringan kiri, kanan, nok
    za=lambda x:Z-(X-x)*L if x<X else Z-(x-X)*R   # sisi atas atap
    # halaman
    k(-5.5,5.5,0,13,-.3,.03,'pijakan',0); k(-5.35,-1.5,.2,2.2,-.02,.07,'rumput',0); k(3.4,5.35,.2,2.3,-.02,.07,'rumput',0); k(-5.3,4.9,12.55,12.85,-.02,.06,'rumput',0)
    if d: k(-1.5,-1.4,.15,2.3,0,.1,'kanstin'); k(-5.38,-1.5,2.2,2.3,0,.1,'kanstin'); k(3.3,3.4,.15,2.3,0,.1,'kanstin')
    # pagar depan rendah dengan pita roster, pagar samping
    for a,b in((-5.5,-1.5),(3.4,5.5)):
        if d:
            k(a,b,0,.15,-.3,.55,'cat_putih'); k(a,b,-.0,.15,.9,1.05,'cat_putih'); k(a,a+.2,0,.15,.55,.9,'cat_putih'); k(b-.2,b,0,.15,.55,.9,'cat_putih')
            n=round((b-a-.4)/.16); w=(b-a-.4)/n; k(a+.2,b-.2,.04,.11,.707,.743,'roster_terakota',0)
            for i in range(n+1): x=a+.2+i*w; k(max(a+.2,x-.02),min(b-.2,x+.02),.02,.13,.55,.9,'roster_terakota',0)
        else: k(a,b,0,.15,-.3,1.05,'cat_putih'); k(a+.2,b-.2,-.01,.16,.55,.9,'roster_oranye')
        k(a-.0,b,-.0,.17,1.05,1.12,'cat_abu')
    for s in(-1,1): a,b=sorted((s*5.5,s*5.38)); k(a,b,.17,13,-.3,1.05,'cat_putih'); k(a,b,.17,13,1.05,1.12,'cat_abu')
    k(-5.38,5.38,12.88,13,-.3,1.05,'cat_putih'); k(-5.38,5.38,12.88,13,1.05,1.12,'cat_abu')
    # lantai dan undakan
    k(-4,4.3,3.4,12.4,-.3,G,'granit',.015); k(-3.4,3.2,3.05,3.4,-.2,.16,'granit',.015)
    # muka serambi: gunungan putih dengan bukaan, tiang di tengah
    T=.17; zb=lambda x:za(x)-T; h=2.85
    p([(-4,h),(4.3,h),(4.3,zb(4.3)),(X,zb(X)),(-4,zb(-4))],3.5,3.68,'cat_putih')
    for a,b in((-4,-3.55),(-.62,-.38),(2.38,2.62),(3.75,4.3)): k(a,b,3.5,3.68,G,h,'cat_abu' if -3<a<3 else 'cat_putih')
    if d:
        k(X-.008,X+.008,3.494,3.5,h,zb(X)-.02,'alu_hitam',0); k(-1.9,-1.884,3.494,3.5,h,zb(-1.9)-.02,'alu_hitam',0)
        k(-4,4.3,3.49,3.5,h-.0,h+.05,'cat_abu',0)
    # dinding ruang salat
    H=3.0; D0,D1=5.3,5.45
    F=[(-3.2,-2.0,.9+G,H-.25),(-1.4,2.0,G,H-.25),(2.6,3.6,.9+G,H-.25)]
    dinding('x',-4,4.3,D0,D1,G,H,'cat_putih',F); p([(-4,H),(4.3,H),(4.3,zb(4.3)),(X,zb(X)),(-4,zb(-4))],D0,D1,'cat_putih',t=0)
    jendela('x',*F[0][:2],D0+.07,*F[0][2:],1,2); jendela('x',*F[2][:2],D0+.07,*F[2][2:],1,2)
    for i in range(4 if d else 1): w=3.4/(4 if d else 1); jendela('x',-1.4+i*w,-1.4+(i+1)*w,D0+(.05 if i in(0,3) else .1),G,H-.25,0,2)
    J=[(6.2,6.9,.8+G,2.7),(8.4,9.1,.8+G,2.7),(10.6,11.3,.8+G,2.7)]
    dinding('y',D1,12.4,4.15,4.3,-.3,zb(4.3)+.0,'cat_putih',J); [jendela('y',a,b,4.22,u,v,0,3) for a,b,u,v in J]
    W=[(10.6,11.3,.8+G,2.7)]
    dinding('y',D1,12.4,-4,-3.85,-.3,zb(-4),'cat_putih',[(5.75,6.6,G,2.45)]+W); jendela('y',*W[0][:2],-3.92,*W[0][2:],0,3); k(-3.95,-3.9,5.79,6.56,G,2.41,'kayu_pintu',.004)
    for a,b in((4.15,4.3),): k(a,b,3.68,D0,G,1.05,'cat_putih')
    k(-4,-3.85,3.68,D0-.0,G,1.05,'cat_putih')
    # dinding belakang + mihrab
    k(-4,-.95,12.25,12.4,-.3,H,'cat_putih'); k(.95,4.3,12.25,12.4,-.3,H,'cat_putih'); k(-.95,.95,12.25,12.4,2.6,H,'cat_putih'); p([(-4,H),(4.3,H),(4.3,zb(4.3)),(X,zb(X)),(-4,zb(-4))],12.25,12.4,'cat_putih',t=0)
    if d: k(-1.07,-.95,12.3,12.86,-.3,2.6,'cat_putih'); k(.95,1.07,12.3,12.86,-.3,2.6,'cat_putih'); k(-.95,.95,12.74,12.86,-.3,2.6,'cat_putih'); k(-.95,.95,12.4,12.74,-.3,G,'granit')
    else: k(-1.07,1.07,12.3,12.86,-.3,2.6,'cat_putih')
    k(-1.15,1.15,12.4,12.94,2.6,2.72,'cat_abu')
    if d:
        k(-3.8,4.1,5.6,12.2,G,G+.015,'hijau_pesona',0)
        for y in range(6): k(-3.8,4.1,6.7+y*.95,6.76+y*.95,G+.015,G+.018,'emas',0)
        for x in(-1.2,1.2): k(x-.05,x+.05,4.5,4.6,za(x)-T-.25,za(x)-T,'lampu',0)
    # atap: penutup gelap, plafon miring di bawah, lisplang
    for s,(u,v) in(('k',(-5.3,X)),('n',(X,4.75))):
        y0,y1=3.2,12.75
        p([(u,za(u)-.1),(v,za(v)-.1),(v,za(v)),(u,za(u))],y0+.06,y1-.06,'genteng',t=0)
        p([(u+(.05 if s=='k' else 0),za(u)-T+(.05*L if s=='k' else 0)),(v,za(v)-T),(v,za(v)-.1),(u,za(u)-.1)],y0+.06,y1-.06,'plafon',t=0)
        for y in(y0,y1-.06): p([(u,za(u)-.24),(v,za(v)-.24),(v,za(v)+.03),(u,za(u)+.03)],y,y+.06,'cat_abu',t=0)
    k(-5.36,-5.3,3.2,12.75,za(-5.3)-.2,za(-5.3)+.03,'cat_abu'); k(4.75,4.81,3.2,12.75,za(4.75)-.2,za(4.75)+.03,'cat_abu')
    p([(X-.16,Z-.16*L+.0),(X,Z-.02),(X+.16,Z-.16*R),(X+.16,Z-.16*R+.05),(X,Z+.06),(X-.16,Z-.16*L+.05)],3.26,12.69,'cat_abu',t=0)
    # tempat wudu di bawah tritisan kiri
    k(-5.2,-4,7,11,-.1,.1,'granit'); k(-4.12,-4,7,11,.1,1.5,'granit',.006); k(-4.62,-3.9,5.7,6.65,-.1,.15,'granit'); d and (k(-4.75,-4.65,7.1,10.9,.1,.2,'kanstin'),k(-4.66,-4.12,7.1,10.9,.1,.115,'batu',0))
    for y in(7,10.9): k(-4.66,-4.0,y,y+.1,-.1,1.9,'cat_putih')   # sekat pendek, lorong 0,7 m tetap terbuka
    for y in(7.05,10.95): tb([(-5.15,y,0),(-5.15,y,za(-5.15)-.17)],.045,'logam_gelap',8)
    if d:
        for i in range(5): y=7.6+i*.72; tb([(-4.12,y,.95),(-4.22,y,.95),(-4.25,y,.9)],.014,'krom',6); k(-4.2,-4.17,y-.03,y+.03,.965,.98,'krom',0)
        k(-4.2,-4.12,7.2,10.8,1.4,1.43,'granit',0)
    # menara berkisi di sudut kanan depan, mengikuti render brosur
    a0,a1,b0,b1=3.72,5.12,2.35,3.75; K=9.0; w=a1-a0; e=w-.14
    k(a0,a1,b0,b1,-.3,3.0,'cat_putih'); k(a0+.1,a1-.1,b0+.1,b1-.1,3.0,K,'alu_hitam',0)
    for x in(a0,a1-.14):
        for y in(b0,b1-.14): k(x,x+.14,y,y+.14,3.0,K,'cat_putih',0)
    def bilah(q0,q1,z0,z1,sisi=range(4)):
        for s in sisi:
            if s<2: y=(b0+.01,b1-.09)[s]; k(a0+q0,a0+q1,y,y+.08,z0,z1,'cat_putih',0)
            else: x=(a0+.01,a1-.09)[s-2]; k(x,x+.08,b0+q0,b0+q1,z0,z1,'cat_putih',0)
    if d:
        import random; r=random.Random(7); z=3.0
        # kisi abstrak: palang datar dengan ruas labirin di antaranya (bukan tulisan)
        while z<K-.15:
            bilah(.14,e,z,z+.085)
            if r.random()<.5 and z<K-.7:
                m1=.14+(w-.28)*r.choice([.3,.5,.7])
                bilah(m1-.04,m1+.04,z+.085,z+.42)
                if r.random()<.5: bilah(.14,m1-.12,z+.21,z+.29)
                else: bilah(m1+.12,e,z+.21,z+.29)
                z+=.42
            else: z+=.165
        bilah(.14,e,K-.1,K)
    else:
        for i in range(4): bilah(.14,e,3.0+i*1.5,3.8+i*1.5)
    k(a0-.12,a1+.12,b0-.12,b1+.12,K,K+.14,'cat_abu',.02); k(a0+.2,a1-.2,b0+.2,b1-.2,K+.14,K+.34,'cat_putih')
    # kubah kecil: badan putar + bulan sabit
    cx,cy,z=(a0+a1)/2,(b0+b1)/2,K+.34; n=8 if d else 4; r=.48
    Q=[(r*1.0*math.cos(t)*(1+.12*math.sin(2*t)),r*1.25*math.sin(t)) for t in(math.pi/2*i/n for i in range(n))]+[(.02,r*1.27)]
    tb([(cx,cy,z+q[1]) for q in Q],[q[0] for q in Q],'logam_gelap',24,8); tb([(cx,cy,z+r*1.2),(cx,cy,z+1.0)],.018,'emas',6,3)
    if d:
        T2=[-.35+i*(math.pi+.7)/10-math.pi for i in range(11)]; tb([(cx+.11*math.cos(t),cy,z+1.11+.11*math.sin(t)) for t in T2],[.004+.02*math.sin(math.pi*i/10) for i in range(11)],'emas',6)

def lampu_jalan():
    tb([(0,0,-.3),(0,0,.0),(0,0,1.1),(0,0,1.13),(0,0,5.2),(0,-.05,5.4),(0,-.18,5.5),(0,-1.3,5.62)] if d else [(0,0,-.3),(0,0,5.35),(0,-1.3,5.62)],[.085,.085,.08,.058,.045,.04,.036,.03] if d else [.07,.045,.03],'logam_gelap',12,5)
    if d:
        k(-.17,.17,-.17,.17,-.3,.06,'kanstin',.02); k(-.12,.12,-.12,.12,.06,.075,'logam_gelap',0); k(-.03,.03,-.092,-.07,.45,.8,'logam_gelap',.004)
        for a in(-.09,.09):
            for b in(-.09,.09): tb([(a,b,.07),(a,b,.11)],.012,'logam_terang',6)
    p([(-1.95,5.63),(-1.9,5.69),(-1.45,5.72),(-1.2,5.68),(-1.2,5.6),(-1.95,5.59)],-.13,.13,'logam_gelap','x',.012); k(-.1,.1,-1.88,-1.4,5.578,5.6,'lampu',0)
def tiang_listrik():
    tb([(0,0,-.3),(0,0,9)],[.165,.095],'kanstin',14,6)
    isol='kayu_pintu'
    for z,w in((8.65,.85),(7.9,.6)):
        k(-w,w,-.17,-.1,z-.04,z+.04,'logam_gelap',.004 if z>8.5 else 0)
        for x in(-w+.08,0,w-.08) if z>8.5 else (-w+.08,w-.08):
            if d: tb([(x,-.135,z+.04),(x,-.135,z+.1),(x,-.135,z+.105),(x,-.135,z+.14),(x,-.135,z+.145),(x,-.135,z+.2),(x,-.135,z+.24)],[.02,.02,.055,.05,.045,.04,.02],isol,10)
            else: k(x-.04,x+.04,-.175,-.095,z+.04,z+.24,isol)
        if d:
            for s in(-1,1): tb([(s*w*.6,-.135,z-.03),(0,-.13,z-.36)],.014,'logam_gelap',5)
            k(-.13,.13,-.135,-.1,z-.05,z+.05,'logam_terang',0); k(-.13,.13,.1,.125,z-.05,z+.05,'logam_terang',0)
    k(-.17,.17,-.36,-.13,5.0,5.5,'logam_terang')
    if d:
        k(-.19,.19,-.38,-.12,5.5,5.52,'logam_terang',0)
        for x in(-.06,.06): tb([(x,-.2,5.5),(x,-.17,6.2),(x,-.14,7.5),(x*3,-.16,7.88)],.012,'karet',6)
def tempat_sampah():
    for x in(-.33,.33): k(x-.02,x+.02,-.02,.02,-.2,.95,'logam_gelap',.004 if d else 0)
    k(-.31,.31,-.02,.02,.9,.94,'logam_gelap',0)
    if d: k(-.35,.35,-.12,.12,-.2,.03,'kanstin')
    p([(-.19,.14),(.19,.14),(.24,.82),(-.24,.82)],-.27,.27,'hijau_pesona','x',.03)
    p([(-.26,.82),(.26,.82),(.26,.86),(.12,.93),(-.12,.93),(-.26,.86)],-.29,.29,'karet','x',.012)
    if d:
        for z in(.3,.62): k(-.285,.285,-.02-.21*1-.02*z,.02+.21+.02*z,z,z+.03,'hijau_pesona',.004)
        k(-.12,.12,-.262,-.25,.845,.86,'krom',0); tb([(-.33,0,.5),(.33,0,.5)],.015,'logam_gelap',8)
def bangku():
    for x in(-.62,.62):
        k(x-.06,x+.06,-.2,.24,-.15,.4,'beton_carport',.015); p([(.14,.4),(.24,.4),(.34,.86),(.27,.86)],x-.03,x+.03,'logam_gelap','x',.004)
    if d:
        for i in range(5): y=-.23+i*.095; k(-.8,.8,y,y+.08,.4,.44,'kayu_pintu',.008)
        for i in range(3): z=.53+i*.115; c=.24+(z-.4)*.2-.06; p([(c,z),(c+.03,z-.006),(c+.05,z+.09),(c+.02,z+.096)],-.8,.8,'kayu_pintu','x',.006)
    else: k(-.8,.8,-.23,.23,.4,.44,'kayu_pintu'); p([(.2,.52),(.23,.52),(.32,.86),(.29,.86)],-.8,.8,'kayu_pintu','x')
def papan_blok():
    for x in(-.42,.42): tb([(x,0,-.25),(x,0,2.2)],.028,'logam_gelap',10,4)
    k(-.5,.5,-.045,-.025,1.78,2.14,'cat_putih',.004 if d else 0)
    bidang(-.48,.48,-.0475,1.8,2.12,'papan_blok'); bidang(-.48,.48,-.0225,1.8,2.12,'papan_blok',True)
    if d:
        for x in(-.42,.42): k(x-.07,x+.07,-.07,.07,-.25,.05,'kanstin'); tb([(x,0,2.2),(x,0,2.215)],.034,'logam_gelap',10); [k(x-.035,x+.035,-.03,.032,z,z+.03,'logam_gelap',0) for z in(1.84,2.05)]
def gardu_taman():
    k(-1.5,1.5,0,3,-.3,.15,'beton_carport',.02); k(-.6,.6,-.3,0,-.3,.07,'beton_carport',.015)
    Q=[(x,y) for x in(-1.3,1.3) for y in(.2,2.8)]
    for x,y in Q: k(x-.06,x+.06,y-.06,y+.06,.15,2.45,'kayu_pintu',.008); d and k(x-.1,x+.1,y-.1,y+.1,.15,.3,'kanstin',.01)
    for y in(.2,2.8): k(-1.5,1.5,y-.04,y+.04,2.33,2.47,'kayu_pintu',0)
    for x in(-1.3,1.3) if d else (): k(x-.04,x+.04,.0,3.0,2.33,2.47,'kayu_pintu',0)
    e=1.85; c=1.5; z=2.42; V0=[(-e,c-e,z),(e,c-e,z),(e,c+e,z),(-e,c+e,z)]
    taruh(jala('atap',V0+[(a,b,h+.08) for a,b,h in V0]+[(0,c,3.75)],[(3,2,1,0)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(i+4,(i+1)%4+4,8) for i in range(4)],'genteng'))
    if d:
        taruh(jala('plafon',[(a*.97,(b-c)*.97+c,h-.006) for a,b,h in V0],[(3,2,1,0)],'kayu_pintu'))
        for a,b,h in V0: tb([(a,b,h+.09),(0,c,3.76)],.04,'logam_gelap',6)
        tb([(0,c,3.7),(0,c,3.84),(0,c,3.95)],[.1,.07,.01],'logam_gelap',8); k(-.08,.08,c-.08,c+.08,2.34,2.415,'lampu',0)
        for i in range(4): y=2.35+i*.1; k(-1.24,1.24,y,y+.085,.55,.59,'kayu_pintu',.006)
        for s in(-1,1):
            for i in range(4): x=sorted((s*(.84+i*.1),s*(.84+i*.1+.085))); k(*x,.4,2.34,.55,.59,'kayu_pintu',0)
            k(*sorted((s*1.27,s*1.33)),.26,2.74,.98,1.05,'kayu_pintu',0)
            for y in(.5,1.4): k(*sorted((s*.86,s*1.22)),y,y+.06,.15,.55,'kayu_pintu',0)
            for i in range(9): y=.42+i*.27; k(*sorted((s*1.285,s*1.315)),y-.015,y+.015,.59,.98,'kayu_pintu',0)
        k(-1.24,1.24,2.77,2.83,.98,1.05,'kayu_pintu',0)
        for i in range(9): x=-1.08+i*.27; k(x-.015,x+.015,2.785,2.815,.59,.98,'kayu_pintu',0)
    else:
        k(-1.24,1.24,2.35,2.74,.5,.59,'kayu_pintu')
        for s in(-1,1): k(*sorted((s*.84,s*1.24)),.4,2.35,.5,.59,'kayu_pintu')

# nama: (fungsi, peta L0, peta L1, batas L0, batas L1, [bukti: (akhiran, dari, ke, lensa)])
A={'gerbang':(gerbang,2048,512,24000,1500,[('masuk',(.3,-5.2,1.9),(.6,9,2),22),('kanan',(-.6,-3.2,1.75),(10.5,8,1.9),24),('kantor',(1,3.4,1.75),(9,11.6,2),22),('nama',(-1.6,5.2,1.6),(-6.6,9.8,.9),26),('atas',(-3,-12,15),(6,7,1),28)]),
 'tembok':(tembok,256,128,1500,150,[('',(-1.2,-3.6,1.6),(1.5,0,.9),35)]),
 'mushola':(mushola,1024,512,9000,1200,[('depan',(-3,-12,1.65),(0,5,3.4),28),('kiri',(-15,2,3.5),(-1,7,2),30),('atas',(-10,-9,15),(0,6,1.5),32),('belakang',(12,21,8),(0,7,2),30),('serambi',(-1.5,-1.2,1.65),(1.5,5,1.7),24),('menara',(-1,-6,3),(4.2,3,6.8),40)]),
 'lampu-jalan':(lampu_jalan,0,0,1500,150,[('',(3.5,-6,1.6),(0,-.4,3),30),('kepala',(1.2,-3,5),(0,-1.2,5.6),45)]),
 'tiang-listrik':(tiang_listrik,0,0,1500,150,[('',(4,-9,1.6),(0,0,4.6),26),('kepala',(1.8,-3.2,7.6),(0,0,8.2),45)]),
 'tempat-sampah':(tempat_sampah,0,0,1500,150,[('',(1.2,-1.8,1.4),(0,0,.5),40)]),'bangku':(bangku,0,0,1500,150,[('',(1.5,-2.2,1.4),(0,0,.4),40)]),
 'papan-blok':(papan_blok,0,0,1500,150,[('',(1.2,-3.2,1.6),(0,0,1.2),35)]),
 'gardu-taman':(gardu_taman,512,256,1500,150,[('',(3.4,-4.8,1.65),(0,1.5,1.5),30),('belakang',(-4,8,4.5),(0,1.5,1.4),32)])}
def tekstur_periksa():
    """Pasang logo di papan_nama hanya untuk render bukti."""
    m=bpy.data.materials.get('papan_nama')
    if not m: return
    n=m.node_tree; t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(ASET,'tekstur','papan-nama.webp')); b=n.nodes['Principled BSDF']; n.links.new(t.outputs[0],b.inputs['Base Color']); n.links.new(t.outputs[1],b.inputs['Alpha'])
W=sys.argv[sys.argv.index('--')+1:]; cek='cek' in W
for nama in [w for w in W if w!='cek']:
    f,u0,u1,m0,m1,bk=A[nama]; mulai(); O=[]
    for i,(u,mx) in enumerate(((u0,m0),(u1,m1))):
        d=i==0; B.clear(); UV.clear(); f(); o=satukan(list(B),f'L{i}',tuple(UV)); o.data.calc_loop_triangles(); n=len(o.data.loop_triangles); co=np.array([v.co for v in o.data.vertices])
        print('ASET',nama,o.name,'segitiga',n,'batas',mx,'LEWAT' if n>mx else 'ok','min',co.min(0).round(2),'maks',co.max(0).round(2))
        assert cek or n<=mx,(nama,o.name,n,mx)
        if u and not cek: panggang(o,f'{nama}-L{i}',u,(),256 if d else 128)
        o.hide_render=True; O.append(o)
    if not cek: ekspor(nama,O)
    tekstur_periksa()
    for i,o in enumerate(O):
        o.hide_render=False
        for s,dari,ke,l in bk if i==0 else bk[:1]: foto(nama+('-'+s if s else '')+('-L1' if i else ''),dari,ke,l,(1200,900) if nama in('gerbang','mushola') else (700,700),48)
        o.hide_render=True
