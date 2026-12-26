# Tata letak kawasan -> web/aset/tata.json. Susunan blok dari siteplan 2025 (GP0955), skala dan jalan desa dari vektor 2024. python blender/tata.py
# Bingkai kawasan: titik nol di mulut jalan utama, +y masuk kawasan, meter.
import json, math, os, random
import numpy as np
D=os.path.dirname(os.path.abspath(__file__)); R=random.Random(66)
r2=lambda v:round(float(v),2)
def px(x,y): # piksel potongan 'depan' GP0955 (geser 200,820) -> meter. Potongan 'belakang' = depan + (950,-570)
    dx,dy=x-466,y-805; return (4+(dx*.8646+dy*.5025)/8.4, 4+(dx*.5025-dy*.8646)/8.4)
bl=lambda x,y:px(x+950,y-570)
def pdf(x,y): # meter pada siteplan 2024 -> meter kawasan
    dx,dy=x-68.72,y-87.34; return (dx*.9438-dy*.3307, dx*.3307+dy*.9438)
UK={'azalea':(6,11),'amarilis':(5.8,13)}
rumah=[]; _brs=-1
def deret(jenis,blok,nomor,A,B,geser=0):
    global _brs; _brs+=1
    """Jalan berada di sisi kanan saat berjalan A ke B. Garis A-B = garis depan kavling."""
    A,B=np.array(A,float),np.array(B,float); L=np.linalg.norm(B-A); u=(B-A)/L; f=np.array([u[1],-u[0]]); n=len(nomor); w=max(L/n,UK[jenis][0]); c=(A+B)/2
    for i,no in enumerate(nomor):
        p=c+u*((i+.5-n/2)*w)+f*geser; rumah.append(dict(t=jenis,x=r2(p[0]),y=r2(p[1]),r=round(math.atan2(u[1],u[0]),4),blok=blok,no=no,brs=_brs))
S=lambda a,b:list(range(a,b+1)); T=lambda a,b:list(range(a,b-1,-1))
# depan: angka bulat
deret('amarilis','Bima 1',S(1,6),(-42,6.5),(-7.2,6.5))
deret('azalea','Arjuna 1',S(1,6),(-6,30.5),(-42,30.5))
deret('azalea','Arjuna 1',S(7,12),(-42,37.5),(-6,37.5))
deret('azalea','Arjuna 2',S(1,6),(-6,59.5),(-42,59.5))
deret('azalea','Arjuna 2',S(7,12),(-42,66.5),(-6,66.5))
deret('amarilis','Bima 2',T(12,3),(4,73.6),(4,15.6))   # nomor 1 dan 2 ditempati Marketing Gallery, seperti render 2024/BAHAN/new design dan GP0607
# belakang: dibaca dari GP0955
deret('amarilis','Bima 2',T(18,13),bl(83,402),bl(-168,855))
deret('amarilis','Bima 2',T(22,19),bl(195,247),bl(98,408))
deret('azalea','Kresna',S(1,9),bl(222,113),bl(605,300))
deret('azalea','Kresna',S(10,24),bl(646,319),bl(1356,470))
deret('azalea','Nakula',S(1,5),bl(380,273),bl(246,470),.9)
deret('azalea','Sadewa',T(5,1),bl(405,548),bl(535,345),.9)
deret('azalea','Sadewa',T(10,6),bl(583,370),bl(450,570))
deret('azalea','Abimanyu',T(2,1),bl(700,520),bl(746,440),.75)
deret('azalea','Abimanyu',T(5,3),bl(818,430),bl(738,550),.4)
deret('azalea','Antasena',T(4,1),bl(888,645),bl(985,485),.8)
deret('azalea','Antasena',T(11,5),bl(1383,563),bl(1050,478))
# siteplan dibaca dari piksel: deret yang beradu sampai 0,6 m digeser utuh sampai tidak bertumpuk
def sudut4(h): w,d=UK[h['t']]; c,s=math.cos(h['r']),math.sin(h['r']); return np.array([(h['x']+u*c-v*s,h['y']+u*s+v*c) for u,v in((-w/2,0),(w/2,0),(w/2,d),(-w/2,d))])
def adu(a,b): # vektor dorong terpendek (SAT), None bila tidak bertumpuk
    A,B=sudut4(a),sudut4(b); m=None
    for r in (a['r'],a['r']+math.pi/2,b['r'],b['r']+math.pi/2):
        n=np.array([math.cos(r),math.sin(r)]); p,q=A@n,B@n; t=min(p.max(),q.max())-max(p.min(),q.min())
        if t<=.03: return None
        if m is None or t<m[0]: m=(t,n if p.mean()>q.mean() else -n)
    return m[0]*m[1]
for _ in range(400):
    G={}
    for i,a in enumerate(rumah):
        for b in rumah[:i]:
            if a['brs']!=b['brs'] and abs(a['x']-b['x'])+abs(a['y']-b['y'])<40 and (v:=adu(a,b)) is not None:
                for k,s in((a['brs'],1),(b['brs'],-1)):
                    if k not in G or np.linalg.norm(v)/2>np.linalg.norm(G[k]): G[k]=v*s*.5
    if not G: break
    for h in rumah:
        if h['brs'] in G: h['x']=float(h['x']+G[h['brs']][0]); h['y']=float(h['y']+G[h['brs']][1])
print('perapian deret',_,'putaran')
for h in rumah: del h['brs']; h['x']=r2(h['x']); h['y']=r2(h['y'])
ma,mb=np.array(bl(236,185)),np.array(bl(197,245)); mc=(ma+mb)/2
mushola=dict(x=r2(mc[0]),y=r2(mc[1]),r=round(math.atan2(*(mb-ma)[::-1]),4))
# mihrab ada di sisi +y model; diputar 180 derajat supaya menghadap -x kawasan (azimut 289, kiblat setempat sekitar 295). Pintunya jadi menghadap jalan Blok Nakula.
_r=mushola['r']; mushola=dict(x=r2(mushola['x']-13*math.sin(_r)),y=r2(mushola['y']+13*math.cos(_r)),r=round(_r+math.pi,4))
jalan_utara=[pdf(*p) for p in((-10,119.1),(28.3,103.7),(83.3,81.4),(138.5,59),(155.5,55),(165.8,57.9),(253.6,127),(285,145.8),(319,175.1))]
jalan_selatan=[pdf(*p) for p in((-10,114.6),(28.2,99.1),(81.7,77.4),(137.2,54.9),(155.5,50.6),(167.9,54.1),(256,123.4),(287.4,142.2),(319,168.4))]
U=lambda x:float(np.interp(x,[p[0] for p in jalan_utara[:5]],[p[1] for p in jalan_utara[:5]]))   # tepi utara jalan desa
paving=[[(-42.2,U(-42.2)),(0,U(0)-.1),(17.2,U(17.2)),(17.2,15.6),(4.3,15.6),(4.3,74),(4.3,77.6),(-4,77.6),(-42.2,77.6)],
        [(-4,76),(4.3,72)]+[bl(-168,855),bl(140,425),bl(205,452),bl(537,612),bl(620,470),bl(738,550),bl(933,675),bl(1030,567),bl(1383,650),bl(1460,680),bl(1490,597),bl(1356,495),bl(1356,470),bl(646,319),bl(605,300),bl(222,113),bl(130,235),bl(20,400),bl(-92,570)]]
hijau=[[(-6.8,6.45),(-5.7,6.5),(-5.05,6.7),(-4.6,7.1),(-4.36,7.6),(-4.3,8.2),(-4.3,29.8),(-6.8,29.8)],[(-5.9,38.2),(-4.3,38.2),(-4.3,58.8),(-5.9,58.8)],[(-5.9,67.2),(-4.3,67.2),(-4.3,77.6),(-5.9,77.6)],
       [bl(384,258),bl(538,332),bl(533,344),bl(381,272)],[bl(590,359),bl(765,404),bl(748,438),bl(672,394),bl(660,404),bl(584,370)],[bl(822,417),bl(998,456),bl(985,484),bl(910,436),bl(890,470),bl(818,430)],[bl(638,226),bl(664,238),bl(646,316),bl(608,298)],[bl(300,292),bl(286,290),bl(190,442),bl(203,450)],[bl(1050,480),bl(1028,566),bl(950,686),bl(934,674)]]
for h in [h for h in rumah if h['blok']=='Bima 2' and 13<=h['no']<=18]:
    c,s_=math.cos(h['r']),math.sin(h['r']); hijau.append([(h['x']+u*c-v*s_,h['y']+u*s_+v*c) for u,v in((2.95,.05),(7.4,.05),(7.4,13),(2.95,13))])
# --- isi: poligon halang untuk penyebaran pohon
def dalam(p,P):
    c=False
    for i in range(len(P)):
        (a,b),(x,y)=P[i-1],P[i]
        if (b>p[1])!=(y>p[1]) and p[0]<(x-a)*(p[1]-b)/(y-b)+a: c=not c
    return c
def jarak(p,P): # jarak ke garis patah
    m=1e9; p=np.array(p)
    for a,b in zip(P[:-1],P[1:]):
        a,b=np.array(a),np.array(b); t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1); m=min(m,np.linalg.norm(p-a-(b-a)*t))
    return m
def kotak(h,m=0):
    w,d=UK[h['t']]; c,s=math.cos(h['r']),math.sin(h['r']); return [(h['x']+u*c-v*s,h['y']+u*s+v*c) for u,v in((-w/2-m,-m),(w/2+m,-m),(w/2+m,d+m),(-w/2-m,d+m))]
# taman dipotong lurus sepanjang sisi kavling: rumah selalu menang, kanstin tidak pernah masuk ke bidang rumah
def luas(P): return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1])))/2
def potong(P,a,b): # sisakan bagian di kanan garis a ke b (di luar kotak berlawanan jarum jam)
    sisi=lambda p:(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]); H=[]
    for p,q in zip(P,P[1:]+P[:1]):
        d,e=sisi(p),sisi(q)
        if d<=0: H.append(p)
        if d*e<0: t=d/(d-e); H.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return H
def rapikan(P):
    P=[tuple(map(float,p)) for p in P]
    for h in rumah:
        if min(p[0] for p in P)-15>h['x'] or max(p[0] for p in P)+15<h['x'] or min(p[1] for p in P)-15>h['y'] or max(p[1] for p in P)+15<h['y']: continue
        w,d=UK[h['t']]; c,s=math.cos(h['r']),math.sin(h['r'])
        if any(dalam((h['x']+u*c-v*s,h['y']+u*s+v*c),P) for u in np.arange(-w/2+.03,w/2,.06) for v in np.arange(.03,d,.12)):
            K=kotak(h,.08); P=max((potong(P,a,b) for a,b in zip(K,K[1:]+K[:1])),key=luas)
    return P
_l=[luas(P) for P in hijau]; hijau=[rapikan(P) for P in hijau]; print('taman dipotong',[(i,round(a,1),round(luas(P),1)) for i,(a,P) in enumerate(zip(_l,hijau)) if a-luas(P)>.05]); hijau=[P for P in hijau if luas(P)>1.5]
KT=[(np.array([h['x'],h['y']]),kotak(h,3.2)) for h in rumah]
def kosong(p,m=2.5):
    if any(dalam(p,q) for q in paving): return False
    if any(jarak(p,q+[q[0]])<m for q in paving): return False
    if min(jarak(p,jalan_utara),jarak(p,jalan_selatan))<m+1: return False
    P=np.array(p); return not any(np.linalg.norm(P-c)<20 and dalam(p,q) for c,q in KT)
tanaman=[]
def tanam(j,x,y,s=1): tanaman.append([j,r2(x),r2(y),round(s*R.uniform(.85,1.18),2),round(R.uniform(0,6.28),2)])
for y in np.arange(14.8,20,1.5): tanam('kelapa',-5.0,y,.36)       # palem kecil setelah dinding nama
for y in np.arange(7.2,13.6,.8): tanam('semak',-5.4+.15*math.sin(y*3),y,.42)
for a,b in((21,29),(39.5,58),(68.5,77)):       # cemara dan semak di tepi jalan utama
    y=a
    while y<b: tanam('cemara',-5.1,y,.95); tanam('semak',-5.1,y+1.35,.8); y+=2.7
P=[bl(20,400),bl(130,235),bl(215,112)]; Q=[(-6,79),bl(-215,810),bl(-92,570)]+P    # deret rapat di kiri jalan belakang
for a,b in zip(Q[:-1],Q[1:]):
    n=int(math.dist(a,b)/3.1)
    for i in range(n): t=i/n; tanam('cemara',a[0]+(b[0]-a[0])*t-2.2,a[1]+(b[1]-a[1])*t+.8,1.25)
# kebun di sekitar: rapat dekat kawasan, jarang dan mengecil jumlahnya ke tepi yang memudar
C=[(2,40),(35,130),(110,110)]; T_=[]
def sebar(n,rad0,rad1,jml_min,skala):
    k=0
    while n and k<60000:
        k+=1; x,y=R.uniform(-150,250),R.uniform(-110,270); d=min(math.dist((x,y),c) for c in C)
        if not rad0<d<rad1 or R.random()>1.1-(d-rad0)/(rad1-rad0) or not kosong((x,y)): continue
        if any((x-a)**2+(y-b)**2<jml_min**2 for a,b in T_): continue
        T_.append((x,y)); tanam(R.choices(['pohon-a','pohon-b','kelapa'],[.5,.32,.18])[0],x,y,skala); n-=1
sebar(230,18,95,5.2,1); sebar(330,70,190,6.5,1.05)
semak=[]
for x,y in T_[:200]:
    for _ in range(2):
        a=R.uniform(0,6.28); p=(x+math.cos(a)*R.uniform(1.5,3),y+math.sin(a)*R.uniform(1.5,3))
        if kosong(p,1.2): tanam('semak',*p,1.0)
# perabot
lampu=[dict(x=5.,y=.95,r=0)]+[dict(x=3.55,y=float(y),r=-1.5708) for y in range(12,75,16)]+[dict(x=-24.,y=36.9,r=0),dict(x=-24.,y=65.9,r=0),dict(x=-12.,y=36.9,r=0),dict(x=-12.,y=65.9,r=0)]
# lampu blok belakang: di tepi jalan, bukan di jalurnya. Sisi kiri 40 cm dari tepi paving; Blok Kresna tepat di batas dua kavling supaya tidak menutup carport
_k=paving[1]; _E=[(-4.15,70),bl(-92,570),bl(20,400)]
for y in(84,99,114,129,150):
    x=float(np.interp(y,[p[1] for p in sorted(_E,key=lambda p:p[1])],[p[0] for p in sorted(_E,key=lambda p:p[1])])); lampu.append(dict(x=r2(x+.4),y=float(y),r=1.5708))
for h in rumah:
    if h['blok']=='Kresna' and h['no']%4==0 and h['no']<24: c,q=math.cos(h['r']),math.sin(h['r']); lampu.append(dict(x=r2(h['x']+3*c+.25*q),y=r2(h['y']+3*q-.25*c),r=r2(h['r']+math.pi)))
tiang=[dict(x=r2(x),y=r2(U(x)-5.2),r=.05) for x in range(-105,95,30)]
def ruas(a,b,l=3.0):
    n=max(1,round(math.dist(a,b)/l)); w=math.dist(a,b)/n/l; r=math.atan2(b[1]-a[1],b[0]-a[0]); return [dict(x=r2(a[0]+(b[0]-a[0])*i/n),y=r2(a[1]+(b[1]-a[1])*i/n),r=round(r,4),s=round(w,3)) for i in range(n)]
tembok=ruas((-42.4,77.8),(-42.4,U(-42.4)+.45))   # muka kawasan terbuka: rumah Bima 1 langsung ke jalan desa
kerikil=[(4.55,.75),(5.2,.35),(15,-.1),(17.1,-.15),(17.1,9.3),(5.2,9.3),(4.55,8.8)]
muda=lambda P:[[r2(a),r2(b)] for a,b in P]
# lalu lintas kiri. Mobil: garis tengah jalan digeser 1,4 m ke kiri arah jalan, berputar di simpang desa dan di pelataran ujung Blok Kresna
def lajur(P,g):
    P=np.array(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; return [tuple(p) for p in P+np.stack([-T[:,1],T[:,0]],1)*g]
tengah=[(0,8),(0,40),(0,74),(.1,95),(.3,118),(1.3,140),(2.6,160),(2.9,167),(3.7,171.5),(6.3,174),(11,174.3),(20,174.7),(38,176.1),(51,176.3),(60,178.2),(75,182.5),(90,187.2),(100,190.6),(110,193.2),(122,196.7),(135,200.3)]
# putaran: mobil di simpang desa dan pelataran ujung Blok Kresna; motor dan sepeda melebar dulu supaya beloknya berjari-jari wajar
# jalur kendaraan sengaja tidak saling memotong: mobil dan motor beriringan di putaran yang sama, motor kedua dan sepeda berputar di jalan bloknya sendiri
utama=muda(lajur(tengah,1.4)+[(142,203.0),(148,202.35),(154.5,201.6),(157.8,197.6),(155.6,193.8),(152,194.6),(150.9,198.9),(147.8,201.1),(141,200.7)]+lajur(tengah,-1.4)[::-1]+[(2.6,2.4),(2.8,-1),(1,-3),(-2,-2.9),(-3.6,-.6),(-2.7,2.8)])
def putar_blok(y0,y1,x0=-34,x1=-11): return muda([(x1,y0),(x0,y0),(x0-3.2,y0-1),(x0-5.8,y0-.3),(x0-5.8,y1+.3),(x0-3.2,y1+1),(x0,y1),(x1,y1),(x1+2.6,y1+.8),(x1+4.8,y1),(x1+4.8,y0),(x1+2.6,y0-.8)])
jalur=[dict(jenis='mobil',titik=utama,putar=True),dict(jenis='motor',titik=utama,putar=True),dict(jenis='motor',titik=putar_blok(33.4,35.5),putar=True),dict(jenis='sepeda',titik=putar_blok(61.6,63.4),putar=True)]
jalur+=[dict(jenis='orang',titik=muda(t),putar=True) for t in([(3.2,11),(3.2,30),(2.95,30.5),(2.75,30),(2.75,11),(2.95,10.5)],[(-3.3,56),(-3.3,24),(-3.05,23.5),(-2.8,24),(-2.8,56),(-3.05,56.5)],[(-12,31.55),(-33,31.55),(-33.3,31.75),(-33,31.95),(-12,31.95),(-11.7,31.75)],[(-12,65.35),(-30,65.35),(-30.3,65.15),(-30,64.95),(-12,64.95),(-11.7,65.15)],[(3.2,36),(3.2,57.4),(2.95,57.9),(2.75,57.4),(2.75,36),(2.95,35.5)])]
jalur.append(dict(jenis='orang',model='orang-remaja',titik=muda([(-3.3,21),(-3.3,9),(-3.05,8.5),(-2.8,9),(-2.8,21),(-3.05,21.5)]),putar=True))   # di seberang Ibu supaya ada yang disapa
parkir=[]
for i,h in enumerate(rumah):
    if R.random()>.42: continue
    # muat di carport: ruang bebas diukur dengan  node alat/tabrak.mjs --cari ; z = tinggi lantai carport
    az=h['t']=='azalea'; j='mobil' if R.random()<.62 else 'motor'; m='motor' if j=='motor' else 'mobil-a' if az or i%2 else 'mobil-b'
    u=-1.4 if az else 1.35; v=1.7 if az else 2.4; c,s=math.cos(h['r']),math.sin(h['r'])
    parkir.append(dict(jenis=j,model=m,rumah=h['t'],z=.03 if az else .04,x=r2(h['x']+u*c-v*s),y=r2(h['y']+u*s+v*c),arah=round(h['r'],3)))
# perabot taman (usulan, tidak ada di siteplan): bangku, tempat sampah, gardu, bunga, pagar hidup
perabot=[]
def kotakP(P): X=[p[0] for p in P]; Y=[p[1] for p in P]; return min(X),max(X),min(Y),max(Y)
def rabot(j,x,y,r=0): perabot.append([j,r2(x),r2(y),round(r,3)])
for P in hijau:
    a,b,c,d=kotakP(P); m=(c+d)/2
    if a<-4 and b-a<3 :
        c=max(c,14.2) if c<7 else c   # di depan dinding nama hanya semak rendah
        for i in range(int((d-c-.6)/2)): rabot("pagar-hidup",a+.45,c+1.3+i*2,math.pi/2)
        for i in range(int((d-c-1)/1.3)): rabot('bunga',b-.35,c+.8+i*1.3,i*1.7)
    elif 4<a<6 and b-a>10:
        rabot('bangku',a+1.0,m-1.1,-math.pi/2); rabot('tempat-sampah',a+1.0,m+.3,-math.pi/2)
        for i in range(8): rabot('bunga',a+3+i*1.2,c+.4,i*1.7)
# papan nama blok: di ujung deret yang paling dekat jalan utama
blok={}
for h in rumah: blok.setdefault(h['blok'],[]).append(h)
for nama,H in blok.items():
    C=[]
    for h in H:
        for s in(-1,1):
            u=s*(UK[h['t']][0]/2+.75); p=(h['x']+u*math.cos(h['r'])-.35*math.sin(h['r']),h['y']+u*math.sin(h['r'])+.35*math.cos(h['r']))
            if not any(dalam(p,kotak(k,.3)) for k in rumah) and not (-8<p[0]<-4 and 5<p[1]<14) and abs(p[0]+42.4)>1.2 and not (p[0]>4 and p[1]<16.5): C.append((math.hypot(p[0],p[1]-40),p,h['r']))
    if C: _,p,r=min(C); perabot.append(['papan-blok',r2(p[0]),r2(p[1]),r,nama])
# gardu: 3,7 x 3,7 m termasuk atap, sejajar kavling, di tengah celah antara dua rumah, muka ke jalan utama
a_,b_=[h for h in rumah if h['blok']=='Bima 2' and h['no'] in(15,16)]; gr=(a_['r']+b_['r'])/2; cg,sg=math.cos(gr),math.sin(gr)
gx,gy=(a_['x']+b_['x'])/2-4.4*sg,(a_['y']+b_['y'])/2+4.4*cg; rabot('gardu-taman',gx,gy,gr)
for u in np.linspace(-1.95,1.95,9):
    for v in np.linspace(-.45,3.45,9):
        q=(gx+u*cg-v*sg,gy+u*sg+v*cg); assert not any(dalam(q,kotak(h)) for h in rumah),('gardu masuk kavling',q)
# singkirkan tanaman di jalan OSM, di jalur rendah kamera pembuka, dan di gardu
def ruas(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy or 1))); return math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dy*t)
_s=os.path.join(D,'../web/aset/sekitar.json'); _J=[(a,b,j['lebar']/2+.9) for j in json.load(open(_s,encoding='utf8'))['jalan'] for a,b in zip(j['titik'],j['titik'][1:])] if os.path.exists(_s) else []
_J+=[(a,b,5.5) for a,b in (((-21,-72),(-19,-56)),((-19,-56),(-6.5,-28)),((-6.5,-28),(0,-12)))]+[(p[1:3],p[1:3],4.5) for p in perabot if p[0]=='gardu-taman']
_n=len(tanaman); tanaman=[t for t in tanaman if not any(ruas(t[1:3],a,b)<w for a,b,w in _J)]; print('tanaman disingkirkan',_n-len(tanaman))
parkir+=[dict(jenis='mobil',x=8.6,y=4.2,arah=.12,z=.02),dict(jenis='mobil',x=11.6,y=4.0,arah=.12,z=.02)]   # tamu kantor pemasaran
T=dict(kerikil=muda(kerikil),perabot=perabot,rumah=rumah,mushola=mushola,paving=[muda(p) for p in paving],hijau=[muda(p) for p in hijau],desa=muda(jalan_utara+jalan_selatan[::-1]),tanaman=tanaman,lampu=lampu,tiang=tiang,tembok=tembok,jalur=jalur,parkir=parkir,utara=round(math.atan2(.3307,.9438),4))
json.dump(T,open(os.path.join(D,'../web/aset/tata.json'),'w'),separators=(',',':'))
if __name__=='__main__':
    from collections import Counter; n=Counter(h['t'] for h in rumah); print(n,len(rumah),'tanaman',Counter(t[0] for t in tanaman))
    # tumpang tindih rumah: titik dalam rumah yang juga di dalam rumah lain
    for i,a in enumerate(rumah):
        w,d=UK[a['t']]; c,s=math.cos(a['r']),math.sin(a['r'])
        for b in rumah[:i]:
            q=kotak(b,-.35)
            if any(dalam((a['x']+u*c-v*s,a['y']+u*s+v*c),q) for u in np.linspace(-w/2+.35,w/2-.35,5) for v in np.linspace(.35,d-.35,7)): print('TUMPANG',a['blok'],a['no'],b['blok'],b['no'])
    from PIL import Image,ImageDraw
    k=5; W=Image.new('RGB',(1300,1250),(120,130,90)); g=ImageDraw.Draw(W); f=lambda p:(350+p[0]*k,1000-p[1]*k)
    g.polygon([f(p) for p in T['desa']],fill=(70,70,75))
    for p in paving: g.polygon([f(q) for q in p],fill=(190,180,165))
    for p in hijau: g.polygon([f(q) for q in p],fill=(70,130,50))
    for h in rumah: g.polygon([f(p) for p in kotak(h)],fill=(230,120,100) if h['t']=='azalea' else (90,110,200),outline=(255,255,255)); g.line([f(p) for p in kotak(h)[:2]],fill=(0,0,0),width=3)
    for t in tanaman: x,y=f(t[1:3]); q=2 if t[0]=='semak' else 6; g.ellipse((x-q,y-q,x+q,y+q),outline=(20,80,20))
    for l in lampu: x,y=f((l['x'],l['y'])); g.ellipse((x-3,y-3,x+3,y+3),fill=(255,255,0))
    x,y=f((mushola['x'],mushola['y'])); g.ellipse((x-6,y-6,x+6,y+6),fill=(0,200,0)); W.save(os.path.join(D,'../bukti/tata.png'))
