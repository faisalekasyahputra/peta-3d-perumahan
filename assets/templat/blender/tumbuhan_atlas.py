# Tahap 1 tumbuhan: susun ranting berdaun 3D di kisi 8x8 sel lalu render orto jadi warna+alfa dan normal.
# Lalu: python blender/tumbuhan_tekstur.py (pelebaran tepi + webp), lalu tumbuhan.py (model).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dasar import *
from tumbuhan_petak import PETAK
R=np.random.default_rng(7); U=R.uniform
VV=[];FF=[];CC=[];nv=0; Z=0.
L3=lambda *c:np.array(lin(c))
HIJAU=[L3(.38,.49,.23),L3(.32,.44,.21),L3(.44,.53,.24),L3(.29,.41,.21)]; URAT=L3(.62,.67,.42); KUNING=L3(.56,.55,.22); COKLAT=L3(.36,.27,.17); MUDA=L3(.52,.61,.27)
def hijau(var=.13,muda=0.):
    c=HIJAU[R.integers(4)]*(1-muda)+MUDA*muda; c=c*(1+R.normal(0,var)); return c+(KUNING-c)*(U(.2,.55) if U()<.05 else U(0,.07))
def grid(P,C):
    global nv
    a,b=P.shape[:2]; i=np.arange(a*b).reshape(a,b)+nv; VV.append(P.reshape(-1,3)); CC.append(np.clip(C,0.003,.9).reshape(-1,3)); FF.append(np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)); nv+=a*b
def daun(p,arah,pj,lb,c,z=0,lipat=.25,kulai=.25,guling=0,angkat=0,urat=9,na=30,nb=13,puncak=.8,runcing=.75,belok=0,kerut=.012,nada=1.):
    """Daun lonjong: arah radian di bidang petak, lipat sepanjang tulang tengah, kulai di ujung, guling pada sumbu, urat samping."""
    s=np.linspace(0,1,na)[:,None]; t=np.linspace(-1,1,nb)[None,:]
    w=lb*np.sin(np.pi*np.clip(s,1e-4,.9999)**puncak)**runcing*np.where(s>.8,1-.5*((s-.8)/.2)**2,1); w=np.maximum(w,.0008)
    y=t*w*(1+.05*np.sin(s*23+p[0]*9)); zz=lipat*np.abs(y)-kulai*pj*s**2+angkat*pj*s
    f=s*urat-np.abs(t)*1.1+.5; g=np.abs(f-np.round(f)); zz=zz+kerut*pj*np.cos(2*np.pi*f)*(1-np.abs(t))*(np.abs(t)>.05)
    x=pj*s*np.ones_like(t); a=belok*s; cg,sg=math.cos(guling),math.sin(guling); y,zz=y*cg-zz*sg*.6,y*sg+zz*cg
    h=arah+a; X=p[0]+x*np.cos(h)-y*np.sin(h); Y=p[1]+x*np.sin(h)+y*np.cos(h)
    C=np.broadcast_to(c,(na,nb,3)).copy()*nada; v=np.exp(-(np.abs(t)*w/(.012*pj+.0025))**2)*(1-.5*s)+.62*np.exp(-(g/.075)**2)*(1-.55*np.abs(t))
    C=C+(URAT*nada-C)*np.clip(v,0,1)[...,None]*.68
    bercak=(.5+.5*np.sin(X*17+p[1]*31)*np.cos(Y*13+p[0]*17)); C*=(1+.16*(bercak-.5))[...,None]
    tepi=np.clip((np.abs(t)-.86)/.14,0,1)*.25+np.clip((s-.93)/.07,0,1)*.35*(U()<.5); C=C+(KUNING*.8-C)*tepi[...,None]*.6
    grid(np.stack([X,Y,zz+z],-1),C)
def helai(p,arah,pj,lb,c,z=0,belok=0,n=10,kulai=0,guling=.3,nada=1.,c2=None):
    """Helai sempit (rumput, anak daun kelapa, jarum)."""
    s=np.linspace(0,1,n)[:,None]; t=np.array([[-1,0,1.]]); w=lb*(np.minimum(1,s*9+.3))*(1-s**2.2)+.0006; h=arah+belok*s**1.4
    d=pj/(n-1); x=np.cumsum(np.r_[[[0]],np.cos(h[:-1])*d],0)+p[0]; y=np.cumsum(np.r_[[[0]],np.sin(h[:-1])*d],0)+p[1]
    X=x-np.sin(h)*t*w; Y=y+np.cos(h)*t*w; zz=z-kulai*s**2*pj+w*(guling*t+.5*np.abs(t))
    C=np.broadcast_to(c,(n,3,3)).copy()*nada; C=C*np.array([.92,1.25,1.0])[None,:,None]
    if c2 is not None: C=C+(c2-C)*np.clip((s-.72)/.28,0,1)[...,None]*.8
    grid(np.stack([X,Y,zz],-1),C)
def tangkai(P,r0,r1,c,z=0):
    P=np.array(P,float); n=len(P); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; r=np.linspace(r0,r1,n)[:,None]; q=np.linspace(0,np.pi,6)[None,:]
    X=P[:,:1]-d[:,1:2]*np.cos(q)*r; Y=P[:,1:2]+d[:,:1]*np.cos(q)*r; grid(np.stack([X,Y,z+np.sin(q)*r],-1)[:,::-1],np.broadcast_to(c,(n,6,3)))
def lengkung(p,arah,pj,belok,n=16):
    P=[np.array(p,float)]
    for i in range(n-1): h=arah+belok*(i/(n-1)); P.append(P[-1]+np.array([math.cos(h),math.sin(h)])*pj/(n-1))
    return np.array(P)
at=lambda P,s:P[min(int(s*(len(P)-1)),len(P)-1)]
def arah(P,s): i=min(int(s*(len(P)-1)),len(P)-2); d=P[i+1]-P[i]; return math.atan2(d[1],d[0])
def jati(x,y,w,h,balik=1):
    # daun jati/mahoni lebar berhadapan; cabang samping dulu (lebih bawah dan gelap), lalu ujung
    b=(x+w/2,y+.03); U0=lengkung(b,math.pi/2+.12*balik,2.35,-.25*balik); tangkai(U0,.035,.012,COKLAT,0)
    cab=[(.12,1,1.12),(.2,-1,1.15),(.36,1,1.12),(.44,-1,1.08),(.6,1,.8),(.66,-1,.8)]
    for k,(s,sd,pj) in enumerate(cab):
        sd*=balik; a=arah(U0,s)-sd*U(.72,.95); P=lengkung(at(U0,s),a,pj,sd*U(.15,.45)); tangkai(P,.02,.008,COKLAT,.02+k*.02)
        for i,q in enumerate(np.linspace(.3,1,4)):
            for sg in (-1,1):
                l=U(.5,.68)*(1.02-.2*q); daun(at(P,q),arah(P,q)+sg*U(.6,1.05)*(1.15-.55*q),l,l*U(.21,.27),hijau(),.05+k*.06+i*.03,lipat=U(.1,.5),kulai=U(.1,.5),guling=sg*U(-.2,.6),belok=-sg*U(0,.4),nada=U(.78,.98))
        [daun(at(P,1),arah(P,1)+b,.52,.125,hijau(muda=.2),.2+k*.06,guling=U(-.3,.3)) for b in (-.7,.65,0)]
    for i,q in enumerate(np.linspace(.3,1,6)):
        for sg in (-1,1):
            l=U(.62,.78)*(1.05-.28*q); daun(at(U0,q),arah(U0,q)+sg*(1.25-.65*q)*U(.85,1.1),l,l*U(.21,.28),hijau(muda=.25*q),.5+i*.07,lipat=U(.1,.5),kulai=U(.1,.4),guling=sg*U(-.2,.5),belok=-sg*U(0,.35),nada=U(.92,1.08))
    for a in (-1.15,1.05,-.45,.4,0): daun(at(U0,1),arah(U0,1)+a,U(.42,.56),.115,hijau(muda=.45),1.0,guling=U(-.3,.3))
def kecil(x,y,w,h,balik=1,pjd=.27,n=13):
    # daun kecil rapat berseling, untuk pohon rindang
    U0=lengkung((x+w/2,y+.03),math.pi/2-.1*balik,2.5,.22*balik); tangkai(U0,.028,.008,COKLAT,0)
    for k in range(n):
        s=.1+.86*k/(n-1); sd=(1 if k%2 else -1)*balik; P=lengkung(at(U0,s),arah(U0,s)-sd*U(.65,1.0),1.28*(1-.62*s**1.6)*U(.88,1.1),sd*U(-.1,.5)); z=.03+.04*k; tangkai(P,.012,.004,COKLAT*1.2,z)
        m=int(5+5*(1-s))
        for i in range(m):
            q=.16+.84*i/(m-1)
            for sg in (-1,1): l=pjd*U(.8,1.2); daun(at(P,q),arah(P,q)+sg*U(.45,1.1),l,l*U(.22,.31),hijau(.16,.35*q*(U()<.5)),z+.02+U(0,.09),na=14,nb=9,urat=6,lipat=U(.1,.5),kulai=U(0,.4),guling=U(-.6,.6),belok=-sg*U(0,.4),nada=U(.72,1.08))
        daun(at(P,1),arah(P,1),pjd*1.1,pjd*.28,hijau(muda=.4),z+.12,na=14,nb=9,urat=6)
    for a in (-.5,0,.5): daun(at(U0,1),arah(U0,1)+a,pjd,pjd*.28,hijau(muda=.5),.8,na=14,nb=9)
def kelapa(x,y,w,h):
    U0=lengkung((x+w/2,y+.02),math.pi/2,h-.75,0,60); c0=L3(.52,.52,.25); 
    for sg in (-1,1):
        for i in range(92):
            q=.10+.90*i/91; l=(1.2*math.sin(math.pi*min(1,.12+q*.80))**.6)*U(.9,1.06); l=max(l,.3); a=1.02-.62*q+U(-.09,.09); c=hijau(.12,.12)
            helai(at(U0,q)+(0,U(0,.03)),math.pi/2+sg*a,min(l,.93/max(math.sin(a),.3)),.021,c,z=U(0,.12),belok=sg*U(-.15,.22),n=14,kulai=U(0,.3),guling=U(-.7,.7),nada=U(.78,1.12),c2=KUNING*.75 if U()<.22 else None)
    tangkai(U0,.05,.008,c0,.13)
def cemara(x,y,w,h):
    # kipas cemara: cabang bertingkat dengan jarum pendek rapat
    U0=lengkung((x+w/2,y+.02),math.pi/2,1.72,.06,24); tangkai(U0,.016,.005,COKLAT,0); G=[L3(.33,.42,.20),L3(.38,.47,.21),L3(.27,.36,.18)]
    def jarum(P,z,m,lj):
        for i in range(m):
            q=i/(m-1); 
            for sg in (-1,0,1): helai(at(P,q)+U(-.006,.006,2),arah(P,q)+sg*U(.3,.75),lj*U(.8,1.25)*(1-.3*q),.0085,G[R.integers(3)]*(1+.45*q)*U(.75,1.15),z+U(0,.05),n=5,belok=-sg*.3)
    for k in range(17):
        s=.05+.93*k/16; sd=1 if k%2 else -1; P=lengkung(at(U0,s),arah(U0,s)-sd*U(.55,.8),.98*(1-.72*s**1.3)*U(.85,1.08),sd*U(.1,.5),14); jarum(P,.05+.02*k,int(24*(1-.5*s)),.105)
        for j in range(5):
            q=.2+.7*j/4; s2=1 if j%2 else -1; Q=lengkung(at(P,q),arah(P,q)-s2*U(.5,.8),.36*(1-.5*q)*U(.8,1.1),s2*.3,8); jarum(Q,.08+.02*k,11,.09)
    jarum(U0,.45,40,.1)
def semak(x,y,w,h):
    for k,(dx,a,pj) in enumerate([(-.12,.62,1.25),(.12,-.62,1.25),(-.08,.34,1.6),(.08,-.34,1.55),(0,.05,1.72)]):
        P=lengkung((x+w/2+dx,y+.03),math.pi/2+a,pj,-a*.55); z=.1*k; tangkai(P,.016,.006,COKLAT,z)
        for i in range(10):
            q=.12+.88*i/9
            for sg in (-1,1): l=U(.27,.37)*(1.05-.25*q); daun(at(P,q),arah(P,q)+sg*U(.5,1.15),l,l*U(.23,.31),hijau(.14,.4*q),z+.05+U(0,.08),na=18,nb=9,urat=7,guling=U(-.6,.6),lipat=U(.1,.5),kulai=U(0,.4),nada=U(.6,.95))
        daun(at(P,1),arah(P,1),.25,.065,hijau(muda=.6),z+.15,na=18,nb=9)
def rumput(x,y,w,h):
    for i in range(125):
        u=(U()-U())*.66; a=-u*U(.05,.3)+R.normal(0,.08); c=hijau(.16,U(.1,.6)); l=U(.55,1.0)*(1.75-1.7*abs(u)); 
        if U()<.12: c=c*.4+L3(.62,.55,.33)*.6
        helai((x+w/2+u,y+.0),math.pi/2+a,l,U(.011,.021),c,z=U(0,.35),belok=(1 if a>0 else -1)*U(0,.5)*(1-abs(u)),n=14,nada=U(.75,1.1),guling=U(-.6,.6))
def bunga(x,y,w,h,kelopak,inti,pusat):
    U0=lengkung((x+w/2,y+.02),math.pi/2,1.5,.05); tangkai(U0,.012,.005,COKLAT,0)
    for k in range(9):
        s=.12+.86*k/8; sd=1 if k%2 else -1; P=lengkung(at(U0,s),arah(U0,s)-sd*.75,.42*(1-.4*s),sd*.3,8); tangkai(P,.006,.003,COKLAT,.02)
        for q in (.3,.6,.9):
            for sg in (-1,1): l=U(.17,.23); daun(at(P,q),arah(P,q)+sg*U(.5,1.1),l,l*.28,hijau(.14,.2),.05+k*.03,na=12,nb=7,urat=5,nada=U(.75,1.05))
        if k>1:
            for j in range(6 if k>2 else 3):
                p=at(P,1)+R.normal(0,.065,2); p[0]=min(max(p[0],x+.1),x+w-.1); a0=U(0,6.28); m=pusat; cc=kelopak*U(.72,1.12)
                for i in range(m): daun(p,a0+i*2*math.pi/m,.082,.036,cc,.5+k*.02+j*.01,na=9,nb=7,urat=3,kerut=0,lipat=.5,puncak=.9)
                for i in range(3): helai(p+U(-.01,.01,2),U(0,6.28),.02,.006,inti,.62+k*.02,n=3)
def isi(n):
    global nv
    x,y,w,h=PETAK[n]['sel']; return x,8-y-h,w,h
s=mulai()
jati(*isi('jati-1')); jati(*isi('jati-2'),-1); kecil(*isi('kecil-1')); kecil(*isi('kecil-2'),-1,.24,14); kelapa(*isi('kelapa')); cemara(*isi('cemara')); semak(*isi('semak')); rumput(*isi('rumput'))
bunga(*isi('bunga-1'),L3(.78,.16,.42),L3(.93,.88,.70),3); bunga(*isi('bunga-2'),L3(.90,.45,.13),L3(.95,.75,.2),4)
V_=np.concatenate(VV); F_=np.concatenate(FF); C_=np.concatenate(CC); me=bpy.data.meshes.new('ranting'); me.from_pydata(V_,[],F_); me.polygons.foreach_set('use_smooth',[True]*len(F_))
a=me.color_attributes.new('w','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C_,np.ones(len(C_))].astype('f').ravel()); print('simpul atlas',len(V_))
def bahan(normal):
    m=bpy.data.materials.new('m'); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; N.clear(); o=N.new('ShaderNodeOutputMaterial')
    if normal:
        g=N.new('ShaderNodeNewGeometry'); e=N.new('ShaderNodeEmission'); q=N.new('ShaderNodeVectorMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=q.inputs[2].default_value=(.5,.5,.5); K(g.outputs['Normal'],q.inputs[0]); K(q.outputs[0],e.inputs[0]); K(e.outputs[0],o.inputs[0]); return m
    c=N.new('ShaderNodeVertexColor'); c.layer_name='w'; d=N.new('ShaderNodeBsdfDiffuse'); t=N.new('ShaderNodeBsdfTranslucent'); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.3
    K(c.outputs[0],d.inputs[0]); K(c.outputs[0],t.inputs[0]); K(d.outputs[0],x.inputs[1]); K(t.outputs[0],x.inputs[2]); K(x.outputs[0],o.inputs[0]); return m
me.materials.append(bahan(False)); o=bpy.data.objects.new('ranting',me); s.collection.objects.link(o)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=8; k=bpy.data.objects.new('c',c); k.location=(4,4,20); s.collection.objects.link(k); s.camera=k
L=bpy.data.lights.new('m','SUN'); L.energy=1.5; L.angle=.8; l=bpy.data.objects.new('m',L); s.collection.objects.link(l); l.rotation_euler=V((-.5,.6,.6)).to_track_quat('Z','Y').to_euler()
dunia((1,1,1),.72); s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.resolution_x=s.render.resolution_y=2048; s.cycles.samples=300; s.cycles.use_denoising=False; s.cycles.filter_width=1.1; s.render.image_settings.color_mode='RGBA'
s.render.filepath=HASIL+'/atlas-warna.png'; bpy.ops.render.render(write_still=True)
me.materials[0]=bahan(True); s.view_settings.view_transform='Raw'; s.cycles.samples=48; s.render.filepath=HASIL+'/atlas-normal.png'; bpy.ops.render.render(write_still=True)
