# Tahap 3 tumbuhan (memanggil tahap 1 dan 2 bila arg 'atlas' atau tanpa arg): model GLB + impostor + bukti. bash blender/gpu.sh -b -P blender/tumbuhan.py -- [atlas] [model] [bukti] [kebun]
# Simpul: COLOR_0.r = keterbukaan tajuk (0 teduh penuh, 1 terbuka; cocok dengan vTeduh di web/modul/bahan.js), .g = bobot goyang angin, .b = acak per kartu untuk ragam warna.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dasar import *
import json
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['atlas','model','bukti','kebun']
def tekstur(m): subprocess.run([r'C:\Python313\python.exe',D+'/tumbuhan_tekstur.py',m],check=True,env={k:v for k,v in os.environ.items() if not k.startswith('PYTHON')})
if 'atlas' in arg: exec(open(D+'/tumbuhan_atlas.py',encoding='utf8').read(),{'__file__':D+'/tumbuhan_atlas.py','__name__':'atlas'}); tekstur('atlas')
R=np.random.default_rng(3); U=R.uniform; TEK=ASET+'/tekstur/'; PX=json.load(open(HASIL+'/kotak-daun.json'))
sat=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9); a3=lambda *p:np.array(p,float)
# meter per piksel atlas tiap petak (ukuran nyata daun)
SKALA={'jati-1':.42/256,'jati-2':.42/256,'kelapa':3.9/1536,'kecil-1':.42/256,'kecil-2':.42/256,'cemara':.27/256,'semak':.22/256,'rumput':.17/256,'bunga-1':.23/256,'bunga-2':.23/256}
LB={n:((b[2]-b[0])*SKALA[n],(b[3]-b[1])*SKALA[n]) for n,b in PX.items()}
UVK={n:(b[0]/2048,1-b[3]/2048,b[2]/2048,1-b[1]/2048) for n,b in PX.items()}   # gaya Blender: v ke atas
# petak pohon-jauh (px x,y,w,h) + bingkai meter (lebar, tinggi); 'atas' = tampak atas persegi
JAUH={'pohon-a':((0,0,640,1024),(7.5,12.0)),'pohon-b':((640,0,704,700),(9.65,9.595)),'kelapa':((1344,0,544,816),(7.4,11.1)),'cemara':((1888,0,160,448),(1.44,4.032)),
 'pohon-a-atas':((640,704,320,320),(7.5,7.5)),'pohon-b-atas':((960,704,320,320),(9.65,9.65))}
class Rakit:
    def __init__(s): s.v=[];s.n=[];s.u=[];s.c=[];s.f=[];s.m=[];s.k=0;s.pusat=[]
    def tambah(s,v,n,u,c,f,m): s.v.append(v);s.n.append(sat(n));s.u.append(u);s.c.append(c);s.f+=[tuple(int(i)+s.k for i in q) for q in f];s.m+=[m]*len(f);s.k+=len(v)
    def kartu(s,p,d,muka,petak,skala=1,normal=None,segi=4,lipat=.22,kulai=.18,goyang=(.5,1),acak=None):
        """Kartu ranting: pangkal p, arah d, sisi depan 'muka'. segi 4 = dilipat di tulang tengah, 2 = bidang puntir. normal(v)->arah bulat tajuk."""
        w,h=LB[petak]; w*=skala/2; h*=skala; d=sat(a3(*d)); x=sat(np.cross(d,muka)); z=np.cross(x,d); u0,v0,u1,v1=UVK[petak]; p=a3(*p)
        if segi==4:
            t=[(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]; f=[(0,1,4,3),(1,2,5,4)]
        else: t=[(-1,0),(1,0),(-1,1),(1,1)]; f=[(0,1,3,2)]
        k=U(-.16,.16) if segi==2 else 0
        v=np.array([p+x*w*a*(1-.06*b)+d*h*b*.97+z*(-lipat*w*abs(a)*(segi==4)-kulai*h*b*b+k*w*a*(2*b-1)) for a,b in t]); n=normal(v) if normal else np.repeat(z[None],len(v),0)
        g=np.array([[0,goyang[0]+(goyang[1]-goyang[0])*b,0] for a,b in t]); g[:,2]=U() if acak is None else acak
        if (n.mean(0)@z)<0: f=[q[::-1] for q in f]
        s.pusat.append(p+d*h*.5); s.tambah(v,n,np.array([(u0+(u1-u0)*(a+1)/2,v0+(v1-v0)*b) for a,b in t]),g,f,0)
    def pipa(s,T,r,sisi,goyang=lambda p:0,akar=0):
        T=np.array(T,float); r=np.array(r,float); d=sat(np.gradient(T,axis=0)); up=sat(np.cross(d[0],(0,1,0) if abs(d[0][1])<.9 else (1,0,0))); V_=[];N_=[];U_=[];G=[]; pj=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T,axis=0),axis=1))]; kel=max(.2,2*math.pi*r[0]); q=np.arange(sisi+1)/sisi*2*np.pi
        for i in range(len(T)):
            up=sat(up-d[i]*(up@d[i])); b=np.cross(d[i],up); n=np.outer(np.cos(q),up)+np.outer(np.sin(q),b); rr=r[i]*(1+akar*math.exp(-pj[i]/.28)*(.7+.5*np.cos(q*3+1)))[:,None] if akar else r[i]
            V_.append(T[i]+n*rr); N_.append(n); U_.append(np.c_[q/2/np.pi*kel,np.full(sisi+1,pj[i])]); G.append(np.repeat([[0,goyang(T[i]),.5]],sisi+1,0))
        w=sisi+1; s.tambah(np.concatenate(V_),np.concatenate(N_),np.concatenate(U_),np.concatenate(G),[(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(len(T)-1) for j in range(sisi)],1)
    def jadi(s,nama,jari=.35,padat=.30,mats=('daun','batang')):
        """Teduh = rata-rata halangan kartu lain ke 14 arah langit, lalu jadi mesh."""
        v=np.concatenate(s.v); n=np.concatenate(s.n); u=np.concatenate(s.u); c=np.concatenate(s.c)
        if s.pusat:
            P=np.array(s.pusat); i=np.arange(14)+.5; z=i/14; th=i*2.39996; D_=np.c_[np.cos(th)*np.sqrt(1-z*z),np.sin(th)*np.sqrt(1-z*z),z]; o=np.zeros(len(v))
            for a in range(0,len(v),400):
                q=P[None]-v[a:a+400,None]; jj=(q**2).sum(-1)
                for dd in D_: t=q@dd; o[a:a+400]+=1-np.exp(-padat*((t>jari*.6)&(jj-t*t<jari*jari)).sum(1))
            c[:,0]=1-np.clip(o/14,0,1)**1.3
        me=bpy.data.meshes.new(nama); me.from_pydata(v,[],s.f); me.polygons.foreach_set('use_smooth',[True]*len(s.f)); uv=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',u[li].astype('f').ravel())
        a=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel()); me.color_attributes.active_color=a
        pakai=[m for i,m in enumerate(mats) if i in s.m]; [me.materials.append(bahan(m)) for m in pakai]; me.polygons.foreach_set('material_index',[pakai.index(mats[m]) for m in s.m]); me.normals_split_custom_set_from_vertices(n.tolist()); me.update()
        o=bpy.data.objects.new(nama,me); bpy.context.scene.collection.objects.link(o); return o
def bahan(n):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse')
    if n=='batang':
        u=N.new('ShaderNodeUVMap'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,1.6,1); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=2.2; t.inputs['Detail'].default_value=6; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.7
        r.color_ramp.elements[0].color=(*lin((.22,.18,.14)),1); r.color_ramp.elements[1].color=(*lin((.52,.46,.38)),1); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=.02
        K(u.outputs[0],mp.inputs[0]); K(mp.outputs[0],t.inputs[0]); K(t.outputs[0],r.inputs[0]); K(r.outputs[0],d.inputs[0]); K(t.outputs[0],b.inputs['Height']); K(b.outputs[0],d.inputs['Normal']); K(d.outputs[0],o.inputs[0]); return m
    i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TEK+('daun-warna.webp' if n=='daun' else 'pohon-jauh.webp'),check_existing=True); i.image.alpha_mode='CHANNEL_PACKED'
    # potong alfa .4 seperti alphaTest di web
    p=N.new('ShaderNodeMath'); p.operation='GREATER_THAN'; p.inputs[1].default_value=.4; K(i.outputs[1],p.inputs[0]); g=N.new('ShaderNodeNewGeometry')   # Cycles memakai normal asli kartu; normal bulat hanya untuk web
    c=N.new('ShaderNodeVertexColor'); c.layer_name='Color'; e=N.new('ShaderNodeSeparateColor'); K(c.outputs[0],e.inputs[0]); h=N.new('ShaderNodeHueSaturation'); mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.485; mr.inputs[4].default_value=.512; K(e.outputs[2],mr.inputs[0]); K(mr.outputs[0],h.inputs['Hue']); mv=N.new('ShaderNodeMapRange'); mv.inputs[3].default_value=.8; mv.inputs[4].default_value=1.2; K(e.outputs[2],mv.inputs[0]); K(mv.outputs[0],h.inputs['Value']); K(i.outputs[0],h.inputs['Color'])
    t=N.new('ShaderNodeBsdfTranslucent'); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.5; y=N.new('ShaderNodeMixShader'); l=N.new('ShaderNodeBsdfTransparent')
    if n=='daun': K(g.outputs['True Normal'],d.inputs['Normal']); K(g.outputs['True Normal'],t.inputs['Normal'])
    for w in (d,t): K(h.outputs[0],w.inputs[0])
    K(d.outputs[0],x.inputs[1]); K(t.outputs[0],x.inputs[2]); K(p.outputs[0],y.inputs[0]); K(l.outputs[0],y.inputs[1]); K(x.outputs[0],y.inputs[2]); K(y.outputs[0],o.inputs[0]); return m
def tumbuh(batang,titik,langkah=.32,pengaruh=2.6,habis=.55,arah=(0,0,.12),maks=150):
    """Kolonisasi ruang: cabang mencari titik tajuk. Kembali posisi, induk, jari-jari (hukum pipa)."""
    P=[a3(*p) for p in batang]; I=[-1]+list(range(len(P)-1)); T=np.array(titik)
    for _ in range(maks):
        if not len(T): break
        Q=np.array(P); d=np.linalg.norm(T[:,None]-Q[None],axis=2); j=d.argmin(1); m=d.min(1); T_=T[m<pengaruh]; jj=j[m<pengaruh]
        if not len(T_): pengaruh*=1.4; continue
        baru=[]
        for k in np.unique(jj):
            v=sat(sat(T_[jj==k]-Q[k]).mean(0)+a3(*arah)+R.normal(0,.13,3)); q=Q[k]+v*langkah
            if np.linalg.norm(Q-q,axis=1).min()>langkah*.35: baru.append((q,k))
        if not baru: break
        for q,k in baru: P.append(q); I.append(int(k))
        Q=np.array(P); T=T[np.linalg.norm(T[:,None]-Q[None],axis=2).min(1)>habis]
    P=np.array(P); r=np.zeros(len(P)); anak=np.zeros(len(P),int)
    for i in range(len(P)-1,0,-1):
        r[i]=max(r[i],.011**2.35) if anak[i]==0 else r[i]; r[I[i]]+=r[i]; anak[I[i]]+=1
    return P,np.array(I),r**(1/2.35),anak
def cabang(k,P,I,r,rmin,sisi,rapat,goyang,akar,r0):
    f=r0/r[0]; rr=np.maximum(r*f,.01) if f<1 else np.where(r>.05,r*f,r); A=[[] for _ in P]
    for i in range(1,len(P)): A[I[i]].append(i)
    tumpuk=[(0,None)]
    while tumpuk:
        i,ind=tumpuk.pop(); rantai=[i]; 
        while A[rantai[-1]]:
            c=sorted(A[rantai[-1]],key=lambda q:-r[q]); [tumpuk.append((q,rantai[-1])) for q in c[1:]]; rantai.append(c[0])
        if rr[rantai[0]]<rmin: continue
        rantai=[q for q in rantai if rr[q]>=rmin*.6]; T=[P[q] for q in rantai]; s=[rr[q] for q in rantai]
        if ind is not None: T=[P[ind]]+T; s=[s[0]*1.15]+s
        if len(T)<2: continue
        idx=sorted(set(list(range(0,len(T),rapat))+[len(T)-1])); k.pipa([T[q] for q in idx],[s[q] for q in idx],sisi(s[0]),goyang,akar if ind is None else 0)
def gumpal(pusat,jari,n,kulit=.45):
    """Titik di gumpalan-gumpalan tajuk, condong ke kulit atas."""
    K_=[]
    for c,j in zip(pusat,jari):
        d=sat(R.normal(0,1,(n,3))); d[:,2]=np.where(d[:,2]<-.35,-d[:,2]*.6,d[:,2]); K_.append(a3(*c)+d*a3(*j)*(kulit+(1-kulit)*U(0,1,(n,1))**.5))
    return np.concatenate(K_)
def pohon(nama,tinggi,batang,pusat,jari,petak,nkartu,r0,titik,skala=1.,merunduk=.1):
    pusat=np.array(pusat,float); jari=np.array(jari,float); inti=pusat.mean(0)-(0,0,1.0); P,I,r,anak=tumbuh(batang,gumpal(pusat,jari,titik)); goy=lambda p:float(np.clip(max(0,p[2])/tinggi,0,1)**1.6*.55)
    def nrm(v):
        g=((v[:,None]-pusat[None])/jari[None]); j=(g**2).sum(-1).argmin(1); return sat(sat(v-pusat[j]+(0,0,.15))*.62+sat(v-inti)*.55+a3(0,0,.22))
    calon=np.where((np.arange(len(P))>=len(batang))&(r<.034))[0]; ujung=calon[anak[calon]==0]; H=[]
    for nt,seg,sk in ((nkartu,4,skala),(370,2,skala*1.62)):
        k=Rakit()
        if seg==4: cabang(k,P,I,r,.0145,lambda q:9 if q>.12 else 6 if q>.05 else 4 if q>.024 else 3,2,goy,.55,r0)
        else: cabang(k,P,I,r,.043,lambda q:5 if q>.12 else 3,5,goy,0,r0)
        pil=np.r_[R.permutation(ujung),R.permutation(ujung),R.permutation(calon)]; pil=pil[:nt] if len(pil)>=nt else R.choice(pil,nt)
        for i in pil:
            p=P[i]; d0=sat(p-P[I[i]]); g=(p-pusat)/jari; c=pusat[(g**2).sum(-1).argmin()]; keluar=sat(p-c+(0,0,.1)); d=sat(d0*.5+keluar*.75+R.normal(0,.5,3)-(0,0,merunduk)); m=sat(keluar*.5+(0,0,.55)+R.normal(0,.55,3)); m=m if abs(m@d)<.93 else sat(np.cross(d,R.normal(0,1,3)))
            sc=sk*U(.8,1.15); k.kartu(p-d*.28*sc,d,m,petak[R.integers(len(petak))],sc,nrm,seg,lipat=U(.1,.4),kulai=U(0,.3),goyang=(goy(p)+.1,min(1,goy(p)+.5)))
        H.append(k.jadi('L0' if seg==4 else 'L1',.45 if seg==4 else .7,.33 if seg==4 else .5))
    return H
def buat_a():
    c=[(0,0,9.9),(1.1,.5,9.0),(-1.2,.3,8.9),(.2,-1.2,8.8),(-.1,1.3,8.7)]+[(2.15*math.cos(t)*q,2.15*math.sin(t)*q,z) for t,q,z in ((.3,1,7.3),(1.5,.95,7.7),(2.6,1,7.0),(3.8,.95,7.5),(5.1,1,7.1))]+[(1.9*math.cos(t),1.9*math.sin(t),z) for t,z in ((.9,5.6),(2.2,5.2),(3.3,5.7),(4.5,5.3),(5.8,5.7))]+[(0,0,7.4)]
    j=[(1.0*U(.85,1.15),1.0*U(.85,1.15),.72*U(.9,1.15)) for _ in c]; c=[(x+U(-.35,.35),y+U(-.35,.35),z+U(-.35,.35)) for x,y,z in c]+[(1.6,-.9,4.2),(-1.4,.9,4.6)]; j+=[(.6,.6,.45)]*2; b=[(0,0,-.1)]+[(.05*math.sin(z*.8),.05*math.sin(z*.9),z) for z in np.arange(.3,3.3,.33)]; return pohon('pohon-a',11,b,c,j,['jati-1','jati-2','jati-1','jati-2','kecil-1'],1180,.17,34,.98,.38)
def buat_b():
    c=[(0,0,6.9),(1.4,.3,6.6),(-1.2,.8,6.7),(.2,-1.4,6.5),(-.9,-.9,6.8),(.6,1.4,6.4)]+[(2.75*math.cos(t),2.75*math.sin(t),z) for t,z in ((.1,5.3),(.9,5.7),(1.75,5.2),(2.5,5.6),(3.3,5.1),(4.1,5.6),(4.8,5.2),(5.6,5.6))]+[(1.9*math.cos(t),1.9*math.sin(t),z) for t,z in ((.5,4.1),(2.1,4.3),(3.6,4.0),(5.2,4.2))]
    j=[(1.15*U(.85,1.15),1.15*U(.85,1.15),.72*U(.9,1.15)) for _ in c]; b=[(0,0,-.1)]+[(.12*math.sin(z*1.1),.09*math.sin(z*1.3+1)-.07,z) for z in np.arange(.25,1.75,.3)]; c=[(x+U(-.3,.3),y+U(-.3,.3),z+U(-.25,.35)) for x,y,z in c]; return pohon('pohon-b',8,b,c,j,['kecil-1','kecil-2'],1220,.21,30,1.08,.34)
def buat_kelapa():
    H=[]; T=[(.0,0,-.1)]+[(.62*(z/8.2)**2.0,.12*math.sin(z*.35),z) for z in np.linspace(.12,8.2,15)]; T=np.array(T); pk=T[-1]; goy=lambda p:float(np.clip(p[2]/10,0,1)**2*.4)
    for lod,nf,ns,rm in ((0,34,8,2),(1,24,4,1)):
        k=Rakit(); t=T if lod==0 else T[[0,5,10,15]]; r=[.13+.12*math.exp(-max(0,p[2])/.35)-.025*p[2]/8+(.012*(i%2) if lod==0 else 0) for i,p in enumerate(t)]; k.pipa(t,r,10 if lod==0 else 6,goy)
        k.pipa([pk+(0,0,-.05),pk+(0.02,0,.35),pk+(.03,0,.8)],[.13,.10,.02],6 if lod==0 else 4,goy)
        for i in range(nf):
            q=i/(nf-1); az=i*2.39996+U(-.2,.2); e0=math.radians(82-88*q+U(-7,7)); pj=(2.6+1.15*min(1,q*3))*U(.92,1.06); tur=(1.0+1.0*q)*U(.85,1.15); s=np.linspace(0,1,ns+1); e=e0-tur*s**1.35; ds=pj/ns; hr=np.r_[0,np.cumsum(np.cos((e[1:]+e[:-1])/2)*ds)]; vz=np.r_[0,np.cumsum(np.sin((e[1:]+e[:-1])/2)*ds)]; geser=U(-.35,.35)
            sm=pk+(0,0,.12+.25*(1-q)); A=az+geser*s**2; C=sm+np.c_[np.cos(A)*hr,np.sin(A)*hr,vz]; tg=sat(np.gradient(C,axis=0)); sp=np.c_[-np.sin(A),np.cos(A),0*A]; up=np.cross(tg,sp); up*=np.sign(up[:,2:3].mean())or 1; u0,v0,u1,v1=UVK['kelapa']; w=LB['kelapa'][0]/2*1.18; acak=U(0,.45)+.5*(1-q)
            for V_t in ((-.28,-.75) if rm==2 else (-.45,)):   # dua lapis V: anak daun datar dan menjuntai
                ct,st=math.cos(V_t),math.sin(V_t); v=[];n=[];u=[];g=[]
                for a in range(ns+1):
                    for x in (-1,0,1): v.append(C[a]+sp[a]*x*w*ct+up[a]*abs(x)*w*st); n.append(sat(up[a]*.75+sat(C[a]-sm+(0,0,.3))*.35+(0,0,.35)+sp[a]*x*.35)); u.append((u0+(u1-u0)*(x+1)/2,v0+(v1-v0)*s[a])); g.append((0,.38+.62*s[a]**1.3,acak))
                k.tambah(np.array(v),np.array(n),np.array(u),np.array(g),[(a*3+b,a*3+b+1,a*3+b+4,a*3+b+3) if (np.cross(sp[a],tg[a])@up[a])>0 else (a*3+b+3,a*3+b+4,a*3+b+1,a*3+b) for a in range(ns) for b in (0,1)],0)
            k.pusat+=[p for p in C[1:]]
        if lod==0:
            for i in range(9): c=pk+(.24*math.cos(i*2.4),.24*math.sin(i*2.4),-.02-.13*(i%3)); k.pipa([c+(0,0,.15),c+(0,0,.08),c+(0,0,-.05),c+(0,0,-.13)],[.02,.1,.11,.03],6,goy)
        H.append(k.jadi('L%d'%lod,.4,.22))
    return H
def buat_cemara():
    H=[]; prof=lambda z:.50*(1-max(0,(z-.55)/2.95)**1.35)**.85*(.72+.28*min(1,z/.55)) if z<3.5 else 0
    for lod,n,sk in ((0,820,1.0),(1,250,1.75)):
        k=Rakit(); k.pipa([(0,0,-.05),(0,0,.5),(.01,0,2.9)],[.05,.04,.012],6 if lod==0 else 4,lambda p:0)
        for i in range(n):
            q=(i+.5)/n; z=.16+3.2*(1-(1-q)**.72) ; az=i*2.39996; rr=prof(z)*(1+.16*math.sin(az*3+z*5)*math.sin(z*7+az)); sc=sk**(1-.5*(z/3.5)**2)*(U(.72,1.0)-.42*(z/3.5)**1.6); h=LB['cemara'][1]*sc; el=math.radians(38+46*(z/3.5)**2.2+U(-14,14)); d=a3(math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))+R.normal(0,.12*(1-z/3.6),3); ru=max(.0,rr-h*math.cos(el)*.8); p=a3(math.cos(az)*ru,math.sin(az)*ru,min(z,3.5-h*math.sin(el)-(U(0,.45) if q<.985 else 0))-h*math.sin(el)*.12)
            m=sat(a3(math.cos(az),math.sin(az),.35)+R.normal(0,.55,3)); k.kartu(p,d,m,'cemara',sc,lambda v:sat(sat(np.c_[v[:,:2],np.full(len(v),.16)])*.9+(0,0,.3)),4 if lod==0 else 2,U(.1,.5),U(-.1,.15),(z/3.5*.4,z/3.5*.6+.2))
        H.append(k.jadi('L%d'%lod,.10*sk,.35))
    return H
def kubah(n,rx,ry,rz,petak,segi,sk,ujung=.96,bawah=.0):
    """Semak: kartu dari dalam ke luar kubah."""
    k=Rakit(); nr=lambda v:sat(v*(1/rx,1/ry,.75/rz)+(0,0,.28))
    for i in range(n):
        q=(i+.5)/n; z=bawah+(1-bawah)*q**.85; a=i*2.39996+U(-.3,.3); rr=math.sqrt(max(0,1-z*z)); d=a3(math.cos(a)*rr,math.sin(a)*rr,z); pt=petak(q); sc=sk*U(.82,1.12); h=LB[pt][1]*sc; t=d*(rx,ry,rz)*U(.86,1.04)*ujung; dr=sat(d*(1,1,.8)+(0,0,.22)+R.normal(0,.3,3)); p=t-dr*h*.92; p[2]=max(p[2],-.02); dr=sat(t-p)
        k.kartu(p,dr,sat(d+(0,0,.2)+R.normal(0,.4,3)),pt,sc,nr,segi,U(.1,.4),U(-.05,.2),(.05+.3*max(0,p[2])/rz,.3+.7*t[2]/rz))
    return k
def buat_semak(): return [kubah(n,.50,.50,.90,lambda q:'semak',s,k).jadi('L%d'%i,.12*k,.35) for i,(n,s,k) in enumerate(((98,4,1.0),(40,2,1.5)))]
def buat_bunga():
    H=[]
    for i,(n,s,k) in enumerate(((98,4,.95),(40,2,1.5))): f=lambda q:'semak' if U()>.62 else 'bunga-1'; H.append(kubah(n,.36,.36,.62,f,s,k*.95).jadi('L%d'%i,.10*k,.33))
    return H
def buat_pagar():
    H=[]
    for lod,n,s,sk in ((0,390,4,.86),(1,130,2,1.35)):
        k=Rakit()
        for i in range(n):
            x=-1+2*((i*.6180339)%1); q=(i+.5)/n; sisi=i%7; hh=LB['semak'][1]*sk*U(.8,1.1)
            if sisi<2 : t=a3(x,U(-.21,.21),.88+U(-.05,.02)); d=a3(U(-.4,.4),t[1]*1.4,1); nm=a3(0,0,1)
            else: y=1 if (i//7)%2 else -1; t=a3(x,y*U(.20,.25),.08+.72*((i*.7548777)%1)); d=a3(U(-.7,.7),y*.7,U(-.3,.7)); nm=a3(0,y,.25)
            d=sat(d); p=t-d*hh*.9; p[2]=max(p[2],-.02); d=sat(t-p); k.kartu(p,d,sat(nm+R.normal(0,.24,3)),'semak',hh/LB['semak'][1],lambda v:sat(np.c_[v[:,0]*0,v[:,1]*3.2,np.clip(v[:,2]-.45,0,1)*1.9+.28]),s,U(.1,.4),U(0,.15),(.05+.2*max(0,p[2]),.15+.4*t[2]))
        H.append(k.jadi('L%d'%lod,.12*sk,.33))
    return H
def buat_rumput():
    H=[]
    for lod,n,s in ((0,6,4),(1,2,2)):
        k=Rakit()
        for i in range(n):
            a=i*math.pi/n+U(-.2,.2)+(.3 if lod else 0); p=a3(U(-.07,.07),U(-.07,.07),-.01) if lod==0 else a3(0,0,-.01); m=a3(math.cos(a),math.sin(a),0)*(1 if i%2 else -1); k.kartu(p,sat(m*U(.0,.35)+(0,0,1)),m,'rumput',U(.88,1.08) if lod==0 else 1.05,lambda v:sat(v*(.9,.9,0)+(0,0,1)),s,U(-.25,.25),U(0,.2),(0,1))
        o=k.jadi('L%d'%lod,.06,.12); a=o.data.color_attributes['Color']
        for q,vv in zip(a.data,o.data.vertices): q.color=(min(1,.25+vv.co.z*4.5),q.color[1],q.color[2],1)
        H.append(o)
    return H
def buat_jauh(nama):
    (x,y,w,h),(lb,tg)=JAUH[nama]; k=Rakit(); u=(x+1)/2048,(x+w-1)/2048,1-(y+h-1)/1024,1-(y+1)/1024
    for s in ((1,0),(0,1)): v=np.array([(s[0]*a*lb/2,s[1]*a*lb/2,b*tg-.1) for a,b in ((-1,0),(1,0),(1,1),(-1,1))]); k.tambah(v,np.array([(s[0]*a*.45,s[1]*a*.45,.6+.5*b) for a,b in ((-1,0),(1,0),(1,1),(-1,1))]),np.array([(u[0],u[2]),(u[1],u[2]),(u[1],u[3]),(u[0],u[3])]),np.array([(.65,0,.5)]*2+[(1.,.5,.5)]*2),[(0,1,2,3)],0)
    o=k.jadi('L2',mats=('pohon_jauh','batang')); o.visible_shadow=False; return o
def ekspor_tumbuhan(nama,objs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    for i,o in enumerate(objs): o.name=o.data.name='x%d'%i
    for i,o in enumerate(objs): o.name=o.data.name='L%d'%i
    a=HASIL+'/'+nama+'.glb'; b=ASET+'/'+nama+'.glb'
    bpy.ops.export_scene.gltf(filepath=a,use_selection=True,export_format='GLB',export_yup=True,export_image_format='NONE',export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_tangents=False)
    # bukan 'optimize': dedup-nya melebur material yang isinya sama walau namanya beda (daun/batang/pohon_jauh)
    q=['cmd','/c','gltf-transform']; subprocess.run(q+['meshopt',a,b],check=True,stdout=subprocess.DEVNULL)
    T=[]
    for o in objs: o.data.calc_loop_triangles(); T.append(len(o.data.loop_triangles))
    print('EKSPOR',nama,'segitiga',T,os.path.getsize(b)//1024,'KB'); return T
def kamera(dari,ke,orto=None,lensa=35):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.lens=lensa; k=bpy.data.objects.new('c',c); s.collection.objects.link(k); k.location=dari; k.rotation_euler=(V(ke)-V(dari)).to_track_quat('-Z','Y').to_euler(); s.camera=k
    if orto: c.type='ORTHO'; c.ortho_scale=orto
def potret(o,nama):
    s=bpy.context.scene; (x,y,w,h),(lb,tg)=JAUH[nama]
    for q in s.collection.objects: q.hide_render=q is not o
    kamera(*(((0,0,40),(0,0,0)) if 'atas' in nama else ((0,-40,tg/2-.1),(0,0,tg/2-.1))),orto=max(lb,tg)); s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='Standard'; s.cycles.samples=128; s.cycles.use_denoising=False; s.cycles.transparent_max_bounces=64; s.cycles.diffuse_bounces=8; s.cycles.transmission_bounces=8; s.cycles.max_bounces=16; s.render.filepath=HASIL+'/jauh-'+nama+'.png'; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(s.render.filepath); a=np.array(im.pixels[:],'f').reshape(h,w,4)[::-1].copy(); m=(a[...,1]>a[...,0]*1.04)&(a[...,3]>.5); r=a[m][:,1]/a[m][:,1].mean(); a[m,:3]*=(.335*r**.72/np.maximum(a[m][:,1],.01))[:,None]; b_=~m&(a[...,3]>0); a[b_,:3]*=.62; a[...,:3]=np.clip(a[...,:3],0,1); JH[y:y+h,x:x+w]=a
    for q in s.collection.objects: q.hide_render=False
BUAT={'pohon-a':buat_a,'pohon-b':buat_b,'kelapa':buat_kelapa,'cemara':buat_cemara,'semak':buat_semak,'pagar-hidup':buat_pagar,'rumput':buat_rumput,'bunga':buat_bunga}
s=mulai(); SEMUA={}; JH=np.zeros((1024,2048,4),'f'); INFO={}
dunia((1,1,1),1.05)
for n,f in BUAT.items():
    SEMUA[n]=f()
    for o in SEMUA[n]: v=np.array([q.co for q in o.data.vertices]); print(n,o.name,'batas',v.min(0).round(2),v.max(0).round(2))
    if n in JAUH and 'model' in arg:
        potret(SEMUA[n][0],n)
        if n+'-atas' in JAUH: potret(SEMUA[n][0],n+'-atas')
if 'model' in arg:
    im=bpy.data.images.new('jh',2048,1024,alpha=True); im.pixels.foreach_set(JH[::-1].ravel()); im.filepath_raw=HASIL+'/pohon-jauh.png'; im.file_format='PNG'; im.save()
    tekstur('jauh')
for n in SEMUA:
    if n in JAUH: SEMUA[n].append(buat_jauh(n))
    v=np.array([q.co for q in SEMUA[n][0].data.vertices])
    if 'model' in arg: INFO[n]={'segitiga':ekspor_tumbuhan(n,SEMUA[n]),'lebar':round(float(np.ptp(v[:,:2],axis=0).max()),2),'tinggi':round(float(v[:,2].max()),2)}
if 'model' in arg:
    g=lambda b,W,H:[round(b[0]/W,5),round(b[1]/H,5),round(b[2]/W,5),round(b[3]/H,5)]
    json.dump({'catatan':{'uv':'[u0,v0,u1,v1] titik nol kiri atas gambar (flipY=false, sama dengan glTF)','warna_simpul':'r = keterbukaan tajuk (0 teduh penuh, 1 terbuka); g = bobot goyang angin (0 pangkal, 1 ujung); b = acak per kartu. Bukan warna: matikan perkalian vertexColors bawaan three.js','normal':'sudah dibulatkan ke luar tajuk; jangan dibalik di sisi belakang (hapus faceDirection)','alfa':'alphaTest 0.4 atau alphaToCoverage'},
     'daun':{'tekstur':'tekstur/daun-warna.webp','normal':'tekstur/daun-normal.webp','petak':{n:{'uv':g(b,2048,2048),'ukuran':[round(q,3) for q in LB[n]]} for n,b in PX.items()}},
     'pohon_jauh':{'tekstur':'tekstur/pohon-jauh.webp','petak':{n:{'uv':g((p[0],p[1],p[0]+p[2],p[1]+p[3]),2048,1024),'ukuran':list(m)} for n,(p,m) in JAUH.items()}},'model':INFO},open(ASET+'/tumbuhan.json','w'),indent=1)
def salin(n,l,x,y,rz=0,sk=1,z=0):
    o=bpy.data.objects.new('s',SEMUA[n][l].data); bpy.context.scene.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler[2]=rz; o.scale=(sk,)*3; o.visible_shadow=l<2; return o
def tanah(w='rumput',sembunyi=True):
    for q in SEMUA.values():
        for o in q: o.hide_render=True; 
def jepret(berkas,dari,ke,lensa,uk,sampel=96,mthr=(-.45,-.5,.74)): s.cycles.transparent_max_bounces=48; s.render.film_transparent=False; s.view_settings.view_transform='AgX'; s.view_settings.exposure=1.0; s.cycles.diffuse_bounces=8; s.cycles.transmission_bounces=8; s.cycles.max_bounces=16; s.render.image_settings.color_mode='RGB'; foto(berkas,dari,ke,lensa,uk,sampel,mthr,4.6)
tanah()
if 'bukti' in arg:
    for grup,tata,kam in (('pohon',[('pohon-a',0,-14,1),('pohon-b',0,-4,1),('kelapa',0,4.5,1),('pohon-a',1,12,1),('pohon-b',1,21,1),('kelapa',1,29,1),('pohon-a',2,36,1),('pohon-b',2,44.5,1),('kelapa',2,53,1)],((19.5,-75,7),(19.5,0,5.2),36,(2600,560))),
     ('dekat',[('pohon-a',0,-4.6,1),('pohon-b',0,4.2,1)],((0,-15,1.7),(0,0,5.4),26,(1500,1200))),
     ('kecil',[('cemara',0,-3,1),('cemara',1,-1.6,1),('cemara',2,-.3,1),('semak',0,1.1,1),('semak',1,2.3,1),('pagar-hidup',0,4.2,1),('pagar-hidup',0,6.2,1),('rumput',0,7.7,1),('rumput',0,8.1,1),('rumput',1,8.7,1),('bunga',0,9.6,1),('bunga',1,10.6,1)],((3.8,-13,1.7),(3.8,0,1.5),32,(2400,900)))):
        L=[salin(n,l,x,0,0,k) for n,l,x,k in tata]; jepret('tumbuhan-'+grup,*kam); [bpy.data.objects.remove(o) for o in L]
if 'kebun' in arg:
    R=np.random.default_rng(11); U=R.uniform; L=[]
    g=jala('g',[(-60,-10,-.03),(60,-10,-.03),(60,90,-.03),(-60,90,-.03)],[(0,1,2,3)],'rumput'); L.append(g)
    for i in range(26): L.append(salin('pohon-a pohon-b pohon-a kelapa pohon-b'.split()[i%5],0 if i<14 else 1,-24+(i%13)*4+U(-1.4,1.4),(7 if i<13 else 15)+U(-2,2.5),U(0,6.28),U(.82,1.1)))
    for i in range(40): L.append(salin('pohon-a pohon-b kelapa'.split()[i%3],2,-45+i*2.3,26+U(0,12),U(0,6.28),U(.9,1.25)))
    for x in range(-12,13,2): L.append(salin('pagar-hidup',0,x,3.2))
    for x in (-6.4,-3.2,0,3.2,6.4): L.append(salin('cemara',0,x,2.2,U(0,6),U(.8,1.0)))
    for i in range(16): L.append(salin('semak' if i%3 else 'bunga',0,U(-9,9),1.1+U(-.5,.5),U(0,6.28),U(.7,1)))
    for i in range(16000): L.append(salin('rumput',0,U(-11,11),U(-7,3.4),U(0,6.28),U(.3,.6)))
    jepret('tumbuhan-kebun',(0,-12.5,1.7),(0,4,3.6),28,(1800,1100),128)
    jepret('tumbuhan-atas',(-16,-22,24),(0,12,2),32,(1600,1000),96)
