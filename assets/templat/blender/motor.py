# Motor matic dan sepeda. Titik nol di tengah sumbu roda, di tanah, menghadap -y. Titik duduk, pegangan dan pedal mengikuti MOTOR/SEPEDA di orang.py.
# motor = matik 110 cc karburator 2012 (tanpa logo); motor_umum = matik rancangan pertama, disimpan sebagai cadangan.
# Pakai: bash blender/gpu.sh -b -P blender/motor.py -- motor sepeda
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from orang import *
def sdf(n,f,lo,hi,vx,tg,m,l1=.16):
    a,r=dari_sdf(n,f,lo,hi,vx,m,tg); l=r.copy(); l.data=r.data.copy(); bpy.context.scene.collection.objects.link(l); d=l.modifiers.new('d','DECIMATE'); d.ratio=max(8,tg*l1)/segitiga(l); terapkan(l); normal_dari(a,r,.35); normal_dari(l,r,.1); bpy.data.objects.remove(r); return a,l
def roda_kecil(R,ban,lebar,jari,rinci,spoke=False):
    s=30 if rinci else 14; O=[]; r=R-ban; t=lebar
    P=[(t*.55,r),(t,r+ban*.45),(t*.75,R-ban*.12),(0,R),(-t*.75,R-ban*.12),(-t,r+ban*.45),(-t*.55,r)] if rinci else [(t*.8,r),(0,R),(-t*.8,r)]
    O.append(putaran('ban',P,s,'karet',tajam=70)); mr='logam_terang' if spoke else 'logam_gelap'
    O.append(putaran('pelek',[(t*.62,r+.002),(t*.62,r-.012),(t*.25,r-.02),(-t*.25,r-.02),(-t*.62,r-.012),(-t*.62,r+.002)] if rinci else [(t*.6,r+.002),(0,r-.022),(-t*.6,r+.002)],s,mr,tajam=40))
    if spoke:
        for i in range(jari):
            a=2*math.pi*i/jari; g=1 if i%2 else -1; b=a+.35*(1 if i%4<2 else -1); O.append(tabung('j',[(g*.022,.022*math.cos(b),.022*math.sin(b)),(0,(r-.012)*math.cos(a),(r-.012)*math.sin(a))],.0013 if rinci else .0022,'logam_terang',3,False))
        O.append(putaran('hub',[(-.034,0),(-.034,.014),(-.025,.022),(.025,.022),(.034,.014),(.034,0)],8 if rinci else 5,'logam_terang'))
    else:
        for i in range(jari):
            a=2*math.pi*i/jari; O.append(tabung('j',[(0,.03*math.cos(a),.03*math.sin(a)),(0,r*.55*math.cos(a+.10),r*.55*math.sin(a+.10)),(0,(r-.012)*math.cos(a+.22),(r-.012)*math.sin(a+.22))],[.020,.012,.015],mr,5 if rinci else 3,False))
        O.append(putaran('hub',[(-.05,0),(-.05,.035),(.05,.035),(.05,0)],12 if rinci else 6,mr))
        if rinci: O.append(putaran('cakram',[(.045,.055),(.045,.105),(.049,.105),(.049,.055)],20,'logam_terang'))
    return gabung(O,'roda')
def node(n,o,p,L): o.name=n; o.location=p; o.parent=L; return o
def motor_umum():
    A,B=[],[]; yf,yb,R=-.64,.62,.283
    def tmb(p): A.append(p[0]); B.append(p[1])
    def k2(o,l1=True):
        A.append(o)
        if l1: q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); B.append(q)
    x=lambda Q:np.abs(Q[...,0]); Y=lambda Q:Q[...,1]; Z=lambda Q:Q[...,2]
    def muka(Q): # tameng depan
        q=Q.copy(); q[...,1]=Y(Q)+.42*x(Q)**2*-6*.18-.0; d=kapsul(q,(0,-.455,.40),(0,-.375,.93),.150,.118,(1.18,.62,1)); X=np.stack([x(Q),Y(Q),Z(Q)],-1); d=smin(d,kapsul(X,(.13,-.375,.40),(.155,-.345,.72),.040,.050,(1,.55,1)),.06); d=smin(d,kapsul(X,(.155,-.345,.72),(.08,-.33,.90),.050,.03,(1,.55,1)),.05); d=smin(d,kapsul(q,(0,-.50,.66),(0,-.43,.90),.085,.060,(1,.8,1)),.05)
        d=smax(d,(Y(Q)+.405+(Z(Q)-.40)*-.10-1.6*x(Q)**2),.012); return smax(d,-(np.hypot(Y(Q)-yf,Z(Q)-R)-R-.045),.012)
    tmb(sdf('muka',muka,(-.25,-.66,.22),(.25,-.25,1.05),.0085,950,'cat_mobil'))
    def dalam(Q): d=kapsul(Q,(0,-.36,.40),(0,-.315,.88),.150,.105,(1.12,.34,1)); return smin(d,balok(Q,(0,-.16,.285),(.135,.235,.028),.018),.05)
    tmb(sdf('dalam',dalam,(-.2,-.45,.22),(.2,.12,1.02),.010,500,'alu_hitam'))
    def badan(Q): # bodi belakang
        d=kapsul(Q,(0,.13,.46),(0,.60,.66),.150,.105,(.86,1,1)); d=smin(d,kapsul(Q,(0,.45,.67),(0,.90,.79),.105,.040,(1,1,.75)),.06); d=smin(d,kapsul(Q,(0,.10,.33),(0,.32,.42),.115,.12),.06); d=smin(d,kapsul(Q,(0,.115,.38),(0,.10,.66),.105,.100,(1.05,.95,1)),.06); d=smin(d,kapsul(Q,(0,.14,.655),(0,.52,.69),.098,.090),.05)
        d=smax(d,Z(Q)-.725-.16*np.clip(Y(Q)-.35,0,1),.012); d=smax(d,-(np.hypot(Y(Q)-yb,Z(Q)-R)-R-.055),.012); g=np.abs(Z(Q)-(.545+.30*(Y(Q)-.2)))-.004; return smax(d,-np.maximum(g,-(d+.007)),.003)
    tmb(sdf('badan',badan,(-.19,-.04,.18),(.19,1.0,.86),.0085,1300,'cat_mobil'))
    def jok(Q):
        zz=.755+.065*halus01(.36,.60,Y(Q))-.02*halus01(.0,.25,Y(Q)); q=Q.copy(); q[...,2]=Z(Q)-zz; w=.125-.055*halus01(.18,-.05,Y(Q))-.045*halus01(.55,.9,Y(Q)); d=balok(np.stack([Q[...,0]*.125/w,Y(Q),q[...,2]+.35*Q[...,0]**2],-1),(0,.405,0),(.125,.415,.040),.034); return d*.6
    tmb(sdf('jok',jok,(-.16,-.05,.66),(.16,.86,.96),.0085,420,'alu_hitam'))
    def sayap(Q): r=np.hypot(Y(Q)-yf,Z(Q)-R); d=np.maximum(np.abs(r-(R+.028)+x(Q)**2*3.0)-.006,x(Q)-.066); a=np.arctan2(Z(Q)-R,-(Y(Q)-yf)); return smax(d,np.abs(a-1.62)*R-.40,.02)
    tmb(sdf('sayap',sayap,(-.08,-1.0,.25),(.08,-.27,.64),.0075,420,'cat_mobil',.2))
    def setang(Q): d=gab(.05,elip(Q,(0,-.385,1.005),(.135,.082,.060)),kapsul(Q,(-.20,-.345,1.03),(.20,-.345,1.03),.024)); return d
    tmb(sdf('setang',setang,(-.25,-.5,.92),(.25,-.28,1.09),.0075,420,'cat_mobil'))
    def mesin(Q): d=gab(.03,balok(Q,(.075,.36,.30),(.075,.20,.075),.04),kapsul(Q,(.10,.36,.31),(.10,.62,.285),.075,.06,(.6,1,1)),kapsul(Q,(0,.18,.30),(0,.34,.33),.07)); return d
    tmb(sdf('mesin',mesin,(-.09,.05,.18),(.19,.72,.42),.009,420,'logam_gelap'))
    def knalpot(Q): return smax(kapsul(Q,(-.155,.34,.265),(-.165,.80,.345),.050,.044,(.85,1,1)),(Y(Q)-.80),.01)
    tmb(sdf('knalpot',knalpot,(-.24,.26,.18),(-.09,.84,.42),.009,220,'alu_hitam')); k2(putaran('ujung',[(.80,.030),(.812,.030),(.812,.018),(.78,.016)],10,'krom','y',(-.165,0,.345)),False)
    # lampu depan mengikuti tameng, lampu belakang, sein
    def lampu(g,o_=0): return lambda Q: smax(smax(muka(Q)-.004+o_,g(Q),.006),0*Z(Q)-1,.001)
    L=lambda Q:smax(np.abs(Z(Q)-.765-.55*x(Q)**1.2)-.045+.12*x(Q),Y(Q)+.40,.004)
    tmb(sdf('lampu',lampu(L),(-.2,-.66,.62),(.2,-.36,.95),.0065,220,'kaca'))
    for s in (-1,1): k2(tabung('siang',[(s*(.02+.10*t),-.520+.085*t**2+.028*t,.735+.075*t) for t in np.linspace(0,1,5)],.006,'plafon',4),False)
    tmb(sdf('ekor',lambda Q:elip(Q,(0,.905,.775),(.060,.040,.026)),(-.08,.85,.73),(.08,.96,.82),.007,90,'lampu_merah',.3))
    for s in (-1,1):
        k2(tabung('garpu',[(s*.068,yf,R),(s*.068,yf+.10,R+.24)],[.022,.019],'logam_terang',8)); k2(tabung('grip',[(s*.20,-.345,1.03),(s*.375,-.325,1.035)],[.0165,.0175],'karet',8)); k2(tabung('tuas',[(s*.19,-.375,1.02),(s*.25,-.405,1.02),(s*.34,-.395,1.02)],[.008,.007,.005],'logam_gelap',5),False)
        k2(tabung('tk',[(s*.17,-.36,1.05),(s*.205,-.375,1.13),(s*.235,-.37,1.19)],.006,'alu_hitam',5)); sp=sdf('spion',lambda Q,s=s:smax(elip(Q,(s*.255,-.365,1.225),(.068,.026,.043)),Y(Q)+.352,.005),(min(s*.18,s*.33),-.40,1.17),(max(s*.18,s*.33),-.34,1.28),.0055,120,'alu_hitam',.2); tmb(sp); k2(putaran('cr',[(-.3525,.030),(-.3515,0)],12,'krom','y')); 
        for q in ([A[-1],B[-1]]): q.scale=(1.75,1,1.05); q.location=(s*.255,0,1.225)
        k2(tabung('pij',[(s*.12,.36,.34),(s*.215,.37,.335)],.013,'karet',6),False)
    k2(tabung('leng',[(-.06,yb,R),(-.075,.42,.34)],.022,'logam_gelap',6),False); k2(tabung('per',[(.07,.66,.36),(.075,.60,.62)],.024,'logam_gelap',8),False); k2(tabung('per2',[(-.07,.66,.36),(-.075,.60,.62)],.024,'logam_gelap',8),False)
    sp=sdf('spak',lambda Q:smax(smax(np.abs(np.hypot(Y(Q)-yb,Z(Q)-R)-(R+.04))-.006,x(Q)-.055,.004),-(Y(Q)-yb-.10),.004),(-.07,.70,.25),(.07,.98,.62),.0075,130,'alu_hitam',.3); tmb(sp)
    for y,z,t in ((.968,.60,-.35),(-.565,.60,.0)): 
        if y<0: continue
        p=kotak('plat',-.115,.115,-.004,.004,-.048,.048,'plafon',.003); p.location=(0,y-.02,z); p.rotation_euler.x=t; k2(p)
        k2(tabung('dud',[(0,.86,.72),(0,y-.03,z+.03)],.02,'alu_hitam',5),False)
    k2(tabung('standar',[(.09,.30,.24),(.17,.42,.255)],.010,'logam_gelap',5),False); k2(kotak('karpet',-.115,.115,-.33,.03,.311,.318,'karet',.003),False)
    L0=gabung(A,'L0'); r=roda_kecil(R,.075,.045,5,True); H=[]
    for n,y in (('roda_depan',yf),('roda_belakang',yb)): o=bpy.data.objects.new(n,r.data); bpy.context.scene.collection.objects.link(o); H.append(node(n,o,(0,y,R),L0))
    bpy.data.objects.remove(r)
    for y in (yf,yb): q=roda_kecil(R,.075,.045,3,False); q.location.y=y; q.location.z=R; B.append(q)
    return L0,gabung(B,'L1'),H
def tabel(P,lebar=.02):
    """Kurva halus dari titik (z, nilai)."""
    z=np.linspace(P[0][0]-.1,P[-1][0]+.1,400); v=np.interp(z,*zip(*P)); k=np.exp(-.5*(np.arange(-60,61)*(z[1]-z[0])/lebar)**2); k/=k.sum(); v=np.convolve(np.pad(v,60,'edge'),k,'valid'); return lambda q:np.interp(q,z,v)
def poli(P,u,w):
    """Jarak bertanda ke poligon 2D."""
    d=np.full(u.shape,1e9); t=np.zeros(u.shape,bool)
    for i in range(len(P)):
        (a,b),(c,e)=P[i-1],P[i]; x,y=c-a,e-b; h=np.clip(((u-a)*x+(w-b)*y)/(x*x+y*y),0,1); d=np.minimum(d,np.hypot(u-a-h*x,w-b-h*y))
        if b!=e: t^=((b>w)!=(e>w))&(u<(c-a)*(w-b)/(e-b)+a)
    return np.where(t,-d,d)
def motor():
    A,B=[],[]; yf,yb,R=-.62,.62,.245
    def tmb(p): A.append(p[0]); B.append(p[1])
    def k2(o,l1=True):
        A.append(o)
        if l1: q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); B.append(q)
    x=lambda Q:np.abs(Q[...,0]); Y=lambda Q:Q[...,1]; Z=lambda Q:Q[...,2]
    # ---- tameng V: permukaan depan dari profil samping, tepi dari garis tampak depan ----
    yc=tabel([(.54,-.535),(.60,-.560),(.68,-.550),(.80,-.480),(.90,-.415),(1.0,-.355)]); wd=tabel([(.54,.055),(.60,.110),(.68,.165),(.76,.195),(.84,.190),(.92,.158),(.99,.132)],.015); yr=tabel([(.54,-.44),(.70,-.360),(.85,-.315),(1.0,-.285)])
    zi=lambda Q:.672+7.4*x(Q)**2; zo=lambda Q:.556+11.2*x(Q)**2
    def kulit_muka(Q): return (yc(Z(Q))+.10*x(Q)+1.75*x(Q)**2-Y(Q))*.82
    def muka(Q):
        d=smax(kulit_muka(Q),Y(Q)-yr(Z(Q)),.012); d=smax(d,(x(Q)-wd(Z(Q)))*.9,.018); d=smax(d,(zo(Q)-.016-Z(Q))*.5,.008); d=smax(d,Z(Q)-.975-.16*x(Q),.012)
        tengah=(zi(Q)+.004-Z(Q))*.5; d=np.minimum(d,smax(smax(kulit_muka(Q)-.007,tengah,.006),smax(x(Q)-wd(Z(Q))*.80,np.maximum(Z(Q)-.965,Y(Q)-yr(Z(Q))),.006),.006)); return d
    tmb(sdf('muka',muka,(-.23,-.62,.5),(.23,-.26,1.02),.0065,1250,'cat_mobil',0.095))
    def lensa(Q): return smax(smax(kulit_muka(Q)-.004,np.maximum(Z(Q)-zi(Q),zo(Q)-Z(Q))*.45,.004),Y(Q)+.345,.004)
    tmb(sdf('lensa',lensa,(-.22,-.62,.52),(.22,-.30,.95),.0055,320,'krom',.19)); B[-1].location.y=-.009
    tmb(sdf('reflektor',lambda Q:smax(kulit_muka(Q)-.0065,np.hypot(Q[...,0]/1.25,Z(Q)-.618)-.040,.004),(-.07,-.60,.55),(.07,-.50,.68),.005,60,'kaca',.3)); B[-1].location.y=-.012
    for k in range(3):
        P=[(q,float(yc(z_))+.10*abs(q)+1.75*q*q-.0085,z_) for q in np.linspace(-.042+.008*k,.042-.008*k,5) for z_ in [.755-.017*k+.30*abs(q)]]; k2(tabung('kisi',P,.0032,'alu_hitam',4),False)
    # ---- dek dan tameng dalam: hitam ----
    yd=tabel([(.24,-.285),(.40,-.285),(.60,-.330),(.80,-.315),(1.0,-.275)]); wl=tabel([(.24,.125),(.40,.150),(.55,.165),(.72,.158),(.90,.125),(1.0,.10)])
    def dalam(Q):
        d=smax(np.abs(Y(Q)-yd(Z(Q))+.045-.9*x(Q)**2)-.052,(x(Q)-wl(Z(Q)))*.9,.03); d=smax(d,np.maximum(Z(Q)-.965,.235-Z(Q)),.02); d=smin(d,kapsul(Q,(0,-.30,.62),(0,-.285,.90),.075,.055,(1,.75,1)),.05); d=smin(d,balok(Q,(0,-.135,.272),(.132,.215,.026),.016),.045); d=smin(d,balok(Q,(0,-.06,.225),(.085,.20,.035),.03),.03)
        return smax(d,-(np.hypot(Y(Q)-yf,Z(Q)-R)-R-.040),.012)
    tmb(sdf('dalam',dalam,(-.2,-.46,.17),(.2,.17,1.0),.009,760,'alu_hitam',0.095))
    # ---- bodi belakang: inti hitam, bilah warna menyapu dari buntut ke dek ----
    def inti(Q):
        d=kapsul(Q,(0,.13,.44),(0,.56,.70),.135,.085,(.92,1,1)); d=smin(d,kapsul(Q,(0,.42,.70),(0,.80,.835),.095,.036,(1,1,.8)),.06); d=smin(d,kapsul(Q,(0,.085,.33),(0,.075,.655),.108,.088,(1.05,.85,1)),.06); d=smin(d,kapsul(Q,(0,.10,.67),(0,.50,.70),.095,.085),.05)
        d=smax(d,Z(Q)-.715-.17*np.clip(Y(Q)-.30,0,1),.012); d=smax(d,-(np.hypot(Y(Q)-yb,Z(Q)-R)-R-.075),.015); return smax(d,.245-Z(Q),.02)
    bl=[(.835,.862),(.70,.800),(.50,.752),(.30,.715),(.20,.690),(.135,.560),(.085,.430),(.045,.310),(.085,.295),(.205,.350),(.330,.470),(.450,.590),(.590,.695),(.710,.770),(.82,.830)]
    bilah=lambda Q:smax(inti(Q)-.009,poli(bl,Y(Q),Z(Q)),.007)
    tmb(sdf('inti',inti,(-.18,-.05,.2),(.18,.88,.9),.0085,900,'alu_hitam',0.090)); tmb(sdf('bilah',lambda Q:smax(bilah(Q),.030-x(Q),.004),(-.18,.02,.27),(.18,.88,.9),.0065,1000,'cat_mobil',0.095))
    gs=[(.74,.800),(.48,.700),(.30,.575),(.115,.335),(.140,.335),(.33,.555),(.51,.675)]; a,l=sdf('striping',lambda Q:smax(smax(inti(Q)-.0115,poli(gs,Y(Q),Z(Q)),.002),.03-x(Q),.002),(-.18,.06,.33),(.18,.74,.83),.0055,260,'logam_gelap',0.112); A.append(a); bpy.data.objects.remove(l)
    def jok(Q):
        y=Y(Q); zz=.742+.055*halus01(.30,.46,y)+.012*halus01(.45,.70,y)-.012*halus01(.02,.20,y)*(1-halus01(.20,.34,y)); w=.125-.055*halus01(.18,-.03,y)-.050*halus01(.45,.72,y); d=balok(np.stack([Q[...,0]*.125/w,y,Z(Q)-zz+.35*Q[...,0]**2],-1),(0,.335,0),(.125,.355,.034),.030); return d*.6
    tmb(sdf('jok',jok,(-.16,-.05,.65),(.16,.74,.88),.0085,420,'alu_hitam',.09))
    # ---- spakbor depan berparuh ----
    def sayap(Q):
        r=np.hypot(Y(Q)-yf,Z(Q)-R); a=np.arctan2(Z(Q)-R,-(Y(Q)-yf)); w=.048+.036*halus01(.55,1.25,a)-.012*halus01(1.9,2.6,a); d=smax(np.abs(r-(R+.030)+x(Q)**2*4.5)-.006,(x(Q)-w)*.9,.006); return smax(d,np.maximum(.62-a,a-2.45)*R,.02)
    tmb(sdf('sayap',sayap,(-.095,-.93,.28),(.095,-.34,.55),.0065,460,'cat_mobil',0.112))
    # ---- batok, setang, spion ----
    batok=lambda Q:smax(gab(.04,elip(Q,(0,-.345,1.005),(.120,.085,.050)),kapsul(Q,(-.155,-.300,1.012),(.155,-.300,1.012),.026)),.968-Z(Q)-.35*(Y(Q)+.36),.012)
    tmb(sdf('batok',lambda Q:smax(batok(Q),Y(Q)+.315-.25*x(Q),.004),(-.22,-.45,.93),(.22,-.22,1.08),.0065,360,'cat_mobil',0.112)); tmb(sdf('batok_b',lambda Q:smax(batok(Q)-.0-.0,-(Y(Q)+.317-.25*x(Q)),.004),(-.22,-.45,.93),(.22,-.22,1.08),.0075,200,'alu_hitam',0.112))
    k2(putaran('spido',[(.0,.0),(.0,.040),(-.006,.043)],14,'kaca','z',(0,0,0)),False); A[-1].location=(0,-.300,1.046); A[-1].scale=(1.35,.8,-1); A[-1].rotation_euler.x=.45
    for s in (-1,1):
        k2(tabung('garpu',[(s*.062,yf,R),(s*.062,yf+.085,R+.235),(s*.062,yf+.13,R+.36)],[.024,.018,.016],'logam_gelap',8)); k2(tabung('grip',[(s*.17,-.300,1.012),(s*.355,-.278,1.012)],[.0165,.0175],'karet',8)); k2(tabung('tuas',[(s*.165,-.330,1.005),(s*.23,-.358,1.004),(s*.325,-.345,1.004)],[.008,.007,.005],'logam_terang',5),False)
        k2(tabung('tk',[(s*.135,-.315,1.03),(s*.160,-.325,1.11),(s*.200,-.318,1.180)],.0055,'alu_hitam',5)); tmb(sdf('spion',lambda Q:smax(elip(Q,(0,-.315,0),(.068,.026,.043)),Y(Q)+.302,.005),(-.08,-.35,-.05),(.08,-.29,.05),.0055,120,'alu_hitam',0.112)); k2(putaran('cr',[(-.3025,.030),(-.3015,0)],12,'krom','y'),False)
        for q in (A[-2],B[-1]): q.location=(s*.215,0,1.215)
        for q in (A[-1],): q.scale=(1.75,1,1.05); q.location=(s*.215,0,1.215)
        k2(tabung('pij',[(s*.11,.37,.315),(s*.205,.38,.310)],.012,'karet',6),False)
    # ---- buntut: lampu, behel, spakbor plat ----
    tmb(sdf('ekor',lambda Q:smax(elip(Q,(0,.790,.822),(.078,.085,.040)),-(Y(Q)-.775+.35*x(Q)),.004),(-.09,.70,.77),(.09,.90,.88),.006,110,'lampu_merah',0.168))
    k2(tabung('behel',[(.080,.54,.785),(.094,.64,.822),(.084,.76,.862),(.035,.815,.878),(-.035,.815,.878),(-.084,.76,.862),(-.094,.64,.822),(-.080,.54,.785)],.013,'alu_hitam',6),False); B.append(tabung('behel1',[(.090,.60,.81),(.05,.81,.875),(-.05,.81,.875),(-.090,.60,.81)],.013,'alu_hitam',3,False))
    k2(prisma('dudukan',[(.70,.775),(.80,.800),(.985,.555),(.965,.545),(.80,.735)],-.045,.045,'alu_hitam','x',.004)); p=kotak('plat',-.115,.115,-.003,.003,-.045,.045,'plafon'); p.location=(0,.935,.655); p.rotation_euler.x=.62; k2(p)
    for s in (-1,1): k2(tabung('sein',[(s*.040,.880,.725),(s*.078,.875,.728),(s*.105,.875,.730)],[.010,.021,.008],'lampu_merah',6),False)
    # ---- mesin, CVT, knalpot, sokbreker ----
    def mesin(Q): d=gab(.03,kapsul(Q,(.095,.27,.275),(.100,.60,.250),.078,.070,(.55,1,1)),kapsul(Q,(0,.14,.300),(0,.32,.300),.062),balok(Q,(.02,.33,.29),(.085,.10,.070),.03)); return smin(d,elip(Q,(.125,.29,.275),(.030,.060,.060)),.01)
    tmb(sdf('mesin',mesin,(-.10,.06,.17),(.17,.70,.40),.0085,460,'logam_gelap',.09)); tmb(sdf('filter',lambda Q:balok(Q,(.095,.50,.405),(.040,.095,.048),.025),(.04,.38,.34),(.15,.61,.47),.010,120,'alu_hitam',0.140))
    def knalpot(Q): d=kapsul(Q,(-.150,.42,.275),(-.165,.80,.335),.058,.050,(.80,1,1)); return smax(smin(d,kapsul(Q,(-.10,.24,.225),(-.145,.44,.265),.020,.026),.03),Y(Q)-.815+.3*(Z(Q)-.33),.012)
    tmb(sdf('knalpot',knalpot,(-.23,.20,.17),(-.05,.86,.42),.0085,330,'alu_hitam',.09)); k2(putaran('ujung',[(.812,.026),(.828,.026),(.828,.016),(.80,.014)],10,'logam_terang','y',(-.165,0,.335)),False)
    n=13; k2(tabung('sok',[(.088-.012*t,.665-.115*t,.300+.345*t) for t in np.linspace(0,1,n)],[.016]+[.031 if i%2 else .022 for i in range(n-2)]+[.018],'logam_gelap',8),False); A[-1].data.polygons.foreach_set('use_smooth',[False]*len(A[-1].data.polygons)); q=tabung('sok1',[(.088,.665,.300),(.076,.55,.645)],.026,'logam_gelap',4); B.append(q)
    k2(tabung('leng',[(-.055,yb,R),(-.070,.36,.29)],.022,'logam_gelap',6),False)
    tmb(sdf('spak',lambda Q:smax(smax(np.abs(np.hypot(Y(Q)-yb,Z(Q)-R)-(R+.032))-.006,x(Q)-.050,.004),np.maximum(-(Z(Q)-R-.13),-(Y(Q)-yb-.03)),.004),(-.07,.60,.25),(.07,.94,.58),.0075,120,'alu_hitam',0.168))
    for s in (-1,1): k2(tabung('standar',[(s*.060,.33,.225),(s*.095,.44,.115),(s*.120,.47,.100)],.010,'logam_gelap',5),False)
    k2(kotak('karpet',-.112,.112,-.30,.02,.297,.303,'karet',.002),False)
    L0=gabung(A,'L0'); r=roda_kecil(R,.052,.040,5,True); H=[]
    for n,y in (('roda_depan',yf),('roda_belakang',yb)): o=bpy.data.objects.new(n,r.data); bpy.context.scene.collection.objects.link(o); H.append(node(n,o,(0,y,R),L0))
    bpy.data.objects.remove(r)
    for y in (yf,yb): q=roda_kecil(R,.052,.040,5,False); q.location.y=y; q.location.z=R; B.append(q)
    return L0,gabung(B,'L1'),H
def sepeda():
    yf,yb,R=-.56,.49,.335; bb=V(SEPEDA['engkol']); O=[]; W='cat_mobil'
    def buat(n,rinci):
        s=n; O=[]; T=lambda P,r,m,k=8,t=True:O.append(tabung('t',P,r,m,max(3,k if rinci else k//2),t and rinci))
        ks=V((0,.215,.80)); kp=V((0,-.395,.86)); kb=V((0,-.435,.70)); 
        T([bb,ks],.0155,W); T([kp+V((0,-.008,-.03)),ks+V((0,-.005,-.06))],.015,W); T([kb+V((0,.0,.02)),bb],.018,W); T([kp,kb],.021,W)
        for x in (-1,1): T([bb+V((x*.03,.03,0)),(x*.060,yb,R)],.010,W,6); T([ks+V((x*.016,.0,-.05)),(x*.058,yb,R)],.009,W,6); T([kb+V((x*.030,-.004,-.02)),(x*.050,-.505,.52),(x*.050,yf,R)],[.013,.012,.009],W,6)
        T([ks,V((0,.235,.875))],.0125,'logam_terang'); T([kp,V((0,-.375,.94)),V((0,-.41,.985))],[.014,.014,.013],'logam_terang')
        g=SEPEDA['tangan']; st=[(-g[0]-.05,g[1]+.02,g[2]),(-g[0]+.08,g[1]-.03,g[2]),(-.08,-.41,.99),(.08,-.41,.99),(g[0]-.08,g[1]-.03,g[2]),(g[0]+.05,g[1]+.02,g[2])]; T(st,.0115,'logam_terang'); 
        for x in (-1,1): T([(x*(g[0]-.06),g[1]-.022,g[2]),(x*(g[0]+.052),g[1]+.0205,g[2])],.0165,'karet')
        if rinci:
            for x in (-1,1): T([(x*.17,-.395,1.0),(x*.21,-.43,1.0),(x*.27,-.415,1.0)],.005,'logam_gelap',5); T([(x*.19,-.41,1.0),(x*.10,-.47,.96),(0,-.43,.83)],.003,'karet',4)
            for y0,a0,a1 in ((yf,.35,2.25),(yb,.75,2.95)): 
                v=[]; f=[]; N=14
                for i in range(N): a=a0+(a1-a0)*i/(N-1); c_,s_=math.cos(a),math.sin(a); v+=[(x,y0-(R+q)*c_,R+(R+q)*s_) for x,q in ((-.030,.008),(-.016,.020),(.016,.020),(.030,.008))]
                f=[(i*4+j,i*4+j+1,i*4+5+j,i*4+4+j) for i in range(N-1) for j in range(3)]; q=jala('sp',v,f,'logam_gelap'); d=q.modifiers.new('s','SOLIDIFY'); d.thickness=.002; terapkan(q); O.append(tajamkan(q,50))
            T([(.03,bb.y-.0,bb.z+.055),(.03,yb,R+.028)],.004,'logam_gelap',4); T([(.03,bb.y,bb.z-.055),(.03,yb,R-.028)],.004,'logam_gelap',4); O.append(putaran('gir',[(.026,.010),(.026,.034),(.034,.034),(.034,.010)],12,'logam_gelap','x',(0,yb,R)))
            T([(-.03,.30,.52),(-.12,.40,.02+.02)],.007,'logam_gelap',5) if 0 else None
            # boncengan
            for x in (-1,1): T([(x*.055,.24,.70),(x*.055,.66,.70)],.006,'logam_gelap',5); T([(x*.055,.60,.70),(x*.062,yb,R)],.005,'logam_gelap',5)
            for y in (.30,.42,.54,.655): T([(-.055,y,.70),(.055,y,.70)],.005,'logam_gelap',4)
            O.append(putaran('pantul',[(.672,0),(.672,.022),(.664,.024)],10,'lampu_merah','y',(0,0,.665)))
        a,r=dari_sdf('sadel',lambda Q:elip(np.stack([Q[...,0]/(.35+.65*halus01(.10,.30,Q[...,1])),Q[...,1],Q[...,2]+.0*Q[...,0]],-1),(0,.225,.888),(.078,.140,.026))*.45,(-.1,.06,.85),(.1,.38,.93),.0065,'karet',170 if rinci else 40); normal_dari(a,r,.2); bpy.data.objects.remove(r); O.append(a)
        return O
    def engkol(rinci):
        O=[putaran('as',[(-.075,0),(-.075,.012),(.075,.012),(.075,0)],8,'logam_terang')]; b=SEPEDA['lengan']
        for x,g in ((1,1),(-1,-1)): O.append(tabung('l',[(x*.070,0,0),(x*.078,0,g*b)],[.013,.009],'logam_terang',6 if rinci else 3))
        O.append(putaran('gigi',[(.034,.014),(.034,.082),(.029,.086),(.026,.082),(.026,.014)],22 if rinci else 8,'logam_gelap')); return O
    def pedal(s,rinci): c=SEPEDA['pedal']*s-.078*s; return kotak('pedal',c-.045 if s>0 else c-.045,c+.045,-.040,.040,-.012,.010,'karet',.004 if rinci else 0)
    L0=gabung(buat('L0',True),'L0'); H=[]; r=roda_kecil(R,.040,.021,24,True,True)
    for n,y in (('roda_depan',yf),('roda_belakang',yb)): o=bpy.data.objects.new(n,r.data); bpy.context.scene.collection.objects.link(o); H.append(node(n,o,(0,y,R),L0))
    bpy.data.objects.remove(r); e=node('engkol',gabung(engkol(True),'engkol'),bb,L0); H.append(e); b=SEPEDA['lengan']
    for n,s in (('pedal_ki',1),('pedal_ka',-1)): H.append(node(n,gabung([pedal(s,True)],n),(s*.078,0,s*b),e))
    B=buat('L1',False); 
    for y in (yf,yb): q=roda_kecil(R,.040,.021,8,False,True); q.location.y=y; q.location.z=R; B.append(q)
    for q in engkol(False): q.location=bb; B.append(q)
    for s in (1,-1): q=pedal(s,False); q.location=bb+V((s*.078,0,s*b)); B.append(q)
    return L0,gabung(B,'L1'),H
if __name__=='__main__':
    for n in sys.argv[sys.argv.index('--')+1:]:
        t0=time.time(); mulai(); L0,L1,H=globals()[n](); cm=mat('cat_mobil').node_tree.nodes['Principled BSDF'].inputs; cm['Base Color'].default_value=(*lin((.62,.04,.05) if n!='sepeda' else (.10,.30,.34)),1); cm['Coat Weight'].default_value=.7
        print(n,'L0 total',segitiga(L0)+sum(segitiga(o) for o in H),'L1',segitiga(L1),'detik',round(time.time()-t0,1)); ekspor2(n,[L0,L1]+H); bpy.context.view_layer.update()
        jala('lantai',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],'paving'); L1.hide_render=True
        for b,dr in (('dpn',(2.2,-2.6,1.25)),('blk',(-2.2,2.6,1.35)),('sisi',(4.2,0,.75)))+((('muka',(.25,-3.4,1.0)),('kanan',(-4.2,0,.75))) if n=='motor' else ()): foto(n+'-'+b,dr,(0,.05,.58),55 if b not in ('sisi','kanan') else 62,(760,560),24,alas=False)
        L1.hide_render=False; L0.hide_render=True
        for o in H: o.hide_render=True
        foto(n+'-L1',(2.2,-2.6,1.25),(0,.05,.58),55,(760,560),12,alas=False)
