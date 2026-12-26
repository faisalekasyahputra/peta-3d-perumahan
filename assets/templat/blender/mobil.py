# Mobil warga: hatchback (a) dan MPV keluarga (b). Bodi = permukaan halus dari kurva, lalu jendela, lampu dan celah dipotong boolean sedalam beberapa milimeter.
# Pakai: bash blender/gpu.sh -b -P blender/mobil.py -- a b
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pustaka_warga import *
A=dict(nama='mobil-a',L=3.92,W=.85,poros=(-1.22,1.30),jari=.302,bawah=.19,
 atas=[(-1.96,.79),(-1.75,.865),(-1.4,.93),(-1.0,.985),(-.86,1.015),(-.5,1.215),(-.17,1.385),(.12,1.462),(.5,1.485),(1.0,1.47),(1.5,1.425),(1.96,1.37)],
 sabuk=[(-1.96,.73),(-1.5,.82),(-.95,.90),(0,.935),(1,.985),(1.96,1.03)],lebar=[(-1.96,.81),(-1.3,.85),(0,.853),(1.2,.853),(1.96,.82)],
 depan=[(.18,.07),(.28,.015),(.42,0),(.56,.012),(.70,.05),(.86,.13)],belakang=[(.2,.08),(.34,.01),(.6,0),(.74,.03),(1.0,.09),(1.2,.22),(1.48,.44)],miring=.25,
 kaca_sisi=[(-.70,.965),(0,.978),(.7,1.008),(1.30,1.055),(1.20,1.19),(1.05,1.295),(.75,1.345),(.35,1.36),(.03,1.338),(-.22,1.24)],pilar=[.33,1.02],pintu=(-.80,.335,1.12),
 kaca_belakang=[(-.60,1.075),(.60,1.075),(.545,1.31),(.50,1.345),(-.50,1.345),(-.545,1.31)],
 lampu_d=[(.47,.655),(.60,.60),(.90,.63),(.90,.745),(.66,.715)],lampu_b=[(.50,.86),(.95,.80),(.95,1.03),(.62,.985)],garis_kap=-1.70,velg=5,hidung_tutup=1,cat=(.72,.73,.74))
B=dict(nama='mobil-b',L=4.40,W=.865,poros=(-1.36,1.36),jari=.315,bawah=.22,
 atas=[(-2.2,.88),(-1.98,.955),(-1.6,1.02),(-1.2,1.07),(-1.04,1.10),(-.65,1.33),(-.30,1.525),(0,1.625),(.5,1.675),(1.2,1.68),(1.8,1.655),(2.2,1.61)],
 sabuk=[(-2.2,.82),(-1.7,.92),(-1.1,.985),(0,1.01),(1.2,1.035),(2.2,1.06)],lebar=[(-2.2,.825),(-1.5,.862),(0,.866),(1.5,.866),(2.2,.835)],
 depan=[(.2,.07),(.3,.015),(.46,0),(.65,.008),(.80,.03),(.97,.10)],belakang=[(.2,.08),(.34,.01),(.62,0),(.8,.02),(1.05,.05),(1.35,.13),(1.7,.27)],miring=.20,
 kaca_sisi=[(-.86,1.045),(0,1.055),(1,1.072),(1.93,1.095),(1.88,1.30),(1.76,1.47),(1.45,1.51),(.7,1.53),(.15,1.51),(-.10,1.445),(-.40,1.30)],pilar=[.24,1.13],pintu=(-.95,.245,1.24),
 kaca_belakang=[(-.64,1.12),(.64,1.12),(.60,1.44),(.55,1.485),(-.55,1.485),(-.60,1.44)],
 lampu_d=[(.42,.775),(.55,.69),(.92,.70),(.92,.845),(.62,.825)],lampu_b=[(.60,.80),(.95,.76),(.95,1.22),(.70,1.20),(.67,.93)],garis_kap=-1.93,velg=6,cat=(.16,.20,.27))
SISI=kurva([(0,.925),(.07,.965),(.25,.982),(.5,.992),(.72,1.0),(.86,.988),(.95,.962),(1,.925)])
def permukaan(c,ns,n=(8,4,4,5),dalam=0,nama='bodi',m='cat_mobil'):
    """Bodi tertutup: penampang per stasiun y, ujung membulat, lalu depan/belakang dilengkungkan. dalam = susut ke dalam (m)."""
    h=c['L']/2; at,sb,lb=kurva(c['atas']),kurva(c['sabuk']),kurva(c['lebar']); r=.09; zb=c['bawah']; E=[]
    def penampang(y):
        zt,zs,w=float(at(y)),float(sb(y)),float(lb(y)); P=[(0,zb),(w*.55,zb),(w*.86,zb+.004)]
        for t in np.linspace(0,1,n[0]+1): P.append((w*float(SISI(t)),zb+.03+(zs-zb-.03)*t))
        mah=.045; ze=zt-mah; t0=max(ze-zs,.012); R=min(.12,t0*.85); x0=w*.925-.006; mir=lambda z:x0-.20*(z-zs)-.22*(z-zs)**2
        zc=ze-R*.8
        for t in np.linspace(0,1,n[1]+1)[1:]: z=zs+(zc-zs)*t; P.append((mir(z),z))
        xa=mir(zc); xb=max(xa-R*1.15,.05); zz=lambda x:zt-mah*(x/xa)**2*.8
        for t in np.linspace(0,1,n[2]+1)[1:]: P.append(((1-t)**2*xa+2*t*(1-t)*(xa-.10*R)+t*t*xb,(1-t)**2*zc+2*t*(1-t)*(ze-.02*R)+t*t*zz(xb)))
        for t in np.linspace(0,1,n[3]+1)[1:]: P.append((xb*(1-t),zz(xb*(1-t))))
        return np.array(P)
    def susut(P,e): c0=np.array([0,(P[:,1].min()+P[:,1].max())/2]); s=np.array([1-e/P[:,0].max(),1-e/(P[:,1].max()-c0[1])]); return c0+(P-c0)*s
    # stasiun lebih rapat di kaca depan
    st=[]; 
    for sgn,yu in ((-1,-h),(1,h)):
        S=[]; Pr=penampang(yu)
        for s in ((.18,.42,.66,.86) if ns>24 else (.5,)): S.append((yu,susut(Pr,r)*[s,1]+[0,0] if False else np.array([0,susut(Pr,r)[:,1].mean()])+(susut(Pr,r)-[0,susut(Pr,r)[:,1].mean()])*s))
        for a in np.linspace(0,math.pi/2,5 if ns>24 else 3)[:-1]: S.append((yu-sgn*r*(1-math.cos(a)) if False else yu-sgn*r*(1-math.sqrt(max(0,1-(1-math.sin(a))**2))),susut(penampang(yu-sgn*r*(1-math.cos(a))),r*(1-math.sin(a)))))
        E.append(S)
    yy=np.linspace(-h+r,h-r,ns); tengah=[(y,penampang(y)) for y in yy]; semua=E[0]+tengah+E[1][::-1]
    v=[]; k=len(semua[0][1])
    for y,P in semua:
        for x,z in P: v.append((x,y,z))
        for x,z in P[1:-1][::-1]: v.append((-x,y,z))
    K=2*k-2; q=np.array(v,float); f=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(len(semua)-1) for j in range(K)]
    # tutup ujung dijahit sebagai lajur kiri-kanan
    for b in (0,(len(semua)-1)*K): f+=[(b+j,b+j+1,b+(K-j-1)%K,b+(K-j)%K) if j else (b,b+1,b+K-1) for j in range(k-1)]
    f=[g if len(set(g))==len(g) else tuple(dict.fromkeys(g)) for g in f]
    x,y,z=q.T; ax=np.abs(x); d0=y+h; d1=h-y; pd,pb=kurva(c['depan']),kurva(c['belakang'])
    wa=np.clip((np.vectorize(at)(y)-np.vectorize(sb)(y)-.09)/.35,0,1)*(1-halus01(0,.9,y))*(z>np.vectorize(sb)(y)); dy=.17*(ax/.7)**2*wa
    dy=dy+np.clip(1-d0/1.0,0,1)**2*(c['miring']*(ax/.82)**2.6+pd(z))-np.clip(1-d1/1.25,0,1)**1.5*(.17*(ax/.82)**2.8+pb(z))
    for p in c['poros']: rr=np.hypot(y-p,z-c['jari']); q[:,0]+=np.sign(x)*np.where(ax>.6,.017*np.exp(-((rr-c['jari']-.07)/.055)**2),0)
    q[:,0]+=np.sign(x)*np.where(ax>.6,.011*np.exp(-((z-np.vectorize(sb)(y)+.115)/.018)**2),0)*halus01(-h+.75,-h+1.35,y)
    q[:,1]=y+dy; o=jala(nama,q,f,m,True); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data)
    if dalam:
        b.normal_update()
        for w in b.verts: w.co-=w.normal*dalam
        b.to_mesh(o.data)
    b.free(); return o
def cukil(bodi,c,ns,bentuk,dalam,lantai,tepi='alu_hitam',n=(8,4,4,5)):
    """bentuk: [(poligon,a,b,sumbu)]. Memotong bodi sedalam 'dalam'; dasar cukilan bermaterial 'lantai'."""
    luas=lambda o:sum(p.area for p in o.data.polygons if o.data.materials[p.material_index].name==lantai) if lantai in o.data.materials else 0
    for P,a,b,s,*mr in bentuk:
        lp=abs(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))))/2; terbaik=(0,None); P0=P
        for ke,coba in enumerate((1,1.22,.8,1.5,1.1,.9)): # boolean kadang gagal pada bidang yang nyaris berimpit: ulangi dengan kedalaman sedikit lain
            inti=permukaan(c,ns,n,dalam*coba,'inti',lantai); P=[(x+.0013*ke,z+.0017*ke) for x,z in P0]; p=prisma('p',P,a,b,tepi,s)
            if mr: # ujung prisma dimiringkan supaya tepi lampu di samping mengikuti garis bodi
                zc=np.mean([q[1] for q in P]); jauh=b if mr[0]>0 else a
                for v in p.data.vertices:
                    if abs(v.co.y-jauh)<1e-4: v.co.y+=abs(mr[0])*(v.co.z-zc)*(1 if mr[0]>0 else -1)
            boolean(p,inti); lama=bodi.data.copy(); l0=luas(bodi); vol=segitiga(bodi)
            if len(p.data.polygons): boolean(bodi,p)
            else: bpy.data.objects.remove(p)
            dl=luas(bodi)-l0
            if segitiga(bodi)>vol*.6 and dl>terbaik[0]: terbaik=(dl,bodi.data.copy())
            if terbaik[0]>.3*lp: break
            print('ulang cukil',lantai,coba,round(dl,5),'dari',round(lp,5),flush=True); bodi.data=lama
        if terbaik[1]: bodi.data=terbaik[1]
def sisi(P): return [(P,.35,1.4,'x'),(P,-1.4,-.35,'x')]
def roda(c,rinci=True):
    """Satu roda, sisi luar ke +x, titik nol di poros."""
    R=c['jari']; r=R*.665; t=.0975; s=24 if rinci else 10; O=[]
    if not rinci:
        O=[putaran('ban',[(-t,R*.93),(-t*.7,R),(t*.7,R),(t,R*.93),(t*.95,r)],s,'karet',tajam=60),putaran('v',[(t*.9,r*1.01),(t*.5,r*.6),(t*.7,.0)],s,'logam_terang')]; return gabung(O,'roda')
    O.append(putaran('ban',[(-t*.8,r*.97),(-t*.98,r*1.06),(-t,R*.87),(-t*.80,R*.985),(t*.80,R*.985),(t,R*.87),(t*.98,r*1.06),(t*.8,r*.97)],s,'karet',tajam=50))
    O.append(putaran('bibir',[(t*.80,r*1.02),(t*.90,r*.99),(t*.86,r*.945),(t*.2,r*.90),(-t*.6,r*.90)],s,'logam_terang',tajam=40)); O.append(putaran('gelap',[(-t*.3,r*.93),(-t*.3,.0)],s,'alu_hitam')); O.append(putaran('cakram',[(-t*.1,r*.62),(-t*.02,r*.62),(-t*.02,.0)],20,'logam_gelap'))
    for i in range(c['velg']):
        for e in (-.17,.17):
            a=2*math.pi*i/c['velg']; v=[]
            for rr,l,x0,x1,ge in ((r*.16,.020,t*.35,t*.80,.25),(r*.55,.016,t*.30,t*.78,.8),(r*.93,.019,t*.35,t*.80,1.25)):
                aa=a+e*ge; u=V((0,math.cos(aa),math.sin(aa))); w=V((0,-math.sin(aa),math.cos(aa)))
                v+=[u*rr+w*l*.95+V((x0,0,0)),u*rr-w*l*.95+V((x0,0,0)),u*rr-w*l*.6+V((x1,0,0)),u*rr+w*l*.6+V((x1,0,0))]
            f=[(k*4+j,k*4+(j+1)%4,k*4+4+(j+1)%4,k*4+4+j) for k in range(2) for j in range(1,4)]; o=jala('jari',v,f,'logam_terang'); O.append(tajamkan(o,30)); bpy.context.view_layer.update(); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data)
            if o.data.polygons[1].normal.x<0: bmesh.ops.reverse_faces(b,faces=b.faces); b.to_mesh(o.data)
            b.free()
    O.append(putaran('tutup',[(t*.4,r*.24),(t*.86,r*.20),(t*.92,r*.12),(t*.92,0)],14,'logam_terang'))
    return gabung(O,'roda')
def bangun(c,rinci=True):
    h=c['L']/2; ns=40 if rinci else 12; n=(9,4,4,5) if rinci else (4,1,2,2); s=5 if rinci else 3
    acu=permukaan(c,110,(16,8,8,10),0,'acuan'); bodi=permukaan(c,ns,n); K=lambda B,d,l,t='alu_hitam': cukil(bodi,c,ns,B,d,l,t,n)
    at,sb=kurva(c['atas']),kurva(c['sabuk']); y0,y1,y2=c['pintu']; ya,yb=c['poros']; R=c['jari']
    # rongga roda
    for p in c['poros']:
        L=[(p+(R+.055)*math.cos(t),R+(R+.055)*math.sin(t)) for t in np.linspace(-.9,math.pi+.9,26 if rinci else 10)]
        for a,b in ((.52,1.3),(-1.3,-.52)): q=prisma('r',L,a,b,'alu_hitam','x'); boolean(bodi,q)
    D=c['kaca_sisi']; dalam=lambda P,e:[tuple(np.array(p)+e*np.array(q)) for p,q in zip(P,arah(P))]
    def arah(P):
        P=np.array(P); a=np.roll(P,1,0)-P; b=np.roll(P,-1,0)-P; a/=np.linalg.norm(a,axis=1)[:,None]; b/=np.linalg.norm(b,axis=1)[:,None]; t=b-a; t/=np.linalg.norm(t,axis=1)[:,None]; m=np.stack([-t[:,1],t[:,0]],1); s_=np.sign(((P.mean(0)-P)*m).sum(1)); return m*s_[:,None]
    if rinci: K(sisi(bulat(D,.05,2)),.005,'alu_hitam')
    I=dalam(D,.018); tp=[-9]+c['pilar']+[9]; J=[]
    for a,b in zip(tp[:-1],tp[1:]):
        P=potong_x(I,a+.022,b-.022)
        if len(P)>2: J+=sisi(bulat(P,.03,2) if rinci else P)
    K(J,.010 if rinci else .006,'kaca')
    # kaca depan dan belakang
    yc=float(np.interp(sb(-.9)+.10,[z for _,z in c['atas']][:7],[y for y,_ in c['atas']][:7])); ya_=float(np.interp(max(z for _,z in c['atas'])-.075,[z for _,z in c['atas']][:8],[y for y,_ in c['atas']][:8]))
    xs=np.linspace(-1,1,9 if rinci else 3); kd=lambda g:[(x*(.70-g),yc+g*1.3+.155*(x*.70/.7)**2) for x in xs]+[(x*(.575-g*.6),ya_-g*1.3+.115*(x*.6/.7)**2) for x in xs[::-1]]
    if rinci: K([(kd(0),sb(-.9),2.2,'z')],.004,'alu_hitam')
    K([(kd(.018),sb(-.9),2.2,'z')],.007,'kaca')
    kb=c['kaca_belakang']; 
    if rinci: K([(bulat(kb,.03,2),h-.95,h+.3,'y')],.004,'alu_hitam')
    K([(bulat(dalam(kb,.022),.03,2) if rinci else kb,h-.95,h+.3,'y')],.008,'kaca')
    # lampu, gril, bumper
    ld,lb=c['lampu_d'],c['lampu_b']; zl=(ld[0][1]+ld[-1][1])/2; acu_y=0; zg=ld[0][1]; g0=zg-.09
    K([(bulat(q,.02,2) if rinci else q,-h-.3,-h+.47,'y',1.1) for q in (ld,cermin(ld))],.012,'logam_gelap')
    K([(bulat(q,.02,2) if rinci else q,h-.44,h+.3,'y',-.45) for q in (lb,cermin(lb))],.008,'lampu_merah')
    xg=ld[0][0]-.045; gr=[(-xg+.02,g0+.02),(xg-.02,g0+.02),(xg,zg+.02),(xg-.05,zg+.05),(-xg+.05,zg+.05),(-xg,zg+.02)]; bw=[(-.50,.265),(.50,.265),(.60,.33),(.55,.425),(-.55,.425),(-.60,.33)]
    K([(bulat(q,.02,2) if rinci else q,-h-.3,-h+.45,'y') for q in ((bw,) if c.get('hidung_tutup') else (gr,bw))],.020,'alu_hitam')
    bb=[(-.62,.10),(.62,.10),(.66,.33),(.55,.40),(-.55,.40),(-.66,.33)]; K([(bb,h-.4,h+.3,'y')],.007,'alu_hitam')
    O=[]
    if rinci:
        zr=lambda y:float(at(y))-.10; bw0=c['bawah']+.075
        depan=[(y0+.02,bw0),(y0-.03,.45),(y0-.03,.75),(y0+.02,float(sb(y0))+.01)]; tengah=[(y1-.01,bw0),(y1,.6),(y1+.0,float(sb(y1))+.045)]
        rr=R+.115; bel=[(yb-rr*math.sin(t),R+rr*math.cos(t)) for t in np.linspace(1.85,.55,7)]; bel=[(bel[0][0]-.02,bw0)]+bel+[(y2,.90),(y2+.03,float(sb(y2))+.05)]
        S=[garis(t) for t in (depan,tengah,bel)]+[garis([(y0+.02,bw0),(bel[0][0],bw0)])]
        K([x for P in S for x in sisi(P)],.010,'alu_hitam')
        yk=c['garis_kap']; kp=[(-.665,yc-.04),(-.70,yk+.45),(-.66,yk+.17),(-.45,yk+.035),(0,yk),(.45,yk+.035),(.66,yk+.17),(.70,yk+.45),(.665,yc-.04)]
        K([(garis(kp),.7,2,'z')],.010,'alu_hitam')
        zb1=kb[0][1]; pb=[(-.63,zb1-.02),(-.60,lb[0][1]-.02),(-.56,.62),(-.50,.535),(.50,.535),(.56,.62),(.60,lb[0][1]-.02),(.63,zb1-.02)]; K([(garis(pb),h-.45,h+.3,'y')],.009,'alu_hitam')
        T=bvh(acu)[0]; temu=lambda o,d:T.ray_cast(V(o),V(d))
        # bilah gril, plat kosong, gagang, spion
        for z,l in ((zg+.020,ld[0][0]-.08),(zg-.025,ld[0][0]-.08),(.305,.52),(.35,.55),(.39,.53))[2 if c.get('hidung_tutup') else 0:]: O.append(tabung('b',[(x,temu((x,-4,z),(0,1,0))[0].y+.012,z) for x in np.linspace(-l,l,9)],.008,'krom' if z>.5 else 'logam_gelap',4))
        for sg,z in ((-1,.485),(1,c['kaca_belakang'][0][1]-.27)):
            p=temu((0,sg*4,z),(0,-sg,0))[0]; pl=kotak('plat',-.215,.215,-.006,.006,-.0675,.0675,'plafon',.004); nn=temu((0,sg*4,z),(0,-sg,0))[1]; pl.location=p+V((0,sg*.009,0)); pl.rotation_euler.x=math.atan2(-nn.z*sg,1)*.9; O.append(pl)
        for sx in (-1,1):
            for yh in (y1-.12,y2-.10):
                zz=float(sb(yh))-.085; P=[]
                for t in np.linspace(-1,1,6): q=temu((sx*2,yh+t*.085,zz),(-sx,0,0))[0]; P.append(q+V((sx*(.012 if abs(t)==1 else .030),0,0)))
                O.append(tabung('gagang',P,[.008,.012,.013,.013,.012,.008],'cat_mobil',6))
            # lampu depan: dua lensa dan garis siang
            cx=(ld[1][0]+.13)*sx; 
            for x,rl in ((cx-.055*sx,.036),(cx+.045*sx,.030)):
                q=temu((x,-4,zl-.008),(0,1,0)); p=q[0]+V((0,.012,0)); O.append(putaran('cincin',[(p.y+.006,rl),(p.y-.012,rl*.96),(p.y-.010,rl*.80),(p.y+.004,rl*.7)],12,'krom','y',(p.x,0,p.z))); O.append(putaran('lensa',[(p.y+.002,rl*.8),(p.y-.012,rl*.6),(p.y-.017,rl*.3),(p.y-.019,0)],10,'kaca','y',(p.x,0,p.z)))
            P=[temu((sx*x,-4,z),(0,1,0))[0]+V((0,.002,0)) for x,z in zip(np.linspace(ld[0][0]+.05,.76,6),np.linspace(ld[1][1]+.045,ld[1][1]+.030,6))]; O.append(tabung('siang',P,.006,'plafon',4))
            # lampu kabut
            q=temu((sx*.665,-4,.36),(0,1,0))[0]; O.append(putaran('kabut',[(q.y+.015,.036),(q.y-.003,.036),(q.y+.002,.028),(q.y-.003,.018),(q.y-.004,0)],12,'logam_gelap','y',(q.x,0,q.z)))
            # spion
            ym=y0+.17; zm=float(sb(ym))+.10; q=temu((sx*2,ym,zm-.04),(-sx,0,0))[0]; cx=q.x+sx*.135
            def spi(Q,k=(cx,ym,zm)): return smax(elip(Q,k,(.112,.085,.066)),Q[...,1]-(k[1]+.032),.012)
            sp,ra=dari_sdf('spion',spi,(cx-.13,ym-.09,zm-.09),(cx+.13,ym+.09,zm+.09),.006,'cat_mobil',260); normal_dari(sp,ra,.5); bpy.data.objects.remove(ra); O.append(sp)
            O.append(putaran('cermin',[(ym+.0345,.058),(ym+.036,0)],14,'krom','y',(0,0,0))); O[-1].scale=(1.45,1,1); O[-1].location=(cx,0,zm); O.append(tabung('tangkai',[(q.x-sx*.02,ym+.0,zm-.055),(cx-sx*.03,ym,zm-.045)],[.030,.022],'alu_hitam',6))
            if c is B:
                P=[]
                for y in np.linspace(-.02,1.72,9): q=temu((sx*.545,y,3),(0,0,-1))[0]; P.append(q+V((0,0,.045 if -.0<y<1.7 else .0)))
                O.append(tabung('rel',P,.013,'logam_gelap',6))
        # penyeka, antena, sayap atap
        for x0,x1 in ((-.50,.02),(.08,.56)):
            P=[]
            for t in np.linspace(0,1,6): x=x0+(x1-x0)*t; y=yc+.055+.155*x*x+t*.05; q=temu((x,y,3),(0,0,-1)); P.append(q[0]+q[1]*.012)
            O.append(tabung('seka',P,.007,'alu_hitam',4))
        q=temu((0,h-.75,3),(0,0,-1))[0]; O.append(tabung('antena',[q-V((0,0,.01)),q+V((0,.05,.03)),q+V((0,.17,.16))],[.013,.007,.002],'alu_hitam',6))
        # klip sayap belakang
        ys=[]; v=[]; yt=temu((0,4,kb[2][1]+.03),(0,-1,0))[0].y
        for x in np.linspace(-.52,.52,11):
            e=.10*(1-.5*abs(x/.52)**4); q=temu((x,yt-.20,4),(0,0,-1))[0]; u=temu((x,yt-.05,4),(0,0,-1))[0]; zz=q.z-.012; ys.append((x,yt+e,zz))
            v+=[(x,yt-.20,q.z-.004),(x,yt+e,zz),(x,yt+e+.004,zz-.018),(x,yt-.04,max(min(u.z,zz)-.035,zz-.055))]
        f=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(10) for j in range(4)]+[(0,1,2,3),(43,42,41,40)]; sy=jala('sayap',v,f,'cat_mobil'); _r(sy); O.append(tajamkan(sy,40)); O.append(tabung('remtiga',[(x,y+.004,z-.010) for x,y,z in ys[4:7]],.006,'lampu_merah',4))
        # pipa buang
        O.append(putaran('knalpot',[(h-.32,.024),(h-.10,.026),(h-.10,.020),(h-.2,.018)],10,'krom','y',(-.42,0,c['bawah']+.045)))
    # rapikan jala bodi: segitiga pipih dari boolean dilebur
    b=bmesh.new(); b.from_mesh(bodi.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0006 if rinci else .004); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=.0006)
    b.normal_update(); hitam=len(bodi.data.materials)
    for f in b.faces:
        if f.normal.z<-.8 and f.calc_center_median().z<c['bawah']+.12: f.material_index=hitam
    bodi.data.materials.append(mat('alu_hitam'))
    bmesh.ops.dissolve_limit(b,angle_limit=math.radians(3.2 if rinci else 15),verts=b.verts,edges=b.edges,delimit={'MATERIAL'})
    b.to_mesh(bodi.data); b.free()
    normal_dari(bodi,acu,.6); bpy.data.objects.remove(acu); print('bodi',segitiga(bodi)); return bodi,O
def _r(o): b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
def pasang_roda(c,rd,induk,ujung=''):
    X=c['W']-.115; H=[]
    for n,x,y in (('dk',1,c['poros'][0]),('dn',-1,c['poros'][0]),('bk',1,c['poros'][1]),('bn',-1,c['poros'][1])):
        o=bpy.data.objects.new('roda_'+n+ujung,rd.data); bpy.context.scene.collection.objects.link(o); o.location=(x*X,y,c['jari']); o.rotation_euler.z=0 if x>0 else math.pi; o.parent=induk; H.append(o)
    bpy.data.objects.remove(rd); return H
if __name__=='__main__':
    arg=sys.argv[sys.argv.index('--')+1:]; 
    for k in arg:
        if k not in 'ab': continue
        import time; t0=time.time(); mulai(); c=A if k=='a' else B; cm=mat('cat_mobil').node_tree.nodes['Principled BSDF'].inputs; cm['Base Color'].default_value=(*lin(c['cat']),1); cm['Coat Weight'].default_value=.8
        bodi,O=bangun(c); L0=gabung([bodi]+O,'L0'); H=pasang_roda(c,roda(c),L0); print(k,'L0 total',segitiga(L0)+sum(segitiga(r) for r in H))
        print('L0 detik',time.time()-t0); bodi,O=bangun(c,False); rd=roda(c,False); H1=pasang_roda(c,rd,None); L1=gabung([bodi]+H1,'L1'); print(k,'L1 total',segitiga(L1))
        print('L1 detik',time.time()-t0); jala('lantai',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],'paving'); L1.hide_render=True; n=c['nama']; 
        for nm,dr,ke,ls in (('dpn',(3.6,-5.2,1.55),(0,-.1,.66),45),('blk',(-3.6,5.2,1.9),(0,.1,.72),45),('sisi',(9,0,1.0),(0,0,.75),70),('muka',(0.9,-5,1.1),(0,-1,.65),70),('ekor',(-.9,5,1.3),(0,1,.75),70)): foto(n+'-'+nm,dr,ke,ls,(900,570),28,alas=False)
        L1.hide_render=False; L0.hide_render=True
        for r in H: r.hide_render=True
        foto(n+'-L1',(3.6,-5.2,1.55),(0,-.1,.66),45,(900,570),16,alas=False)
        ekspor2(n,[L0,L1]+H)
