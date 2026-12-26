# Perabot rencana interior Azalea. Tiap rencana = satu fungsi di RENCANA; benda dan kotak halang terkumpul lewat T() dan hal() milik interior_ruang.
from interior_ruang import *
def sofa(x0,x1,y0,y1,z): # membelakangi dinding +x; sandaran beralur tegak seperti acuan
    n=8; m='kain_biru'; w=(y1-y0-.10)/n; T(empuk('sofa',x0+.05,x1-.02,y0+.05,y1-.05,z+.13,z+.32,.05,m,(0,0,0)))
    for i in range(n): t=abs((i+.5)/n*2-1); T(empuk('sofa',x1-.27,x1,y0+.05+i*w-.004,y0+.05+(i+1)*w+.004,z+.24,z+.86-.10*t**3,.055,m,(0,0,2),lambda p,u:(p.x+.075*max(0,-u.z)*0-.05*(1-(u.z+1)/2),p.y,p.z)))
    for a,s in((y0,1),(y1,-1)):
        for i in range(4): k=x0+.02+(x1-x0-.12)*i/4; T(empuk('sofa',k-.004,k+(x1-x0-.12)/4+.03,*sorted((a,a+s*.19)),z+.13,z+.56+.065*i,.06,m,(0,0,0)))
    g=(y1-y0-.40)/3
    for i in range(3): T(empuk('sofa',x0+.01,x1-.22,y0+.20+i*g+.003,y0+.20+(i+1)*g-.003,z+.29,z+.46,.055,m,(2,2,0),lambda p,u:(p.x,p.y,p.z+(.022*(1-u.x**2)*(1-u.y**2) if u.z>0 else 0))))
    for a in(y0+.14,y1-.14):
        for b in(x0+.12,x1-.12): T(tabung('kaki',[(b,a,z),(b,a,z+.15)],[.014,.022],'kayu_muda',8))
    hal(x0,x1,y0,y1)
def meja(cx,cy,z): # meja ubin kayu dan marmer berselang
    w,d=.60,1.17; a,b=w/2,d/3
    for i in range(2):
        for j in range(3):
            x,y=cx-w/2+(i+.5)*a,cy-d/2+(j+.5)*b; r=.055; q=[(x+sx*(a/2-.004-r)+r*math.cos(t),y+sy*(b/2-.004-r)+r*math.sin(t)) for sx,sy,t0 in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for t in(math.pi/2*(t0+k/4) for k in range(5))]
            T(prisma('meja',q,z+.375+.012*((i+j)%2),z+.40+.012*((i+j)%2),'marmer' if (i+j)%2 else 'kayu_muda','z',.004))
    for sx in(-1,1):
        for sy in(-1,0,1): T(tabung('kaki',[(cx+sx*(w/2-.07),cy+sy*(d/2-.09),z),(cx+sx*(w/2-.085),cy+sy*(d/2-.11),z+.24),(cx+sx*(w/2-.11),cy+sy*(d/2-.14),z+.375)],[.012,.017,.023],'kayu_muda',8))
        T(tabung('palang',[(cx+sx*(w/2-.085),cy-d/2+.11,z+.24),(cx+sx*(w/2-.095),cy-.25,z+.30),(cx+sx*(w/2-.085),cy,z+.24),(cx+sx*(w/2-.095),cy+.25,z+.30),(cx+sx*(w/2-.085),cy+d/2-.11,z+.24)],.012,'kayu_muda',6))
    for sy in(-1,0,1): T(tabung('palang',[(cx-w/2+.085,cy+sy*(d/2-.11),z+.24),(cx+w/2-.085,cy+sy*(d/2-.11),z+.24)],.011,'kayu_muda',6))
    hal(cx-w/2,cx+w/2,cy-d/2,cy+d/2)
def cangkir(x,y,z): T(putar('tatak',[(0,0),(.035,0),(.068,.009),(.067,.011),(.034,.004),(0,.004)],(x,y,z),'keramik',20),putar('cangkir',[(0,.004),(.022,.004),(.036,.022),(.040,.052),(.038,.052),(.034,.026),(.0,.012)],(x,y,z),'keramik',20),putar('kopi',[(0,.044),(.0375,.044)],(x,y,z),'kulit',16,False),tabung('kuping',[(x+.037,y,z+.045),(x+.058,y,z+.040),(x+.056,y,z+.022),(x+.034,y,z+.018)],.004,'keramik',6))
def vas(x,y,z,s=1,m='granit_gelap',h=.22): T(putar('vas',[(0,0),(.030*s,0),(.046*s,.035*s),(.043*s,.07*s),(.017*s,h*.62),(.012*s,h*.82),(.021*s,h),(.016*s,h),(.009*s,h*.8),(0,h*.7)],(x,y,z),m,18))
def meja_bundar(x,y,z,r,h):
    T(putar('daunmeja',[(0,h-.018),(r-.012,h-.018),(r-.012,h-.004),(0,h-.004)],(x,y,z),'kayu_muda',32,False),tabung('gelang',[(x+r*math.cos(t),y+r*math.sin(t),z+h-.010) for t in np.linspace(0,2*math.pi,25)],.009,'emas',6,False))
    for i in range(3): a=i*2.094+.5; T(tabung('kaki',[(x+r*math.cos(a),y+r*math.sin(a),z+h-.01),(x+r*math.cos(a),y+r*math.sin(a),z+.01),(x,y,z+.01)],.008,'emas',6))
    hal(x-r,x+r,y-r,y+r)
def buku(x,y,z,n,rz=0,w=.22,d=.16,warna=('seni_kabut','kain_putih','cat_abu','seni_bata')):
    for i in range(n):
        t=.018+.008*(i%2); k=1-.04*i; o=K('buku',-w/2*k,w/2*k,-d/2*k,d/2*k,0,t-.001,warna[i%len(warna)],.002); q=K('isi',-w/2*k+.004,w/2*k+.0015,-d/2*k-.0015,d/2*k+.0015,.003,t-.004,'kain_putih')
        for e in(o,q): e.location=(x,y,z); e.rotation_euler.z=rz+.13*(i%3-1)
        T(o,q); z+=t
    return z
def kredensa(x0,x1,y0,y1,z):
    T(K('rak',x0,x1,y0,y1,z+.46,z+.48,'kayu_muda',.002),K('rak',x0,x1,y0,y1,z+.14,z+.16,'kayu_muda',.002),K('rak',x0,x1,y0,y0+.02,z+.16,z+.46,'kayu_muda'),K('rak',x0,x1,y1-.02,y1,z+.16,z+.46,'kayu_muda'),K('rak',x0,x0+.01,y0+.02,y1-.02,z+.16,z+.46,'kayu_muda')); w=(y1-y0-.04)/3
    for i in(1,2): T(K('rak',x0,x1-.02,y0+.02+i*w-.008,y0+.02+i*w+.008,z+.16,z+.46,'kayu_muda'))
    T(K('rak',x0,x1-.03,y0+.02+w,y0+.02+2*w,z+.31,z+.324,'kayu_muda'),laci(x0,x1-.02,y0+.024,y0+w+.008,z+.165,z+.455,'putih_doff',muka_='+x'),laci(x0,x1-.02,y0+2*w+.034,y1-.024,z+.165,z+.455,'putih_doff',muka_='+x'),laci(x0,x1-.03,y0+w+.034,y0+2*w+.008,z+.165,z+.30,'putih_doff',muka_='+x'))
    for a in(y0+.1,y1-.1):
        for b,s in((x0+.06,0),(x1-.06,.03)): T(tabung('kaki',[(b+s,a,z),(b,a,z+.14)],[.010,.017],'kayu_muda',8))
    hal(x0,x1,y0,y1)
def tv(sb,p,s,a0,a1,z0,z1):
    q=lambda e,f,a,b,c,d,m,bv=0:T(K('tv',*sorted((p+s*e,p+s*f)),a,b,c,d,m,bv) if sb=='x' else K('tv',a,b,*sorted((p+s*e,p+s*f)),c,d,m,bv)); q(0,.025,a0+.2,a1-.2,z0+.15,z1-.15,'alu_hitam'); q(.025,.055,a0,a1,z0,z1,'alu_hitam',.003); q(.0545,.0556,a0+.008,a1-.008,z0+.014,z1-.008,'layar')
def foto_(x,y,z,rz,w=.13,h=.17):
    P=[K('pigura',-w/2,w/2,-.008,.008,0,h,'logam_terang',.002),muka('isi',[(-w/2+.012,-.0085,.012),(w/2-.012,-.0085,.012),(w/2-.012,-.0085,h-.012),(-w/2+.012,-.0085,h-.012)],(0,-1,0),'seni_krem'),muka('isi',[(-w/2+.012,-.009,.012),(w/2-.012,-.009,.012),(w/2-.012,-.009,h*.38),(0,-.009,h*.55),(-w/2+.012,-.009,h*.42)],(0,-1,0),'seni_kabut')]
    for o in P: o.location=(x,y,z); o.rotation_euler=(math.radians(-9),0,rz)
    T(P)
def cekung(x0,x1,y0,y1,z,dalam,m,bibir=.022): # bak terbuka: bibir di atas meja
    a,b,c,d=x0+bibir,x1-bibir,y0+bibir,y1-bibir; e=.02; Lp=lambda x0,x1,y0,y1,z:[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; v=Lp(x0,x1,y0,y1,z)+Lp(x0+.003,x1-.003,y0+.003,y1-.003,z+.004)+Lp(a,b,c,d,z+.004)+Lp(a+e,b-e,c+e,d-e,z-dalam)
    T(jala('bak',v,[(r*4+i,r*4+(i+1)%4,r*4+4+(i+1)%4,r*4+4+i) for r in range(3) for i in range(4)]+[(12,13,14,15)],m))
def ranjang(x0,x1,y0,y1,z,nb,m='kain_abu',m2='kain_krem',mk='kain_krem'): # kepala di y1
    T(empuk('dipan',x0+.02,x1-.02,y0+.02,y1-.10,z+.05,z+.30,.025,mk,(0,0,0)),empuk('kasur',x0+.01,x1-.01,y0+.01,y1-.10,z+.29,z+.50,.05,'kain_putih',(1,1,0)))
    n=nb; w=(x1-x0)/n
    for i in range(n): T(empuk('sandaran',x0+i*w+.004,x0+(i+1)*w-.004,y1-.12,y1-.012,z+.12,z+1.02,.045,mk,(3,0,3),lambda p,u:(p.x,p.y-(.028*(1-u.x**2)*(1-u.z**2) if u.y<0 else 0),p.z)))
    for a in(y0+.12,y1-.25):
        for b in(x0+.1,x1-.1): T(silinder('kaki',(b,a,z),.02,.06,'alu_hitam',10))
    zt=z+.50; T(kain('selimut',x0+.01,x1+.012,y0-.012,y1-.78,zt,.37,m,24,20,.022,(0,1,1,0),benih=x0),kain('lipatan',x0+.01,x1+.024,y1-.98,y1-.70,zt+.036,.30,'kain_putih',24,6,.010,(0,1,0,0),benih=y0),kain('selempang',x0+.01,x1+.036,y0+.30,y0+.84,zt+.034,.33,m2,28,12,.034,(0,1,0,0),4.2,benih=y0+3,miring=.10))
    for i in range(nb): c=x0+(i+.5)*(x1-x0)/nb; T(bantal('bantal',(c,y1-.27,z+.70),.62 if nb>1 else .66,.42,.17,'kain_putih',(62,0,4*(i*2-1))))
    if nb>1: T(bantal('bantal',((x0+x1)/2,y1-.44,z+.66),.50,.32,.13,m2,(58,0,-3)))
    hal(x0,x1,y0,y1)
def nakas(x0,x1,y0,y1,z): T(K('nakas',x0,x1,y0,y1,z+.44,z+.46,'marmer',.002),K('nakas',x0+.01,x1-.01,y0+.02,y1,z+.10,z+.44,'putih_doff'),laci(x0+.01,x1-.01,y0+.02,y1,z+.105,z+.435,'putih_doff',1,2),K('nakas',x0+.03,x1-.03,y0+.05,y1,z,z+.10,'granit_gelap')); hal(x0,x1,y0,y1)
def cermin(ke,w,h): # cermin lengkung bercahaya tepi
    r=w/2; P=[(-r,0),(r,0)]+[(r*math.cos(t),h-r+r*math.sin(t)) for t in np.linspace(0,math.pi,15)]; L=[(u*(1-.055/w),.012+v*(1-.028/h)) for u,v in P]; a=V(ke(0,0,1))-V(ke(0,0,0)); 
    T(muka('cermin',[ke(u,v,.022) for u,v in L],a,'cermin')); n=len(P); v=[ke(u,w_,d) for d,Q in((0,P),(.021,P),(.022,L)) for u,w_ in Q]; T(jala('tepicermin',v,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(2) for i in range(n)],'lampu'))
def rias(x,y,z,arah): # alat rias kecil di meja
    for i,(d,h,r,m) in enumerate(((-.14,.13,.016,'kain_putih'),(-.09,.09,.018,'granit_gelap'),(-.03,.06,.022,'emas'),(.12,.05,.028,'granit_gelap'))): T(silinder('rias',(x+d*arah[0],y+d*arah[1],z),r,h,m,10))
def pouf(x,y,z,r=.19,h=.40): T(putar('pouf',[(0,0),(r-.02,0),(r,.03),(r+.008,h/2),(r,h-.04),(r-.03,h),(0,h+.006)],(x,y,z),'kain_abu',28)); hal(x-r,x+r,y-r,y+r)
def lemari(x0,x1,y0,y1,z,urut,h=2.15,w1='lemari_biru',w2='kayu_abu'): # urut: daftar (jenis,lebar) sepanjang y
    T(K('lemari',x0+.02,x1,y0,y1,z+.0,z+.06,'cat_abu'),K('lemari',x0+.02,x1,y0,y1,z+h-.02,z+h,'kayu_muda')); y=y0
    for j,w in urut:
        a,b=y,y+w; y=b
        if j=='pintu': T(K('lemari',x0+.02,x1,a,b,z+.06,z+h-.02,w1),laci(x0+.02,x1,a,b,z+.84,z+h-.022,w1,max(1,round(w/.5)),1,'-x'),laci(x0+.02,x1,a,b,z+.70,z+.83,w2,max(1,round(w/.5)),1,'-x'),laci(x0+.02,x1,a,b,z+.065,z+.69,w1,max(1,round(w/.5)),2,'-x'))
        elif j=='kaca':
            T(K('lemari',x1-.02,x1,a,b,z+.06,z+h-.02,'kayu_abu'),K('lemari',x0+.03,x1,a,a+.018,z+.06,z+h-.02,'kayu_muda'),K('lemari',x0+.03,x1,b-.018,b,z+.06,z+h-.02,'kayu_muda'),*[K('ambalan',x0+.05,x1-.02,a+.018,b-.018,z+q,z+q+.018,w1) for q in(.06,.75,1.72)],tabung('gantungan',[(x1-.27,a+.02,z+1.66),(x1-.27,b-.02,z+1.66)],.010,'logam_terang',6))
            for i in range(5): u=a+.07+(w-.14)*i/4; T(empuk('baju',x1-.46,x1-.08,u-.016,u+.016,z+.92+.05*(i%2),z+1.60,.012,('kain_putih','cat_biru','kain_krem','kain_abu','seni_bata')[i],(1,1,1)))
            for i in range(3): T(empuk('lipat',x1-.44,x1-.10,a+.06,b-.06,z+.08+i*.07,z+.145+i*.07,.02,('kain_krem','kain_putih','kain_biru')[i]))
            T(K('kaca',x0+.008,x0+.014,a+.012,b-.012,z+.07,z+h-.03,'kaca_asap')); T([K('rangka',x0,x0+.02,*q,'kayu_muda',.002) for q in((a,a+.02,z+.06,z+h-.02),(b-.02,b,z+.06,z+h-.02),(a+.02,b-.02,z+.06,z+.08),(a+.02,b-.02,z+h-.04,z+h-.02))])
        else: # rak buka berujung bulat di sisi b
            q=[(x1,a),(x1,b)]+[(x1-(x1-x0-.03)*math.sin(t),a+w*math.cos(t)) for t in np.linspace(.25,math.pi/2,9)]
            T(K('lemari',x0+.02,x1,a,b,z+.06,z+.80,w1),laci(x0+.02,x1,a,b,z+.065,z+.80,w1,1,3,'-x'),K('lemari',x0,x1,a,b,z+.80,z+.82,'kayu_muda',.002),K('lemari',x1-.015,x1,a,b,z+.82,z+h-.02,'kayu_muda'),K('lemari',x0+.03,x1,a,a+.018,z+.82,z+h-.02,'kayu_muda'))
            for i,e in enumerate((1.14,1.46,1.78,h-.04)): T(prisma('ambalan',q,z+e,z+e+.022,w1 if e<2 else 'kayu_muda','z',.002))
            xm=(x0+x1)/2+.08; ym=a+w*.42; vas(xm,ym,z+1.482,1.3,'granit_gelap',.12); buku(xm,ym,z+1.162,3,1.5,.14,.11); T(silinder('kotakrak',(xm,ym,z+1.802),.05,.09,'granit_gelap',14),prisma('layar1',[(ym-.01,z+.90),(ym-.01,z+1.10),(ym-.10,z+.90)],xm-.002,xm+.002,'kain_putih','x'),prisma('layar2',[(ym+.01,z+.90),(ym+.01,z+1.06),(ym+.08,z+.90)],xm-.002,xm+.002,'kain_putih','x'),empuk('perahu',xm-.022,xm+.022,ym-.11,ym+.10,z+.835,z+.885,.02,'granit_gelap'),tabung('tiang',[(xm,ym,z+.86),(xm,ym,z+1.11)],.003,'kayu_muda',5))
    hal(x0,x1,y0,y1)
def melayang(ke0,ke1,sisi0,sisi1,z,n,arah,m2,w1='lemari_biru'): # meja laci melayang
    T(K('melayang',ke0,ke1,sisi0,sisi1,z,z+.17,w1,.002),laci(ke0+.01,ke1-.01,sisi0+.01,sisi1-.01,z+.012,z+.158,m2,n,1,arah)); hal(ke0,ke1,sisi0,sisi1)
def tamu_keluarga():
    sofa(1.99,2.86,4.82,6.92,LT)
    T(bantal('bantal',(2.44,6.44,LT+.67),.44,.44,.13,'kain_krem',(0,-68,8)),bantal('bantal',(2.38,6.24,LT+.65),.40,.40,.12,'kain_putih',(0,-62,-12)),bantal('bantal',(2.45,5.28,LT+.66),.42,.42,.13,'cat_biru',(0,-66,-6)))
    T(empuk('karpet',.72,2.25,4.92,6.86,LT,LT+.012,.006,'karpet'),empuk('karpet',.80,2.17,5.0,6.78,LT+.004,LT+.0135,.004,'kain_putih'))
    meja(1.42,5.86,LT+.0135); zm=LT+.0135
    cangkir(1.27,5.48,zm+.40); cangkir(1.57,6.24,zm+.40)
    vas(1.42,5.86,zm+.413)
    for i,(a,b,c) in enumerate(((.05,.03,.24),(-.03,.05,.20),(.0,-.05,.27))):
        x,y,z=1.42+a,5.86+b,zm+.60+c; T(tabung('tangkai',[(1.42,5.86,zm+.58),(1.42+a*.4,5.86+b*.4,zm+.60+c*.6),(x,y,z)],.0022,'daun',5)); T(putar('bunga',[(0,.004),(.012,.006),(.030,.0),(.034,.006)],(x,y,z),'kain_putih',10,False),putar('putik',[(0,.013),(.009,.008),(.010,.003)],(x,y,z),'emas',8))
    meja_bundar(2.60,4.46,LT,.20,.56)
    z=buku(2.58,4.44,LT+.557,2,.2); T(putar('bola',[(.045*math.sin(t),.045-.045*math.cos(t)) for t in np.linspace(0,math.pi,9)],(2.55,4.43,z),'emas',16)); vas(2.70,4.52,LT+.557,1.2,'putih_doff',.17)
    for i in range(7): a=i*2.4; T(tabung('ranting',[(2.70,4.52,LT+.70),(2.70+.05*math.cos(a),4.52+.05*math.sin(a),LT+.83),(2.70+.11*math.cos(a),4.52+.09*math.sin(a),LT+.92+.03*(i%3))],[.003,.0025,.0015],'kayu_abu',5)); [T(putar('daunbulat',[(0,.0),(.017,.004)],(2.70+(.04+.07*k)*math.cos(a+.2*k),4.52+(.04+.055*k)*math.sin(a+.2*k),LT+.80+.13*k+.02*(i%3)),'daun',7,False)) for k in(.2,.6,1)]
    meja_bundar(2.62,7.14,LT,.17,.54)
    T(putar('lampumeja',[(0,0),(.055,0),(.05,.012),(.012,.03),(.012,.09),(.04,.14),(.035,.19),(.010,.23),(.008,.30)],(2.62,7.14,LT+.537),'kayu_muda',16),putar('kap',[(.105,.27),(.095,.43),(.092,.43),(.102,.27)],(2.62,7.14,LT+.537),'kain_putih',24))
    kredensa(-.03,.33,5.10,6.14,LT)
    tv('x',-.04,1,5.06,6.10,LT+.92,LT+1.52)
    vas(.12,5.24,LT+.48,1.05,'granit_gelap',.30); vas(.17,5.34,LT+.48,.9,'granit_gelap',.23); buku(.15,5.98,LT+.48,3,1.5)
    foto_(.14,5.54,LT+.48,math.pi/2+.2); foto_(.13,5.74,LT+.48,math.pi/2-.15,.17,.13)
    T(tanaman((.15,7.16,LT),1.15,.27,True,3,18,.13,.34)); hal(.02,.28,7.03,7.29)
    D=lambda y,z:(lambda u,v,d:(2.88-d,y-u,z+v))
    for y,z,w,h in((5.20,2.22,.62,.40),(5.03,1.78,.30,.38),(5.36,1.78,.30,.38),(5.76,2.00,.42,.62),(6.10,2.22,.20,.34),(6.33,2.22,.20,.34),(6.215,1.80,.43,.42)): T(lukisan(D(y,z),w,h,'kabut','kain_putih'))
def dapur():
    kx0,kx1,ky=1.10,2.88,8.68; zk=LT
    T(K('meja',kx0,kx1,ky,9.26,zk+.80,zk+.84,'marmer',.003),K('badan',kx0+.02,kx1,ky+.045,9.26,zk+.09,zk+.80,'putih_doff'),K('kaki',kx0+.02,kx1,ky+.09,9.26,zk,zk+.09,'cat_abu'),laci(kx0+.02,kx1,ky+.045,9.26,zk+.10,zk+.785,'putih_doff',4)); hal(kx0,kx1,ky,9.26)
    T(ubin('y',9.26,-1,kx0,2.88,zk+.84,zk+1.42,.2967,.145),K('strip',kx0+.05,2.85,9.02,9.04,zk+1.412,zk+1.42,'lampu'))
    T(K('ambalan',kx0,1.95,9.02,9.26,zk+1.42,zk+1.445,'kayu_muda',.002),K('lemari',1.95,2.88,8.96,9.26,zk+1.42,zk+2.02,'kayu_muda',.002),laci(2.42,2.88,8.96,9.26,zk+1.43,zk+2.01,'lemari_biru'))
    T(muka('ceruk',[(1.975,8.957,zk+1.445),(2.40,8.957,zk+1.445),(2.40,8.957,zk+1.995),(1.975,8.957,zk+1.995)],(0,-1,0),'kayu_abu'),K('ambalan',1.975,2.40,8.945,8.96,zk+1.70,zk+1.718,'kayu_muda'))
    for i in range(4):
        for j in range(2): silx=2.03+i*.10; T(silinder('toples',(silx,8.935,zk+(1.447 if j==0 else 1.719)),.034,.11,('seni_jingga','emas','daun','seni_bata')[(i+j)%4],12),silinder('tutup',(silx,8.935,zk+(1.557 if j==0 else 1.829)),.036,.02,'kayu_muda',12))
    for i,(x,h,r,m) in enumerate(((1.20,.17,.04,'keramik'),(1.31,.20,.032,'granit_gelap'),(1.41,.14,.045,'kayu_muda'))): T(silinder('wadah',(x,9.13,zk+1.445),r,h,m,14))
    T(K('talenan',1.55,1.75,9.20,9.22,zk+1.445,zk+1.74,'kayu_pintu',.006),K('talenan',1.70,1.86,9.17,9.19,zk+1.445,zk+1.67,'kayu_muda',.006),tabung('rel',[(kx0+.08,9.225,zk+1.30),(1.80,9.225,zk+1.30)],.006,'logam_terang',6))
    for i in range(5): x=1.25+i*.11; T(tabung('sutil',[(x,9.215,zk+1.30),(x,9.215,zk+1.08)],.005,'logam_terang',5),K('sutil',x-.028,x+.028,9.208,9.216,zk+.99,zk+1.08,'logam_terang',.003))
    T(K('kompor',1.72,2.30,8.77,9.15,zk+.84,zk+.852,'layar',.002))
    for x in(1.86,2.16):
        T(putar('tungku',[(.0,.012),(.035,.012),(.045,.004),(.075,.004),(.08,0)],(x,8.98,zk+.852),'logam_terang',18)); T([K('tatakan',x-.10,x+.10,8.976,8.984,zk+.862,zk+.872,'alu_hitam'),K('tatakan',x-.004,x+.004,8.88,9.08,zk+.862,zk+.872,'alu_hitam')],putar('kenop',[(0,.018),(.016,.018),(.018,0)],(x,8.80,zk+.852),'logam_terang',12))
    T(putar('panci',[(0,0),(.085,0),(.095,.012),(.095,.11),(.10,.114),(.09,.125),(.03,.145),(.012,.147),(.012,.165),(0,.168)],(1.86,8.98,zk+.873),'keramik',24),*[tabung('kuping',[(1.86+k*.093,8.95,zk+.965),(1.86+k*.12,8.96,zk+.967),(1.86+k*.12,9.0,zk+.967),(1.86+k*.093,9.01,zk+.965)],.006,'alu_hitam',6) for k in(-1,1)])
    zb=zk+.8405; cekung(2.42,2.80,8.80,9.14,zb+.006,-.0,'logam_terang')
    T(muka('dasarbak',[(2.46,8.84,zb+.008),(2.76,8.84,zb+.008),(2.76,9.10,zb+.008),(2.46,9.10,zb+.008)],(0,0,1),'logam_gelap'))
    T(tabung('keran',[(2.61,9.18,zb),(2.61,9.18,zb+.24),(2.61,9.14,zb+.29),(2.61,9.06,zb+.29),(2.61,9.03,zb+.25)],.010,'logam_terang',8),silinder('keran',(2.61,9.18,zb),.022,.03,'logam_terang',12))
    T(K('kulkas',2.24,2.86,7.58,8.20,LT+.03,LT+1.62,'logam_gelap',.008),K('kulkas',2.19,2.235,7.58,8.20,LT+.05,LT+1.02,'logam_terang',.008),K('kulkas',2.19,2.235,7.58,8.20,LT+1.03,LT+1.62,'logam_terang',.008))
    for a,b in((.62,1.00),(1.05,1.40)): T(K('gagang',2.155,2.175,8.12,8.145,LT+a,LT+b,'alu_hitam',.003),K('gagang',2.17,2.195,8.125,8.14,LT+a+.02,LT+a+.05,'alu_hitam'),K('gagang',2.17,2.195,8.125,8.14,LT+b-.05,LT+b-.02,'alu_hitam'))
    hal(2.17,2.88,7.58,8.20)
def utama_keluarga():
    ranjang(-2.86,-1.36,5.06,7.10,LT,2)
    D=lambda x,z:(lambda u,v,d:(x+u,7.10-d,z+v)); T(lukisan(D(-2.42,1.92),.46,.64,'siang'),lukisan(D(-1.86,1.92),.46,.64,'malam'))
    nakas(-1.33,-.97,6.72,7.09,LT); buku(-1.20,6.85,LT+.46,2,.1,.18,.13); vas(-1.06,6.99,LT+.46,1.1,'seni_kabut',.20)
    for i in range(6): a=i*1.9; T(tabung('ranting',[(-1.06,6.99,LT+.64),(-1.06+.03*math.cos(a),6.985+.03*math.sin(a),LT+.80),(-1.06+.10*math.cos(a),6.975+.07*math.sin(a),LT+.95+.03*(i%3))],[.0025,.002,.001],'kayu_abu',4))
    lemari(-.72,-.17,4.13,5.88,LT,[('pintu',.62),('kaca',.63),('rak',.50)])
    melayang(-1.52,-.73,4.13,4.52,LT+.62,3,'+y',['kayu_abu','kayu_muda']); cermin(lambda u,v,d:(-1.10-u,4.12+d,LT+.84+v),.50,1.16); rias(-1.10,4.28,LT+.79,(1,0)); pouf(-1.12,4.66,LT)
    melayang(-2.02,-1.52,4.13,4.42,LT+.44,2,'+y',['lemari_biru','kayu_abu']);
    buku(-1.80,4.27,LT+.61,2,.1,.2,.15); T(tanaman((-2.60,4.40,LT),1.10,.27,True,3,18,.13,.34)); hal(-2.74,-2.46,4.26,4.54)
def kedua_keluarga():
    T(lukisan(lambda u,v,d:(-2.36+u,9.72-d,1.92+v),.46,.64,'siang'))
    ranjang(-2.86,-1.86,7.70,9.72,LT,1)
    lemari(-.72,-.17,8.80,9.71,LT,[('kaca',.45),('pintu',.46)])
    melayang(-.56,-.17,8.24,8.79,LT+.62,2,'-x',['kayu_abu','kayu_muda']); cermin(lambda u,v,d:(-.16-d,8.50-u,LT+.84+v),.42,1.10); rias(-.32,8.50,LT+.79,(0,1)); pouf(-.62,8.44,LT,.16,.38)
def mandi():
    T(putar('ember',[(0,0),(.115,0),(.145,.25),(.152,.255),(.152,.265),(.140,.265),(.112,.012),(0,.012)],(1.66,10.32,zm),'cat_biru',24),putar('air',[(0,.21),(.134,.21)],(1.66,10.32,zm),'kaca',20,False)); hal(1.50,1.82,10.16,10.48)
    T(putar('gayung',[(0,0),(.055,0),(.065,.09),(.062,.09),(.052,.006),(0,.006)],(1.70,10.36,zm+.20),'hijau_pesona',16),tabung('gagang',[(1.76,10.38,zm+.28),(1.86,10.42,zm+.29)],.010,'hijau_pesona',8))
    T(tabung('handuk',[(1.386,10.62,1.55),(1.43,10.62,1.55),(1.43,10.84,1.55),(1.386,10.84,1.55)],.007,'logam_terang',6),empuk('handuk',1.415,1.445,10.65,10.81,1.00,1.565,.013,'kain_putih',(1,2,4)))
# ---------- perabot rencana lain
def letakkan(P,x,y,z,rz): # benda yang dibuat di titik nol, menghadap -y
    c=M.Translation(V((x,y,z)))@M.Rotation(rz,4,'Z'); bpy.context.view_layer.update()
    for o in P: o.matrix_world=c@o.matrix_world
    T(P)
def sofa_dua(x0,x1,y0,y1,z,m='kain_abu',b=('kain_krem','kain_putih')): # sofa dua dudukan berlengan ramping, membelakangi +x
    T(empuk('sofa',x0+.03,x1-.02,y0+.02,y1-.02,z+.12,z+.28,.03,m)); g=(y1-y0-.28)/2
    for a in(y0,y1-.14): T(empuk('sofa',x0+.02,x1,a,a+.14,z+.12,z+.56,.045,m,(2,1,1)))
    for i in(0,1):
        a=y0+.14+i*g; T(empuk('sofa',x0,x1-.20,a+.003,a+g-.003,z+.27,z+.43,.05,m,(3,3,1),lambda p,u:(p.x,p.y,p.z+(.022*(1-u.x**2)*(1-u.y**2) if u.z>0 else 0))),empuk('sofa',x1-.25,x1-.02,a+.004,a+g-.004,z+.38,z+.80,.06,m,(1,3,3),lambda p,u:(p.x-(.03*(1-u.y**2)*(1-u.z**2) if u.x<0 else 0)+.05*(u.z+1)/2-.03,p.y,p.z)))
    for a in(y0+.08,y1-.08):
        for c in(x0+.08,x1-.08): T(tabung('kaki',[(c,a,z),(c,a,z+.13)],[.011,.017],'kayu_muda',8))
    T(bantal('bantal',(x1-.38,y0+.36,z+.61),.42,.42,.13,b[0],(0,-66,8)),bantal('bantal',(x1-.37,y1-.36,z+.60),.40,.40,.12,b[1],(0,-64,-9))); hal(x0,x1,y0,y1)
def meja_kopi(x,y,z,r=.36,h=.36): # daun bundar, kaki silang kayu
    T(putar('daunmeja',[(0,h-.022),(r-.02,h-.022),(r,h-.010),(r-.004,h),(0,h)],(x,y,z),'kayu_muda',40,False))
    for i in range(3): a=i*2.094+.4; T(tabung('kaki',[(x+(r-.05)*math.cos(a),y+(r-.05)*math.sin(a),z),(x+(r-.16)*math.cos(a),y+(r-.16)*math.sin(a),z+h-.02)],[.013,.020],'kayu_muda',8))
    hal(x-r,x+r,y-r,y+r)
def karpet(x0,x1,y0,y1,z,m='karpet'): T(empuk('karpet',x0,x1,y0,y1,z,z+.012,.006,m))
def meja_kerja(w,d,h=.74,laci_=True): # titik nol = tengah tepi belakang; menghadap -y
    P=[K('meja',-w/2,w/2,-d,0,h-.028,h,'kayu_muda',.003),K('palang',-w/2+.05,w/2-.05,-.05,-.03,h-.10,h-.028,'alu_hitam')]
    for x in(-w/2+.05,w/2-.05): P+=[K('kaki',x-.015,x+.015,-d+.05,-d+.08,0,h-.028,'alu_hitam',.002),K('kaki',x-.015,x+.015,-.08,-.05,0,h-.028,'alu_hitam',.002),K('kaki',x-.015,x+.015,-d+.08,-.08,.0,.03,'alu_hitam')]
    if laci_: P+=[K('laci',w/2-.46,w/2-.08,-d+.08,-.10,.10,h-.05,'putih_doff',.003)]+laci(w/2-.46,w/2-.08,-d+.08,-.10,.105,h-.055,'putih_doff',1,3)
    return P
def monitor(w=.56): h=w*.58; return [K('kakim',-.12,.12,-.09,.09,0,.012,'alu_hitam',.003),K('tiangm',-.02,.02,.02,.035,.012,.26,'alu_hitam',.002),K('monitor',-w/2,w/2,-.012,.022,.12,.12+h,'alu_hitam',.004),K('layarm',-w/2+.008,w/2-.008,-.0135,-.011,.132,.12+h-.008,'layar')]
def laptop(): P=[K('laptop',-.16,.16,-.11,.11,0,.014,'logam_terang',.003),K('tombol',-.14,.14,-.02,.09,.0135,.0145,'alu_hitam')]; q=K('tutupl',-.16,.16,-.004,.004,0,.21,'logam_terang',.002); l=K('layarl',-.15,.15,-.0052,-.0035,.012,.20,'layar'); [setattr(o,'location',(0,.112,.012)) or setattr(o,'rotation_euler',(math.radians(-18),0,0)) for o in(q,l)]; return P+[q,l]
def kursi_kerja(): # titik nol = sumbu; duduk menghadap -y ... sandaran di +y
    P=[empuk('dudukan',-.235,.235,-.24,.22,.43,.51,.035,'kain_abu',(3,3,1),lambda p,u:(p.x,p.y,p.z-(.018*(1-u.x**2)*(1-u.y**2) if u.z>0 else 0))),empuk('sandar',-.215,.215,.21,.265,.60,1.02,.026,'kain_abu',(3,1,3),lambda p,u:(p.x,p.y+.05*(1-u.x**2)*0+.045*(u.z+1)/2-.03*(1-u.x**2),p.z)),tabung('tiang',[(0,.02,.09),(0,.02,.43)],.025,'alu_hitam',12),tabung('penyangga',[(0,.10,.43),(0,.27,.45),(0,.285,.75)],.016,'alu_hitam',8)]
    for i in range(5): a=i*1.2566+.3; c,s_=math.cos(a),math.sin(a); P+=[tabung('jari',[(0,.02,.105),(.25*c,.02+.25*s_,.07)],[.024,.014],'alu_hitam',8),tabung('roda',[(.25*c-.014*s_,.02+.25*s_+.014*c,.028),(.25*c+.014*s_,.02+.25*s_-.014*c,.028)],.028,'karet',10)]
    for k in(-1,1): P+=[tabung('lengan',[(k*.20,.02,.45),(k*.27,.02,.47),(k*.27,.02,.64)],.012,'alu_hitam',8),empuk('lengan',k*.27-.025,k*.27+.025,-.14,.12,.635,.665,.012,'alu_hitam')]
    return P
def lampu_belajar(): return [putar('alas',[(0,0),(.07,0),(.07,.012),(0,.016)],(0,0,0),'alu_hitam',20),tabung('lengan1',[(0,0,.012),(0,.07,.26)],.006,'alu_hitam',8),tabung('lengan2',[(0,.07,.26),(0,-.10,.44)],.006,'alu_hitam',8),tabung('kepala',[(0,-.08,.455),(0,-.13,.39)],[.022,.062],'alu_hitam',16,False),tabung('bohlam',[(0,-.115,.41),(0,-.122,.40)],.040,'lampu',12)]
def ambalan(w,d=.20): return [K('ambalan',-w/2,w/2,-d,0,0,.024,'kayu_muda',.002)]
def buku_tegak(n,benih=1): # deret buku berdiri, punggung ke -y
    P=[];x=0;R=random.Random(benih)
    for i in range(n): t=R.uniform(.018,.038);h=R.uniform(.17,.24);d=R.uniform(.12,.155);P+=[K('buku',x,x+t-.0015,-d,0,0,h,R.choice(('seni_kabut','kain_putih','cat_abu','seni_bata','seni_krem','seni_biru')),.002)];x+=t
    return P
def lampu_lantai(x,y,z): T(putar('alas',[(0,0),(.13,0),(.13,.014),(0,.02)],(x,y,z),'alu_hitam',24),tabung('tiang',[(x,y,z+.015),(x,y,z+1.36)],.009,'alu_hitam',8),putar('kap',[(.15,1.30),(.12,1.56),(.117,1.56),(.147,1.30)],(x,y,z),'kain_putih',28)); hal(x-.13,x+.13,y-.13,y+.13)
def tirai_(x0,x1,y,z0,z1,m='kain_putih',n=26): # tirai lipit pada satu sisi jendela
    v=[(x0+(x1-x0)*i/n,y+.022*math.sin(i*1.35)+(.006*math.sin(i*.7) if k==0 else 0),(z0,z1)[k]) for i in range(n+1) for k in(0,1)]; T(jala('tirai',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],m,True))
galeri=lambda y,z:(lambda u,v,d:(2.88-d,y-u,z+v))
# ---------- minimalis: sedikit benda, kayu terang, putih dan abu hangat
def tamu_minimalis():
    karpet(.70,2.20,5.05,6.75,LT); sofa_dua(2.02,2.86,5.10,6.72,LT,'kain_krem',('kain_putih','kain_abu')); meja_kopi(1.42,5.90,LT+.012); buku(1.36,5.80,LT+.372,2,.4); vas(1.55,6.02,LT+.372,1.2,'putih_doff',.20)
    for i in range(5): a=i*2.2; T(tabung('ranting',[(1.55,6.02,LT+.55),(1.55+.03*math.cos(a),6.02+.03*math.sin(a),LT+.72),(1.55+.10*math.cos(a),6.02+.08*math.sin(a),LT+.90+.03*(i%3))],[.003,.0025,.0015],'kayu_abu',5))
    T(lukisan(galeri(5.91,1.92),1.05,.70,'kabut','kayu_muda')); lampu_lantai(2.66,4.72,LT)
    kredensa(-.03,.33,5.10,6.14,LT); vas(.13,5.28,LT+.48,1.1,'putih_doff',.26); buku(.15,5.92,LT+.48,3,1.5); T(lukisan(lambda u,v,d:(-.04+d,5.62+u,LT+1.36+v),.50,.66,'siang','kayu_muda')); T(tanaman((.15,7.16,LT),1.15,.27,True,3,16,.13,.34)); hal(.02,.28,7.03,7.29)
def utama_minimalis():
    ranjang(-2.86,-1.36,5.06,7.10,LT,2,'kain_putih','kain_abu','kayu_muda'); nakas(-1.33,-.97,6.72,7.09,LT); vas(-1.15,6.92,LT+.46,1.1,'putih_doff',.18); T(lukisan(lambda u,v,d:(-2.11+u,7.10-d,1.95+v),.95,.52,'kabut','kayu_muda'))
    lemari(-.72,-.17,4.13,5.73,LT,[('pintu',1.60)],2.15,'putih_doff','kayu_muda'); T(tanaman((-2.60,4.40,LT),1.10,.27,True,3,16,.13,.34)); hal(-2.74,-2.46,4.26,4.54); cermin(lambda u,v,d:(-1.35-u,4.12+d,LT+.30+v),.48,1.50); pouf(-1.95,4.44,LT)
def kedua_minimalis():
    ranjang(-2.86,-1.86,7.70,9.72,LT,1,'kain_putih','kain_biru','kayu_muda'); T(lukisan(lambda u,v,d:(-2.36+u,9.72-d,1.92+v),.60,.46,'kabut','kayu_muda')); lemari(-.72,-.17,8.72,9.71,LT,[('pintu',.99)],2.15,'putih_doff','kayu_muda')
    letakkan(ambalan(.90),-2.88,8.60,LT+1.42,math.pi/2); letakkan(buku_tegak(7,4),-2.88,8.42,LT+1.444,math.pi/2)
# ---------- kerja: kamar kedua jadi ruang kerja, ruang tamu punya sudut rapat
def tamu_kerja():
    karpet(.70,2.20,5.05,6.75,LT); sofa_dua(2.02,2.86,5.10,6.72,LT,'kain_biru',('cat_biru','kain_putih')); meja_kopi(1.42,5.90,LT+.012); letakkan(laptop(),1.44,5.92,LT+.372,math.pi/2); cangkir(1.32,6.10,LT+.372)
    for y,z,w,h in((5.42,2.0,.42,.60),(5.91,2.0,.42,.60),(6.40,2.0,.42,.60)): T(lukisan(galeri(y,z),w,h,'kabut','alu_hitam'))
    kredensa(-.03,.33,5.10,6.14,LT); tv('x',-.04,1,5.06,6.10,LT+.92,LT+1.52); vas(.13,5.26,LT+.48,1.05,'granit_gelap',.28); buku(.15,5.98,LT+.48,3,1.5); lampu_lantai(2.66,4.72,LT); T(tanaman((.15,7.16,LT),1.15,.27,True,3,16,.13,.34)); hal(.02,.28,7.03,7.29)
def utama_kerja():
    ranjang(-2.86,-1.36,5.06,7.10,LT,2,'cat_biru','kain_krem','kain_abu'); nakas(-1.33,-.97,6.72,7.09,LT); buku(-1.20,6.85,LT+.46,2,.1,.18,.13); T(lukisan(lambda u,v,d:(-2.42+u,7.10-d,1.95+v),.46,.60,'siang'),lukisan(lambda u,v,d:(-1.86+u,7.10-d,1.95+v),.46,.60,'malam'))
    lemari(-.72,-.17,4.13,5.88,LT,[('pintu',.62),('kaca',.63),('rak',.50)],2.15,'putih_doff'); T(tanaman((-2.60,4.40,LT),1.10,.27,True,3,16,.13,.34)); hal(-2.74,-2.46,4.26,4.54)
def kedua_kerja():
    karpet(-2.30,-1.20,8.05,9.25,LT,'kain_abu'); letakkan(meja_kerja(1.60,.62),-2.87,8.62,LT,math.pi/2); hal(-2.88,-2.25,7.80,9.44)
    letakkan(monitor(),-2.62,8.72,LT+.74,math.pi/2); letakkan(monitor(.40),-2.58,8.16,LT+.74,math.pi/2+.35); letakkan([K('papanketik',-.21,.21,-.06,.06,0,.018,'putih_doff',.004),K('tetikus',.27,.33,-.05,.05,0,.028,'putih_doff',.010)],-2.38,8.70,LT+.74,math.pi/2); letakkan(lampu_belajar(),-2.70,9.30,LT+.74,math.pi/2); cangkir(-2.42,9.12,LT+.74)
    letakkan(kursi_kerja(),-1.98,8.66,LT,math.pi/2+.35); hal(-2.24,-1.72,8.40,8.92)
    for i,z in enumerate((1.36,1.74)): letakkan(ambalan(1.30),-2.88,8.62,LT+z,math.pi/2); letakkan(buku_tegak(11,i+2),-2.88,8.05+.35*i,LT+z+.024,math.pi/2)
    vas(-2.79,9.16,LT+1.384,1.1,'putih_doff',.17); T(silinder('kotakrak',(-2.79,8.15,LT+1.764),.05,.10,'granit_gelap',14)); T(lukisan(lambda u,v,d:(-2.10+u,9.72-d,1.85+v),.55,.72,'siang'))
    lemari(-.72,-.17,8.80,9.71,LT,[('kaca',.45),('pintu',.46)],2.15,'putih_doff'); T(tanaman((-1.66,9.50,LT),1.05,.25,True,3,16,.12,.32)); hal(-1.79,-1.53,9.37,9.63)
RENCANA={'keluarga':('Keluarga muda',(tamu_keluarga,dapur,utama_keluarga,kedua_keluarga,mandi)),'minimalis':('Minimalis',(tamu_minimalis,dapur,utama_minimalis,kedua_minimalis,mandi)),'kerja':('Kerja dari rumah',(tamu_kerja,dapur,utama_kerja,kedua_kerja,mandi))}
