# Eksterior Azalea (kavling 6 x 11 m) -> web/aset/azalea.glb (L0, L1). Arg: cepat = hanya bentuk + foto, tanpa panggang/ekspor.
# Ukuran fasad: angka komplek.py rumah(), dikoreksi perspektif GP1113 (kamera 10,5 m dari fasad, f=1100 px pada foto 1050x1400).
# u = 0..6 dari kiri (x=u-3). Bidang DEPAN y=3,9 (d positif ke jalan), dinding belakang y=9,85 (kamar) dan y=9,39 (dapur).
# Node GLB: L0, pintu (engsel di titik nol, anak pintu_gagang), belakang (pintu dan jendela belakang; sembunyikan bila interior tampil), L1.
# Badan rumah kosong: ruang diisi interior-azalea.glb (dinding dalam mulai y=4,12; lantai z=0,12; plafon z=3,12).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from dasar import *
import random
from mathutils.bvhtree import BVHTree
CEPAT='cepat' in sys.argv; YD,YB,YP=3.9,9.85,9.39; ENGSEL=(.085,3.96,.12); KM=.185
zr=lambda y:4.35-(y-4.0)*KM                       # tinggi atap di kedalaman y
def bangun(L0):
    O=[]; PT=[]; GG=[]; BL=[]; POT=[]; B=(lambda b:b) if L0 else (lambda b:0)  # tingkat jauh tanpa bevel
    def tambah(o): O.append(o); return o
    def P(n,P_,d0,d1,m,b=0,bid=0):
        y0,y1=(YD-d1,YD-d0) if bid==0 else ((YB,YP)[bid-1]+d0,(YB,YP)[bid-1]+d1); return tambah(prisma(n,[(u-3,z) for u,z in P_],y0,y1,m,'y',B(b)))
    k=lambda n,u0,u1,d0,d1,z0,z1,m,b=0,bid=0:P(n,[(u0,z0),(u1,z0),(u1,z1),(u0,z1)],d0,d1,m,b,bid)
    y=lambda n,u0,u1,y0,y1,z0,z1,m,b=0:tambah(kotak(n,u0-3,u1-3,y0,y1,z0,z1,m,B(b)))
    def lereng(o,y0=4.0):                         # miringkan mengikuti atap
        for v in o.data.vertices: v.co.z-=(v.co.y-y0)*KM
        return o
    def lubang(o,*kk):                            # lubang bukaan sungguhan
        if not L0: return
        for u0,u1,z0,z1,y0,y1 in kk:
            c=kotak('potong',u0-3,u1-3,y0,y1,z0,z1,o.data.materials[0].name); q=o.modifiers.new('l','BOOLEAN'); q.object=c; q.operation='DIFFERENCE'; q.solver='EXACT'; POT.append(c)
        q=o.modifiers.new('b','BEVEL'); q.width=.006; q.segments=1; q.limit_method='ANGLE'
    def kusen(u0,u1,z0,z1,d0,d1,w,b=.004,bid=0,bawah=True):  # empat batang aluminium
        k('ks',u0,u0+w,d0,d1,z0,z1,'alu_hitam',b,bid); k('ks',u1-w,u1,d0,d1,z0,z1,'alu_hitam',b,bid); k('ks',u0+w,u1-w,d0,d1,z1-w,z1,'alu_hitam',b,bid)
        if bawah: k('ks',u0+w,u1-w,d0,d1,z0,z0+w,'alu_hitam',b,bid)
    def jendela(u0,u1,z0,z1,tegak=(),datar=(),bid=0):
        if not L0: k('jd',u0,u1,-.05,.02,z0,z1,'alu_hitam',0,bid); jala('x',[],[],'kaca'); bpy.data.objects.remove(bpy.data.objects['x']); s=-1 if bid==0 else 1; Y=(YD if bid==0 else YB)+s*.022; q=[(u0+.07-3,Y,z0+.07),(u1-.07-3,Y,z0+.07),(u1-.07-3,Y,z1-.07),(u0+.07-3,Y,z1-.07)]; tambah(jala('kc',q if bid==0 else q[::-1],[(0,1,2,3)],'kaca')); return
        kusen(u0,u1,z0,z1,-.09,.018,.042,.005,bid); a,b,c,d=u0+.042,u1-.042,z0+.042,z1-.042; kusen(a,b,c,d,-.065,-.012,.034,.004,bid)
        a,b,c,d=a+.034,b-.034,c+.034,d-.034; s=-1 if bid==0 else 1; Y=(YD if bid==0 else YB)-s*.04; q=[(a-3,Y,c),(b-3,Y,c),(b-3,Y,d),(a-3,Y,d)]; tambah(jala('kc',q if bid==0 else q[::-1],[(0,1,2,3)],'kaca'))
        for t in tegak: x=a+(b-a)*t; k('ki',x-.008,x+.008,-.038,-.024,c,d,'alu_hitam',0,bid)
        for t in datar: z=c+(d-c)*t; k('ki',a,b,-.038,-.026,z-.008,z+.008,'alu_hitam',0,bid)
    # ---- fasad: dinding dua kedalaman, bingkai puncak, sirip, bata
    w1=P('dinding',[(.13,-.08),(2.92,-.08),(2.92,6.52),(.13,4.62)],-.22,0,'cat_putih'); lubang(w1,(.17,.84,.76,2.60,3,4.5)); jendela(.17,.84,.76,2.60)
    P('dinding2',[(2.9,2.7),(4.38,2.7),(4.38,5.44),(2.9,6.54)],.2,.5,'cat_putih'); k('ceruk',2.905,2.94,-.219,.21,2.7,6.42,'cat_putih')
    P('bingkai',[(0,-.08),(0,4.71),(2.9,6.73),(4.49,5.54),(4.49,2.8),(4.34,2.8),(4.34,5.40),(2.9,6.48),(.15,4.575),(.15,-.08)],-.215,.6,'cat_abu',.008)
    P('plafonmiring',[(.15,4.575),(2.89,6.473),(2.89,6.455),(.15,4.557)],0,.59,'cat_putih')
    k('sirip',2.884,2.906,0,.492,2.6,6.44,'cat_abu',.003); k('tiang',2.884,3.03,-.02,.42,-.08,2.63,'cat_abu',.006)
    k('nat',.852,.868,-.01,.003,0,5.06,'alu_hitam'); k('bata',4.49,6,-.15,.1,2.7,4.81,'bata',.006);
    # ---- teras
    w2=k('dindingteras',2.9,5.88,-.22,0,-.08,2.7,'cat_putih'); lubang(w2,(3.03,4.06,.1,2.58,3,4.5),(4.04,4.61,.69,2.58,3,4.5),(5.12,5.85,.59,2.59,3,4.5))
    k('kanopi',2.884,5.87,-.05,1.0,2.61,2.83,'cat_abu',.008); k('sayap',5.86,6,-.1,1.015,-.08,2.83,'cat_abu',.008); k('teras',2.884,5.87,0,1.0,-.08,.12,'granit',.008)
    if L0:
        kusen(3.03,4.06,.12,2.58,-.09,.02,.05,bawah=False); k('ambang',3.03,4.06,-.02,0,.08,.12,'granit'); n0=len(O)
        k('daun',3.085,3.78,-.06,-.012,.128,2.526,'kayu_pintu',.004); k('panel',3.78,4.005,-.06,-.018,.128,2.526,'alu_hitam',.004)
        for i in range(5): u=3.815+i*.036; k('alur',u,u+.02,-.02,-.008,.17,2.49,'alu_hitam',.003)
        PT+=O[n0:]; n1=len(O)
        for s_,y0 in((-1,YD+.012),(1,YD+.06)):    # gagang luar dan dalam
            y1=y0+s_*.055; tambah(tabung('gagang',[(.945,y1,.95),(.945,y1,1.35)],.011,'krom',8)); [tambah(tabung('kaki',[(.945,y0-s_*.01,z),(.945,y1,z)],.008,'krom',6)) for z in(1.0,1.3)]; y('plat',3.925,3.965,*sorted((y0-s_*.008,y0+s_*.006)),.86,.92,'krom',.003)
        GG+=O[n1:]; del O[n0:]
    else: k('daun',3.09,3.78,-.06,.02,.13,2.53,'kayu_pintu'); k('panel',3.03,4.06,-.06,.015,.12,2.58,'alu_hitam')
    jendela(4.045,4.61,.69,2.58,(.5,),(.76,))
    # ---- roster 5 x 8: rangka blok, sirip tegak berseling kiri/kanan dan mundur, lubang tembus ke ruang gelap
    U,Z,a,b=5.12,.59,.146,.25
    if L0:
        for j in range(9): z=Z+j*b; k('rd',U,U+5*a,-.10,.022,max(z-.021,Z),min(z+.021,Z+8*b),'roster_merah',.004)
        for i in range(5):
            for j in range(8):
                u=U+i*a; z0,z1=Z+j*b+.018,Z+(j+1)*b-.018
                for p,q in((u,u+.019),(u+a-.019,u+a)): k('rt',p,q,-.10,.014,z0,z1,'roster_merah')
                g=.012*(1 if (i+j)%2 else -1); k('rs',u+a/2+g-.02,u+a/2+g+.02,-.085,-.012,z0,z1,'roster_merah',.003)
    else: k('roster',U,U+5*a,-.05,.02,Z,Z+8*b,'roster_merah')
    # ---- kotak meter dan lampu teras
    if L0:
        k('meter',5.80,5.862,.10,.26,1.90,2.10,'plafon',.008); k('kwh',5.795,5.802,.13,.23,1.99,2.07,'kaca'); tambah(tabung('pipa',[(2.845,YD-.18,2.10),(2.845,YD-.18,2.62)],.01,'plafon',6))
        for u in(3.9,5.2): tambah(tabung('lampu',[(u-3,YD-.5,2.605),(u-3,YD-.5,2.615)],.055,'lampu',12)); tambah(tabung('ring',[(u-3,YD-.5,2.598),(u-3,YD-.5,2.615)],[.068,.075],'plafon',12))
    # ---- halaman: alas, carport berpetak, kanstin, rumput, pijakan, pagar
    if L0:
        y('alas',.08,2.88,.03,3.9,-.07,.004,'tanah'); W=(2.868-.095)/3; H=3.9/3
        for i in range(3):
            for j in range(3): y('cp',.095+i*W+.007,.095+(i+1)*W-.007,j*H+(.007 if j else 0),(j+1)*H-.007,-.08,.03,'beton_carport',.005)
    else: y('cp',.09,2.87,0,3.9,-.08,.03,'beton_carport')
    y('ka',2.87,3.01,0,2.9,-.08,.12,'kanstin',.012); y('ka',5.41,5.53,.12,2.9,-.08,.12,'kanstin',.012); y('ka',3.01,5.91,0,.12,-.08,.075,'kanstin',.012)
    y('rumput',3.0,5.42,.1,2.91,-.07,.045,'rumput'); y('tanah',5.52,5.92,.1,2.91,-.07,.06,'tanah'); p=(5.41-3.01)/3
    for i in range(3):
        for j in range(3): u=3.01+(i+.5)*p; Y=2.9-.44-j*.92; y('pj',u-.31,u+.31,Y-.31,Y+.31,.0,.07,'pijakan',.006)
    for u0,u1,Y in((0,.09,YD-.55),(5.91,6,2.95)): tambah(prisma('pagar',[(0,-.08),(Y,-.08),(Y,.77),(0,.72)],u0-3,u1-3,'cat_abu','x',B(.007)))
    # ---- badan: dinding batas dengan bibir di atas atap, dinding belakang
    for u0,u1 in((0,.12),(5.88,6)):
        Y0=3.95; tambah(prisma('batas',[(Y0,-.08),(YB,-.08),(YB,zr(YB)+.13),(Y0,zr(Y0)+.13)],u0-3,u1-3,'cat_putih','x')); c=(0,.135) if u0==0 else (5.865,6); lereng(y('tutup',*c,4.04,YB+.012,4.35+.13,4.35+.15,'logam_terang',.003))
    # kulit dinding belakang: kamar y=9,85, dapur mundur y=9,39, kamar mandi kanan. Tebal dan tepi lubang milik interior.
    w3=y('bkamar',.11,2.97,YB-.012,YB,-.08,zr(YB)-.02,'cat_putih'); lubang(w3,(1.58,2.20,.95,2.35,9.4,10.2)); w4=y('bdapur',2.96,5.89,YP-.012,YP,-.08,zr(YP)-.02,'cat_putih'); lubang(w4,(3.08,3.90,.09,2.30,9,9.8)); y('bsamping',2.958,2.97,YP-.011,YB-.001,-.08,zr(YB)-.02,'cat_putih')
    w5=y('bmandi',4.25,4.262,YP-.001,10.88,-.08,3.03,'cat_putih'); lubang(w5,(4,4.5,.09,2.15,9.50,10.20))
    y('sisi',0,.13,YB-.01,11,-.08,3.0,'cat_putih'); y('sisi',5.88,6,YB-.01,11,-.08,3.03,'cat_putih'); y('ujungb',.12,4.26,10.87,11,-.08,3.0,'cat_putih'); y('ujungb',4.26,5.89,10.88,11,-.08,3.03,'cat_putih')
    y('topi',0,.145,YB+.02,11,3.0,3.045,'cat_abu',.004); y('topi',.145,4.25,10.855,11,3.0,3.045,'cat_abu',.004)
    y('rumputb',.12,2.97,YB-.01,10.88,-.07,.03,'rumput'); y('lantaib',2.96,4.26,YP-.01,10.88,-.07,.09,'beton_carport',.006)
    n0=len(O); jendela(1.58,2.20,.95,2.35,(.5,),(.25,.5,.75),1); k('daunb',3.12,3.86,-.07,-.03 if L0 else .015,.10,2.26,'kayu_pintu',.004,2); y('daunm',4.262 if L0 else 4.235,4.30,9.54,10.16,.10,2.11,'logam_gelap',.004)
    if L0:
        kusen(3.08,3.90,.09,2.30,-.09,.015,.045,.004,2); tambah(tabung('gagang2',[(.80,YP+.03,1.1),(.68,YP+.03,1.1)],.009,'krom',6))
        for Y0,Y1,h0,h1 in((9.50,9.54,.09,2.15),(10.16,10.20,.09,2.15),(9.54,10.16,2.11,2.15)): y('ksm',4.24,4.32,Y0,Y1,h0,h1,'alu_hitam',.004)
        BL+=O[n0:]; del O[n0:]
        k('ambang',1.54,2.24,-.01,.05,.905,.948,'cat_putih',.005,1); [y('angin',4.232,4.255,Y,Y+.28,2.42,2.66,'alu_hitam',.003) for Y in(9.54,9.88)]; [y('sirip2',4.224,4.234,Y+.02,Y+.26,h,h+.02,'logam_terang') for Y in(9.54,9.88) for h in(2.47,2.53,2.59)]
    # ---- atap galvalum bergelombang, miring ke belakang, padat supaya tepinya tertutup
    n=30; g=5.76/n; T=[]
    if L0:
        for i in range(n): T+=[(.12+i*g+q*g,h) for q,h in((0,0),(.66,0),(.76,.026),(.90,.026))]
        T+=[(5.88,0),(5.88,-.03),(.12,-.03)]
    else: T=[(.12,.008),(5.88,.008),(5.88,-.03),(.12,-.03)]
    lereng(tambah(prisma('atap',[(u-3,4.35+h) for u,h in T],4.0,YB+.2,'atap_merah')))
    lereng(y('talangceruk',2.93,4.4,3.68,4.02,4.33,4.352,'logam_terang')); lereng(y('lis',.12,5.88,YB+.16,YB+.185,4.15,4.325,'cat_abu',.004)); lereng(y('plafonb',.12,5.88,YB-.02,YB+.17,4.24,4.255,'plafon'))
    if L0: lereng(y('kilap',.12,5.88,4.03,4.17,4.378,4.386,'logam_terang',.002))
    z=zr(YB+.24)-.05; r=.05
    if L0:                                        # talang setengah lingkaran + pipa turun
        s=[(YB+.24+r*math.cos(t),z+r*math.sin(t)) for t in (math.pi+math.pi*i/8 for i in range(9))]; s+=[(YB+.24+.9*r*math.cos(t),z+.9*r*math.sin(t)) for t in (2*math.pi-math.pi*i/8 for i in range(9))]
        tambah(prisma('talang',s,-2.87,2.87,'logam_terang','x')); [y('ujung',u,u+.01,YB+.19,YB+.29,z-.05,z,'logam_terang') for u in(.12,5.87)]
        tambah(tabung('pipaturun',[(-2.75,YB+.24,z-.04),(-2.75,YB+.24,z-.13),(-2.75,YB+.045,z-.32),(-2.75,YB+.045,.1)],.032,'plafon',8)); [y('klem',.205,.295,YB,YB+.08,h,h+.025,'logam_terang') for h in(.6,1.7,2.7)]
    else: y('talang',.12,5.88,YB+.185,YB+.29,z-.05,z,'logam_terang')
    # ---- atap kamar mandi
    T=[(4.19,.008),(5.99,.008),(5.99,-.02),(4.19,-.02)]
    if L0:
        n=10; g=1.8/n; T=[(4.19+i*g+q*g,h) for i in range(n) for q,h in((0,0),(.6,0),(.72,.02),(.88,.02))]+[(5.99,0),(5.99,-.02),(4.19,-.02)]
    tambah(prisma('atapm',[(u-3,3.052+h) for u,h in T],YP+.0,11,'logam_terang'))
    for o in O+PT+BL:
        for q in o.modifiers:
            if q.type=='BEVEL' and q.width>=.005: q.segments=2
    if L0: G=[satukan(q,n) for q,n in((PT,'pintu'),(GG,'pintu_gagang'),(BL,'belakang'))]
    o=satukan(O,'L0' if L0 else 'L1'); [bpy.data.objects.remove(c) for c in POT]; buang(o); return [o]+G if L0 else o
def buang(o):
    """Hapus muka yang tidak terlihat dari titik mana pun di luar kavling (sinar tidak pernah keluar kotak kavling)."""
    me=o.data; b=bmesh.new(); b.from_mesh(me); kc=[i for i,m in enumerate(me.materials) if m.name=='kaca']; bmesh.ops.dissolve_degenerate(b,dist=1e-5,edges=b.edges[:]); L0=o.name=='L0'
    if L0:                                        # buang muka dalam: ruang milik interior-azalea.glb. Bagian di atas atap dipertahankan
        F=[f for f in b.faces if all(abs(v.co.y-4.12)<.002 for v in f.verts)]; bmesh.ops.bisect_plane(b,geom=F+list({e for f in F for e in f.edges}|{v for f in F for v in f.verts}),plane_co=(0,0,4.28),plane_no=(0,0,1)); b.normal_update()
        BD=[(1,1,4.12,4.29),(1,-1,YB-.012,9),(1,-1,YP-.012,9),(1,-1,YP-.011,9),(1,-1,10.88,9),(0,1,-2.88,9),(0,-1,2.88,9),(0,-1,-.042,9),(0,1,1.262,9)]
        H=[f for f in b.faces if any(f.normal[a]*t>.99 and all(abs(v.co[a]-c)<.002 and v.co.z<zz for v in f.verts) for a,t,c,zz in BD)]; print('MUKA DALAM',len(H)); bmesh.ops.delete(b,geom=H,context='FACES')
    vs=[v.co.copy() for v in b.verts]; b.verts.index_update(); fs=[[v.index for v in f.verts] for f in b.faces if f.material_index not in kc]; n=len(vs); vs+=[V(p) for p in((-9,-9,-.075),(9,-9,-.075),(9,20,-.075),(-9,20,-.075))]; fs.append([n,n+1,n+2,n+3]); t=BVHTree.FromPolygons(vs,fs); R=random.Random(7)
    arah=[V((math.sqrt(1-h*h)*math.cos(i*2.39996),math.sqrt(1-h*h)*math.sin(i*2.39996),h)) for i in range(160) for h in [1-2*(i+.5)/160]]
    def tampak(f):
        L=[l.vert.co for l in f.loops]; T=[(L[0],L[i],L[i+1]) for i in range(1,len(L)-1)]; A=[max((q-p).cross(r-p).length,1e-9) for p,q,r in T]
        for _ in range(70 if f.calc_area()>.02 else 30):
            p,q,r=R.choices(T,A)[0]; s,w=R.random(),R.random(); s,w=(1-s,1-w) if s+w>1 else (s,w); c=p+(q-p)*s+(r-p)*w+f.normal*.0006
            if c.z<-.075: continue
            for a in R.sample(arah,80):
                if a.dot(f.normal)>.03:
                    h=t.ray_cast(c,a)
                    if L0 and a.y>0 and c.y<4.12 and .1<c.z+a.z*(4.12-c.y)/a.y<2.65 and abs(c.x+a.x*(4.12-c.y)/a.y)<2.88 and (h[0] is None or h[0].y>4.12): return True   # terlihat dari dalam ruang
                    if h[0] is None or abs(h[0].x)>3.02 or h[0].y<-.02 or h[0].y>11.02: return True
        return False
    H=[f for f in b.faces if not tampak(f)]; print('BUANG',o.name,len(H),'dari',len(b.faces)); bmesh.ops.delete(b,geom=H,context='FACES'); b.to_mesh(me); b.free()
mulai(); l1=bangun(False); l1.hide_render=True; BG=bangun(True); l0=BG[0]
# digabung hanya untuk memanggang satu peta cahaya; dipisah lagi sebelum ekspor
for i,o in enumerate(BG): a=o.data.attributes.new('bagian','INT','FACE'); a.data.foreach_set('value',[i]*len(o.data.polygons))
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in BG]; bpy.context.view_layer.objects.active=l0; bpy.ops.object.join()
for o in(l0,l1):
    o.data.calc_loop_triangles(); X=[v.co for v in o.data.vertices]; print(o.name,'segitiga',len(o.data.loop_triangles),'batas',[round(f(p[i] for p in X),3) for i in range(3) for f in(min,max)],sorted(m.name for m in o.data.materials))
    assert len(o.data.loop_triangles)<=(20000 if o==l0 else 1200) and all(abs(p.x)<=3.001 and -.001<=p.y<=11.001 for p in X)
def bukti(t=''):
    foto('azalea-depan'+t,(-.08,-6.6,1.6),(.16,3.9,1.93),28.3,(1050,1400),64); foto('azalea-kiri'+t,(-5.5,-5,2.2),(-.2,3.5,2.3),28); foto('azalea-kanan'+t,(5.5,-5,2.2),(.2,3.5,2.3),28); foto('azalea-belakang'+t,(5.5,17,9),(0,7,2.2),30); foto('azalea-kebun'+t,(-1.6,14.2,4.6),(.6,9.8,1.6),30)
def pisah():
    R=[]
    for i,n in enumerate(('L0','pintu','pintu_gagang','belakang')):
        me=l0.data.copy(); me.name=n; b=bmesh.new(); b.from_mesh(me); q=b.faces.layers.int['bagian']; bmesh.ops.delete(b,geom=[f for f in b.faces if f[q]!=i],context='FACES'); b.faces.layers.int.remove(b.faces.layers.int['bagian']); b.to_mesh(me); b.free()
        o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); R.append(o)
    l0.name='gabungan'; bpy.data.objects.remove(l0); R[0].name='L0'
    for o in R[1:3]: o.data.transform(M.Translation(-V(ENGSEL)))
    R[1].location=ENGSEL; R[2].parent=R[1]        # anak menjaga titik engsel tetap utuh saat kuantisasi gltf-transform
    return R
def bakar(o,berkas,uk):
    """Panggang dengan rumah sebelah, tetapi dinding batas (x=+-3) memakai hasil tanpa tetangga: hanya terlihat pada rumah ujung, jangan hitam."""
    p=os.path.join(HASIL,berkas); me=o.data; panggang(o,berkas,uk); A=np.load(p+'.npy'); uv=lambda:np.array([d.uv[:] for d in me.uv_layers['cahaya'].data]); u0=uv()
    panggang(o,berkas,uk,(-6,6)); C=np.load(p+'.npy'); u=uv(); assert np.abs(u-u0).max()<1e-4,'UV berubah antar panggang'
    K=np.zeros((uk,uk),bool); K2=K.copy(); me.calc_loop_triangles()
    for t in me.loop_triangles:
        W=[me.vertices[i].co for i in t.vertices]; tepi=abs(t.normal.x)>.99 and min(abs(q.x) for q in W)>2.995; cy=sum(q.y for q in W)/3
        dalam=max(q.z for q in W)<2.66 and max(abs(q.x) for q in W)<2.89 and (cy>3.963 or cy>3.9 and t.normal.y>.5) and cy<4.13   # menghadap ruang: rumah kosong gelap saat dipanggang
        if not(tepi or dalam): continue
        KK=K if tepi else K2; a,b,c=[u[l]*uk for l in t.loops]; lo=np.floor(np.min([a,b,c],0)).astype(int)-2; hi=np.ceil(np.max([a,b,c],0)).astype(int)+2; X,Y=np.meshgrid(np.arange(max(lo[0],0),min(hi[0],uk)),np.arange(max(lo[1],0),min(hi[1],uk)))
        D=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(D)<1e-9: continue
        w=[((q[0]-p_[0])*(Y+.5-p_[1])-(q[1]-p_[1])*(X+.5-p_[0]))/D for p_,q in((a,b),(b,c),(c,a))]; KK[Y,X]|=(w[0]>=0)&(w[1]>=0)&(w[2]>=0)
    for _ in range(2): K,K2=[q|np.roll(q,1,0)|np.roll(q,-1,0)|np.roll(q,1,1)|np.roll(q,-1,1) for q in(K,K2)]
    C[K2[::-1]]=np.maximum(C[K2[::-1]],.28)
    C[K[::-1]]=A[K[::-1]]; np.save(p+'.npy',C); simpan_gambar(np.clip(C,0,1)**(1/2.2),p+'.png'); webp(p+'.png',os.path.join(ASET,berkas+'.webp'),86); print('BAKAR',berkas,'dinding batas',round(float(K.mean()),3),'terang',C[K[::-1]].mean())
def deret():                                      # tiga rumah berjajar: periksa pertemuan antar kavling
    T=[bpy.data.objects.new('t',l0.data) for _ in(0,1)]; [bpy.context.scene.collection.objects.link(q) for q in T]; T[0].location.x=-6; T[1].location.x=6
    foto('azalea-deret',(-9,-8,6),(1,4,1.6),30); foto('azalea-deret-belakang',(-8,19,9),(0,7,1.5),32); [bpy.data.objects.remove(q) for q in T]
if CEPAT: bukti(); deret(); foto('azalea-roster',(1.6,1.2,1.5),(1.6,3.9,1.4),30,(1100,900)); foto('azalea-kebun',(-1.6,14.2,4.6),(.6,9.8,1.6),30); l0.hide_render=True; l1.hide_render=False; foto('azalea-L1',(-5.5,-5,2.2),(-.2,3.5,2.3),28)
else:
    l0.hide_render=True; l1.hide_render=False; bakar(l1,'azalea-L1',512); l1.hide_render=True; l0.hide_render=False; bakar(l0,'azalea-L0',1024); G=pisah(); ekspor('azalea',G+[l1]); l0=G[0]; bukti(); G[1].rotation_euler.z=math.radians(80); foto('azalea-pintu-buka',(-.9,-.6,1.6),(.7,4,1.35),24); foto('azalea-dari-dalam',(1.6,7.6,1.6),(1.1,3.9,1.4),22); G[1].rotation_euler.z=0
