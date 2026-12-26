# Rumah Amarilis (desain 5 Desember 2025). Ukuran diambil dari denah V02 dan pengukuran perspektif gambar acuan
# (kamera acuan: tinggi 2,217 m, jarak 4,94 m, fokus 987 px; semua angka z di bawah berasal dari situ).
# Pakai: bash blender/gpu.sh -b -P blender/amarilis.py -- [foto] [draf]   (foto = render bukti juga, draf = tanpa panggang + ekspor)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from dasar import *
from mathutils.bvhtree import BVHTree
ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
CX,R,ZS=-1.41,.74,1.76                 # lengkung teras: pusat, jari-jari, garis pangkal
MR=math.tan(math.radians(28)); ZE=3.98 # atap utama: kemiringan, tinggi tepi
O=[]; RINCI=True
def K(*a,t=.006): o=kotak('k',*a,t if RINCI else 0); O.append(o); return o
def P(p,a,b,m,s='y',t=0): o=prisma('p',p,a,b,m,s,t if RINCI else 0); O.append(o); return o
def J(v,f,m,halus=False): o=jala('j',v,f,m,halus); O.append(o); return o
def T(p,r,m,n=8): o=tabung('t',p,r,m,n); O.append(o); return o
def pindah(i,x=0,y=0,z=0,putar=0):
    for o in O[i:]: o.matrix_world=M.Translation((x,y,z))@M.Rotation(math.radians(putar),4,'Z')
def busur(r,n,a=0,b=180): return [(CX-r*math.cos(math.radians(a+(b-a)*i/n)),ZS+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def pita(z0,z1):
    """Potongan mendatar dinding depan antara z0 dan z1, dikurangi bukaan lengkung. Mengembalikan daftar poligon (x,z)."""
    f=lambda z:CX-(R if z<=ZS else math.sqrt(max(0,R*R-(z-ZS)**2))); atas=ZS+R
    if z0>=atas: return [[(-2.9,z0),(0,z0),(0,z1),(-2.9,z1)]]
    n=1 if z1<=ZS or z1-z0<.05 else 5; k=[(f(z0+(min(z1,atas)-z0)*i/n),z0+(min(z1,atas)-z0)*i/n) for i in range(n+1)]
    if z1>=atas:
        # pita puncak: satu poligon bertakik, titik dirapatkan menurut sudut
        a=math.degrees(math.asin((z0-ZS)/R)) if z0>ZS else 0; b=busur(R,14 if RINCI else 6,a,180-a)
        return [[(-2.9,z0)]+([] if z0>ZS else [(CX-R,z0)])+b+([] if z0>ZS else [(CX+R,z0)])+[(0,z0),(0,z1),(-2.9,z1)]]
    return [[(-2.9,z0)]+k+[(-2.9,z1)],[(2*CX-x,z) for x,z in k][::1]+[(0,z1),(0,z0)]]
def jendela(x0,x1,z0,z1,y,nx,nz,b=.045):
    """Kusen aluminium berkisi, muka depan di y menghadap -y."""
    m='alu_hitam'; d=.06
    if RINCI:
        K(x0,x0+b,y,y+d,z0,z1,m,t=.004); K(x1-b,x1,y,y+d,z0,z1,m,t=.004); K(x0+b,x1-b,y,y+d,z1-b,z1,m,t=.004); K(x0+b,x1-b,y,y+d,z0,z0+b,m,t=.004)
        for i in range(1,nx): c=x0+b+(x1-x0-2*b)*i/nx; K(c-.009,c+.009,y+.02,y+.045,z0+b,z1-b,m,t=0)
        for i in range(1,nz): c=z0+b+(z1-z0-2*b)*i/nz; K(x0+b,x1-b,y+.022,y+.045,c-.009,c+.009,m,t=0)
        J([(x0+b,y+.036,z0+b),(x1-b,y+.036,z0+b),(x1-b,y+.036,z1-b),(x0+b,y+.036,z1-b)],[(0,1,2,3)],'kaca')
    else:
        J([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],m); g=.012
        for i in range(nx):
            for j in range(0,nz,2):   # L1: kisi mendatar dijarangkan
                a=x0+b+(x1-x0-2*b)*i/nx+g; c=x0+b+(x1-x0-2*b)*(i+1)/nx-g; e=z0+b+(z1-z0-2*b)*j/nz+g; h=z0+b+(z1-z0-2*b)*min(nz,j+2)/nz-g
                J([(a,y-.004,e),(c,y-.004,e),(c,y-.004,h),(a,y-.004,h)],[(0,1,2,3)],'kaca')
def lentera(x):
    y=2.36; h='logam_gelap'
    if not RINCI:
        P([(x-.055,1.6),(x+.055,1.6),(x+.095,1.8),(x-.095,1.8)],y-.07,y+.07,'lampu'); P([(x-.12,1.8),(x+.12,1.8),(x+.03,1.93),(x-.03,1.93)],y-.1,2.5,h); return
    def limas(z,w,m): 
        v=[]; f=[]
        for q,s in zip(z,w): v+=[(x-s,y-s,q),(x+s,y-s,q),(x+s,y+s,q),(x-s,y+s,q)]
        for i in range(len(z)-1): f+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
        J(v,f+[(3,2,1,0),tuple(len(v)-4+j for j in range(4))],m)
    limas([1.605,1.80],[.05,.088],'lampu')
    limas([1.795,1.815,1.83,1.87,1.915,1.935],[.118,.122,.10,.066,.045,.018],h); limas([1.575,1.59,1.605],[.03,.058,.062],h)
    for a in (-1,1):
        for b in (-1,1): T([(x+a*.053,y+b*.053,1.6),(x+a*.092,y+b*.092,1.8)],.009,h,4)
    T([(x,y,1.55),(x,y,1.58)],[.012,.02],h,8)
    K(x-.045,x+.045,2.47,2.5,1.52,1.86,h,t=.012)
    # gantungan melengkung dari pelat dinding ke puncak lentera
    T([(x,2.485,1.80),(x,2.462,1.90),(x,2.455,1.98),(x,2.43,2.035),(x,2.395,2.05),(x,2.365,2.03),(x,2.355,1.985),(x,2.36,1.925)],[.011,.012,.013,.013,.013,.012,.011,.011],h,6)
    T([(x,2.36,1.985),(x,2.385,1.965),(x,2.405,1.985),(x,2.395,2.005)],.007,h,5)
def roster():
    m='roster_terakota'; x0,x1,z0,z1=-2.74,-1.22,.07,1.0; nx,nz=8,5; dx=(x1-x0)/nx; dz=(z1-z0)/nz; b=.017; ya,yb=.025,.145
    for i in range(nx+1): c=min(max(x0+dx*i,x0+b),x1-b); K(c-b,c+b,ya,yb,z0,z1,m,t=.003)
    for j in range(nz+1): c=min(max(z0+dz*j,z0+b),z1-b); K(x0,x1,ya+.0015,yb-.0015,c-b,c+b,m,t=0)
    # arah bilah miring tiap lubang, dibaca dari gambar acuan (V tegak, H miring atas, h miring bawah)
    pola=['VHVHHVHV','HhHhhHhH','hHhHHhHh','rVrVVrVr','VHVHHVHV']; u=dx/2-b; w=dz/2-b; ym=(ya+yb)/2
    for j,b_ in enumerate(pola):
        for i,t in enumerate(b_):
            cx=x0+dx*(i+.5); cz=z1-dz*(j+.5); s=.052; e=.006
            if t in 'V': q=[(cx-u*.45,ya+.012),(cx+u,yb-.012)]; q=[q[0],q[1],(q[1][0],q[1][1]-.016),(q[0][0]+.012,q[0][1]-.004)]; o=[(a,c) for a,c in q]; fn=lambda:P(o,cz-w,cz+w,m,'z')
            else:
                k={'H':-1,'h':1,'r':1}[t]; g=.35 if t=='r' else .72
                q=[(ya+.01,cz+k*w*.95*(1 if t!='r' else .9)),(yb-.01,cz-k*w*g),(yb-.01,cz-k*w*g+.014),(ya+.01,cz+k*w*.95*(1 if t!='r' else .9)+.014*(-1 if k>0 else 1)+(.014 if k>0 else 0))]
                q[3]=(ya+.01,q[0][1]+.014)
                q=[(a,min(max(c,cz-w),cz+w)) for a,c in q]; fn=lambda:P(q,cx-u,cx+u,m,'x')
            if RINCI: fn()
            elif t!='V': J([(cx-u,q[0][0],q[0][1]),(cx+u,q[0][0],q[0][1]),(cx+u,q[1][0],q[1][1]),(cx-u,q[1][0],q[1][1])],[(0,1,2,3) if k<0 else (3,2,1,0)],m)
def genteng(sisi,y0,y1):
    """Bidang genteng beton satu sisi: baris bertumpuk dengan gelombang nyata. sisi -1 kiri, 1 kanan."""
    L=2.76/math.cos(math.atan(MR)); c,s=math.cos(math.atan(MR)),math.sin(math.atan(MR)); zr=ZE+2.76*MR
    p=lambda t,y,h:(sisi*(2.76-t*c+h*s),y,ZE+t*s+h*c)   # t dari tepi bawah naik ke bubungan
    if not RINCI: J([p(0,y0,.04),p(0,y1,.04),p(L,y1,.04),p(L,y0,.04)],[(3,2,1,0) if sisi<0 else (0,1,2,3)],'genteng')
    else:
        nb=9; nt=round((y1-y0)/.30); g=[0,.35,.5,.65,1]; H=[0,.004,.026,.004,0]   # satu gulungan bulat per genteng
        ys=[(y0+(y1-y0)*(i+a)/nt,h) for i in range(nt) for a,h in ((0,.022),(.14,.020),(.27,.004),(.42,0),(.72,0),(.86,.008))]+[(y1,.022)]; v=[]; f=[]; n=len(ys)
        for b in range(nb):
            a0,a1=L*b/nb,L*(b+1)/nb; k=len(v)
            v+=[p(a0,y,h+.0) for y,h in ys]+[p(a0-.004,y,h+.03) for y,h in ys]+[p(a0,y,h+.03) for y,h in ys]+[p(a1,y,h) for y,h in ys]
            for r in (0,2): f+=[(k+r*n+i,k+r*n+i+1,k+(r+1)*n+i+1,k+(r+1)*n+i) for i in range(n-1)]
        J(v,[q[::-1] if sisi<0 else q for q in f],'genteng',True)
    # papan alas sekaligus lisplang tepi belakang
    P([(sisi*2.76,ZE-.10),(0,zr-.10),(0,zr-.006),(sisi*2.76,ZE-.006)],y0,y1+.012,'cat_abu')
def bubungan(y0,y1):
    z=ZE+2.76*MR+.0; n=round((y1-y0)/.42)
    if not RINCI: P([(-.14,z-.02),(.14,z-.02),(0,z+.1)],y0,y1,'genteng'); return
    for i in range(n): a=y0+(y1-y0)*i/n; b=y0+(y1-y0)*(i+1)/n; T([(0,a,z),(0,b+(.03 if i<n-1 else 0),z)],[.105,.125],'genteng',10)
def bangun(rinci):
    global O,RINCI; O=[]; RINCI=rinci; W,A,L='cat_putih','cat_abu','logam_gelap'
    # --- tapak: carport berpetak, taman depan ---
    K(-2.9,2.9,.02,13,-.05,.015,A,t=0); K(-1.03,2.75,0,.03,-.05,.012,'beton_carport',t=0); K(-2.9,-1.03,0,.03,-.05,.0,A,t=0); K(2.75,2.9,0,.03,-.05,.0,A,t=0)
    gx=[-2.17,-1.45,0,1.45,2.75]; gy=[.0,1.49,2.94,4.39,5.0]; aw=lambda i,j:(.155 if i<2 else 0) if j==0 else gy[j]+.006
    if rinci:
        for j in range(4):
            for i in range(4):
                if i==1 and j==0: P([(-1.444,.162),(-1.028,.162),(-1.028,0),(-.006,0),(-.006,1.484),(-1.444,1.484)],.01,.04,'beton_carport','z',.004); continue
                if j>0 and i<2: 
                    if j==1: K(gx[i]+.006,gx[i+1]-.006,gy[1]+.006,2.5,.01,.04,'beton_carport',t=.004)
                    continue
                K(gx[i]+.006,gx[i+1]-.006,aw(i,j),gy[j+1]-.006,.01,.04,'beton_carport',t=.004)
    else:
        for i in range(4):
            for j in range(4 if i>1 else 2): J([(gx[i]+.012,aw(i,j),.04),(gx[i+1]-.012,aw(i,j),.04),(gx[i+1]-.012,min(gy[j+1]-.012,5 if i>1 else 2.5),.04),(gx[i]+.012,min(gy[j+1]-.012,5 if i>1 else 2.5),.04)],[(0,1,2,3)],'beton_carport')
    if not rinci: J([(-1.03,0,.04),(-.012,0,.04),(-.012,.155,.04),(-1.03,.155,.04)],[(0,1,2,3)],'beton_carport')
    K(-2.26,-2.17,.15,2.5,.01,.16,'kanstin'); K(-2.75,-2.26,.15,2.5,.01,.11,'tanah',t=0)
    # --- pagar depan dan samping rendah: muka dalam abu, muka luar putih ---
    K(-2.9,-2.74,0,.16,0,1.02,A,t=.008); K(-1.22,-1.03,0,.16,0,1.02,A,t=.008); K(-2.74,-1.22,.01,.155,0,.07,A)
    K(2.75,2.9,0,.15,0,.92,A,t=.008); roster()
    for s,h,yb in ((-1,1.0,2.5),(1,.9,3.8)):
        a,b=(s*2.80,s*2.9) if s>0 else (-2.9,-2.80); c,d=(2.75,2.80) if s>0 else (-2.80,-2.75)
        K(a,b,.15,yb,0,h-.03,W,t=0); K(c,d,.15,yb,0,h-.03,A,t=0); K(min(a,c),max(b,d),.15,yb,h-.03,h,A,t=.006)
    # --- blok teras lengkung: pita dinding dengan alur nyata ---
    za=[0]+[.135+.3985*i for i in range(8)]+[3.27]; n=20 if rinci else 8; b=busur(R,n)
    P([(-2.9,0),(CX-R,0)]+b+[(CX+R,0),(0,0),(0,3.27),(-2.9,3.27)],2.53 if rinci else 2.5,2.65,W)
    if rinci:
        for z0,z1 in zip(za,za[1:]):
            for p in pita(z0+(.007 if z0 else 0),z1-(.007 if z1<3.2 else 0)): P(p,2.5,2.53,W,t=.004)
    for z in za[1:-1]:
        for p in pita(z-.0075,z+.0075):
            if rinci: P(p,2.514,2.53,A)
            else: q=p if len(p)<9 else p; o=J([(x,2.496,zz) for x,zz in q],[tuple(range(len(q)))],A); (o.data.flip_normals() if o.data.polygons[0].normal.y>0 else None)
    for r0,r1,t in (((.745,.775,.022),(.775,.815,.045),(.815,.845,.030)) if rinci else ((.745,.84,.04),)): P(busur(r0,24 if rinci else 8)+busur(r1,24 if rinci else 8)[::-1],2.5-t,2.5,A)
    for s in (-1,1):
        x=CX+s*.795
        if rinci: K(x-.062,x+.062,2.42,2.5,1.735,1.762,A,t=.004); K(x-.055,x+.055,2.435,2.5,1.71,1.735,A,t=.004); P([(2.5,1.575),(2.462,1.575),(2.447,1.61),(2.458,1.66),(2.44,1.71),(2.5,1.71)],x-.046,x+.046,A,'x',.003)
        else: K(x-.055,x+.055,2.43,2.5,1.575,1.762,A)
    lentera(-2.52); lentera(-.33)
    # sisi kanan teras terbuka ke carport: balok atas; dinding kiri, atap dak, plafon
    K(-.13,0,2.65,4.0,2.6,3.27,W,t=0); K(-.13,0,3.88,4.0,.0,2.6,W,t=0); K(-2.9,-2.77,2.65,3.8,0,3.27,W,t=0); K(-2.77,-2.755,2.65,4.0,.15,2.7,'bata',t=0)
    K(-2.77,-.13,2.65,4.0,2.7,2.74,'plafon',t=0); K(-2.77,-.13,2.65,4.0,3.05,3.12,W,t=0)
    for a in ((-2.9,0,2.5,2.66),(-2.9,-2.76,2.66,3.8),(-.14,0,2.66,4.0)): K(*a,3.27,3.30,W,t=.006)
    # lantai teras granit dengan langkan abu
    K(-2.15,-.67,2.5,2.53,.0,.13,A,t=0); K(-2.77,0,2.53,4.0,.0,.13,A,t=0)
    if rinci:
        X=[-2.75,-2.15,-1.55,-.95,-.35,.0]; Y=[2.65,3.2,3.8,4.0]
        for i in range(5):
            for j in range(3): K(X[i]+.0015,X[i+1]-.0015,Y[j]+.0015,Y[j+1]-.0015,.12,.152,'granit',t=.0015)
        K(CX-R,CX+R,2.495,2.6485,.12,.152,'granit',t=.004)
    else: K(-2.75,0,2.65,4.0,.12,.152,'granit'); K(CX-R,CX+R,2.495,2.65,.12,.152,'granit')
    # --- dinding pintu y=4 ---
    y=4.0
    for a in ((-2.755,-2.50,.15,2.7),(-.45,-.13,.15,2.7),(-2.50,-.45,2.5,2.7),(-2.50,-1.90,.15,.52),(-.87,-.45,.15,.52)): K(a[0],a[1],y,y+.12,a[2],a[3],W,t=0)
    jendela(-2.50,-1.90,.52,2.5,y+.03,2,4); jendela(-.87,-.45,.52,2.5,y+.03,1,4)
    m='alu_hitam'; K(-1.90,-1.86,y+.01,y+.1,.15,2.5,m,t=.004); K(-.91,-.87,y+.01,y+.1,.15,2.5,m,t=.004); K(-1.86,-.91,y+.01,y+.1,2.45,2.5,m,t=.004)
    K(-1.86,-1.16,y+.035,y+.09,.16,2.45,'kayu_pintu',t=.004); K(-1.155,-.91,y+.045,y+.09,.16,2.45,m,t=.004)
    if rinci: T([(-1.03,y-.02,.95),(-1.03,y-.02,1.85)],.013,L,8); [T([(-1.03,y-.02,z),(-1.03,y+.05,z)],.009,L,6) for z in (1.05,1.75)]
    # --- puncak segitiga: bingkai abu menjorok, soffit terang, kiri maju kanan dalam ---
    zt=7.0; ze=4.1; g=lambda x:zt-abs(x)*(zt-ze)/2.9; h=.25; yg=5.4
    P([(-2.9,ze),(0,zt),(2.9,ze),(2.9,ze-h),(0,zt-h),(-2.9,ze-h)],3.8,yg,A,t=.01)
    v=lambda x,d:g(x)-d
    for s in (-1,1): P([(s*2.75,v(2.75,h)),(0,v(0,h)),(0,v(0,h+.07)),(s*2.75,v(2.75,h+.07))],3.86,5.0,'plafon')
    P([(-2.75,2.7),(0,2.7),(0,v(0,h)),(-2.75,v(2.75,h))],4.0,4.12,W); P([(-.12,0),(0,0),(0,v(0,h)),(-.12,v(.12,h))],4.12,5.0,A)
    P([(0,0),(1.970,0),(1.970,v(1.970,h)),(0,v(0,h))],5.0,5.12,W); P([(1.970,0),(1.990,0),(1.990,v(1.990,h)),(1.970,v(1.970,h))],5.008,5.12,A)
    K(1.990,2.75,5.0,5.12,0,.45,W,t=0); P([(1.990,2.5),(2.75,2.5),(2.75,v(2.75,h)),(1.990,v(1.990,h))],5.0,5.12,W); K(2.67,2.75,5.0,5.12,.45,2.5,W,t=0); jendela(1.994,2.67,.45,2.5,4.99,2,4,.055)
    P([(-2.9,ZE-.1),(2.9,ZE-.1),(2.9,ze-h),(0,zt-h),(-2.9,ze-h)][0:2]+[(2.9,ze-.01),(0,zt-.01),(-2.9,ze-.01)],yg-.12,yg-.004,W)
    # kaki bingkai: muka depan dan dalam abu, luar putih
    for s in (-1,1):
        q=lambda a,b:(min(s*a,s*b),max(s*a,s*b)); z=ze-h
        kk=lambda a,b,y0,y1,z0,m:P([(s*a,z0),(s*b,z0),(s*b,v(b,h)+.02),(s*a,v(a,h)+.02)],y0,y1,m); kk(2.75,2.9,3.8,3.83,.0 if s>0 else 3.2,A); kk(2.75,2.79,3.83,5.0,.0 if s>0 else 2.7,A)
        yb=11.0 if s>0 else 9.5
        kk(2.77,2.9,3.83,yg,0,W); K(*q(2.76,2.9),yg-.01,yb+.15,0,ze-.04,W,t=0); K(*q(2.755,2.9),yg-.004,yb+.155,ze-.04,ze,A,t=.006)
        K(*q(2.76,2.9),yb+.15,12.87,0,2.97,W,t=0); K(*q(2.755,2.9),yb+.155,12.865,2.97,3.0,A,t=.006)
    # --- atap utama genteng beton dan dinding belakang ---
    zr=ZE+2.76*MR
    genteng(-1,yg-.005,9.65); genteng(1,yg-.005,11.15); bubungan(yg-.005,11.15)
    P([(-2.76,0),(0,0),(0,zr-.08),(-2.76,ZE-.08)],9.38,9.5,W); P([(0,0),(2.76,0),(2.76,ZE-.08),(0,zr-.08)],10.88,11.0,W); K(0,.12,9.5,11.0,0,zr-.1,W,t=0)
    i=len(O); K(0,.9,-.03,.02,.06,2.2,m,t=.004); K(.05,.85,-.045,.0,.08,2.15,'kayu_pintu',t=.004); pindah(i,-.05,9.5,0,180)
    i=len(O); jendela(-.35,.35,.9,2.2,-.035,2,3); K(-.36,.36,-.02,.03,.88,2.22,m,t=0); pindah(i,0,10.45,0,-90)
    i=len(O); jendela(-.6,.6,1.0,2.2,-.035,3,3); K(-.61,.61,-.02,.03,.98,2.22,m,t=0); pindah(i,-1.95,9.5,0,180)
    # --- halaman belakang, kamar mandi, tembok keliling ---
    K(-2.9,2.9,12.87,13,0,2.97,W,t=0); K(-2.9,2.9,12.865,13,2.97,3.0,A,t=.006)
    K(-2.76,.0,9.5,11.0,.0,.06,'granit',t=.004); K(.0,.9,11.0,12.87,.0,.06,'granit',t=.004); K(-2.76,.0,11.0,12.87,.0,.04,'rumput',t=0)
    K(.9,2.76,11.0,12.87,0,2.72,W,t=0); K(.82,2.76,11.0,12.87,2.72,2.82,A,t=.008)
    i=len(O); K(0,.75,-.03,.02,.06,2.1,m,t=.004); K(.04,.71,-.045,.0,.08,2.05,'kayu_pintu',t=.004); pindah(i,.9,11.95,0,-90)
    # --- kanopi carport: rangka hollow gelap, dua tiang depan, balok melintang ke kiri ---
    zz=lambda y:3.003+(y-.03)*.026; za=lambda y:2.78+(y-.12)*.014
    K(.012,2.9,.06,.12,2.78,3.0,L,t=.006); K(.07,2.75,4.93,4.99,2.98,zz(4.93),L,t=0); K(2.69,2.75,3.8,4.93,2.98,zz(3.8),L,t=0)
    for x0,x1,y1 in ((2.84,2.9,3.8),(.012,.07,4.99)): P([(.12,za(.12)),(y1,za(y1)),(y1,zz(y1)-.002),(.12,zz(.12)-.002)],x0,x1,L,'x',.006)
    K(-1.13,.012,.065,.115,2.83,2.91,L,t=.005); K(-1.13,-1.07,.06,.12,1.02,2.83,L,t=.005); K(2.84,2.9,.06,.12,.92,2.78,L,t=.005)
    if rinci:
        K(-1.15,-1.05,.03,.15,1.02,1.03,L,t=0); K(2.80,2.9,.03,.145,.92,.93,L,t=0)
        for i in range(1,6): y=.12+4.81*i/6; K(.07,2.84 if y<3.8 else 2.69,y-.02,y+.02,zz(y)-.065,zz(y)-.004,L,t=0)
        for x in (.75,1.43,2.11): P([(.12,zz(.12)-.08),(4.93,zz(4.93)-.08),(4.93,zz(4.93)-.01),(.12,zz(.12)-.01)],x-.02,x+.02,L,'x')
    for y0,y1,xb in ((.03,3.8,2.9),(3.8,4.998,2.748)):
        pr=[]; x=.0; i=0
        while x<xb-.001:   # gelombang trapesium tiap 32 cm, ditambah lekuk kecil di tengah (hanya L0)
            pr+=[(x,0),(x+.035,0),(x+.05,.045),(x+.085,.045),(x+.10,0)]+([(x+.19,0),(x+.20,.010),(x+.22,.010),(x+.23,0)] if rinci else []); x+=.32
        pr=[p for p in pr if p[0]<xb-.004]; pr.append((xb,0)); n=len(pr)
        v=[(x,y,zz(y)+q+d) for d in (0,-.004 if rinci else -.01) for y in (y0,y1) for x,q in pr]
        f=[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[(2*n+i+1,2*n+i,3*n+i,3*n+i+1) for i in range(n-1)]+[(2*n+i,2*n+i+1,i+1,i) for i in range(n-1)]+[(n+i,n+i+1,3*n+i+1,3*n+i) for i in range(n-1)]
        if not rinci: f=f[:n-1]; v=v[:2*n]+[(0,y0,zz(y0)-.01),(xb,y0,zz(y0)-.01),(xb,y1,zz(y1)-.01),(0,y1,zz(y1)-.01)]; f+=[(2*n+3,2*n+2,2*n+1,2*n)]
        else: f+=[(n-1,3*n-1,4*n-1,2*n-1)]
        J(v,f,L)
    o=satukan(O,'L0' if rinci else 'L1'); buang(o)
    if rinci: o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(38))
    o.data.calc_loop_triangles(); print('SEGITIGA',o.name,len(o.data.loop_triangles)); return o
def buang(o,ray=220):
    """Hapus sisi yang tidak pernah terlihat dari luar: tidak ada garis lurus dari muka sisi yang lolos ke udara di atas tanah."""
    b=bmesh.new(); b.from_mesh(o.data); b.normal_update(); tr=BVHTree.FromBMesh(b); rg=np.random.default_rng(3); N=rg.normal(size=(ray,3)); N/=np.linalg.norm(N,axis=1)[:,None]; N=[V(q) for q in N]
    def tampak(f):
        c=f.calc_center_median(); n=f.normal; vs=[q.co for q in f.verts]; tt=[]
        for l in range(1,len(vs)-1):
            A,B,C=vs[0],vs[l],vs[l+1]
            if (B-A).cross(C-A).dot(n)>1e-9 or len(vs)<5: tt+=[(A+B+C)/3]+[A*u+B*w+C*(1-u-w) for u,w in ((.9,.05),(.05,.9),(.05,.05),(.45,.45),(.1,.45),(.45,.1))]
        for k,d in enumerate(N):
            d=d if d.dot(n)>0 else -d
            if d.z<-.02 and c.z<.05: continue
            for p in tt if k<40 else tt[k%len(tt)::len(tt)]:
                q=p+n*.0008; h=tr.ray_cast(q,d)[0]
                if h is None and (d.z>=0 or True): 
                    if d.z>=0 or q.z+d.z*30>-60: return True
        return False
    # lantai tanah menahan garis ke bawah: sisi yang menghadap bawah di z<=0 selalu dibuang
    mati=[f for f in b.faces if f.calc_area()<1e-9 or (f.normal.z<-.9 and f.calc_center_median().z<.02) or not tampak(f)]
    print('BUANG',o.name,len(mati),'dari',len(b.faces)); bmesh.ops.delete(b,geom=mati,context='FACES'); b.to_mesh(o.data); b.free()
def bakar(o,berkas,uk):
    """Panggang bersama rumah sebelah, tetapi dinding batas x=+-2,9 memakai hasil tanpa tetangga (hanya terlihat pada rumah ujung, jangan hitam)."""
    p=os.path.join(HASIL,berkas); me=o.data; panggang(o,berkas,uk); A=np.load(p+'.npy'); uv=lambda:np.array([d.uv[:] for d in me.uv_layers['cahaya'].data]); u0=uv()
    panggang(o,berkas,uk,(-5.8,5.8)); C=np.load(p+'.npy'); u=uv(); assert np.abs(u-u0).max()<1e-4,'UV berubah antar panggang'
    k=np.zeros((uk,uk),bool); me.calc_loop_triangles(); Y,X=np.mgrid[:uk,:uk]+.5
    for t in me.loop_triangles:
        if abs(t.normal.x)<.99 or min(abs(me.vertices[i].co.x) for i in t.vertices)<2.895: continue
        a,b,c=[u[l]*uk for l in t.loops]; D=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(D)>1e-9: k|=np.all([((f[0]-e[0])*(Y-e[1])-(f[1]-e[1])*(X-e[0]))/D>=-.02 for e,f in ((a,b),(b,c),(c,a))],0)
    for _ in range(3): k=k|np.roll(k,1,0)|np.roll(k,-1,0)|np.roll(k,1,1)|np.roll(k,-1,1)
    k=k[::-1]; print('BATAS',berkas,k.mean(),C[k].mean(),'->',A[k].mean()); C[k]=A[k]; simpan_gambar(np.clip(C,0,1)**(1/2.2),p+'.png'); webp(p+'.png',os.path.join(ASET,berkas+'.webp'),86)
def bukti(a):
    foto(a+'-depan',(0,-4.94,2.217),(0,10,2.217),28.7,(1159,1238),48)
    foto(a+'-kiri',(-6.2,-6.2,3.0),(-.2,3.4,2.5),30,(1200,900),48); foto(a+'-kanan',(6.5,-6.0,3.6),(.2,3.4,2.4),30,(1200,900),48)
    foto(a+'-belakang',(-6.5,20,9.5),(0,8.5,2.2),34,(1200,900),48); foto(a+'-dekat',(-1.3,-.9,1.75),(-1.35,3,1.55),24,(1200,900),48)
    foto(a+'-atas',(5.5,-4.5,10.5),(.1,5.5,2),34,(1200,900),48)
if __name__=='__main__':
    mulai(); l1=bangun(False); l0=bangun(True); n=[len(q.data.loop_triangles) for q in (l0,l1)]
    if 'foto' in ARG:
        l1.hide_render=True; bukti('amarilis'); l1.hide_render=False; l0.hide_render=True
        foto('amarilis-L1',(5.5,-6.5,4.5),(0,4,2.4),30,(900,675),32); l0.hide_render=False
    assert 8000<=n[0]<=22000 and n[1]<=1300,n
    for o in (l0,l1):
        c=[q.co for q in o.data.vertices]; assert all(-2.9001<=q.x<=2.9001 and -.0001<=q.y<=13.0001 for q in c),'keluar kavling'
    for o in (l0,l1):   # genteng harus menghadap atas; normal terbalik pernah membuat buang() menghapusnya
        i=o.data.materials.find('genteng'); g=sum(q.area for q in o.data.polygons if q.material_index==i and q.normal.z>.3); assert g>27,('genteng hilang atau terbalik',g)
    if 'draf' not in ARG:
        for o,u in ((l0,1024),(l1,512)):
            for q in (l0,l1): q.hide_render=q is not o
            bakar(o,'amarilis-'+o.name,u)
        l0.hide_render=l1.hide_render=False; ekspor('amarilis',[l0,l1])
