# Ruang Azalea tanpa perabot: dinding, lantai, plafon, bukaan, sanitair, taman belakang. Dipakai interior_azalea.py (cangkang) dan struktur_rumah.py (lapisan).
# Warna ikut unit yang sudah jadi (video 15 dan 19 Mei 2026): putih, aksen abu tua di muka dalam ruang tamu dan dinding belakang dapur.
from interior_alat import *
from collections import deque
O=[]; HAL=[]; LT,PL,PKM=.12,3.12,2.70   # muka lantai, plafon, plafon kamar mandi
def T(*a):
    for q in a: O.extend(q if isinstance(q,(list,tuple)) else [q])
def ambil(): # keluarkan benda yang terkumpul
    q=O[:]; O.clear(); return q
hal=lambda *k:HAL.append([round(v,3) for v in k])   # x0,x1,y0,y1
# ---------- ukuran bukaan
PU=(6.22,7.00); P2=(7.32,8.10); PB=(.08,.90); PM=(9.50,10.20); PD=(.03,1.06)
JU=(-2.83,-2.16,.76,2.60); JS=(1.045,1.61,.69,2.58); RO=(2.12,2.85,.59,2.59)   # sama dengan azalea.py (bukaan fasad)
ZD=2.58; JB=(-1.42,-.80,.95,2.35)
def dd(x0,x1,y0,y1,lub=(),sb='x'): # halang dinding, terputus di pintu
    t=(y0 if sb=='x' else x0)
    for a,b in sorted(lub)+[(y1 if sb=='x' else x1,)*2]:
        if a>t: hal(x0,x1,t,a) if sb=='x' else hal(t,a,y0,y1)
        t=b
def dinding_halang():
    dd(-3,-2.88,3.9,11); dd(2.88,3,3.9,11); dd(-.16,-.04,4.12,9.84,[PU,P2]); dd(-3,3,3.9,4.12,[(PD[0]+.045,PD[1]-.045)],'y'); dd(-2.88,-.16,7.10,7.22,(),'y'); dd(-2.88,-.04,9.72,9.84,(),'y'); dd(-.04,2.88,9.26,9.38,[PB],'y'); dd(1.26,1.38,9.38,10.88,[PM]); dd(-3,3,10.88,11,(),'y')
def dinding_ruang():
    T(dinding('y',3.92,4.12,-2.88,-.16,LT,PL,[JU],None,'cat_putih',mr='bk_cat_putih'))
    T(dinding('y',3.92,4.12,-.04,2.88,LT,PL,[(*PD,0,ZD),JS,RO],None,'cat_abu',mr='bk_cat_putih'))
    T(dinding('x',-3,-2.88,4.12,9.72,LT,PL,(),None,'cat_putih',mr=None),dinding('x',-3,-2.88,9.84,10.88,0,3.0,(),None,'cat_putih',mr=None,plint=0))
    T(dinding('x',2.88,3,4.12,9.26,LT,PL,(),'cat_putih',None,mr=None))
    T(dinding('x',-.16,-.04,4.12,9.84,LT,PL,[(*PU,0,2.30),(*P2,0,2.30)],'cat_putih','cat_putih'))
    T(dinding('y',7.10,7.22,-2.88,-.16,LT,PL,(),'cat_putih','cat_putih'))
    T(dinding('y',9.72,9.84,-2.88,-.04,0,PL,[JB],'cat_putih','cat_putih',plint=0))
    T(dinding('y',9.26,9.38,-.04,2.88,LT,PL,[(*PB,0,2.30)],'cat_abu','cat_putih'))
    T(dinding('x',1.26,1.38,9.38,10.88,.04,3.0,[(*PM,0,2.15)],'cat_putih','cat_putih',plint=0))
    T(dinding('y',10.88,11,-2.88,2.88,0,3.0,(),'cat_putih',None,mr=None,plint=0),dinding('x',2.88,3,9.38,10.88,0,3.0,(),'cat_putih',None,mr=None,plint=0))
    T(K('plint',-2.88,-.16,9.71,9.72,LT,LT+.08,'granit'),K('tutup',-3,3,10.86,11,3.0,3.04,'cat_abu'),K('tutup',-3,-2.86,9.84,10.86,3.0,3.04,'cat_abu'))
def lantai():
    lt=lambda x0,x1,y0,y1,z,m:muka('lantai',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],(0,0,1),m)
    T(lt(-2.88,-.16,4.12,7.10,LT,'granit_terang'),lt(-2.88,-.16,7.22,9.72,LT,'granit_terang'),lt(-.04,2.88,4.12,9.26,LT,'granit_terang'),lt(-.16,-.04,*PU,LT,'granit_terang'),lt(-.16,-.04,*P2,LT,'granit_terang'),lt(*PB,9.26,9.38,LT,'granit_terang'),lt(PD[0],PD[1],3.92,4.12,LT,'granit'))
    T(lt(-.04,1.26,9.38,10.88,.10,'granit'),ubin('z',.0555,1,1.38,2.88,9.38,10.88,.25,.25),lt(1.26,1.38,*PM,.08,'granit'),K('undak',-.04,.0,9.84,10.88,.0,.10,'kanstin'),lt(-2.88,-.04,9.84,10.88,.02,'rumput'))
def plafon(x0,x1,y0,y1,z,lis=.045):
    T(muka('plafon',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],(0,0,-1),'plafon'))
    P=[(0,0),(lis,0),(lis,-.010),(.012,-.012),(.012,-lis),(0,-lis)]
    for sb,a,b,c,d in(('x',y0,y1,x0,1),('x',y0,y1,x1,-1),('y',x0,x1,y0,1),('y',x0,x1,y1,-1)): T(prisma('lis',[(c+d*u,z+w) for u,w in P],a,b,'plafon','y' if sb=='x' else 'x'))
LAMPU=[(-1.52,5.6,PL,34),(-1.5,8.45,PL,28),(1.45,5.55,PL,36),(1.45,7.85,PL,30),(2.13,10.13,PKM,17)]
def plafon_semua():
    for r in((-2.88,-.16,4.12,7.10,PL),(-2.88,-.16,7.22,9.72,PL),(-.04,2.88,4.12,9.26,PL),(1.38,2.88,9.38,10.88,PKM)): plafon(*r)
    for x,y,z,w in LAMPU: T(putar('rumahlampu',[(.115,0),(.120,-.010),(.108,-.016),(.098,-.012)],(x,y,z),'putih_doff',28),putar('lampu',[(0,-.009),(.099,-.009)],(x,y,z),'lampu',28,False,True))
def bukaan(B='bk_',roster=True):
    T(jendela('y',3.97,4.05,*JU,2,4,B),jendela('y',3.97,4.05,*JS,2,4,B),kusen('y',3.95,4.07,PD[0],PD[1],LT-.01,ZD,bawah=False,m=B+'alu_hitam'))
    T(daunpintu((PD[0]+.055,4.075),.92,LT,ZD-.05,89,'depan',aw=B))
    if not roster: return
    x0,x1,z0,z1=RO; cx,cz=(x1-x0)/5,(z1-z0)/8
    T([K('r',x0+i*cx-.011*(i>0),x0+i*cx+.011*(i<5),3.94,4.07,z0,z1,B+'roster_merah') for i in range(6)],[K('r',x0,x1,3.942,4.068,z0+j*cz-.012*(j>0),z0+j*cz+.012*(j<8),B+'roster_merah') for j in range(9)])
    for i in range(5):
        for j in range(8):
            u,z=x0+(i+.5)*cx,z0+(j+.5)*cz
            T(K('r',u-.063,u+.063,3.985,4.005,z-.107,z+.107,B+'roster_merah') if (i+j)%2 else K('r',u-.008,u+.008,3.95,4.06,z-.107,z+.107,B+'roster_merah'))
def pintu_dalam():
    T(jendela('y',9.75,9.81,*JB,2,4))
    for (a,b),en,su in((PU,(-.165,PU[1]-.05),180),(P2,(-.165,P2[0]+.05),180)):
        T(kusen('x',-.172,-.028,a,b,LT,2.30,bawah=False)); T(daunpintu(en,b-a-.10,LT,2.25,su)); hal(-.16-(b-a-.09),-.16,en[1]-.03,en[1]+.03)
    T(kusen('y',9.248,9.392,*PB,LT,2.30,bawah=False),daunpintu((PB[0]+.05,9.25),.72,LT,2.25,-91)); hal(PB[0]+.02,PB[0]+.09,8.52,9.26)
    T(kusen('x',1.248,1.392,*PM,.08,2.15,bawah=False,m='putih_doff'),daunpintu((1.39,PM[0]+.05),.60,.09,2.10,0,'pvc')); hal(1.39,2.0,PM[0],PM[0]+.08)
zm=.06
def jongkok(cx,y0,y1,z): # pelat kloset jongkok: cekungan memanjang, dua pijakan beralur, lubang di belakang
    N=28; L=(y1-y0)/2; cy=(y0+y1)/2; h=.10
    sup=lambda a,b,e:[(cx+a*abs(math.cos(t))**(2/e)*(1 if math.cos(t)>=0 else -1),cy+b*abs(math.sin(t))**(2/e)*(1 if math.sin(t)>=0 else -1)) for t in(2*math.pi*(i+.5)/N for i in range(N))]
    R=[(sup(.235,L,9),0),(sup(.235,L,9),h-.012),(sup(.225,L-.010,9),h),(sup(.105,L-.075,3),h),(sup(.095,L-.085,3),h-.010),(sup(.075,L-.11,2.6),h-.055),(sup(.05,L-.15,2.4),h-.075)]
    v=[(x,y,z+q) for P,q in R for x,y in P]; T(jala('kloset',v,[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(R)-1) for i in range(N)]+[tuple(range(6*N,7*N))],'keramik',False))
    T(putar('lubang',[(0,0),(.042,0),(.05,.003)],(cx,cy+L-.24,z+h-.0745),'granit_gelap',18,False))
    for s in(-1,1): T(K('pijak',cx+s*.165-.05,cx+s*.165+.05,cy-.13,cy+.13,z+h-.002,z+h+.008,'keramik',.003),ubin('z',z+h+.0055,1,cx+s*.165-.044,cx+s*.165+.044,cy-.124,cy+.124,.2,.031,d=.003,g=.003))
    hal(cx-.235,cx+.235,y0,y1)
def sanitair(keramik=True):
    if keramik: T(ubin('x',1.38,1,9.38,PM[0],zm,zm+1.75,.25,.25),ubin('x',1.38,1,PM[1],10.88,zm,zm+1.75,.227,.25),ubin('x',2.88,-1,9.38,10.88,zm,zm+1.75,.25,.25),ubin('y',9.38,1,1.38,2.88,zm,zm+1.75,.25,.25),ubin('y',10.88,-1,1.38,2.88,zm,zm+1.75,.25,.25))
    jongkok(2.48,10.12,10.72,zm)
    T(putar('saringan',[(0,.004),(.045,.004),(.05,0)],(1.62,10.60,zm),'logam_terang',20,False),*[K('celah',1.585,1.655,10.572+i*.014,10.578+i*.014,zm+.004,zm+.0048,'granit_gelap') for i in range(5)])
    T(tabung('keran',[(1.386,10.40,zm+.62),(1.47,10.40,zm+.62),(1.50,10.40,zm+.60),(1.50,10.40,zm+.55)],.011,'logam_terang',8),K('kenop',1.43,1.45,10.37,10.43,zm+.635,zm+.65,'logam_terang',.002))
    T(tabung('pancuran',[(2.874,9.92,zm+1.55),(2.874-.03,9.92,zm+1.55),(2.844,9.92,zm+1.98),(2.80,9.92,zm+2.03),(2.62,9.92,zm+2.03)],.009,'logam_terang',8),putar('kepala',[(0,-.03),(.055,-.032),(.06,-.022),(.015,0),(0,0)],(2.62,9.92,zm+2.03),'logam_terang',18),silinder('katup',(2.845,9.92,zm+1.0),.022,.05,'logam_terang',12),tabung('pipa',[(2.845,9.92,zm+1.02),(2.845,9.92,zm+1.55)],.009,'logam_terang',8))
def taman():
    rg=np.random.default_rng(66); n=2200; x=rg.uniform(-2.86,-.06,n); y=rg.uniform(9.86,10.86,n); q=rg.uniform(0,math.pi,n); hh=.05*rg.uniform(.6,1.5,n); le=rg.normal(0,.016,(n,2)); w=.0055
    v=np.stack([np.stack([x-w*np.cos(q),y-w*np.sin(q),np.full(n,.02)],1),np.stack([x+w*np.cos(q),y+w*np.sin(q),np.full(n,.02)],1),np.stack([x+le[:,0],y+le[:,1],.02+hh],1)],1).reshape(-1,3); T(jala('helai',v,np.arange(3*n).reshape(-1,3),'rumput'))
    for px,py in((-2.55,10.55),(-1.75,10.62)): T(tanaman((px,py,.02),1.0,.28,False,3,16)); hal(px-.12,px+.12,py-.12,py+.12)
    for i in range(3): T(K('pijakan',-.60-i*.62,-.18-i*.62,10.02,10.40,.02,.05,'pijakan',.006))
    hal(-2.88,-2.0,9.84,10.88)
