# Warga tur 3D: tubuh, pakaian dan rambut dari medan jarak, kulit bertulang 20 ruas, klip jalan/diam/lambai/sapu/duduk/kayuh.
# Pakai: bash blender/gpu.sh -b -P blender/orang.py -- ibu bapak ...   (tambah 'cepat' = tanpa render klip)
# Menghadap -y. Akhiran _ki = kiri tokoh (+x), _ka = kanan tokoh (-x). Warna titik 'warna' memuat warna x celah gelap (AO).
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pustaka_warga import *; import retarget
from mathutils import Quaternion as Qt
# titik duduk dipakai bersama motor.py dan sepeda.py (koordinat kendaraan)
MOTOR=dict(pantat=(0,.22,.775),kaki=(.105,-.17,.305),tangan=(.285,-.287,1.014),jari=.0)
SEPEDA=dict(pantat=(0,.235,.905),engkol=(0,.03,.30),lengan=.165,pedal=.125,tangan=(.255,-.36,1.02),langkah=3.7)
KULIT=(.60,.415,.305); HITAM=(.045,.038,.034)
S=dict(
 ibu=dict(H=1.56,u=0,p=1,baju=dict(hem=.375,mekar=.028,lengan='panjang',longgar=.012,w=(.40,.50,.44)),celana=dict(hem=.055,longgar=.024,mekar=.018,w=(.17,.17,.20)),hijab=(.66,.55,.46),kaki='sepatu',ws=(.20,.15,.12),kulit=(.66,.47,.35),klip=('jalan','lari','diam','lambai'),D=1.04,T=1.12),
 bapak=dict(H=1.68,u=0,p=0,perut=.022,baju=dict(hem=.475,mekar=.004,lengan='pendek',longgar=.010,w=(.20,.30,.42),kerah=(.15,.23,.33)),celana=dict(hem=.045,longgar=.014,mekar=.006,w=(.45,.40,.32)),rambut='pendek',kaki='sandal',ws=(.13,.10,.08),kulit=(.55,.375,.27),klip=('jalan','lari','diam','sapu'),D=1.18,T=1.14),
 remaja=dict(H=1.66,u=.12,p=0,kurus=-.004,baju=dict(hem=.475,mekar=.008,lengan='pendek',longgar=.014,w=(.74,.73,.69)),celana=dict(hem=.05,longgar=.008,mekar=.0,w=(.19,.25,.35)),rambut='tebal',kaki='sepatu',ws=(.80,.79,.77),kulit=(.61,.42,.31),klip=('jalan','lari','diam','lambai'),D=1.20,T=1.10),
 anak_l=dict(H=1.24,u=.8,p=0,kurus=-.003,baju=dict(hem=.46,mekar=.010,lengan='pendek',longgar=.012,w=(.72,.47,.18)),celana=dict(hem=.285,longgar=.018,mekar=.012,w=(.17,.21,.30)),rambut='pendek',kaki='sandal',ws=(.16,.20,.28),kulit=(.57,.39,.28),klip=('jalan','lari','diam','lambai'),D=.88,T=.90),
 anak_p=dict(H=1.10,u=1,p=1,kurus=-.003,baju=dict(hem=.33,mekar=.045,lengan='pendek',longgar=.010,w=(.72,.42,.44)),celana=dict(hem=.09,longgar=.004,mekar=0,w=(.80,.78,.74)),rambut='kuncir',kaki='sepatu',ws=(.70,.32,.35),kulit=(.63,.45,.335),klip=('jalan','lari','diam','lambai'),D=.76,T=.84),
 motor=dict(H=1.67,u=0,p=0,baju=dict(hem=.475,mekar=.002,lengan='panjang',longgar=.018,w=(.15,.24,.21),kerah=(.10,.17,.15)),celana=dict(hem=.05,longgar=.012,mekar=0,w=(.18,.22,.30)),helm=(.075,.08,.09),kaki='sepatu',ws=(.10,.10,.11),kulit=(.57,.39,.285),klip=('duduk_motor',)),
 sepeda=dict(H=1.64,u=0,p=0,kurus=-.003,baju=dict(hem=.475,mekar=.004,lengan='pendek',longgar=.012,w=(.20,.42,.46)),celana=dict(hem=.055,longgar=.009,mekar=0,w=(.13,.13,.15)),rambut='tebal',kaki='sepatu',ws=(.70,.70,.70),kulit=(.59,.405,.30),klip=('kayuh',)))
SUDUT=35
def rangka_titik(c):
    H,u=c['H'],c['u']; f=lambda a,b:(a+(b-a)*u)*H; w=.096 if c['p'] else .103; J={}
    hh=f(.137,.183); J['hh']=hh; J['pinggul']=V((0,0,f(.535,.50))); J['perut']=V((0,0,f(.60,.565))); J['dada']=V((0,0,f(.70,.665))); J['leher']=V((0,.008*H,f(.828,.79))); J['kepala']=V((0,.002*H,f(.870,.832))); J['puncak']=V((0,.002*H,H))
    a=math.radians(SUDUT); d=V((math.sin(a),0,-math.cos(a)))
    for k,s in (('ki',1),('ka',-1)):
        D=V((d.x*s,0,d.z)); J['bahu_'+k]=V((s*w*H*(1-.06*u),.004*H,f(.788,.750))); J['siku_'+k]=J['bahu_'+k]+D*f(.170,.160); J['perg_'+k]=J['siku_'+k]+D*f(.146,.138); J['jari_'+k]=J['perg_'+k]+D*f(.10,.095)
        x=s*.050*H; J['paha_'+k]=V((x,0,f(.510,.475))); J['lutut_'+k]=V((x*.98,-.004*H,f(.280,.262))); J['kaki_'+k]=V((x*.95,.008*H,f(.046,.052))); J['ujung_'+k]=J['kaki_'+k]+V((0,-.085*H,-f(.03,.034)))
    return J
def tulang_daftar(J,H):
    B={'pinggul':(None,'pinggul','perut',.085),'perut':('pinggul','perut','dada',.080),'dada':('perut','dada','leher',.085),'leher':('dada','leher','kepala',.035),'kepala':('leher','kepala','puncak',.06)}
    for k in ('ki','ka'): B.update({'lengan_'+k:('dada','bahu_'+k,'siku_'+k,.030),'hasta_'+k:('lengan_'+k,'siku_'+k,'perg_'+k,.022),'tangan_'+k:('hasta_'+k,'perg_'+k,'jari_'+k,.018),'paha_'+k:('pinggul','paha_'+k,'lutut_'+k,.046),'betis_'+k:('paha_'+k,'lutut_'+k,'kaki_'+k,.030),'kaki_'+k:('betis_'+k,'kaki_'+k,'ujung_'+k,.026)})
    return {n:(p,J[a],J[b],r*H) for n,(p,a,b,r) in B.items()}
def derau(P,f,s=0):
    x,y,z=(P*f).T if P.ndim==2 else np.moveaxis(P*f,-1,0)
    return (np.sin(x*1.0+1.7*np.sin(y*.8+s)+s)+np.sin(y*1.3+1.5*np.sin(z*.9+2*s))+np.sin(z*1.1+1.6*np.sin(x*.7-s)))/3
def lapis(Q,Z,RX,RY,YC=None,e=2.2):
    """Medan jarak penampang elips yang berubah menurut z."""
    z=Q[...,2]; rx,ry=kurva(list(zip(Z,RX)))(z),kurva(list(zip(Z,RY)))(z); yc=kurva(list(zip(Z,YC)))(z) if YC else 0
    k=(np.abs(Q[...,0]/rx)**e+np.abs((Q[...,1]-yc)/ry)**e)**(1/e); return (k-1)*np.minimum(rx,ry)
def tubuh(c,J):
    H,u=c['H'],c['u']; g=c.get('kurus',0); pr=c.get('perut',0)
    zz=np.array([.44,.50,.56,.62,.69,.755,.795,.82,.845]); zz=zz*(1-.045*u)*H
    rx=np.array([.092,.100,.098,.088 if c['p'] else .092,.098,.103,.080,.048,.036])*H*(1-.03*u)+g; ry=np.array([.068,.074,.072,.064,.072,.068,.052,.040,.036])*H*(1+.06*u)+g+pr*np.array([.2,.6,1,1,.6,.2,0,0,0]); yc=np.array([0,.003,0,-.001,-.002,.002,.005,.007,.007])*H-pr*np.array([.1,.5,1,1,.5,.1,0,0,0])
    F={}
    F['badan']=lambda Q,o=0:lapis(Q,list(zz),list(rx+o),list(ry+o),list(yc))
    F['lengan']=lambda Q,k,o=0,o2=0,ke=1.:gab(.02,kapsul(Q,J['bahu_'+k],J['siku_'+k],.0285*H+g+o,.026*H+g+o*.8+o2*.4),kapsul(Q,J['siku_'+k],J['siku_'+k].lerp(J['perg_'+k],ke),.0255*H+g+o*.8+o2*.4,.0165*H+g*.5+o*.7+o2))
    F['kaki']=lambda Q,k,o=0,o2=0:gab(.03,kapsul(Q,J['paha_'+k],J['lutut_'+k],.050*H+g+o,.034*H+g*.7+o),kapsul(Q,J['lutut_'+k],J['kaki_'+k],.033*H+g*.7+o,.023*H+g*.4+o+o2),kapsul(Q,J['lutut_'+k]+V((0,.012*H,-.03*H)),J['lutut_'+k]+V((0,.012*H,-.10*H)),.030*H+g*.6+o,.026*H+g*.5+o))
    return F
def kepala_f(c,J):
    s=J['hh']/.225; p=c['p']; u=c['u']; zc=J['puncak'].z-.112*s; o=np.array([0,J['kepala'].y,zc]); lh=J['leher']
    L=lambda Q:(Q-o)/s
    def f(Q):
        q=L(Q); d=elip(q,(0,.012,.034),(.0745,.092,.080)); d=smin(d,elip(q,(0,-.022,-.036+.006*u),(.057-.002*p+.004*u,.064,.076-.010*u)),.04); d=smin(d,elip(q,(0,-.063,-.090+.010*u),(.021-.004*p,.019,.016)),.030)
        for x in (-1,1):
            d=smin(d,elip(q,(x*.036,-.058,-.024),(.022,.021,.023+.004*u)),.03); d=smin(d,kapsul(q,(x*.006,-.079,.021),(x*.042,-.066,.022),.0105-.002*p,.008),.022)
            d=smax(d,-elip(q,(x*.0315,-.099,.004),(.018,.016,.0115)),.018); d=d if c.get('hijab') else smax(smin(d,elip(q,(x*.0745,.014,-.004),(.007,.017,.030)),.008),-elip(q,(x*.084,.008,-.002),(.007,.009,.017)),.006)
        ns=.9-.25*u; d=smin(d,kapsul(q,(0,-.082,.012),(0,-.088-.013*ns,-.019),.0065,.0105*ns+.001),.014)
        for x in (-1,1): d=smin(d,elip(q,(x*.011*ns,-.091,-.023),(.0075,.009,.0065)),.007)
        d=smin(d,elip(q,(0,-.080,-.052),(.026,.013,.018)),.02); d=smin(d,elip(q,(0,-.0925,-.0475),(.021,.0065,.0048)),.005); d=smin(d,elip(q,(0,-.0905,-.0575),(.0175,.0068,.0058)),.005)
        n0=(lh-V(o))/s; lr=.050-.008*p-.006*u; return smin(d,kapsul(q,(0,.022,-.055),(n0.x,n0.y+.006,n0.z-.035),lr,lr*1.12),.022)
    return f,L,o,s
def rambut_f(c,L,s):
    j=c.get('rambut'); vol={'pendek':.009,'tebal':.017,'kuncir':.010}[j]; h=kurva([(-.12,.064),(-.075,.060),(-.045,.044),(-.030,.004),(-.012,-.006),(.012,.030),(.030,.018),(.045,-.045),(.10,-.066)]) if j!='tebal' else kurva([(-.12,.048),(-.075,.046),(-.048,.030),(-.032,-.010),(-.010,-.014),(.012,.020),(.030,.006),(.045,-.058),(.10,-.078)])
    def f(Q):
        q=L(Q); a=np.arctan2(q[...,0],q[...,1]+.02); w=.0022*np.sin(a*26+4*np.sin(q[...,2]*60))+.0016*np.sin(a*47+q[...,2]*90)
        d=elip(q,(0,.013,.036),(.0755+vol*.7,.093+vol*.8,.081+vol*1.15)); d=smin(d,elip(q,(0,.045,-.02),(.058+vol*.4,.058+vol*.5,.062)),.03)
        d=smax(d+w,h(q[...,1])-q[...,2]+.003*np.sin(q[...,0]*150),.007)
        if j=='kuncir':
            for z0,z1,y0,y1,r0,r1 in ((.03,.0,.115,.150,.020,.030),(.0,-.075,.150,.150,.030,.022),(-.075,-.125,.150,.135,.022,.005)): d=smin(d,kapsul(q,(0,y0,z0),(0,y1,z1),r0,r1)+w*1.4,.014)
        return d*s
    return f
def hijab_f(c,J,L,s,bj):
    """Kerudung: tudung kepala, leher, lalu jatuhan yang selalu menempel di luar baju. f.hem(q) = tepi bawah."""
    H=c['H']; n=J['leher']; z0=n.z; hem=lambda Q:z0-np.where(Q[...,1]<0,.158,.170)*H+.42*np.clip(np.abs(Q[...,0])-.03*H,0,.2)
    def f(Q):
        q=L(Q); a=np.arctan2(Q[...,0],-Q[...,1]); z=Q[...,2]; d=smin(elip(q,(0,.013,.034),(.0850,.103,.0915)),elip(q,(0,-.018,-.040),(.0735,.073,.083)),.045); d=smin(d,kapsul(q,(0,.030,-.02),(0,.034,-.125),.070,.072),.04)
        lb=np.sqrt((q[...,0]/.0525)**2+((q[...,2]+.012)/.075)**2); lb=(lb-1)*.055; d=smax(d,-np.maximum(lb,q[...,1]+.012),.006)*s
        t=1-halus01(z0-.10*H,z0+.02*H,z); lip=.0050*np.sin(a*7+1.3*np.sin(a*2)+z*9)*(.25+t)+.0025*np.sin(a*13+z*14)*t
        b=np.maximum(bj(Q)-.013,z-(z0+.03*H)); k=kapsul(Q,V((0,-.012*H,z0+.045*H)),V((0,-.010*H,z0-.085*H)),.044*H,.092*H,(1.12,.82,1)); d=smin(smin(d,b,.035),k,.045)-lip*.8
        return smax(d,hem(Q)-z,.007)
    f.hem=hem; return f
def baju_f(c,J,F):
    b=c['baju']; H=c['H']; o=b['longgar']; hem=b['hem']*H; pj=b['lengan']=='panjang'; zp=J['pinggul'].z
    def f(Q):
        z=Q[...,2]; t=np.clip((J['dada'].z-z)/(J['dada'].z-hem),0,1); lp=.0045*derau(Q*np.array([1,1,.45]),46,1.)*(.4+t)+.003*derau(Q,80,2.)
        zz=[hem-.03,zp,J['perut'].z]; d=F['badan'](Q,o)
        # bagian bawah jatuh lurus dari pinggang
        rx=[.108*H+o+b['mekar'],.107*H+o+b['mekar']*.35,.090*H+o]; ry=[.085*H+o+b['mekar'],.079*H+o+b['mekar']*.35,.068*H+o]; pr=c.get('perut',0); ry=[r+pr*.8 for r in ry]
        w=lapis(Q,zz,rx,ry,[-pr*.6,-pr*.7,-pr*.9]); a=np.arctan2(Q[...,0],Q[...,1]); w=w+(b['mekar']*.32)*np.sin(a*9+2*np.sin(a*2))*t; d=np.where(z<J['perut'].z,np.minimum(w,smin(w,d,.03)),smin(d,np.maximum(w,z-J['perut'].z),.05))
        d=smin(d,kapsul(Q,J['bahu_ki']*.78+V((0,0,.22*J['bahu_ki'].z)),J['bahu_ka']*.78+V((0,0,.22*J['bahu_ka'].z)),.024*H+o),.03)
        for k in ('ki','ka'): d=smin(d,kapsul(Q,J['leher']+V((0,.004*H,-.004*H)),J['bahu_'+k]+V((0,.002*H,.002*H)),.026*H+o*.6,.022*H+o),.035)
        for k in ('ki','ka'):
            A,B=J['bahu_'+k],J['siku_'+k]; dr=np.array((B-A).normalized()); s=(Q-np.array(A))@dr; pl=(B-A).length+((J['perg_'+k]-B).length if pj else 0); ujung=pl*(.985 if pj else .70)
            l=F['lengan'](Q,k,o*1.05,.006 if pj else .012); l=l+.0035*np.sin(s*95+3*derau(Q,30))*halus01(0,.12,s) if pj else l; d=smin(d,smax(l,s-ujung,.006),.028)
        d=smax(d+lp,hem+.006*np.sin(a*3)-z,.006); nb=J['leher']; pt=z-(nb.z+.014*H+(Q[...,1]-nb.y)*.35); return smax(d,pt,.006)
    return f
def celana_f(c,J,F):
    b=c['celana']; H=c['H']; o=b['longgar']; hem=b['hem']*H
    def f(Q):
        z=Q[...,2]; r=[F['kaki'](Q,k,o,b['mekar'])+.0040*np.sin(z*(58 if k=='ki' else 66)+5*derau(Q,17,.5 if k=='ki' else 3.)+Q[...,1]*30)*(.25+halus01(J['lutut_ki'].z-.12*H,hem,z)*.75)+.003*derau(Q,38,1.5) for k in ('ki','ka')]
        zs=J['paha_ki'].z-.045*H; sl=halus01(zs+.02*H,zs-.03*H,z); r=[np.maximum(r[0],(.010-Q[...,0])*sl-.03*(1-sl)),np.maximum(r[1],(.010+Q[...,0])*sl-.03*(1-sl))]; d=np.where(z>zs,smin(r[0],r[1],.018),np.minimum(r[0],r[1])); d=smin(d,np.maximum(F['badan'](Q,o*.6-.006),J['paha_ki'].z-.012*H-z),.035); return smax(smax(d,hem-z,.005),z-J['perut'].z,.005)
    return f
def tangan_f(c,J,k,F):
    H=c['H']/1.65; H=H*(1+.05*c['u']); W=J['perg_'+k]; d=(J['jari_'+k]-W).normalized(); s=1 if k=='ki' else -1; t=V((0,-1,0)); n=V((-s*math.cos(math.radians(SUDUT)),0,-math.sin(math.radians(SUDUT)))) # n = arah telapak (ke badan)
    P=lambda a,b,e:W+d*a*H+t*b*H+n*e*H; R=np.array([list(t),list(n),list(d)])
    def f(Q):
        q=(Q-np.array(P(.045,0,.002)))@R.T; r=elip(q,(0,0,0),(.040*H,.0155*H,.052*H)); r=smin(r,kapsul(Q,J['siku_'+k],W,.0245*c['H'],.0155*c['H'],),.018*H)
        for i,(b,l) in enumerate(((.029,.070),(.010,.080),(-.009,.075),(-.026,.058))): A,B,C=P(.082,b,.0),P(.082+l*.55,b*1.05,.006),P(.082+l*.98,b*1.02,.024); r=smin(r,kapsul(Q,A,B,.0092*H,.0083*H),.004*H); r=smin(r,kapsul(Q,B,C,.0083*H,.0068*H),.002*H)
        A,B,C=P(.018,.024,.006),P(.050,.050,.016),P(.078,.056,.022); r=smin(r,kapsul(Q,A,B,.0135*H,.0105*H),.010*H); return smin(r,kapsul(Q,B,C,.0100*H,.0080*H),.003*H)
    return f
def alas_f(c,J,k):
    H=c['H']/1.65*(1+.06*c['u']); x,y=J['kaki_'+k].x,J['kaki_'+k].y; s=1 if k=='ki' else -1
    P=lambda a,b,z:(x+s*a*H,y+b*H,z*H)
    sol=lambda Q:smax(smax(np.minimum(kapsul(Q,P(0,.040,.02),P(.004,-.115,.02),.034*H,.045*H,(1,1,1)),1),Q[...,2]-.020*H,.004),-Q[...,2],.002)
    def sepatu(Q): d=gab(.03,kapsul(Q,P(0,.028,.036),P(.002,-.128,.024),.037*H,.036*H,(1,1,.85)),kapsul(Q,P(0,.014,.085),P(0,-.040,.055),.036*H,.032*H),kapsul(Q,P(.008,-.09,.026),P(.004,-.12,.024),.040*H,.036*H,(1,1,.75))); return smax(smax(d,-Q[...,2],.003),Q[...,2]-J['kaki_'+k].z-.022*H,.004)
    def kaki(Q):
        d=gab(.03,kapsul(Q,P(0,.022,.043),P(.002,-.085,.038),.028*H,.026*H),kapsul(Q,P(0,.004,.09),P(0,-.035,.055),.029*H,.026*H),kapsul(Q,J['lutut_'+k],J['kaki_'+k],.030*c['H'],.0205*c['H']))
        for i,b in enumerate((-.024,-.008,.005,.017,.027)): d=smin(d,kapsul(Q,P(b,-.085,.032),P(b*1.05,-.132+abs(i-.6)*.009,.028),.0115*H-.001*(i>0),.0095*H-.001*(i>0)),.005)
        return smax(d,.019*H-Q[...,2],.002)
    def tali(Q): return smax(smax(smax(kaki(Q)-.005,Q[...,2]-.085*H,.002),.022*H-Q[...,2],.002),np.abs(Q[...,1]-(y-.075*H)-.25*(Q[...,2]-.05*H))-.021*H,.004)
    return sol,sepatu,kaki,tali
def bangun(nama,c):
    J=rangka_titik(c); H=c['H']; F=tubuh(c,J); TL=tulang_daftar(J,H); s_=H/1.65; K=c['kulit']; Pg=[] # potongan: (benda, rapat, target_L1, bobot)
    bj,cl=baju_f(c,J,F),celana_f(c,J,F); kf,L,o,sk=kepala_f(c,J); hb=c.get('hijab'); hj=hijab_f(c,J,L,sk,bj) if hb else None
    def tambah(n,f,lo,hi,vx,tg,warna,mt='kain',tutup=(),tulang=None,l1=.2,tau=.016):
        a,r=dari_sdf(n,f,lo,hi,vx,mt,tg); normal_dari(a,r,.2)
        def buang(ob):
            if not tutup: return
            q=np.array([v.co for v in ob.data.vertices]); d=np.minimum.reduce([t(q) for t in tutup]); b=bmesh.new(); b.from_mesh(ob.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[g for g in b.faces if all(d[v.index]<-.007 for v in g.verts)],context='FACES'); b.to_mesh(ob.data); b.free()
        l=r.copy(); l.data=r.data.copy(); bpy.context.scene.collection.objects.link(l); m=l.modifiers.new('d','DECIMATE'); m.ratio=max(8,tg*l1)/segitiga(l); terapkan(l); normal_dari(l,r,.0)
        for ob in (a,l): nr=ob.data.corner_normals; buang(ob); normal_dari(ob,r,.2); bobot(ob,tulang,tau); cat(ob,warna)
        bpy.data.objects.remove(r); Pg.append((a,l))
    def cat(ob,w):
        me=ob.data; q=np.array([v.co for v in me.vertices]); C=np.array([w(p) for p in q]) if callable(w) else np.tile(w,(len(q),1)); a=me.color_attributes.new('warna','FLOAT_COLOR','POINT'); C=np.array([lin(tuple(x)) for x in np.clip(C,0,1)]); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].ravel().astype('f'))
    def bobot(ob,izin,tau):
        q=np.array([v.co for v in ob.data.vertices]); N=[n for n in TL if izin is None or n in izin]; D=np.stack([kapsul(q,TL[n][1],TL[n][2],TL[n][3]) for n in N],1); 
        if izin and 'paha_ki' in izin and 'paha_ka' in izin:
            t=np.clip((TL['paha_ki'][1].z-.05*H-q[:,2])/(.03*H),0,1)*.3
            for j,n in enumerate(N): D[:,j]+=t*(((q[:,0]<0) if n.endswith('ki') else (q[:,0]>0))&(n[-3:] in('_ki','_ka')))
        D=D-D.min(1)[:,None]; W=np.exp(-D/(tau*s_)); 
        k=np.sort(W,1)[:,-min(4,len(N))][:,None]; W=np.where((W>=k)&(W>.02),W,0); W/=W.sum(1)[:,None]
        for j,n in enumerate(N):
            g=None
            for i in np.nonzero(W[:,j])[0]: g=g or ob.vertex_groups.new(name=n); g.add([int(i)],float(W[i,j]),'REPLACE')
    def tempel(ob,tl,w): bobot(ob,[tl],1); cat(ob,w); Pg.append((ob,None))
    zk=J['leher'].z; kp=c.get('helm'); atas=[bj]+([hj] if hb else [])
    rf=rambut_f(c,L,sk) if c.get('rambut') else None
    gelap=tuple(x*.55 for x in K); bibir=(K[0]*.90,K[1]*.74,K[2]*.73)
    def wk(p):
        q=(p-o)/sk; w=np.array(K)
        if q[2]>-.10 and q[1]<-.03: m=np.exp(-((abs(q[0])-.038)/.018)**2-((q[2]+.022)/.018)**2)*.16; w=w*(1-m)+np.array((K[0]*1.05,K[1]*.86,K[2]*.84))*m; b=np.exp(-(q[0]/.021)**4-((q[2]+.052)/.0095)**4)*(q[1]<-.08); w=w*(1-b)+np.array(bibir)*b
        return w
    tk=[bj]+([hj] if hb else [])+([lambda q:rf(q)+.004] if rf else [])
    tambah('kepala',kf,(-.10*sk,-.14*sk,zk-.05),(.10*sk,.13*sk,H+.01),.0042*sk,1150,wk,'kulit',tk,['kepala','leher','dada'],.22,.010)
    # mata, alis
    for x in (-1,1):
        T=lambda a,b,z:V(o)+V((a,b,z))*sk; 
        e=putaran('mata',[(-.004,.0001)]+[(-.0045*math.cos(t),.0125*math.sin(t)) for t in (.5,1.0,1.5)],10,'kulit','y'); e.scale=(sk,sk,sk*.43); e.location=T(x*.0315,-.0800,.0035); e.rotation_euler.z=x*.22; tempel(e,'kepala',(.70,.66,.62))
        i=putaran('iris',[(-.0062,.0001),(-.0060,.0042),(-.0035,.0060)],8,'kulit','y'); i.scale=(sk,sk,sk*.84); i.location=T(x*.0312,-.0802,.0038); i.rotation_euler.z=x*.22; tempel(i,'kepala',(.06,.04,.03))
        tempel(tabung('bulu',[T(x*(.0315+a),-.0838+.05*abs(a)+(.10*a if a>0 else 0),.0088-24*a*a) for a in (-.0125,-.005,.005,.0135)],[.0008*sk,.0014*sk,.0015*sk,.0008*sk],'kulit',4),'kepala',(.07,.05,.04))
        TK=bvh(Pg[0][0])[0]; al=[]
        for a in np.linspace(.013,.049,5):
            q=TK.ray_cast(T(x*a,-.2,.0222+.0030*math.sin((a-.013)/.036*math.pi)-.0030*(a-.013)/.036),V((0,1,0)))[0]; al.append((q or T(x*a,-.08,.022))+V((0,-.0004,0)))
        tempel(tabung('alis',al,[.0014*sk,(.0026-.0007*c['p'])*sk,.0026*sk,.0020*sk,.0008*sk],'kulit',4),'kepala',(.10,.07,.055))
    TK=bvh(Pg[0][0])[0]; mt=[]
    for a in np.linspace(-.019,.019,7): q=TK.ray_cast(V(o)+V((a,-.2,-.0522+6*a*a))*sk,V((0,1,0)))[0]; mt.append((q or V(o)+V((a,-.095,-.052))*sk)+V((0,-.0018,0)))
    tempel(tabung('mulut',mt,[.0004*sk]+[.0011*sk]*5+[.0004*sk],'kulit',3),'kepala',tuple(x*.45 for x in bibir))
    if c.get('kumis'):
        ku=[]
        for a in np.linspace(-.022,.022,7): q=TK.ray_cast(V(o)+V((a,-.2,-.0385-9*a*a))*sk,V((0,1,0)))[0]; ku.append((q or V(o)+V((a,-.095,-.04))*sk)+V((0,-.0006,0)))
        tempel(tabung('kumis',ku,[.0008*sk]+[.0036*sk]*5+[.0008*sk],'kulit',5),'kepala',(.12,.09,.075))
    if rf: tambah('rambut',rf,(-.12*sk,-.13*sk,o[2]-.15*sk),(.12*sk,.20*sk,H+.03),.0048*sk,520 if c['rambut']!='kuncir' else 640,HITAM,'kain',(),['kepala'],.2)
    if hb: tambah('hijab',hj,(-.19*H,-.15*H,zk-.20*H),(.19*H,.15*H,H+.03),.0075,1250,hb,'kain',(),['kepala','leher','dada','lengan_ki','lengan_ka'],.22,.030)
    if kp:
        def helm(Q): q=L(Q); d=elip(q,(0,.008,.028),(.112,.135,.118)); d=smin(d,elip(q,(0,.02,-.03),(.106,.122,.09)),.03); d=smax(d,-elip(q,(0,.0,.0),(.092,.112,.098)),.004); d=smax(d,-balok(q,(0,-.12,-.075),(.13,.100,.113),.03),.012); return smax(d,-.100-q[...,2]+.25*np.clip(q[...,1],-.1,.1),.008)*sk
        tambah('helm',helm,(-.13*sk,-.16*sk,o[2]-.13*sk),(.13*sk,.17*sk,H+.06*sk),.006*sk,750,kp,'kain',(),['kepala'],.2)
        kc=putaran('visor',[(.036,.134),(.036,.1335),(.02,.1385),(-.0,.1385),(-.045,.134)],22,'kaca','z',penuh=math.pi*1.05); kc.scale=(sk*.83,sk*.98,sk*.8); kc.rotation_euler.z=math.pi*.975; kc.location=V(o)+V((0,-.004,.092))*sk; pt=kc; tempel(pt,'kepala',(1,1,1))
    pjg=c['baju']['lengan']=='panjang'; b=c['baju']; pola=np.array(b['w'])
    tambah('baju',bj,(J['perg_ka'].x-.06,-.17*H,b['hem']*H-.02),(J['perg_ki'].x+.06,.17*H,zk+.05),.0085*s_**.5,1200 if not hb else 1150,lambda p:pola,'kain',[lambda q:hj(q)-.004+(q[:,2]<hj.hem(q)+.03)*1.] if hb else (),None,.22,.022)
    if b.get('kerah'):
        nb=J['leher']; N1=nb+V((0,-.010*H,-.012*H)); N2=nb+V((0,-.004*H,.030*H))
        def kr(Q): d=np.abs(kapsul(Q,N1-V((0,0,.05)),N2+V((0,0,.08)),.047*H,.032*H))-.0035; e=(Q[...,2]-nb.z)-(Q[...,1]-nb.y)*.30; d=smax(d,e-.019*H,.003); d=smax(d,-.012*H-e,.003); return smax(d,-(np.abs(Q[...,0])-.012*H+ (Q[...,2]-nb.z)*-.55+ (Q[...,1]>nb.y)*1),.003)
        tambah('kerah',kr,(-.07*H,-.08*H,nb.z-.05*H),(.07*H,.08*H,nb.z+.06*H),.0045,200,b['kerah'],'kain',(),['leher','dada'],.25,.03)
    tambah('celana',cl,(-.14*H,-.13*H,c['celana']['hem']*H-.02),(.14*H,.13*H,J['perut'].z+.02),.0085*s_**.5,850,c['celana']['w'],'kain',[lambda q:bj(q)-.005+(q[:,2]<b['hem']*H+.05)*1.],['pinggul','perut']+[a+b_ for a in ('paha_','betis_') for b_ in ('ki','ka')],.22,.036)
    for k in ('ki','ka'):
        q=[J['siku_'+k],J['jari_'+k]]; lo=np.min([list(x) for x in q],0)-.07*s_; hi=np.max([list(x) for x in q],0)+.07*s_
        tambah('tangan',tangan_f(c,J,k,F),lo,hi,.0042*s_,350,K,'kulit',[bj],['lengan_'+k,'hasta_'+k,'tangan_'+k],.16,.010)
        if not pjg:
            def ln(Q): return smax(F['lengan'](Q,k,0),(Q-np.array(J['siku_'+k]))@np.array((J['perg_'+k]-J['siku_'+k]).normalized())-.03*H,.004) if 0 else smax(smax(F['lengan'](Q,k,0),(Q-np.array(J['siku_'+k]))@np.array((J['perg_'+k]-J['siku_'+k]).normalized())-.03*H,.004),.64*(J['siku_'+k]-J['bahu_'+k]).length-(Q-np.array(J['bahu_'+k]))@np.array((J['siku_'+k]-J['bahu_'+k]).normalized()),.003)
            tambah('lengan',ln,np.min([list(J['bahu_'+k]),list(J['siku_'+k])],0)-.07*s_,np.max([list(J['bahu_'+k]),list(J['siku_'+k])],0)+.07*s_,.008*s_,150,K,'kulit',[bj],['lengan_'+k,'hasta_'+k],.25,.022)
        sol,sep,kk,tali=alas_f(c,J,k); lo=(J['kaki_'+k].x-.09*s_,-.24*s_,-.01); hi=(J['kaki_'+k].x+.09*s_,.14*s_,.17*s_); iz=['betis_'+k,'kaki_'+k]
        if c['kaki']=='sepatu': ws=np.array(c['ws']); ka=ws.mean()>.4; tambah('sepatu',sep,lo,hi,.0052*s_,240,lambda p:ws if p[2]>.022*s_ else (np.array((.72,.71,.69)) if ws.mean()<.4 or True else ws)*(1 if not hb else .35),'kain',[cl],iz,.2,.012)
        else: tambah('sol',sol,lo,hi,.0055*s_,120,c['ws'],'kain',(),['kaki_'+k],.3); tambah('telapak',kk,lo,(hi[0],hi[1],.2*s_),.0048*s_,175,K,'kulit',[cl],iz,.18,.012); tambah('tali',tali,lo,hi,.0045*s_,170,c['ws'],'kain',(),['kaki_'+k],.25)
        if c['celana']['hem']>.2 or c['kaki']=='sepatu':
            def bt(Q): return smax(F['kaki'](Q,k,0),.055*H-Q[...,2],.004)
            if c['celana']['hem']>.2: tambah('betis',bt,(J['kaki_'+k].x-.08*s_,-.1*s_,.05*H),(J['kaki_'+k].x+.08*s_,.12*s_,.36*H),.008*s_,200,K,'kulit',[cl],['paha_'+k]+iz,.25)
    # celah gelap: sinar pendek dari tiap titik
    A=gabung([p[0] for p in Pg],'L0',True); T=bvh(A)[0]; rng=np.random.default_rng(3); R=[V(x).normalized() for x in rng.normal(size=(28,3))]
    for a,l in Pg:
        for ob in (a,l):
            if ob is None: continue
            me=ob.data; mw=ob.matrix_world; bpy.context.view_layer.update(); at=me.color_attributes['warna']; mv=ob.matrix_world.to_3x3()
            for i,v in enumerate(me.vertices):
                n=(mv@v.normal).normalized(); q=ob.matrix_world@v.co+n*.004; hit=tot=0
                for d in R:
                    w=d.dot(n); e=d if w>0 else -d; w=abs(w); tot+=w; r=T.ray_cast(q,e,.16); hit+=w*(1-(r[3]/.16)**.7) if r[0] else 0
                k=1-.72*min(1,hit/(tot or 1)*1.25); cc=at.data[i].color; at.data[i].color=(cc[0]*k,cc[1]*k,cc[2]*k,1)
    bpy.data.objects.remove(A); L0=gabung([p[0] for p in Pg],'L0',True); L1=gabung([p[1] for p in Pg if p[1]],'L1',True)
    for a,l in Pg:
        for ob in (a,l):
            if ob: bpy.data.objects.remove(ob)
    return J,TL,L0,L1
# ---------------- kerangka dan gerak ----------------
def rig(TL):
    a=bpy.data.armatures.new('rangka'); r=bpy.data.objects.new('rangka',a); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active=r; bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,A,B,_) in TL.items(): b=a.edit_bones.new(n); b.head=A; b.tail=B; b.parent=a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return r
def bingkai(d0,t0,d1,t1):
    def B(d,t): d=V(d).normalized(); t=V(t); t=(t-d*t.dot(d)).normalized(); return M((d,t,d.cross(t))).transposed()
    return (B(d1,t1)@B(d0,t0).transposed()).to_quaternion()
def ik2(a,t,l1,l2,kutub):
    a,t=V(a),V(t); d=t-a; L=min(max(d.length,.05),(l1+l2)*.9985); u=d.normalized(); k=(l1*l1+L*L-l2*l2)/(2*l1*L); k=max(-1,min(1,k)); p=V(kutub); p=(p-u*p.dot(u)).normalized(); s=a+u*l1*k+p*l1*math.sqrt(1-k*k); return s,a+u*L
RX=lambda g:Qt((1,0,0),math.radians(g)); RY=lambda g:Qt((0,1,0),math.radians(g)); RZ=lambda g:Qt((0,0,1),math.radians(g))
class Pose:
    """Menampung putaran tiap tulang dalam sumbu dunia (relatif pose dasar), dari akar ke ujung."""
    def __init__(s,TL): s.TL=TL; s.q={n:Qt() for n in TL}; s.geser=V()
    def badan(s,pin=Qt(),per=None,dada=None,leher=None,kep=None): per=per or pin; dada=dada or per; leher=leher or dada; s.q.update(pinggul=pin,perut=per,dada=dada,leher=leher,kepala=kep or leher)
    def pos(s,n):
        """posisi pangkal tulang n di dunia"""
        p,A,_,_=s.TL[n]
        if p is None: return A+s.geser
        P=s.TL[p]; return s.pos(p)+s.q[p]@(A-P[1])
    def anggota(s,a,b,uj,arah1,arah2,arah3,j0,j1):
        """tiga ruas (paha/betis/kaki atau lengan/hasta/tangan) diarahkan; j0 acuan jempol pose dasar, j1 acuan sekarang"""
        for n,d in ((a,arah1),(b,arah2),(uj,arah3)):
            if d is not None: s.q[n]=bingkai(s.TL[n][2]-s.TL[n][1],j0,d,j1)
    def tangan_ke(s,k,titik,kutub,arah_tgn=None,jempol=(0,-1,0)):
        a=s.pos('lengan_'+k); l1=(s.TL['lengan_'+k][2]-s.TL['lengan_'+k][1]).length; l2=(s.TL['hasta_'+k][2]-s.TL['hasta_'+k][1]).length; e,w=ik2(a,titik,l1,l2,kutub); d2=w-e; s.anggota('lengan_'+k,'hasta_'+k,'tangan_'+k,e-a,d2,V(arah_tgn) if arah_tgn is not None else d2,(0,-1,0),jempol)
    def kaki_ke(s,k,titik,pitch,kutub=(0,-1,0),engsel=False): # engsel: acuan puntir dari sumbu lutut, wajib bila paha bisa mendatar
        a=s.pos('paha_'+k); P,B=s.TL['paha_'+k],s.TL['betis_'+k]; e,w=ik2(a,titik,(P[2]-P[1]).length,(B[2]-B[1]).length,kutub); u=lambda d:d.cross(V((1,0,0))) if engsel else kutub; s.q['paha_'+k]=bingkai(P[2]-P[1],(0,-1,0),e-a,u(e-a)); s.q['betis_'+k]=bingkai(B[2]-B[1],(0,-1,0),w-e,u(w-e)); s.q['kaki_'+k]=RX(pitch); s.luput=max(getattr(s,'luput',0),(w-V(titik)).length)
    def lengan_ayun(s,k,maju,lipat,buka=9,bawa=Qt()):
        g=1 if k=='ki' else -1; ad=RY(g*(SUDUT-buka)); s.q['lengan_'+k]=bawa@RX(-maju)@ad; s.q['hasta_'+k]=bawa@RX(-(maju+lipat))@RY(g*(SUDUT-buka+3)); s.q['tangan_'+k]=bawa@RX(-(maju+lipat+4))@RY(g*(SUDUT-buka+5))
def p_jalan(c,J,TL,t):
    p=Pose(TL); H=c['H']; D=c['D']; T=2*math.pi*t; ah=J['kaki_ki'].z; lb=.085*H*.9; hl=.035*H; y0=J['kaki_ki'].y
    pin=RZ(-5*math.cos(T))@RY(2.2*math.sin(T)); p.geser=V((.012*math.sin(T)*H/1.6,-.004,-.013*H-.012*H*math.cos(2*T)))
    dd=RX(-3 if 0 else 2.5)@RZ(5.5*math.cos(T)); p.badan(pin,RX(1.5)@RZ(0),dd,RZ(1.5*math.cos(T))@RX(2),RX(1+1*math.sin(2*T)))
    for k,f0 in (('ki',0.),('ka',.5)):
        f=(t+f0)%1; st=.61; pit=kurva([(0,-17),(.09,0),(.36,0),(.50,16),(.61,42),(.72,40),(.84,8),(.95,-15),(1,-17)])(f)
        if f<st: y=-st/2*D+D*f+.045*D; z=0
        else: g=(f-st)/(1-st); m=1/(1-st); h=g*g*(3-2*g); vv=D*(1-st); y=.045*D+st/2*D-(st*D)*h+vv*(g*(1-g)**2-g*g*(1-g))*1.; z=.028*H*math.sin(math.pi*g)**1.5*(1-.35*g)
        # telapak berputar pada ujung kaki (angkat tumit) atau tumit (mendarat)
        a=math.radians(pit); py,pz=(-lb,-ah) if pit>0 else (hl,-ah); ry=py*math.cos(a)-pz*math.sin(a); rz=py*math.sin(a)+pz*math.cos(a)
        x=J['kaki_'+k].x*.72; p.kaki_ke(k,(x,y0+y+(py-ry),ah+z+(pz-rz)),float(pit))
        p.lengan_ayun(k,-17*math.cos(2*math.pi*(t+f0)-.15)+1,9+9*max(0,-math.cos(2*math.pi*(t+f0))),8)
    return p
def p_lari(c,J,TL,t):
    """Lari santai dengan fase melayang: telapak menyentuh 25% putaran, badan condong, siku terlipat."""
    p=Pose(TL); H=c['H']; D=LARI*H; T=2*math.pi*t; ah=J['kaki_ki'].z; lb=.0765*H; y0=J['kaki_ki'].y; st=.25
    p.geser=V((0,-.02*H,-.030*H+.020*H*math.cos(2*(T-2*math.pi*.38)))); p.badan(RX(6)@RZ(-8*math.cos(T))@RY(2*math.sin(T)),RX(9),RX(11)@RZ(9*math.cos(T)),RX(5)@RZ(2*math.cos(T)),RX(1))
    PIT=kurva([(0,-6),(.05,0),(.13,4),(.25,46),(.38,78),(.55,66),(.75,18),(.90,-10),(1,-6)]); MJ=kurva([(.25,-.25),(.38,-.30),(.52,-.12),(.68,.14),(.84,.27),(.93,.24),(1,.17)]); ANG=kurva([(.25,0),(.36,.08),(.50,.19),(.65,.17),(.80,.09),(.93,.025),(1,0)])
    for k,f0 in (('ki',0.),('ka',.5)):
        f=(t+f0)%1; pit=float(PIT(f)); a=math.radians(pit); py,pz=(-lb,-ah) if pit>0 else (.035*H,-ah); ry=py*math.cos(a)-pz*math.sin(a); rz=py*math.sin(a)+pz*math.cos(a)
        y,z=(-.17*H+D*f,0) if f<st else (-float(MJ(f))*H,float(ANG(f))*H)
        p.kaki_ke(k,(J['kaki_'+k].x*.60,y0+y+py-ry,ah+z+pz-rz),pit,engsel=True); w=math.cos(2*math.pi*(t+f0)-.1); p.lengan_ayun(k,-34*w-4,84-12*w,12,RX(4))
    return p
def dasar_diam(c,J,TL,t):
    p=Pose(TL); T=2*math.pi*t; H=c['H']; b=math.sin(2*T); x=.010*math.sin(T); p.geser=V((.012+x,0,-.006*H)); p.badan(RY(1.5)@RZ(3),RY(-1),RX(.8*b)@RZ(2),RX(1),RZ(7*math.sin(T)+2*math.sin(2*T))@RX(1.5*math.sin(T+1)))
    for k in ('ki','ka'): g=1 if k=='ki' else -1; p.kaki_ke(k,(J['kaki_'+k].x*1.12,J['kaki_'+k].y+(.03 if k=='ka' else -.02),J['kaki_'+k].z),0,(g*.12,-1,0)); p.lengan_ayun(k,2+1.2*b,10+1.5*b,9+.5*b)
    return p
def p_lambai(c,J,TL,t):
    p=dasar_diam(c,J,TL,t); T=2*math.pi*t; w=math.sin(3*T); a=p.pos('lengan_ka'); p.q['kepala']=RZ(-4)@RY(3)
    p.anggota('lengan_ka','hasta_ka','tangan_ka',V((-.80,-.36,-.18)),V((-.10-.30*w,-.16,.95)),V((-.06-.55*w,-.12,.85)),(0,-1,0),(1,.1,0)); return p
def p_sapu(c,J,TL,t):
    p=Pose(TL); T=2*math.pi*t; H=c['H']; s=math.sin(T); p.geser=V((0,.03,-.030*H)); p.badan(RX(5)@RZ(6*s),RX(12)@RZ(9*s),RX(19)@RZ(13*s),RX(24)@RZ(9*s),RX(30)@RZ(8*s))
    for k,g in (('ki',1),('ka',-1)): p.kaki_ke(k,(J['kaki_'+k].x*1.35,J['kaki_'+k].y+(-.13 if k=='ki' else .10),J['kaki_'+k].z),0,(g*.18,-1,0))
    # gagang sapu: ujung bawah mengayun di lantai, kedua tangan memegang gagang
    naik=.05*max(0,-math.cos(T)); uj=V((-.30*s-.05,-.70+.05*s*s,.03+naik)); at=V((.10+.05*s,-.24,1.02*H/1.68)); d=(at-uj).normalized(); p.sapu=(uj,d)
    p.tangan_ke('ki',at-d*.06+V((.012,.03,.0)),(.8,.35,-.6),(-.55,-.75,-.15),(-d.x,-d.y,-d.z) if 0 else tuple(d)); p.tangan_ke('ka',at-d*.40+V((-.02,.045,.0)),(-.8,.3,-.6),(.35,-.85,-.25),tuple(d)); return p
def duduk(c,J,TL,G,kaki,goyang=0,condong=8,siku=(.55,.5,-.7)):
    p=Pose(TL); P=V(G['pantat']); p.geser=P+V((0,0,.072*c['H']))-J['pinggul']; r=RZ(goyang*.6)@RY(goyang); p.badan(r@RX(condong*.3),RX(condong*.8),RX(condong),RX(condong*.6),RX(1.5))
    for k,g in (('ki',1),('ka',-1)):
        a,pt=kaki(k); p.kaki_ke(k,a,pt,(g*.10,-1,.15)); T_=V((g*G['tangan'][0],G['tangan'][1],G['tangan'][2])); ar=V((-g*.10,-.80,-.42)); w=T_-ar.normalized()*.062*c['H']/1.0*.95+V((0,0,.002)); p.tangan_ke(k,w,(g*siku[0],siku[1],siku[2]),ar,(-g*.9,-.1,.15))
    return p
def p_motor(c,J,TL,t): G=MOTOR; b=math.sin(2*math.pi*t); p=duduk(c,J,TL,G,lambda k:(V(((1 if k=='ki' else -1)*G['kaki'][0],G['kaki'][1]+.05,G['kaki'][2]+J['kaki_ki'].z)),0),0,3); p.q['kepala']=RZ(5*b)@RX(1); return p
def p_kayuh(c,J,TL,t):
    G=SEPEDA; b=G['lengan']; e=V(G['engkol'])
    def kk(k):
        s=1 if k=='ki' else -1; a=2*math.pi*t+(0 if s>0 else math.pi); pd=e+V((s*G['pedal'],-b*math.sin(a),b*math.cos(a))); pt=14+10*math.cos(a-2.2); r=math.radians(pt); u=J['kaki_ki'].z+.012; m=.082*c['H']*.75 # bola kaki di atas pedal
        return pd+V((0,m*math.cos(r)-u*0*math.sin(r)+0-u*math.sin(r)*-1*-1,u*math.cos(r)+m*math.sin(r))),pt
    return duduk(c,J,TL,G,kk,1.6*math.sin(2*math.pi*t),17,(.6,.35,-.6))
def ayun_jalan(p,k,t): w=math.cos(2*math.pi*t-.15); p.lengan_ayun(k,-21*w+1,13+11*max(0,-w),9)
def ayun_lari(p,k,t): w=math.cos(2*math.pi*t-.1); p.lengan_ayun(k,-36*w-4,82-14*w,13,RX(4))
AYUN=dict(jalan=ayun_jalan,lari=ayun_lari)
LARI=1.68 # panjang satu putaran lari dibagi tinggi badan
KLIP=dict(jalan=(p_jalan,None,24),lari=(p_lari,.64,24),diam=(dasar_diam,5.0,20),lambai=(p_lambai,2.6,26),sapu=(p_sapu,1.9,20),duduk_motor=(p_motor,4.0,8),kayuh=(p_kayuh,1.0,24))
def buat_klip(r,c,J,TL):
    fps=bpy.context.scene.render.fps=30; r.animation_data_create(); rest={b.name:b.matrix_local.copy() for b in r.data.bones}; al=bpy.data.objects.get('alat_sapu')
    for n in c['klip']:
        f,dur,N=c.get('gerak',{}).get(n) or KLIP[n]; dur=dur or c['T']; act=bpy.data.actions.new(n); r.animation_data.action=act
        for pb in r.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Qt(); pb.location=V()
        lalu={}; lp=0
        for i in range(N+1):
            p=f(c,J,TL,(i%N)/N); fr=i/N*dur*fps
            lp=max(lp,getattr(p,'luput',0))
            for b,(ind,A,_,_) in TL.items():
                R0=rest[b].to_quaternion(); q=R0.inverted()@(p.q[ind].inverted() if ind else Qt())@p.q[b]@R0
                if b in lalu and lalu[b].dot(q)<0: q=-q
                lalu[b]=q.copy(); pb=r.pose.bones[b]; pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=fr)
                if not ind: pb.location=R0.inverted()@p.geser; pb.keyframe_insert('location',frame=fr)
            if 'alat' in rest:
                R0=rest['alat'].to_quaternion(); pb=r.pose.bones['alat']; h=rest['alat'].translation
                if n=='sapu': q=R0.inverted()@V((0,0,1)).rotation_difference(p.sapu[1])@R0; lo=R0.inverted()@(p.sapu[0]-h)
                else: q=Qt(); lo=V()
                pb.rotation_quaternion=q; pb.location=lo; pb.keyframe_insert('rotation_quaternion',frame=fr); pb.keyframe_insert('location',frame=fr)
        for fc in act.fcurves:
            for k in fc.keyframe_points: k.interpolation='LINEAR'
        print('klip',n,'telapak luput maks (mm)',round(lp*1000,1)); tr=r.animation_data.nla_tracks.new(); tr.name=n; st=tr.strips.new(n,0,act); st.name=n; tr.mute=True; r.animation_data.action=None
def buat_sapu(TL,H):
    """Sapu lidi: tegak di titik nol, ujung lidi di bawah."""
    TL['alat']=(None,V((0,0,0)),V((0,0,.3)),.01); O=[tabung('gagang',[(0,0,.36),(0,0,1.16*H/1.68)],[.013,.012],'kain',7),tabung('ikat',[(0,0,.33),(0,0,.40)],[.026,.020],'kain',8)]; rng=np.random.default_rng(1); W=[(.45,.32,.20),(.12,.10,.09)]
    for i in range(34): a=rng.uniform(0,6.28); r=rng.uniform(.2,1)**.5; O.append(tabung('lidi',[(math.cos(a)*.016*r,math.sin(a)*.016*r,.38),(math.cos(a)*.075*r,math.sin(a)*.035*r,rng.uniform(-.01,.03))],[.0028,.0016],'kain',3,False)); W.append(tuple(np.array((.50,.38,.22))*rng.uniform(.6,1.1)))
    for o,w in zip(O,W):
        a=o.data.color_attributes.new('warna','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.tile((*lin(w),1),(len(o.data.vertices),1)).ravel().astype('f')); g=o.vertex_groups.new(name='alat'); g.add(range(len(o.data.vertices)),1,'REPLACE')
    return gabung(O,'alat_sapu')
def bahan():
    for n in ('kain','kulit'):
        m=mat(n); nt=m.node_tree; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='warna'; nt.links.new(a.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85 if n=='kain' else .55
if __name__=='__main__':
    arg=sys.argv[sys.argv.index('--')+1:]; GERAK={k:retarget.baca(p) for k in ('jalan','lari') if os.path.exists(p:=os.path.join(os.path.dirname(os.path.abspath(__file__)),'gerak',k+'.glb'))}
    for n in [a for a in arg if a in S]:
        t0=time.time(); mulai(); bahan(); c=S[n]; J,TL,L0,L1=bangun(n,c); O=[L0,L1]
        if 'sapu' in c['klip']: O.append(buat_sapu(TL,c['H']))
        r=rig(TL)
        for o in O: o.parent=r; d=o.modifiers.new('rangka','ARMATURE'); d.object=r
        if 'jalan' in c['klip']: # jalan dan lari dari rekaman gerak; p_jalan dan p_lari tinggal cadangan bila berkasnya tidak ada
            c['gerak']={}; L={'jalan':c['D'],'lari':LARI*c['H']}
            for k,g in GERAK.items(): f,L[k]=retarget.pasang(g,c,J,TL,Pose,c.get('ayun',1.),(0 if c['p'] else 2)+(0 if k=='jalan' else 1.5),AYUN[k]); c['gerak'][k]=(f,g['dur']*math.sqrt(c['H']/1.65),32)
            r['langkah']=L['jalan']; r['langkah_lari']=L['lari']
        if n=='sepeda': r['langkah']=SEPEDA['langkah']
        buat_klip(r,c,J,TL); print(n,'bangun detik',round(time.time()-t0,1)); berkas='orang-'+{'anak_l':'anak-laki','anak_p':'anak-perempuan','motor':'pengendara-motor','sepeda':'pengendara-sepeda'}.get(n,n)
        ekspor2(berkas,[r]+O,True)
        jala('lantai',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],'paving'); L1.hide_render=True; H=c['H']; s=bpy.context.scene; tr=r.animation_data.nla_tracks
        def pasang(k,x):
            for q in tr: q.mute=q.name!=k
            s.frame_set(int(x*30*((c.get('gerak',{}).get(k) or KLIP[k])[1] or c['T']))) if k else s.frame_set(0)
            for o in O:
                if o.name=='alat_sapu': o.hide_render=k!='sapu'
        zz=V(MOTOR['pantat']).z*0; du=c['klip'][0] in ('duduk_motor','kayuh')
        k0=c['klip'][-1] if not du else c['klip'][0]
        def F_(b,az,ke,jr,l,k,x,uk=(360,560)): pasang(k,x); a=math.radians(az); foto(berkas+'-'+b,(math.sin(a)*jr,-math.cos(a)*jr,ke+.12*jr),(0,0,ke),l,uk,16,alas=False)
        F_('a',28,H*.52,4.2,70,'diam' if not du else k0,0); F_('b',200,H*.52,4.2,70,'diam' if not du else k0,.1); F_('muka',22,H*.90 if not du else H*.9,1.6,85,'diam' if not du else k0,0)
        if 'cepat' not in arg:
            if 'jalan' in c['klip']:
                for i in range(6): F_('jalan%d'%i,80,H*.5,4.2,70,'jalan',i/6); F_('depan%d'%i,6,H*.5,4.2,70,'jalan',i/6); F_('ldepan%d'%i,6,H*.5,4.2,70,'lari',i/6)
                for i in range(6): F_('lari%d'%i,80,H*.5,4.2,70,'lari',i/6)
            F_('khas',30 if not du else 80,H*.5,4.6,65,k0,.3)
        print(n,'selesai detik',round(time.time()-t0,1))
