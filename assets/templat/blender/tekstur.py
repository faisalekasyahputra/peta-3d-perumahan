# Tekstur PBR berulang tanpa sambungan. Jalankan: python blender/tekstur.py [nama ...]   (tanpa nama = semua + material.json)
# Tinggi (h) dalam meter, jadi kemiringan normal sesuai ukuran asli. Baris gambar teratas = v terbesar (flipY bawaan three.js). Hijau normal = ke atas (OpenGL).
import os, sys, ast, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
AKAR=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); KE=os.path.join(AKAR,'web','aset','tekstur'); BUKTI=os.path.join(AKAR,'bukti')
C=lambda *a:np.array(a,'f'); lin=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
hal=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); campur=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]; kabur=lambda a,s:gaussian_filter(a,s,mode='wrap')
def derau(H,W,b,lebar=.6,pangkat=0,arah=(1,1)):
    """Derau berulang, simpangan 1. b = gelombang per ubin; pangkat>0 = pecahan (banyak skala mulai b). arah=(fx,fy) meregangkan."""
    fy=np.fft.fftfreq(H)[:,None]*H*arah[1]; fx=np.fft.rfftfreq(W)[None]*W*arah[0]; f=np.hypot(fx,fy)+1e-9
    A=np.where(f<b,np.exp(-(np.log(f/b)/.35)**2),(f/b)**-(pangkat+.55)) if pangkat else np.exp(-(np.log(f/b)/lebar)**2)
    A[0,0]=0; n=np.fft.irfft2(np.fft.rfft2(R.standard_normal((H,W)))*A,(H,W)); return (n/n.std()).astype('f')
def grid(H,W,L):
    y,x=np.mgrid[0:H,0:W]; return ((x+.5)/W*L[0]).astype('f'),((H-y-.5)/H*L[1]).astype('f')      # v ke atas
def terdekat(P,x,y,L,k=2):
    P=P%C(*L); d,i=cKDTree(P,boxsize=L).query(np.stack([x%L[0],y%L[1]],-1),k=k); return P,d.astype('f'),i
def celah(h,px,s): return np.clip((kabur(h,s/px)-h)/s,-1,1)     # positif di cekungan
def gambar(H,W,L,daftar,ss=2):
    """Poligon (titik meter, warna) ditumpuk berurutan dan disambung di tepi. Hasil RGBA 0..1."""
    im=Image.new('RGBA',(W*ss,H*ss),(0,0,0,0)); d=ImageDraw.Draw(im); kx=W*ss/L[0]; ky=H*ss/L[1]
    for T,c in daftar:
        c=tuple(int(np.clip(v,0,1)*255) for v in c)+(255,); a=T.min(0); b=T.max(0)
        for ox in [0]+[L[0]]*int(a[0]<0)+[-L[0]]*int(b[0]>L[0]):
            for oy in [0]+[L[1]]*int(a[1]<0)+[-L[1]]*int(b[1]>L[1]): d.polygon([((p+ox)*kx,H*ss-(q+oy)*ky) for p,q in T],fill=c)
    a=np.asarray(im.convert('RGBa').resize((W,H),Image.BOX),'f')/255; return a[...,:3]/np.maximum(a[...,3:],1e-3),a[...,3]
def helai(p,pj,lb,sd,bengkok):
    t=np.linspace(0,1,4)[:,None]; a=C(math.cos(sd),math.sin(sd)); n=C(-a[1],a[0]); m=p+a*pj*t+n*bengkok*pj*t*t; w=lb/2*(1-t*.8); return np.concatenate([m+n*w,(m-n*w)[::-1]])

# ---- tiap fungsi mengembalikan warna sRGB, tinggi (m), kasar ----
def paving(H,W,L):
    x,y=grid(H,W,L); px=L[0]/W; s=.21; x=x+derau(H,W,7)*.0011; y=y+derau(H,W,7)*.0011        # lajur menerus searah v seperti foto
    i=np.floor(x/s).astype(int)%12; y=y+(i%2)*s/2+R.uniform(-.018,.018,12).astype('f')[i]; j=np.floor(y/s).astype(int)%12
    a=x%s-s/2; b=y%s-s/2; ac=lambda lo,hi:R.uniform(lo,hi,(12,12)).astype('f')[i,j]; r=.012; g=ac(.0016,.0034)
    qx=np.abs(a+ac(-.0012,.0012))-(s/2-g-r); qy=np.abs(b+ac(-.0012,.0012))-(s/2-g-r)
    t=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r)+derau(H,W,130,pangkat=1)*.0007      # jarak dari tepi balok
    hb=-.0055*np.clip(1-t/.009,0,1)**2+a*ac(-.012,.012)+b*ac(-.012,.012)+ac(-.0012,.0012)
    pori=np.maximum(derau(H,W,240,.5)-1.5,0); butir=derau(H,W,330,.4); hb=hb+butir*.00016-pori*.0006
    pasir=-.0058+derau(H,W,14)*.0011+butir*.0004; m=hal(-.0005,.001,t); h=np.maximum(np.where(t>0,hb,-.02),pasir); m=m*hal(-.0003,.0006,hb-pasir)
    w=R.random((12,12)); pal=np.stack([C(.57,.545,.505),C(.545,.527,.495),C(.60,.567,.515),C(.553,.52,.48),C(.635,.60,.54)]); w=pal[np.searchsorted([.36,.62,.82,.94],w)]*R.uniform(.93,1.06,(12,12,1)).astype('f'); c=w[i,j]
    n1=derau(H,W,5,pangkat=1.2); n2=derau(H,W,16,pangkat=1.1); c=c*(1+.030*n1+.032*n2+.022*butir)[...,None]-pori[...,None]*.07
    kotor=hal(.2,1.9,derau(H,W,9,pangkat=.9)+1.5*np.exp(-np.maximum(t,0)/.018)-.45); c=campur(c,C(.40,.355,.30),kotor*.55)
    c=c*(1-.20*np.exp(-np.maximum(t,0)/.003))[...,None]
    n=C(.40,.36,.305)*(1+.10*butir+.10*n2)[...,None]; lumut=hal(.7,1.6,derau(H,W,6,pangkat=.8)); n=campur(n,C(.30,.31,.20),lumut*.7); c=campur(n*.80,c,m); c=campur(c,C(.33,.35,.24),lumut*m*np.exp(-np.maximum(t,0)/.012)*.5)
    return c,h,.88+.05*(1-m)+.02*n1
def bata(H,W,L):
    x,y=grid(H,W,L); y=y+derau(H,W,8)*.0004; j=np.floor(y/.075).astype(int)%24; off=np.array([(0,.5,.25,.75)[q] for q in R.integers(0,4,24)])
    for q in range(24):
        if off[q]==off[q-1]: off[q]=(off[q]+.5)%1
    x=x+(off[j]*.24).astype('f')+derau(H,W,8)*.0004; i=np.floor(x/.24).astype(int)%8; ac=lambda lo,hi:R.uniform(lo,hi,(24,8)).astype('f')[j,i]
    a=np.abs(x%.24-.12); b=np.abs(y%.075-.0375); r=.004; g=.0019; qx=a-(.12-g-r); qy=b-(.0375-g-r); t=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r)+derau(H,W,120,pangkat=1)*.0006
    urat=derau(H,W,40,pangkat=1,arah=(1,.35)); bt=derau(H,W,280,.5); m=hal(-.0004,.0012,t); lk=np.maximum(derau(H,W,70,pangkat=.7)-1.3,0)
    h=np.where(t>0,-.0022*np.clip(1-t/.005,0,1)**2,-.0032)+m*(urat*.00025+bt*.00010-lk*.0007+ac(-.0004,.0004)); h=kabur(h,.5)
    pal=np.stack([C(.42,.24,.205),C(.385,.24,.205),C(.315,.225,.21),C(.475,.315,.27),C(.455,.255,.20)]); p=pal[np.searchsorted([.45,.70,.84,.93],R.random((24,8)))]*R.uniform(.9,1.1,(24,8,1)).astype('f'); c=p[j,i]
    n=derau(H,W,14,pangkat=1); c=campur(c,C(.27,.20,.19),hal(.4,2.2,n+.4*urat)*.55); c=c*(1+.07*urat+.035*bt)[...,None]; c=campur(c,C(.55,.45,.40),hal(1.2,2.6,derau(H,W,26,pangkat=.8))*.3)
    return campur(C(.27,.235,.22)*(1+.08*bt)[...,None],c*(1-.22*np.exp(-np.maximum(t,0)/.003))[...,None],m),h,.80+.12*(1-m)+.03*n
def plester(H,W,L):
    rol=derau(H,W,150,.38); g=derau(H,W,5,pangkat=1.6); s=derau(H,W,12,pangkat=1,arah=(.45,1)); h=rol*.00007+np.maximum(rol-1,0)*.00006+g*.0005+s*.0001
    return C(.93,.93,.93)*(1+.007*g+.007*s+.010*rol)[...,None],h,.88+.015*g+.012*rol
def beton(H,W,L):
    g=derau(H,W,3,pangkat=1.3); n=derau(H,W,11,pangkat=1); sapu=derau(H,W,60,pangkat=.9,arah=(.25,1)); bt=derau(H,W,300,.45)
    x,y=grid(H,W,L); P,d,i=terdekat(R.random((900,2))*L,x,y,L,1); r=(R.random(900)**3*.006+.0012).astype('f')[i]; pori=hal(1,.45,d/r)
    noda=hal(.7,2.0,derau(H,W,4,pangkat=.8)); tepi=np.exp(-((derau(H,W,4,pangkat=1.2)-.8)/.10)**2)      # bekas genangan kering
    v=1+.016*g+.022*n+.022*sapu+.022*bt-.035*noda-.045*tepi*hal(-.3,.8,n)-.30*pori
    retak=np.exp(-(derau(H,W,3,pangkat=1.5)/.012)**2)*hal(.9,1.4,derau(H,W,3)); v=v-.16*retak
    return (C(.80,.80,.80)*v[...,None])*(1+(noda*.02)[...,None]*C(1,.3,-1)),n*.0004+sapu*.00022+bt*.00016-pori*.0012-retak*.0008+g*.001,.86+.03*n-.05*noda
def aspal(H,W,L):
    x,y=grid(H,W,L); K=42000; P,d,i=terdekat(R.random((K,2))*L,x,y,L); r=R.uniform(.003,.0075,K).astype('f')[i[...,0]]; q=np.clip(1-(d[...,0]/r)**2,0,1); bt=derau(H,W,200,.5); g=derau(H,W,4,pangkat=1.2)
    w=(.25+.05*R.standard_normal(K)+.08*(R.random(K)>.95)).astype('f')[i[...,0]]; hangat=R.uniform(-.012,.018,K).astype('f')[i[...,0]]; m=hal(.05,.45,q)
    aus=hal(-1.2,1.2,g+.5*derau(H,W,18,pangkat=.8)); v=.185*(1-m)+np.clip(w,.15,.52)*m; v=v*(.93+.11*aus)+.012*bt; c=v[...,None]+(hangat*m)[...,None]*C(1,.1,-1)
    c=campur(c,C(.38,.36,.33),hal(.8,2.4,derau(H,W,7,pangkat=.8))*.22); return c,q**.6*.0022*(.6+.4*aus)+bt*.0002+g*.0012,.93-.04*m
def batu(H,W,L):
    x,y=grid(H,W,L); K=64; u,v=np.meshgrid(np.arange(8),np.arange(8)); P=np.stack([(u+(v%2)*.5).ravel(),v.ravel()],-1)+.5+R.uniform(-.36,.36,(K,2)); P=(P*L[0]/8).astype('f')
    X=x+derau(H,W,12,pangkat=1.7)*.009; Y=y+derau(H,W,12,pangkat=1.7)*.009; P,d,i=terdekat(P,X,Y,L,3); p=P[i[...,0]]; bd=lambda q:(q+C(*L)/2)%C(*L)-C(*L)/2
    t=np.full((H,W),9,'f')
    for k in (1,2): e=bd(P[i[...,k]]-p); ln=np.hypot(e[...,0],e[...,1]); t=np.minimum(t,(d[...,k]**2-d[...,0]**2)/(2*ln))
    t=t-.010-derau(H,W,22,pangkat=1.4)*.0016; o=bd(np.stack([X,Y],-1)-p); ac=lambda lo,hi:R.uniform(lo,hi,K).astype('f')[i[...,0]]; n=derau(H,W,9,pangkat=1.25); f=derau(H,W,40,pangkat=1); bt=derau(H,W,260,.5)
    fas=np.minimum(o[...,0]*ac(-.18,.18)+o[...,1]*ac(-.18,.18),o[...,0]*ac(-.18,.18)+o[...,1]*ac(-.18,.18)+.006)       # dua bidang belahan
    hb=.022*(1-np.clip(1-t/.035,0,1)**2.5)+fas+n*.0022+f*.0006+bt*.00012+ac(-.003,.003); nat=.004+f*.0005+bt*.0004; m=hal(-.001,.002,t); h=nat*(1-m)+np.maximum(hb,nat*.4)*m
    pal=np.stack([C(.50,.475,.435),C(.44,.43,.415),C(.55,.515,.455),C(.47,.42,.37),C(.38,.375,.365)]); c=(pal[R.integers(0,5,K)]*R.uniform(.9,1.1,(K,1)))[i[...,0]]
    c=c*(1+.07*n+.06*f+.035*bt)[...,None]; c=campur(c,C(.48,.38,.27),hal(.7,2.2,derau(H,W,8,pangkat=.9))*.4); c=campur(c,C(.30,.295,.27),hal(.9,2.2,derau(H,W,10,pangkat=.7))*.45)
    c=campur(C(.53,.52,.50)*(1+.05*f+.05*bt)[...,None],c,m); c=c*(1-np.clip(celah(h,L[0]/W,.012),0,1)*.6)[...,None]; return c,h,.90+.03*f
def rumput(H,W,L):
    g=derau(H,W,4,pangkat=1); n=derau(H,W,20,pangkat=1); bt=derau(H,W,300,.6); tn=C(.27,.225,.165)*(1+.10*n+.09*bt)[...,None]; K=52000; P=R.random((K,2))*L
    s=lambda a:a[(H-1-(P[:,1]/L[1]*H).astype(int)).clip(0,H-1),(P[:,0]/L[0]*W).astype(int).clip(0,W-1)]; tebal=s(g)+.6*s(n); D=[]
    dasar=np.stack([C(.225,.34,.12),C(.27,.385,.14),C(.31,.41,.17),C(.36,.41,.19),C(.53,.48,.31)])
    # ponytail: rumpun = titik acak + arah acak; cukup untuk pandangan setinggi mata, rumput 3D ditangani web
    for k in range(K):
        if tebal[k]<R.normal(-1.5,.45): continue
        z=k/K; w=dasar[R.choice(5,p=[.27,.33,.24,.11,.05])]*(.50+.56*z)*R.uniform(.88,1.12)*(1+.05*tebal[k]); D.append((helai(P[k],R.uniform(.025,.075),R.uniform(.003,.0058),R.uniform(0,6.283),R.uniform(-.4,.4)),w))
    c,a=gambar(H,W,L,D); lum=c.mean(-1); c=campur(tn,c,a); h=a*(.003+np.clip(lum-.1,0,.3)*.026)+kabur(a,6)*.004+g*.004+n*.001; return c*(1-.35*np.clip(celah(h,L[0]/W,.012),0,1)*2)[...,None],h,.93+.02*n
def tanah(H,W,L):
    x,y=grid(H,W,L); g=derau(H,W,4,pangkat=1.1); n=derau(H,W,18,pangkat=.95); f=derau(H,W,90,pangkat=.8); bt=derau(H,W,330,.5)
    c=C(.37,.295,.225)*(1+.06*g+.09*n+.08*f+.06*bt)[...,None]; c=campur(c,C(.47,.40,.32),hal(.2,2.2,g+.5*n)*.45); c=campur(c,C(.27,.22,.175),hal(.3,2,derau(H,W,7,pangkat=.9))*.5); h=g*.006+n*.0024+f*.0013+bt*.0004
    K=5200; r=(.0035+.0032*R.pareto(3.2,K)).clip(0,.019).astype('f'); P=R.random((K,2)); X=x+f*.0011; Y=y+n*.0011; P,d,i=terdekat(P*L,X,Y,L,1); q=np.clip(1-(d/r[i])**2,0,1); m=hal(0,.3,q)
    kw=np.stack([C(.50,.46,.41),C(.42,.39,.36),C(.56,.52,.46),C(.40,.32,.25)])[R.integers(0,4,K)]*R.uniform(.82,1.12,(K,1)); c=campur(c,kw[i].astype('f')*(1+.06*f+.04*bt)[...,None],m); h=h+np.sqrt(q)*r[i]*.6
    D=[]; t=np.linspace(0,1,8)[:,None]
    for k in range(230):
        s=R.uniform(0,6.283); a=C(math.cos(s),math.sin(s)); b=C(-a[1],a[0]); pj=R.uniform(.03,.075); lb=pj*R.uniform(.16,.27)*np.sin(np.pi*t**.8)*R.uniform(.7,1); p=R.random(2)*L+a*pj*t+b*pj*R.uniform(-.25,.25)*t*t
        w=np.stack([C(.47,.34,.215),C(.41,.29,.20),C(.55,.44,.31),C(.33,.25,.19)])[R.integers(4)]*R.uniform(.85,1.1); D+=[(np.concatenate([p+b*lb,p[::-1]]),w),(np.concatenate([p,(p-b*lb)[::-1]]),w*.84)]
    for k in range(900): D.append((helai(R.random(2)*L,R.uniform(.012,.06),R.uniform(.002,.0035),R.uniform(0,6.283),R.uniform(-.5,.5)),C(.50,.42,.31)*R.uniform(.7,1.1)))   # serpih jerami
    dc,a=gambar(H,W,L,D); bay=np.roll(kabur(a,1.6),(2,2),(0,1))*(1-a); c=campur(c*(1-.38*bay)[...,None],dc*(1+.05*bt)[...,None],a); h=h*(1-a*.5)+a*.0035; return c*(1-np.clip(celah(h,L[0]/W,.01),0,1)*.7)[...,None],h,.95-.05*m
def kayu(H,W,L):
    x=derau(H,W,3,pangkat=2,arah=(1,2.6)); k=(x*2.6+derau(H,W,14,pangkat=1.2,arah=(1,14))*.22); s=k%1; urat=np.where(s<.8,s/.8,(1-s)/.2)       # garis tumbuh dari kontur derau
    se=derau(H,W,60,pangkat=.7,arah=(1,45)); pr=np.maximum(derau(H,W,130,.5,arah=(1,16))-1.1,0); lb=derau(H,W,5,pangkat=1,arah=(1,6))
    v=1-.16*kabur(urat,.6)+.05*se-.13*pr+.025*lb; h=-pr*.00007+se*.00003; return C(.80,.80,.80)*v[...,None]*(1+(urat*.03)[...,None]*C(1,0,-1)),h,.84+.03*se+.05*pr
def granit(H,W,L):
    x,y=grid(H,W,L); i=np.floor(x/.6).astype(int)%2; j=np.floor(y/.6).astype(int)%2; t=.3-np.maximum(np.abs(x%.6-.3),np.abs(y%.6-.3))-.0013; m=hal(-.0006,.0012,t); K=70000; P,d,q=terdekat(R.random((K,2))*L,x,y,L,1)
    bin_=R.choice([-.11,-.05,0,.03,.06],K,p=[.07,.18,.45,.2,.1]).astype('f')[q]; aw=derau(H,W,6,pangkat=1.1); v=.62+kabur(bin_,.5)+.012*aw+.008*derau(H,W,190,.4)+C(.008,-.007,-.004,.006).reshape(2,2)[i,j]
    tl=R.uniform(-.0025,.0025,(2,2,2)).astype('f')[i,j]; h=-.0011*np.clip(1-t/.003,0,1)**2+(x%.6-.3)*tl[...,0]+(y%.6-.3)*tl[...,1]
    return campur(C(.44,.435,.425)*np.ones((H,W,1),'f'),v[...,None]*C(1,1,.992),m),h,.36+.02*aw+.45*(1-m)
def galvalum(H,W,L):
    x,y=grid(H,W,L); a=np.abs((x%.2)-.1); b=np.abs((x%.2)-.05); al=hal(.017,.009,a); kecil=np.exp(-((np.abs((x%.2)-.1)-.05)/.0035)**2)       # rusuk tiap 20 cm + alur tipis, searah v
    bt=derau(H,W,200,.45); b2=derau(H,W,110,.5); g=derau(H,W,4,pangkat=1.2); ln=derau(H,W,9,pangkat=1,arah=(1,5)); h=al*.006-kecil*.0016+bt*.00042+b2*.00022
    v=1+.075*bt+.04*b2+.012*g+.014*ln-.16*kecil-.12*hal(.024,.018,a)*(1-al); return C(.80,.80,.80)*v[...,None],h,.88+.03*bt
def genteng(H,W,L):
    x,y=grid(H,W,L); s=.3; j=np.floor(y/s).astype(int)%4; x=x+(j%2)*s/2; i=np.floor(x/s).astype(int)%4; ac=lambda lo,hi:R.uniform(lo,hi,(4,4)).astype('f')[i,j]; bt=derau(H,W,190,.45); n=derau(H,W,16,pangkat=1); g=derau(H,W,4,pangkat=1.1)
    b=y%s; a=x%s; b2=b+ac(-.002,.002); tp=np.minimum(a,s-a); h=.016*(1-b/s)-.004*np.clip(1-b/.007,0,1)**2-.0042*np.clip(1-tp/.0042,0,1)+a*ac(-.004,.004)+bt*.00022+n*.0003
    sud=np.exp(-(s-b2)/.012); v=ac(.95,1.05)*(1+.035*n+.045*bt+.03*g)*(1-.42*sud)*(1-.40*np.exp(-(tp/.0035)**2)); v=v*(1-.10*hal(.2,1.8,derau(H,W,14,pangkat=.8,arah=(1,.3))+sud))*(1+.10*np.exp(-b/.006))
    return C(.78,.78,.78)*v[...,None],h,.88+.03*n                                                     # tepi bawah genteng (arah turun atap) = -v
def batang(H,W,L):
    x,y=grid(H,W,L); X=x+derau(H,W,5,pangkat=1.3,arah=(1,1))*.010; e=(L[0],L[1]/3.4); P,d,i=terdekat(R.random((230,2))*e,X,y/3.4,e); t=(d[...,1]-d[...,0])-derau(H,W,24,pangkat=1,arah=(1,.6))*.0018
    al=hal(.0075,.0003,t); n=derau(H,W,8,pangkat=1); s=derau(H,W,50,pangkat=.8,arah=(1,.22)); s2=derau(H,W,40,pangkat=.8,arah=(1,5)); bt=derau(H,W,190,.5); h=-al*.0055+s*.0006+s2*.0008+n*.0014+bt*.0002
    p=R.uniform(.88,1.12,230).astype('f')[i[...,0]]; c=C(.41,.365,.315)*(p*(1+.07*n+.06*s+.07*s2+.03*bt))[...,None]; c=campur(c,C(.19,.16,.135),al*.8); c=campur(c,C(.52,.52,.475),hal(.8,2,derau(H,W,9,pangkat=.8))*(1-al)*.5); return c,h,.93+.02*n
def noise(H,W,L):
    def rata(a): o=np.empty(a.size,'f'); o[np.argsort(a.ravel())]=np.linspace(0,1,a.size); return o.reshape(a.shape)*.86+.12       # sebaran merata .12-.98
    return np.stack([rata(derau(H,W,b,.42)) for b in (5,12,30,2.2)],-1)                             # R,G,B,A

U=lambda f,L,px,pn,kw,kn,sasar:dict(f=f,L=L,px=px,pn=pn,kw=kw,kn=kn,sasar=sasar)       # px/pn = ukuran warna/normal, kw/kn = batas KB, sasar = warna rata-rata sRGB
SET={'paving':U(paving,(2.52,2.52),(1024,)*2,(1024,)*2,135,165,(.58,.543,.493)),'bata':U(bata,(1.92,1.8),(1024,)*2,(1024,)*2,105,130,(.415,.25,.212)),
 'plester':U(plester,(2,2),(512,)*2,(1024,)*2,16,85,(.93,)*3),'beton':U(beton,(3,3),(1024,)*2,(512,)*2,95,45,(.80,)*3),'aspal':U(aspal,(2,2),(512,)*2,(512,)*2,60,60,(.27,.268,.265)),
 'batu':U(batu,(2,2),(1024,)*2,(512,)*2,115,95,(.48,.46,.425)),'rumput':U(rumput,(3,3),(1024,)*2,(512,)*2,200,95,(.265,.345,.155)),'tanah':U(tanah,(3,3),(1024,)*2,(512,)*2,165,85,(.37,.30,.23)),
 'kayu':U(kayu,(1,2),(512,1024),(512,1024),45,22,(.80,)*3),'granit':U(granit,(1.2,1.2),(512,)*2,(512,)*2,40,12,(.62,.62,.612)),'galvalum':U(galvalum,(1,1),(512,)*2,(512,)*2,50,65,(.80,)*3),
 'genteng':U(genteng,(1.2,1.2),(512,)*2,(512,)*2,40,45,(.78,)*3),'batang':U(batang,(1,1),(512,)*2,(512,)*2,45,75,(.40,.355,.305))}
def simpan(a,p,kb,q=94,bawah=50,**k):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1'))
    while True:
        im.save(p,quality=q,method=6,use_sharp_yuv=True,**k); s=os.path.getsize(p)/1024
        if s<=kb or q<=bawah: return f'{s:.0f}KB q{q}'
        q-=3
def normal(h,L):
    H,W=h.shape; gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*L[0]/W); gy=(np.roll(h,1,0)-np.roll(h,-1,0))/(2*L[1]/H); n=np.stack([-gx,-gy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def kecil(a,uk): f=a.shape[1]//uk[0]; H,W=a.shape[:2]; return a.reshape(H//f,f,W//f,f,-1).mean((1,3)).reshape(H//f,W//f,*a.shape[2:])
def buat(n):
    global R; R=np.random.default_rng(sum(map(ord,n))*7+3); s=SET[n]; W,H=(max(a,b) for a,b in zip(s['px'],s['pn'])); c,h,k=s['f'](H,W,s['L']); c=lin(np.clip(c,0,1)); c=c*lin(C(*s['sasar']))/c.mean((0,1)); N=normal(h,s['L'])
    for a,nm in ((c,'warna'),(h,'tinggi')):                                                        # sambungan tidak boleh lebih kasar daripada beda antarbaris di dalam
        a=a.reshape(H,W,-1).mean(-1)
        for ax in (0,1): d=np.abs(np.diff(a,axis=ax)).mean(1-ax); e=np.abs(np.take(a,0,ax)-np.take(a,-1,ax)).mean(); assert e<=d.max()*1.25,(n,nm,ax,e,d.max())
    w=srgb(kecil(c,s['px'])); N=kecil(N,s['pn']); N=N/np.linalg.norm(N,axis=-1,keepdims=True); K=kecil(np.clip(k,0.05,1)*np.ones((H,W)),s['pn'])
    print(f"{n:9}",'warna',simpan(w,f'{KE}/{n}-w.webp',s['kw']),'| normal',simpan(np.dstack([N[...,:2]*.5+.5,K]),f'{KE}/{n}-n.webp',s['kn'],bawah=72),'| miring rata',f'{np.degrees(np.arccos(N[...,2])).mean():.1f}','| kasar',f'{K.mean():.2f}',flush=True)

# ---- tabel material: nama -> (tekstur, warna akhir sRGB, kasar akhir, kekuatan normal); warna & kasar None = dari dasar.py ----
PETA={'cat_putih':('plester',(.86,.855,.838),.85,1),'cat_abu':('plester',(.285,.295,.312),.68,.8),'bata':('bata',None,None,1),'roster_merah':('plester',(.42,.125,.125),.7,.6),'roster_terakota':('plester',(.48,.235,.145),.8,.8),
 'kayu_pintu':('kayu',(.35,.205,.16),.5,1),'granit':('granit',None,None,1),'beton_carport':('beton',(.62,.60,.565),.85,1),'pijakan':('beton',(.625,.61,.58),.85,1),'kanstin':('beton',(.61,.61,.60),.85,1),'tanah':('tanah',None,None,1),
 'rumput':('rumput',None,None,1),'atap_merah':('galvalum',(.48,.17,.15),.75,1),'genteng':('genteng',None,.85,1),'paving':('paving',None,None,1),'aspal':('aspal',None,None,1),'plafon':('plester',(.92,.92,.91),.9,.5),'cat_hitam':('plester',(.08,.082,.09),.75,.8),'seng_hitam':('galvalum',(.20,.21,.235),.65,1.6),'seng_biru':('galvalum',(.055,.075,.20),.6,1.6),'kayu_oranye':('kayu',(.72,.40,.16),.55,1),'roster_oranye':('plester',(.62,.27,.11),.8,.8),'kerikil':('batu',(.55,.56,.58),.95,1.4),'batu':('batu',None,None,1),'batang':('batang',None,None,1)}
def material():
    t=open(os.path.join(AKAR,'blender','dasar.py'),encoding='utf8').read(); W=ast.literal_eval(t[t.index('WARNA={')+6:t.index('\nlin=')]); W['batang']=(*SET['batang']['sasar'],.93,0); o={}
    for n,(r,g,b,k,l) in W.items():
        if n not in PETA: o[n]=dict(tekstur=None,ukuran=[1,1],warna=[r,g,b],kasar=k,logam=l,normal=0); continue
        t,c,ks,kn=PETA[n]; s=SET[t]; milik=len(set(s['sasar']))>1; c=c or (s['sasar'] if milik else (r,g,b)); rt=lin(np.asarray(Image.open(f'{KE}/{t}-w.webp').convert('RGB'),'f')/255).mean((0,1)); kt=np.asarray(Image.open(f'{KE}/{t}-n.webp').convert('RGB'))[...,2].mean()/255
        # warna = sRGB, diubah ke linear lalu dikalikan tekstur linear; kasar = pengali saluran B
        o[n]=dict(tekstur=t,ukuran=list(s['L']),warna=[round(float(v),3) for v in np.clip(srgb(lin(C(*c))/rt),0,1)],kasar=round(min(1,float((ks or kt)/kt)),3),logam=l,normal=kn)
    o['kerikil']['ukuran']=[.8,.8]
    json.dump(o,open(os.path.join(AKAR,'web','aset','material.json'),'w'),indent=1); return o
def baca(n): f=lambda a:np.asarray(Image.open(f'{KE}/{n}-{a}.webp').convert('RGB'),'f')/255; return lin(f('w')),f('n')
def sinari(n,ubin=3,W=760,H=570,kali=(1,1,1),kn=1,m=(-.62,.42,.42)):
    """Bidang datar miring dalam perspektif; matahari dari kiri atas (u-, v+). Tonjolan harus terang di kiri atas, gelap di kanan bawah."""
    w,nt=baca(n); L=SET[n]['L']; ss=2; y,x=np.mgrid[0:H*ss,0:W*ss]; z=1.7*ubin/3; cam=C(L[0]*1.5,-z*.75,z); s=(x/ss-W/2)/W; t=(H/2-y/ss)/W; p=math.radians(-38); d=np.stack([s*1.05,math.cos(p)-t*1.05*math.sin(p),math.sin(p)+t*1.05*math.cos(p)],-1).astype('f'); T=-cam[2]/np.minimum(d[...,2],-.05)
    u=cam[0]+d[...,0]*T; v=cam[1]+d[...,1]*T; a=lambda q:q[(-(v/L[1])%1*q.shape[0]).astype(int)%q.shape[0],((u/L[0])%1*q.shape[1]).astype(int)%q.shape[1]]
    g=a(nt); xy=(g[...,:2]*2-1)*kn; N=np.dstack([xy,np.sqrt(np.clip(1-(xy**2).sum(-1),.01,1))]); l=C(*m); l/=np.linalg.norm(l); e=-d/np.linalg.norm(d,axis=-1,keepdims=True); hh=e+l; hh/=np.linalg.norm(hh,axis=-1,keepdims=True); k=np.clip(g[...,2],.1,1)**2; nl=np.clip(N@l,0,1); nh=np.clip((N*hh).sum(-1),0,1)
    D=k*k/(np.pi*(nh**2*(k*k-1)+1)**2); c=a(w)*C(*kali)*(1.35*nl[...,None]*C(1,.98,.95)+.42*C(.93,.98,1.05))+(.04*D*nl*.6)[...,None]; c=c.reshape(H,ss,W,ss,3).mean((1,3)); return Image.fromarray((srgb(np.clip(c,0,1))*255).astype('u1'))
def bukti(n):
    w=Image.open(f'{KE}/{n}-w.webp').convert('RGB'); a,b=SET[n]['L']; t=w.resize((max(1,int(570*a/b/3)),190),Image.LANCZOS); o=Image.new('RGB',(t.width*3+770+580,570),(20,20,20))
    for i in range(9): o.paste(t,(i%3*t.width,i//3*190))
    o.paste(sinari(n),(t.width*3+5,0)); o.paste(Image.open(f'{KE}/{n}-w.webp').convert('RGB').crop((0,0,285,285)).resize((570,570),Image.LANCZOS),(t.width*3+770,0)); o.save(f'{BUKTI}/tekstur-{n}.png')
if __name__=='__main__':
    os.makedirs(KE,exist_ok=True); os.makedirs(BUKTI,exist_ok=True); pilih=sys.argv[1:] or [*SET,'noise']
    y,x=np.mgrid[-1:1:65j,-1:1:65j]; N=normal(np.maximum(1-x*x-y*y,0)*.3,(2,2)); assert N[32,48,0]>.1 and N[32,16,0]<-.1 and N[16,32,1]>.1 and N[48,32,1]<-.1      # kubah: kanan merah, atas hijau
    for n in pilih:
        if n in SET: buat(n); bukti(n)
        elif n=='noise':
            R=np.random.default_rng(5); a=noise(512,512,1); print('noise',simpan(a,f'{KE}/noise-w.webp',65,alpha_quality=80,exact=True)); q=np.asarray(Image.open(f'{KE}/noise-w.webp')); Image.fromarray(np.vstack([np.hstack([np.tile(q[...,2*r+k],(2,2)) for k in (0,1)]) for r in (0,1)])).resize((1024,1024)).save(f'{BUKTI}/tekstur-noise.png')
    if all(os.path.exists(f'{KE}/{n}-n.webp') for n in SET):
        o=material(); pk=['cat_putih','cat_abu','kayu_pintu','roster_merah','roster_terakota','beton_carport','atap_merah','genteng','pijakan']; S=Image.new('RGB',(1500,1140))      # warna akhir setelah dikalikan, pajanan .65
        for i,n in enumerate(pk): S.paste(sinari(o[n]['tekstur'],1.5,500,380,lin(C(*o[n]['warna']))*.65,o[n]['normal']),(i%3*500,i//3*380))
        S.save(f'{BUKTI}/tekstur-material.png')
    print('TOTAL',sum(os.path.getsize(os.path.join(KE,f)) for f in [*(f'{n}-{a}.webp' for n in SET for a in 'wn'),'noise-w.webp'])//1024,'KB')
