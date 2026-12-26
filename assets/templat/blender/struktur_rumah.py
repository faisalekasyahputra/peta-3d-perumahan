# Lapisan struktur untuk bedah spek dan mode kerangka. Azalea: pondasi, rangka-beton, lantai, dinding, kusen, sanitair, plafon, rangka-atap, atap. Amarilis: pondasi, rangka-beton, rangka-atap.
# Tafsir dari teks spesifikasi (batu belah, bata ringan, baja ringan), bukan gambar kerja.
# Pakai: bash blender/gpu.sh -b -P blender/struktur_rumah.py -- [azalea amarilis] [foto]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import random
from interior_ruang import *
import interior_ruang as IR
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# ---------- pondasi ----------
def sel(p,T,x0,x1,y0,y1): # satu sel Voronoi: kotak dipotong garis tengah ke tiap tetangga
    P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for q in T:
        dx,dy=q[0]-p[0],q[1]-p[1]
        if q is p or dx*dx+dy*dy>1: continue
        c=(q[0]**2+q[1]**2-p[0]**2-p[1]**2)/2; f=lambda v:v[0]*dx+v[1]*dy-c; Q=[]
        for u,v in zip(P,P[1:]+P[:1]):
            A,B=f(u),f(v)
            if A<=0: Q.append(u)
            if A*B<0: k=A/(A-B); Q.append((u[0]+(v[0]-u[0])*k,u[1]+(v[1]-u[1])*k))
        P=Q
    return P
def pasangan_batu(L,H,titik,O): # muka pasangan batu belah acak; titik(t,z,tonjol) -> posisi
    n=max(1,round(L/.25)); m=max(2,round(H/.20)); w,h=L/n,H/m; T=[((i+.5+(j%2-.5)*.5+random.uniform(-.27,.27))*w,(j+.5+random.uniform(-.25,.25))*h) for j in range(m) for i in range(-(j%2),n+1)]; vs,fs=[],[]
    for p in T:
        P=sel(p,T,0,L,0,H); P=[v for v,u in zip(P,P[1:]+P[:1]) if math.dist(v,u)>.02]
        if len(P)<3: continue
        cx,cy=(sum(v[i] for v in P)/len(P) for i in(0,1)); r=max(math.dist(v,(cx,cy)) for v in P)
        if r<.05: continue
        t0,gx,gy=random.uniform(.022,.045),random.uniform(-.10,.10),random.uniform(-.10,.10); k=len(P); o=len(vs)
        for kecil,dasar in((.93,-.012),(random.uniform(.70,.80),None)):
            for v in P:
                x,y=cx+(v[0]-cx)*kecil,cy+(v[1]-cy)*kecil; vs.append(titik(x,y,dasar if dasar is not None else t0+(x-cx)*gx+(y-cy)*gy+random.uniform(-.005,.005)))
        fs+=[(o+i,o+(i+1)%k,o+(i+1)%k+k,o+i+k) for i in range(k)]+[tuple(range(o+k,o+2*k))]
    if fs: O.append(jala('batu',vs,fs,'batu'))
def menerus(x0,y0,x1,y1,zs,O,bawah=.60,atas=.28,dalam=.65):
    """Pondasi menerus dari (x0,y0) ke (x1,y1), as dinding; zs = sisi bawah sloof."""
    a,b=V((x0,y0,0)),V((x1,y1,0)); d=(b-a); L=d.length; d.normalize(); n=V((-d.y,d.x,0)); rz=math.atan2(d.y,d.x); z0=zs-dalam
    P=[(-bawah/2+.06,z0),(bawah/2-.06,z0),(atas/2-.03,zs),(-atas/2+.03,zs)]; k=[a+n*u+V((0,0,z)) for u,z in P]+[b+n*u+V((0,0,z)) for u,z in P]; o=jala('adukan',k,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],'beton_carport'); b_=bmesh.new(); b_.from_mesh(o.data); bmesh.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(o.data); b_.free(); O.append(o)
    for v in o.data.vertices: v.co.x=min(BATAS-.03,max(-BATAS+.03,v.co.x)) # adukan mundur 3 cm dari garis kavling, batu tetap menonjol
    O.append(prisma('pasir',[(-bawah/2-.05,0),(bawah/2+.05,0),(bawah/2+.05,L),(-bawah/2-.05,L)],z0-.07,z0,'tanah','z')); O[-1].location=a; O[-1].rotation_euler.z=rz-math.pi/2
    for s in(-1,1): # batu di kedua muka miring; arah t dibalik supaya muka selalu menghadap keluar
        def titik(t,z,o,s=s):
            q=a+d*(t if s<0 else L-t)+n*s*((bawah+(atas-bawah)*z/dalam)/2-.03+o); return (min(BATAS,max(-BATAS,q.x)),q.y,z0+z)
        pasangan_batu(L,dalam,titik,O)
def balok(x0,y0,x1,y1,z0,z1,t,O,m='beton_carport'):
    """Balok beton datar sepanjang as."""
    if abs(x1-x0)>abs(y1-y0): O.append(kotak('balok',min(x0,x1)-t/2,max(x0,x1)+t/2,y0-t/2,y0+t/2,z0,z1,m,.004))
    else: O.append(kotak('balok',x0-t/2,x0+t/2,min(y0,y1)-t/2,max(y0,y1)+t/2,z0,z1,m,.004))
# ---------- baja ringan: profil C 75 x 35 ----------
def kanal(a,b,O,tinggi=.075,sayap=.035,puntir=None,m='logam_terang'):
    a,b=V(a),V(b); d=(b-a).normalized(); up=V(puntir) if puntir else V((0,0,1)) if abs(d.z)<.95 else V((1,0,0)); s=d.cross(up).normalized(); u=s.cross(d).normalized(); h,w,t=tinggi/2,sayap,.0035; P=[(w,h),(0,h),(0,-h),(w,-h),(w,-h+t),(t,-h+t),(t,h-t),(w,h-t)]
    v=[e+s*x+u*y for e in(a,b) for x,y in P]; k=len(P); O.append(jala('kanal',v,[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]+[(7,6,1,0),(6,5,2,1),(5,4,3,2)]+[(8,9,14,15),(9,10,13,14),(10,11,12,13)],m)); o=O[-1]; b_=bmesh.new(); b_.from_mesh(o.data); bmesh.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(o.data); b_.free()
def kuda(P,zb,ke,O,n=None):
    """Kuda-kuda: P = garis atas [(u,z)...], batang bawah di zb, batang isi zigzag. ke(u,z,e) -> titik 3D, e = geser tebal."""
    f=lambda x:next(z0+(z1-z0)*(x-x0)/(x1-x0) for (x0,z0),(x1,z1) in zip(P,P[1:]) if x0-1e-6<=x<=x1+1e-6)
    for (x0,z0),(x1,z1) in zip(P,P[1:]): kanal(ke(x0,z0,0),ke(x1,z1,0),O)
    x0,x1=P[0][0],P[-1][0]; kanal(ke(x0,zb,0),ke(x1,zb,0),O); n=n or max(4,round((x1-x0)/.72)); X=[x0+(x1-x0)*i/n for i in range(n+1)]; puncak=max(P,key=lambda q:q[1])[0]
    for x in X:
        if f(x)-zb>.15: kanal(ke(x,zb,.004),ke(x,f(x),.004),O,.06)
    for a,b in zip(X,X[1:]):
        p,q=((a,zb),(b,f(b))) if (a+b)/2>puncak else ((a,f(a)),(b,zb))
        if max(f(a),f(b))-zb>.25: kanal(ke(*p,.008),ke(*q,.008),O,.05)
def reng(A,B,ta,O,jarak=.34):
    """Reng sejajar di antara garis A (dua titik) dan garis B, tegak ke arah ta."""
    A,B=[V(p) for p in A],[V(p) for p in B]; n=max(1,int((B[0]-A[0]).length/jarak)); d=V(ta).normalized()*.055
    for i in range(n+1): t=min(.985,max(.015,i/n)); kanal(A[0].lerp(B[0],t)+d,A[1].lerp(B[1],t)+d,O,.032,.045,tuple(d))
def miring(a,b,y,O,t=.117,h=.15): # balok beton mengikuti kemiringan, muka atas lewat a dan b (x,z), as di y
    O.append(prisma('balok',[a,b,(b[0],b[1]-h),(a[0],a[1]-h)],y-t/2,y+t/2,'beton_carport','y',.004))
# ---------- lapisan Azalea di atas rangka: koordinat sama dengan azalea.py dan interior-azalea
ZR=lambda y:4.35-(y-4.0)*.185
def potong_bidang(o,bidang):
    b=bmesh.new(); b.from_mesh(o.data)
    for co,no in bidang:
        g=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no,clear_outer=True); e=[x for x in g['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]; bmesh.ops.holes_fill(b,edges=e,sides=0) if e else None
    b.to_mesh(o.data); b.free(); return o
def tembok(sb,p0,p1,a0,a1,z0,z1,lub=(),bidang=(),lapis=.52,balik=False,warna=('cat_putih','cat_putih')):
    """Dinding berlapis: cat, lalu plester, lalu bata ringan terbuka bertangga di satu ujung. lapis = bagian yang masih dicat (1 = semua)."""
    O=[]; L=a1-a0; n=(z1-z0)/.2; q=lambda e,u,v,c,d,m,bv=0:O.append(K('tembok',p0+e,p1-e,u,v,c,d,m,bv) if sb=='x' else K('tembok',u,v,p0+e,p1-e,c,d,m,bv)); cm=lambda u:a0+a1-u
    Z=sorted({round(z0+.2*i,4) for i in range(math.ceil(n))}|{z1}|{x for l in lub for x in l[2:] if z0<x<z1})
    if lapis>=1: Z=sorted({z0,z1}|{x for l in lub for x in l[2:] if z0<x<z1})
    for c,d in zip(Z,Z[1:]):
        if d-c<.004: continue
        jj=int((c-z0+1e-4)/.2); m=(c+d)/2; t=a0; bagian=[]
        for u,v in sorted((l[0],l[1]) for l in lub if l[2]<m<l[3])+[(a1,a1)]:
            if u-t>.01: bagian.append((t,min(u,a1)))
            t=max(t,v)
        b1=a0+L*lapis+(jj-n/2)*.10-.15*(jj%2) if lapis<1 else a1; b2=b1+.30
        if balik: bagian=[(cm(v),cm(u)) for u,v in bagian][::-1]
        for u,v in bagian:
            w=(lambda x0,x1:(cm(x1),cm(x0))) if balik else (lambda x0,x1:(x0,x1)); f=lambda e,x0,x1,mm,bv=0:q(e,*w(x0,x1),c,d,mm,bv) if x1-x0>.008 else None
            if b1>u: f(0,u,min(b1,v),warna[0])
            if min(b2,v)>max(b1,u): f(.012,max(b1,u),min(b2,v),'plester')
            k0=max(b2,u)
            if v>k0:
                f(.032,k0,v,'plester'); x=a0+.3*(jj%2)-.6
                while x<v:
                    x0,x1=max(x+.004,k0),min(x+.596,v); f(.024,x0,x1,'bata_ringan') if d-c<.19 else (q(.024,*w(x0,x1),c+.004,d-.004,'bata_ringan') if x1-x0>.01 else None); x+=.6
    o=satukan(O,'tembok'); return potong_bidang(o,bidang) if bidang else o
def lapisan_azalea():
    X={}; IR.O.clear(); YB=9.85
    def lereng(o,y0=4.0):
        for v in o.data.vertices: v.co.z-=(v.co.y-y0)*.185
        return o
    # lantai: alas beton, lalu granit; kamar mandi keramik
    for x0,x1,y0,y1,z in((-2.88,-.16,4.04,7.10,LT),(-2.88,-.16,7.22,9.72,LT),(-.04,2.88,4.04,9.26,LT),(-.10,2.86,2.92,3.92,LT),(-.04,1.26,9.38,10.88,.10)): T(K('alas',x0,x1,y0,y1,z-.10,z-.014,'beton_carport'),K('granit',x0,x1,y0,y1,z-.014,z,'granit_terang' if y0!=2.92 else 'granit',.002))
    T(K('ambang',-.16,-.04,*PU,.02,LT,'granit_terang'),K('ambang',-.16,-.04,*P2,.02,LT,'granit_terang'),K('ambang',*PB,9.26,9.38,.02,LT,'granit_terang'),K('ambang',*PD,3.92,4.04,.02,LT,'granit'),K('alas',1.38,2.88,9.38,10.88,-.04,.054,'beton_carport'),ubin('z',.0555,1,1.38,2.88,9.38,10.88,.25,.25)); X['lantai']=ambil()
    # dinding
    kiri=((-3,0,4.55),(-1.91,0,2.90)); zg=lambda x:4.55+(x+3)*.6586; n1=V((-.6586,0,1)); n2=V((.7013,0,1)); atap=((0,4.0,ZR(4.0)-.06),(0,.185,1))
    T(tembok('y',3.92,4.04,-3,-.10,.10,6.5,[JU],[((-3,0,4.52),n1)],.50),tembok('y',3.92,4.04,-.10,1.44,2.70,6.5,(),[((-.10,0,6.43),n2)],1),tembok('y',3.92,4.04,-.10,3,.10,2.70,[(*PD,0,ZD),JS,RO],(),.45,warna=('cat_putih',0)),tembok('y',3.92,4.04,1.44,3,2.70,4.72,(),(),1))
    T(tembok('x',-3,-2.88,4.04,9.72,.10,4.4,(),[atap],.45),tembok('x',2.88,3,4.04,9.26,.10,4.4,(),[atap],.45),tembok('x',-.16,-.04,4.04,9.84,.10,3.10,[(*PU,0,2.30),(*P2,0,2.30)],(),.48),tembok('y',7.10,7.22,-2.88,-.16,.10,3.10,(),(),.45,True),tembok('y',9.72,9.84,-3,-.04,.10,3.20,[JB],(),.42),tembok('y',9.26,9.38,-.04,3,.10,3.20,[(*PB,0,2.30)],(),.55),tembok('x',1.26,1.38,9.38,10.88,.10,3.0,[(*PM,0,2.15)],(),.5),tembok('y',10.88,11,-3,3,.10,3.0,(),(),.5),tembok('x',-3,-2.88,9.84,10.88,.10,3.0,(),(),.5,True),tembok('x',2.88,3,9.38,10.88,.10,3.0,(),(),.5,True))
    T(K('bata',1.49,3,3.80,3.918,2.70,4.81,'bata',.006),K('kanopi',-.10,2.87,2.90,3.92,2.61,2.83,'cat_abu',.008),K('sayap',2.86,3,2.885,3.92,-.08,2.83,'cat_abu',.008),prisma('dinding2',[(-.10,2.83),(1.38,2.83),(1.38,5.44),(-.10,6.46)],3.42,3.70,'cat_putih'),prisma('bingkai',[(u-3,z) for u,z in((0,-.08),(0,4.71),(2.9,6.73),(4.49,5.54),(4.49,2.8),(4.34,2.8),(4.34,5.40),(2.9,6.48),(.15,4.575),(.15,-.08))],3.3,3.918,'cat_abu','y',.008),K('tiang',-.116,.03,3.48,3.918,-.08,2.63,'cat_abu',.006)); x0,x1,z0,z1=RO; cx,cz=(x1-x0)/5,(z1-z0)/8
    T([K('r',x0+i*cx-.011*(i>0),x0+i*cx+.011*(i<5),3.92,4.04,z0,z1,'roster_merah') for i in range(6)],[K('r',x0,x1,3.922,4.038,z0+j*cz-.012*(j>0),z0+j*cz+.012*(j<8),'roster_merah') for j in range(9)],[K('r',x0+(i+.5)*cx-w,x0+(i+.5)*cx+w,3.955,4.0,z0+(j+.5)*cz-.107,z0+(j+.5)*cz+.107,'roster_merah') for i in range(5) for j in range(8) for w in((.063,) if (i+j)%2 else (.010,))]); X['dinding']=ambil()
    # kusen, pintu, jendela
    bukaan('',False); pintu_dalam(); X['kusen']=[o for o in ambil() if not o.name.startswith('tebal')]; IR.HAL.clear()
    sanitair(False); X['sanitair']=ambil()
    # plafon: papan gypsum di atas rangka hollow
    for x0,x1,y0,y1,z in((-2.88,-.16,4.12,7.10,PL),(-2.88,-.16,7.22,9.72,PL),(-.04,2.88,4.12,9.26,PL),(1.38,2.88,9.38,10.88,PKM)):
        T(K('gypsum',x0+.004,x1-.004,y0+.004,y1-.004,z,z+.012,'plafon'),K('gypsum',x0+.004,x0+.06,y0+.004,y1-.004,z-.012,z,'plafon'),K('gypsum',x1-.06,x1-.004,y0+.004,y1-.004,z-.012,z,'plafon'),K('gypsum',x0+.06,x1-.06,y0+.004,y0+.06,z-.012,z,'plafon'),K('gypsum',x0+.06,x1-.06,y1-.06,y1-.004,z-.012,z,'plafon')); nx,ny=max(2,round((x1-x0)/.6)),max(2,round((y1-y0)/.6))
        T([K('hollow',x0+.03+(x1-x0-.06)*i/nx-.018,x0+.03+(x1-x0-.06)*i/nx+.018,y0+.01,y1-.01,z+.013,z+.031,'logam_terang') for i in range(nx+1)],[K('hollow',x0+.01,x1-.01,y0+.03+(y1-y0-.06)*i/ny-.018,y0+.03+(y1-y0-.06)*i/ny+.018,z+.032,z+.062,'logam_terang') for i in range(ny+1)])
    for x,y,z,_ in LAMPU: T(putar('rumahlampu',[(.115,0),(.120,-.010),(.108,-.016),(.098,-.012)],(x,y,z),'putih_doff',24),putar('lampu',[(0,-.009),(.099,-.009)],(x,y,z),'lampu',24,False,True))
    X['plafon']=ambil()
    # penutup atap bergelombang, talang, lis
    n=30; g=5.76/n; P=[(-2.88+i*g+q*g,h) for i in range(n) for q,h in((0,0),(.66,0),(.76,.026),(.90,.026))]+[(2.88,0),(2.88,-.012),(-2.88,-.012)]
    T(lereng(prisma('atap',[(x,4.35+h) for x,h in P],4.05,YB+.2,'atap_merah')),lereng(K('lis',-2.88,2.88,YB+.16,YB+.185,4.15,4.325,'cat_abu',.004)))
    n=10; g=1.8/n; T(prisma('atapm',[(1.19+i*g+q*g,3.052+h) for i in range(n) for q,h in((0,0),(.6,0),(.72,.02),(.88,.02))]+[(2.99,3.052),(2.99,3.04),(1.19,3.04)],9.39,11,'logam_terang'))
    z=ZR(YB+.24)-.05; u=.05; c=[(YB+.24+u*math.cos(t),z+u*math.sin(t)) for t in(math.pi+math.pi*i/8 for i in range(9))]+[(YB+.24+.9*u*math.cos(t),z+.9*u*math.sin(t)) for t in(2*math.pi-math.pi*i/8 for i in range(9))]
    T(prisma('talang',c,-2.87,2.87,'logam_terang','x'),K('ujung',-2.88,-2.87,YB+.19,YB+.29,z-.05,z,'logam_terang'),K('ujung',2.87,2.88,YB+.19,YB+.29,z-.05,z,'logam_terang'),K('nok',-2.88,2.88,4.03,4.17,4.378,4.386,'logam_terang')); lereng(IR.O[-1]); X['atap']=ambil(); return X
def rumah(nama):
    global BATAS; BATAS=3 if nama=='azalea' else 2.9
    random.seed(12); s=mulai(); F=[]; R=[]; BT=[]
    if nama=='azalea': # as dinding sama dengan interior_azalea.py; atap miring ke belakang dan puncak depan dari azalea.py
        LT=.12; X0,X1,XT=-2.94,2.94,-.10; YD,YP,YK,YB,YA=3.98,7.16,9.78,9.32,10.93; XM=1.32; zr=lambda y:4.35-(y-4.0)*.185
        G=[(X0,YD,X0,YA),(X1,YD,X1,YA),(X0,YD,X1,YD),(XT,YD,XT,YK),(X0,YP,XT,YP),(X0,YK,XT,YK),(XT,YB,X1,YB),(X0,YA,X1,YA),(XM,YB,XM,YA)]; rendah=[(-.05,2.98,X1,2.98),(X0,.13,X0,YD),(X1,.13,X1,YD)]
        KOL=[(X0,YD,4.48),(XT,YD,6.25),(1.38,YD,5.28),(X1,YD,4.62)]+[(x,y,3.0) for x,y in((XT,YP),(XT,YK),(XT,YB),(XM,YB))]+[(x,y,zr(y)-.22) for x in(X0,X1) for y in((YP,YK) if x<0 else (6.7,YB))]+[(x,y,2.62) for x,y in((X0,YA),(XT,YA),(XM,YA),(X1,YA))]+[(-.04,2.98,2.60),(X1,2.98,2.60)]
        RB=[(X0,YD,X1,YD,3.0),(XT,YD,XT,YK,3.0),(X0,YP,XT,YP,3.0),(X0,YK,XT,YK,3.0),(XT,YB,X1,YB,3.0),(X0,YD,X0,YK,3.0),(X1,YD,X1,YB,3.0),(X0,YK,X0,YA,2.60),(X1,YB,X1,YA,2.60),(X0,YA,X1,YA,2.60),(XM,YB,XM,YA,2.60),(-.04,2.98,X1,2.98,2.62),(-.04,2.98,-.04,YD,2.62),(X1,2.98,X1,YD,2.62),(1.38,YD,X1,YD,4.62)]
        for a,b in(((X0-.05,4.60),(XT,6.46)),((XT,6.46),(1.44,5.38))): miring(a,b,YD,BT)
        for x in(X0,X1): BT.append(prisma('balok',[(YD,zr(YD)-.07),(YK,zr(YK)-.07),(YK,zr(YK)-.22),(YD,zr(YD)-.22)],x-.0585,x+.0585,'beton_carport','x',.004))
        a,b=4.12,9.90; P=[(a,zr(a)-.07),(b,zr(b)-.07)]
        for i in range(6): x=-2.80+5.60*i/5; kuda(P,3.18,lambda u,z,e,x=x:(x+e,u,z),R,8)
        reng(((-2.86,a,P[0][1]),(2.86,a,P[0][1])),((-2.86,b,P[1][1]),(2.86,b,P[1][1])),(0,.185,1),R,.52)
    else: # Amarilis 5,8 x 13: denah V02, bidang atap dan bingkai depan dari amarilis.py
        LT=.15; X0,X1,XT=-2.83,2.83,-.06; Y1,Y2,Y3,Y4,Y5,Y6,Y7=2.58,4.06,5.06,8.5,9.44,10.94,12.93; XM=.95; E,Q=3.86,5.33
        G=[(X0,Y1,X0,Y7),(X1,Y3,X1,Y7),(X0,Y1,XT,Y1),(X0,Y2,XT,Y2),(XT,Y3,X1,Y3),(XT,Y1,XT,Y6),(XT,Y4,X1,Y4),(X0,Y5,XT,Y5),(XT,Y6,X1,Y6),(X0,Y7,X1,Y7),(XM,Y6,XM,Y7)]; rendah=[(X0,.13,X0,Y1),(X1,.13,X1,Y3),(X0,.08,-1.03,.08)]
        KOL=[(x,y,3.15) for x,y in((X0,Y1),(XT,Y1),(XT,6.75),(XT,Y4),(XT,Y5),(XT,Y6))]+[(x,y,3.70) for x,y in((X0,Y2),(X0,6.75),(X0,Y5),(X1,3.9),(X1,Y3),(X1,Y4),(X1,Y6))]+[(XT,Y2,6.55),(XT,Y3,6.55)]+[(x,y,2.80) for x,y in((X0,Y7),(XM,Y7),(X1,Y7))]
        RB=[(X0,Y1,XT,Y1,3.12),(X0,Y1,X0,Y2,3.12),(XT,Y1,XT,Y6,3.0),(X0,Y2,XT,Y2,3.0),(XT,Y3,X1,Y3,3.0),(XT,Y4,X1,Y4,3.0),(X0,Y5,XT,Y5,3.0),(XT,Y6,X1,Y6,3.0),(X0,Y2,X0,Y5,3.66),(X1,3.9,X1,Y6,3.66),(X0,Y5,X0,Y7,2.80),(X1,Y6,X1,Y7,2.80),(X0,Y7,X1,Y7,2.80),(XM,Y6,XM,Y7,2.68),(XT,Y2,XT,Y3,6.40)]
        for y in(3.90,5.32): miring((X0-.05,3.86),(0,6.74),y,BT); miring((0,6.74),(X1+.05,3.86),y,BT)
        for k in(-1,1): reng(((k*2.86,3.95,3.85),(k*2.86,5.27,3.85)),((0,3.95,6.70),(0,5.27,6.70)),(k*.71,0,.71),R,.5)
        for i in range(5): y=5.52+(9.36-5.52)*i/4; kuda([(-2.78,E),(0,Q),(2.78,E)],3.84,lambda u,z,e,y=y:(u,y+e,z),R)
        for y in(10.15,10.86): kuda([(0,Q),(2.78,E)],3.84,lambda u,z,e,y=y:(u,y+e,z),R)
        reng(((-2.80,5.42,E),(-2.80,9.55,E)),((0,5.42,Q),(0,9.55,Q)),(-.47,0,.88),R); reng(((2.80,5.42,E),(2.80,11.05,E)),((0,5.42,Q),(0,11.05,Q)),(.47,0,.88),R)
    zs=-.12
    for g in G: menerus(*g,zs-.0,F); balok(*g,zs,LT-.025,.15,BT)
    for g in rendah: menerus(*g,zs-.05,F,.45,.25,.45); balok(*g,zs-.05,zs+.10,.15,BT)
    for x,y,z in KOL:
        BT.append(kotak('kolom',x-.0585,x+.0585,y-.0585,y+.0585,-.10,z,'beton_carport',.004))
        BT+= [tabung('besi',[(x+a,y+b,z),(x+a,y+b,z+.16)],.006,'logam_gelap',5) for a in(-.04,.04) for b in(-.04,.04)] if z<2.9 else []
    for x0,y0,x1,y1,z in RB: balok(x0,y0,x1,y1,z,z+.15,.117,BT)
    N={'pondasi':F,'rangka-beton':BT,'rangka-atap':R}
    if nama=='azalea': N.update(lapisan_azalea())
    N=[satukan(q,n) for n,q in N.items()]; W,H=(3,11) if nama=='azalea' else (2.9,13)
    for o in N: # pondasi tepi menjadi tegak di garis kavling, tidak menembus rumah sebelah
        for v in o.data.vertices: v.co.x=min(W,max(-W,v.co.x)); v.co.y=min(H,max(0,v.co.y))
        uv_meter(o.data); c=[v.co for v in o.data.vertices]; print(nama,o.name,'batas',[round(min(p[i] for p in c),2) for i in range(3)],[round(max(p[i] for p in c),2) for i in range(3)])
    ekspor('struktur-'+nama,N)
    if 'foto' in arg:
        g={o.name:o for o in N}; URAI={'pondasi':0,'rangka-beton':0,'lantai':1.3,'sanitair':1.9,'dinding':2.7,'kusen':2.7,'plafon':6.4,'rangka-atap':7.8,'atap':9.6}
        if nama=='azalea':
            foto('interior-struktur-utuh',(-9.2,-6.6,5.4),(0,5.6,2.3),34,sampel=40,alas=False)
            for n,o in g.items(): o.location.z=URAI[n]
            foto('interior-struktur-urai',(-17,-12,11.5),(0,5.4,6.2),34,(1000,1300),40,alas=False)
            for o in N: o.location.z=0
        for n,o in g.items(): o.hide_render=n not in('pondasi','rangka-beton','rangka-atap')
        foto('interior-struktur-'+nama,(-9.2,-5.6,5.4),(0,5.6,2.3),36,sampel=40,alas=False)
for n in [a for a in arg if a in('azalea','amarilis')] or ['azalea','amarilis']: rumah(n)
