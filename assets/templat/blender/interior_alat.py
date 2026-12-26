# Alat bentuk khusus interior: dinding berlubang satu sisi, benda empuk, kain, benda putar, tanaman, lukisan. Dipakai interior_azalea.py
import json, random
from dasar import *
import mathutils.noise as NS
random.seed(36)
# material tambahan interior: (r,g,b,kasar,logam). Ditulis juga ke web/aset/interior-material.json
BARU={
 'cat_biru':(.115,.205,.345,.75,0),'kayu_muda':(.74,.63,.47,.5,0),'kayu_abu':(.50,.43,.37,.55,0),'kain_biru':(.60,.70,.76,.95,0),'granit_terang':(.80,.80,.79,.22,0),'kain_abu':(.50,.50,.49,.95,0),
 'kain_putih':(.86,.86,.84,.95,0),'kain_krem':(.66,.59,.49,.95,0),'karpet':(.74,.71,.66,1,0),'lemari_biru':(.62,.70,.77,.45,0),'keramik':(.90,.90,.89,.15,0),
 'marmer':(.87,.87,.87,.2,0),'putih_doff':(.86,.86,.85,.5,0),'cermin':(.86,.88,.89,.04,1),'layar':(.018,.02,.024,.12,0),'daun':(.16,.31,.10,.55,0),
 'kaca_bening':(.80,.88,.90,.04,0),'kaca_asap':(.52,.48,.44,.08,0),'seni_krem':(.86,.80,.70,.8,0),'seni_jingga':(.80,.47,.24,.8,0),'seni_bata':(.50,.20,.15,.8,0),'seni_biru':(.13,.27,.34,.8,0),'seni_kabut':(.56,.64,.68,.8,0),
 'granit_gelap':(.085,.088,.095,.2,0),'nat_gelap':(.10,.10,.10,.9,0),'bata_ringan':(.71,.72,.71,.92,0),'plester':(.56,.55,.53,.92,0)}
ALFA={'kaca_bening':.10,'kaca_asap':.30}
WARNA.update(BARU); WARNA.update({'bk_'+k:v for k,v in list(WARNA.items())}); K=lambda n,x0,x1,y0,y1,z0,z1,m,b=0:kotak(n,x0,x1,y0,y1,z0,z1,m,b if b>=.003 else 0)   # tumpul di bawah 3 mm tidak terlihat di web, hanya menambah berat
def alfa():
    for m in bpy.data.materials:
        a=ALFA.get(m.name.replace('bk_',''))
        if a: m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=a
def muka(n,titik,arah,m):
    """Bidang datar dengan arah muka yang ditentukan."""
    P=[V(p) for p in titik]; nn=(P[1]-P[0]).cross(P[2]-P[1]); return jala(n,P if nn.dot(V(arah))>0 else P[::-1],[tuple(range(len(P)))],m)
def dinding(sb,p0,p1,a0,a1,z0,z1,lubang=(),m0=None,m1=None,mr='cat_putih',plint=.08,potong=()):
    """Dinding tegak lurus sumbu sb, dari p0 ke p1. m0/m1 = material muka di p0 / p1 (None = tidak dibuat). lubang: (a,b,bawah,atas)."""
    q=(lambda p,a,z:(p,a,z)) if sb=='x' else (lambda p,a,z:(a,p,z)); O=[]
    A=sorted({a0,a1,*(x for l in lubang for x in l[:2] if a0<x<a1)}); Z=sorted({z0,z1,*(x for l in lubang for x in l[2:] if z0<x<z1)})
    for p,m,s in((p0,m0,-1),(p1,m1,1)):
        if not m: continue
        v={}; f=[]
        for i in range(len(A)-1):
            for j in range(len(Z)-1):
                c,d=(A[i]+A[i+1])/2,(Z[j]+Z[j+1])/2
                if any(l[0]<c<l[1] and l[2]<d<l[3] for l in lubang): continue
                g=[v.setdefault(k,len(v)) for k in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]; f.append(g if (sb=='y')==(s<0) else g[::-1])
        O.append(jala('dinding',[q(p,A[i],Z[j]) for i,j in v],f,m))
        if plint:   # plint granit, terputus di pintu
            r=sorted([l[:2] for l in lubang if l[2]<=z0+.02]+list(potong)); t=a0
            for b,c in r+[(a1,a1)]:
                if b-t>.02: k=sorted((p,p+s*.010)); O.append(K('plint',*k,t,b,z0,z0+plint,'granit') if sb=='x' else K('plint',t,b,*k,z0,z0+plint,'granit'))
                t=max(t,c)
    if mr:
        for a,b,c,d in lubang:
            c=max(c,z0)
            for P,n in(([(a,c),(a,d)],(1,0)),([(b,c),(b,d)],(-1,0)),([(a,d),(b,d)],(0,-1)),([(a,c),(b,c)],(0,1))):
                if n==(0,1) and c<=z0: continue
                ar=q(0,n[0],n[1]); O.append(muka('tebal',[q(p0,*P[0]),q(p1,*P[0]),q(p1,*P[1]),q(p0,*P[1])],ar,mr))
    return O
def _tepi(a,b,r,n):
    L=[a,a+r*.586,a+r]; I=[a+r+(b-a-2*r)*i/(n+1) for i in range(1,n+1)]; return L+I+[b-r,b-r*.586,b]
def empuk(n,x0,x1,y0,y1,z0,z1,r,m,seg=(1,1,1),bentuk=None):
    """Kotak bertepi bulat dan halus. bentuk(p,u) menggeser titik; u = posisi -1..1 pada kotak."""
    lo,hi=V((x0,y0,z0)),V((x1,y1,z1)); r=min(r,*[(hi[i]-lo[i])*.499 for i in range(3)]); G=[_tepi(lo[i],hi[i],r,seg[i]) for i in range(3)]; b=bmesh.new(); T={}
    def ttk(k):
        if k not in T:
            p=V([G[i][k[i]] for i in range(3)]); c=V([min(max(p[i],lo[i]+r),hi[i]-r) for i in range(3)]); d=p-c
            if d.length>1e-9: p=c+d.normalized()*r
            if bentuk: p=V(bentuk(p,V([2*(p[i]-lo[i])/(hi[i]-lo[i])-1 for i in range(3)])))
            T[k]=b.verts.new(p)
        return T[k]
    for a in range(3):
        u,w=[i for i in range(3) if i!=a]
        for e in(0,len(G[a])-1):
            for i in range(len(G[u])-1):
                for j in range(len(G[w])-1):
                    q=[]
                    for s,t in((0,0),(1,0),(1,1),(0,1)): k=[0]*3; k[a]=e; k[u]=i+s; k[w]=j+t; q.append(ttk(tuple(k)))
                    b.faces.new(q)
    bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new(n); b.to_mesh(me); b.free(); return benda(n,me,m,True)
def bantal(n,p,w,h,t,m,rot=(0,0,0),k=9):
    """Bantal berpusat di p: lebar w, tinggi h, tebal t, sudut runcing."""
    v=[]; f=[]
    for s in(1,-1):
        for i in range(k):
            for j in range(k):
                a,b=2*i/(k-1)-1,2*j/(k-1)-1; g=max(0,(1-a*a)*(1-b*b))**.42; c=1-.07*(1-abs(a*b))*(abs(a)**4+abs(b)**4)
                v.append((a*w/2*c,b*h/2*c,s*(t/2*g+.004)+.010*g*NS.noise(V((a*2.1+p[0]*7,b*2.1,s+p[1]*5)))))
    I=lambda s,i,j:s*k*k+i*k+j
    for i in range(k-1):
        for j in range(k-1): f+=[(I(0,i,j),I(0,i+1,j),I(0,i+1,j+1),I(0,i,j+1)),(I(1,i,j),I(1,i,j+1),I(1,i+1,j+1),I(1,i+1,j))]
    R=[(i,0) for i in range(k)]+[(k-1,j) for j in range(1,k)]+[(i,k-1) for i in range(k-2,-1,-1)]+[(0,j) for j in range(k-2,0,-1)]
    f+=[(I(0,*R[i]),I(1,*R[i]),I(1,*R[(i+1)%len(R)]),I(0,*R[(i+1)%len(R)])) for i in range(len(R))]
    o=jala(n,v,f,m,True); o.location=p; o.rotation_euler=[math.radians(a) for a in rot]; return o
def kain(n,x0,x1,y0,y1,zt,jatuh,m,nx=30,ny=26,lipat=.012,sisi=(1,1,1,0),skala=3.2,benih=0,tebal=.02,miring=0):
    """Kain terhampar di atas kasur (x0..x1,y0..y1), jatuh di sisi (x0,x1,y0,y1) sejauh jatuh m, berkerut. miring = geser y sepanjang x."""
    L=jatuh; X=np.linspace(x0-L*sisi[0],x1+L*sisi[1],nx); Y=np.linspace(y0-L*sisi[2],y1+L*sisi[3],ny); r=.05; v=[]
    def lengkung(s): # s = jarak lewat tepi; hasil (maju, turun)
        if s<=-r: return s,0
        a=min((s+r)/r,math.pi/2) if s+r<r*math.pi/2 else math.pi/2; sisa=max(0,s+r-r*math.pi/2); return -r+r*math.sin(a)+.10*sisa, r*(1-math.cos(a))+sisa
    for y in Y:
        for x in X:
            dx,tx=lengkung(x-x1) if x>(x0+x1)/2 else lengkung(x0-x); xx=x1+dx if x>(x0+x1)/2 else x0-dx
            dy,ty=lengkung(y0-y) if y<(y0+y1)/2 else lengkung(y-y1); yy=y0-dy if y<(y0+y1)/2 else y1+dy; t=max(tx,ty)
            p=V((x*skala*.55+benih,y*skala*1.5+benih,0)); w=abs(NS.noise(p))*1.6+.6*NS.noise(p*2.3)
            gel=lipat*w; ker=.5*lipat*abs(math.sin((x+y)*12+4*NS.noise(p)))*min(1,t/.12)
            v.append((xx+(ker*3 if tx>.05 else 0)*(1 if x>x0 else -1),yy+miring*(x-x0)+(ker*3 if ty>.05 else 0),zt+tebal-t+gel*(1 if t<.05 else .3)))
    f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]; return jala(n,v,f,m,True)
def putar(n,prof,p,m,sisi=18,halus=True,bawah=False):
    k=len(prof); v=[(p[0]+r*math.cos(2*math.pi*j/sisi),p[1]+r*math.sin(2*math.pi*j/sisi),p[2]+z) for j in range(sisi) for r,z in prof]
    f=[(j*k+i,((j+1)%sisi)*k+i,((j+1)%sisi)*k+i+1,j*k+i+1) for j in range(sisi) for i in range(k-1)]; o=jala(n,v,f,m,halus)
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-6); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if (prof[0][0]==0)!=(prof[-1][0]==0) and (sum(f.normal.z*f.calc_area() for f in b.faces)>0)==bawah: bmesh.ops.reverse_faces(b,faces=b.faces) # cakram terbuka: arahkan ke atas, atau ke bawah untuk lampu
    b.to_mesh(o.data); b.free(); return o
def silinder(n,p,r,h,m,sisi=16,b=.004): return putar(n,[(0,0),(r-b,0),(r,b),(r,h-b),(r-b,h),(0,h)],p,m,sisi,False)
def tanaman(p,tinggi,sebar,pot=True,kepala=3,helai=20,rp=.15,hp=.36):
    """Drasena dalam pot putih seperti acuan: beberapa batang, tiap ujung berdaun pita melengkung."""
    O=[]; x,y,z=p
    if pot: O+=[putar('pot',[(0,0),(rp*.72,0),(rp*.95,hp*.3),(rp,hp*.62),(rp*.86,hp),(rp*.76,hp),(rp*.74,hp-.03),(0,hp-.03)],p,'putih_doff',20),putar('tanahpot',[(0,hp-.026),(rp*.75,hp-.026)],p,'tanah',12,False)]
    for h in range(kepala):
        q=h*2.4+x*9; t=tinggi*(1-.17*h); U=V((x+.055*math.cos(q)*h,y+.055*math.sin(q)*h,z+t*.70)); O.append(tabung('batang',[(x+.02*math.cos(q),y+.02*math.sin(q),z+(hp-.04 if pot else 0)),tuple(V((x,y,z+t*.5)).lerp(U,.5)),tuple(U)],.012,'kayu_abu',6)); v=[]; f=[]
        for i in range(helai):
            e=i/helai; a=i*2.399+h; el=math.radians(82-88*e+random.uniform(-7,7)); L=sebar*random.uniform(.8,1.12)*(.75+.35*math.sin(math.pi*e)); w=.017*random.uniform(.85,1.2); d=V((math.cos(a),math.sin(a),0)); s=V((-d.y,d.x,0)); pos=U+V((0,0,.05*(1-e))); n0=len(v)
            for j,lb in enumerate((.45,1,.8,.05)):
                v+=[pos-s*w*lb+V((0,0,.25*w*lb)),pos+s*w*lb+V((0,0,.25*w*lb))]; pos=pos+(d*math.cos(el)+V((0,0,math.sin(el))))*L/3; el-=math.radians(26+14*e)
            f+=[(n0+2*j,n0+2*j+1,n0+2*j+3,n0+2*j+2) for j in range(3)]
        O.append(jala('daun',v,f,'daun',True))
    return O
def lukisan(ke,w,h,jenis,bingkai='alu_hitam'):
    """ke(u,v,d): titik di dinding; u,v dari pusat, d keluar dinding."""
    def bid(P,d,m): Q=[V(ke(u,v,d)) for u,v in P]; return muka('seni',Q,V(ke(0,0,1))-V(ke(0,0,0)),m)
    def kot(u0,u1,v0,v1,d,m):
        c=[ke(u,v,k) for u in(u0,u1) for v in(v0,v1) for k in(0,d)]; lo=[min(p[i] for p in c) for i in range(3)]; hi=[max(p[i] for p in c) for i in range(3)]; return K('bingkai',lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],m)
    a,b=w/2,h/2; O=[kot(-a,a,-b,b,.018,bingkai)]; a-=.012; b-=.012; at='seni_krem' if jenis!='malam' else 'seni_biru'
    if jenis=='kabut': at='seni_krem'
    O.append(bid([(-a,-b),(a,-b),(a,b),(-a,b)],.0185,at)); bukit=lambda y0,am,fa,fr:[(-a,-b)]+[(a*(2*i/10-1),y0+am*math.sin(fr*i/10*math.pi+fa)) for i in range(11)][::1]+[(a,-b)]
    if jenis!='kabut': r=.30*a*1.25; O.append(bid([(a*.35*(1 if jenis=='siang' else -1)+r*math.cos(t),b*.52+r*math.sin(t)) for t in np.linspace(0,2*math.pi,20,endpoint=False)],.0190,'seni_jingga' if jenis=='siang' else 'seni_krem'))
    for i,(y,am,fa,fr,m) in enumerate(((-.12*b,.10*b,.6,1.6,'seni_jingga'),(-.42*b,.09*b,2.2,1.9,'seni_kabut'),(-.62*b,.08*b,.2,1.5,'seni_jingga'),(-.80*b,.06*b,1.5,2,'seni_bata')) if jenis!='kabut' else ((.10*b,.16*b,random.random()*6,1.7,'seni_kabut'),(-.35*b,.13*b,random.random()*6,2.3,'seni_biru'))):
        O.append(bid(bukit(y,am,fa,fr)[::-1],.0195+.0005*i,m))
    return O
def kusen(sb,p0,p1,a0,a1,z0,z1,t=.045,bawah=True,m='alu_hitam'):
    q=(lambda a,b,c,d:K('kusen',p0,p1,a,b,c,d,m,.003)) if sb=='x' else (lambda a,b,c,d:K('kusen',a,b,p0,p1,c,d,m,.003))
    return [q(a0,a0+t,z0,z1),q(a1-t,a1,z0,z1),q(a0+t,a1-t,z1-t,z1)]+([q(a0+t,a1-t,z0,z0+t)] if bawah else [])
def jendela(sb,p0,p1,a0,a1,z0,z1,kol,bar,aw=''):
    O=kusen(sb,p0,p1,a0,a1,z0,z1,m=aw+'alu_hitam'); p=(p0+p1)/2; q=(lambda k,a,b,c,d,m:K('jendela',p-k,p+k,a,b,c,d,aw+m)) if sb=='x' else (lambda k,a,b,c,d,m:K('jendela',a,b,p-k,p+k,c,d,aw+m)); a,b,c,d=a0+.045,a1-.045,z0+.045,z1-.045
    O+=[q(.010,a+(b-a)*i/kol-.009,a+(b-a)*i/kol+.009,c,d,'alu_hitam') for i in range(1,kol)]+[q(.0095,a,b,c+(d-c)*i/bar-.009,c+(d-c)*i/bar+.009,'alu_hitam') for i in range(1,bar)]
    P=[(a,c),(b,c),(b,d),(a,d)]; O.append(muka('kaca',[(p,u,w) if sb=='x' else (u,p,w) for u,w in P],(1,0,0) if sb=='x' else (0,1,0),aw+'kaca_bening')); return O
def daunpintu(engsel,lebar,z0,z1,sudut,gaya='kamar',sisi=1,aw=''):
    """Daun pintu dari engsel, terbentang ke sudut (derajat, 0 = +x). sisi: arah tebal."""
    t=.038; O=[]; k=lambda a,b,c,d,m,e=0,bv=0:O.append(K('daunpintu',a,b,-t/2-e,t/2+e,c,d,aw+m,bv))
    if gaya=='kamar': # kayu muda, lajur cokelat abu, dua garis hitam: seperti acuan
        g=lebar*.72; h=z1-z0; y=[z0+.004,z0+h*.46,z0+h*.60,z1-.003]
        k(0,lebar,y[0],y[3],'nat_gelap')
        for a,b,m in((.0,g-.002,'kayu_muda'),(g+.002,lebar,'kayu_abu')): k(a,b,y[0],y[1]-.007,m,.003); k(a,b,y[2]+.007,y[3],m,.003)
        k(0,lebar,y[1]+.007,y[2]-.007,'kayu_muda',.003); x=lebar-.06; zg=(y[1]+y[2])/2
        for s in(1,-1):
            O.append(K('gagang',x-.022,x+.022,*sorted((s*(t/2+.003),s*(t/2+.010))),zg-.022,zg+.022,aw+'alu_hitam',.002)); O.append(K('gagang',x-.022,x+.022,*sorted((s*(t/2+.003),s*(t/2+.010))),zg-.085,zg-.045,aw+'alu_hitam',.002)); O.append(K('gagang',x-.125,x+.010,*sorted((s*(t/2+.035),s*(t/2+.050))),zg-.008,zg+.008,aw+'alu_hitam',.003)); O.append(K('gagang',x-.008,x+.008,*sorted((s*(t/2+.009),s*(t/2+.036))),zg-.008,zg+.008,aw+'alu_hitam'))
    elif gaya=='depan':
        k(0,lebar,z0+.004,z1-.003,'alu_hitam'); k(.03,lebar-.25,z0+.02,z1-.02,'kayu_pintu',.004); 
        for s in(1,-1):
            O.append(K('gagang',lebar-.13,lebar-.10,*sorted((s*(t/2+.035),s*(t/2+.055))),z0+.55,z0+1.75,aw+'logam_terang',.004))
            for zz in(.70,1.60): O.append(K('gagang',lebar-.122,lebar-.108,*sorted((s*t/2,s*(t/2+.036))),z0+zz-.01,z0+zz+.01,aw+'logam_terang'))
    else: # pvc kamar mandi
        k(0,lebar,z0+.004,z1-.003,'putih_doff',0,.003); k(.09,lebar-.09,z0+.14,z0+.85,'putih_doff',.005,.004); k(.09,lebar-.09,z0+1.0,z1-.14,'putih_doff',.005,.004)
        for s in(1,-1): O.append(putar('gagang',[(0,0),(.012,0),(.012,.03),(.026,.036),(.026,.058),(.012,.068),(0,.068)],(0,0,0),aw+'logam_terang',12)); O[-1].rotation_euler=(-s*math.pi/2,0,0); O[-1].location=(lebar-.055,s*t/2,z0+1.0)
    c=M.Translation(V((engsel[0],engsel[1],0)))@M.Rotation(math.radians(sudut),4,'Z')
    for o in O: bpy.context.view_layer.update(); o.matrix_world=c@o.matrix_world
    return O
def laci(x0,x1,y0,y1,z0,z1,m,kolom=1,baris=1,muka_='-y',celah=.004,tebal=.018):
    """Muka laci/pintu lemari: panel bertepi di depan badan. muka_: arah hadap."""
    O=[]; a0,a1=(x0,x1) if muka_[1]=='y' else (y0,y1); s=-1 if muka_[0]=='-' else 1; p={'-y':y0,'+y':y1,'-x':x0,'+x':x1}[muka_]
    for i in range(kolom):
        for j in range(baris):
            a=a0+(a1-a0)*i/kolom+celah/2; b=a0+(a1-a0)*(i+1)/kolom-celah/2; c=z0+(z1-z0)*j/baris+celah/2; d=z0+(z1-z0)*(j+1)/baris-celah/2; mm=m[(i+j*kolom)%len(m)] if isinstance(m,(list,tuple)) else m; k=sorted((p,p+s*tebal))
            O.append(K('laci',a,b,*k,c,d,mm,.0025) if muka_[1]=='y' else K('laci',*k,a,b,c,d,mm,.0025))
    return O
def ubin(sb,p,s,a0,a1,z0,z1,w,h,m='keramik',nat='kanstin',d=.0045,g=.0015):
    """Bidang ubin: petak dan nat sebidang dalam satu jala, jadi satu pulau peta cahaya (nat tidak menghitam). sb x/y = dinding, z = lantai."""
    q={'x':lambda a,z:(p+s*d,a,z),'y':lambda a,z:(a,p+s*d,z),'z':lambda a,z:(a,z,p+s*d)}[sb]
    def bagi(a,b,w): n=math.ceil((b-a)/w-.02); return sorted({a,b,*(a+i*w+e for i in range(1,n) for e in(-g,g))})
    A,Z=bagi(a0,a1,w),bagi(z0,z1,h); balik=(V(q(a1,z0))-V(q(a0,z0))).cross(V(q(a1,z1))-V(q(a1,z0))).dot(V([s*(k==sb) for k in 'xyz']))<0
    n=len(A); f=[]; mi=[]
    for j in range(len(Z)-1):
        for i in range(n-1): t=(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i); f.append(t[::-1] if balik else t); mi.append(int(A[i+1]-A[i]<2.5*g or Z[j+1]-Z[j]<2.5*g))
    o=jala('ubin',[q(a,z) for z in Z for a in A],f,m); o.data.materials.append(mat(nat)); o.data.polygons.foreach_set('material_index',mi); return o
