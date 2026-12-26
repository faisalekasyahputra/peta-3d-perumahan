# Musik dan efek suara trailer gameplay, seluruhnya disintesis. python promo/trailer/suara.py -> bukti/video/kerja/trailer/suara-gabung.wav (gameplay 44 s + outro 16 s) dan suara-gameplay.wav (57 s)
# Alat musik dipinjam dari promo/suara.py dan bunyi benda dari promo/bunyi.py. Waktu kejadian dibaca dari <alat>.json hasil main.mjs. 120 ketukan per menit.
import sys, json, subprocess, os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
from scipy.io import wavfile
sys.path.insert(0,'promo'); import bunyi as F
D='bukti/video/kerja/trailer'; K={n:json.load(open(f'{D}/{n}.json')) for n in ('laptop','hp')}
R=48000; T0=0.; S=44.; X_LANSKAP=12.; r=np.random.default_rng(11)
exec(open('promo/suara.py',encoding='utf8').read().split("n_=lambda")[1].split('# ---- akor')[0].join(['n_=lambda','']))
def nada(m,d,lebar=.25,terang=2600): t=w(d); f=hz(m)*(1+.003*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.25)); p=np.cumsum(f)/R; x=np.where(p%1<lebar,1.,-1.)-(2*lebar-1)+.6*np.where((p*1.004)%1<.5,1.,-1.); return saring(x,'low',terang)*np.minimum(1,t/.006)*np.exp(-t*1.6/d)*np.minimum(1,(d-t)/.03)*.4
def tom(m=38): t=w(.9); return np.tanh(2*np.sin(2*np.pi*(hz(m)*t+3.2*(1-np.exp(-20*t))))*np.exp(-t*5))+.18*saring(r.standard_normal(len(t)),'band',[200,2500])*np.exp(-t*40)
def dentum(): t=w(3.2); return np.tanh(2.6*np.sin(2*np.pi*(31*t+4.2*(1-np.exp(-6*t))))*np.exp(-t*1.5))+.5*saring(r.standard_normal(len(t)),'low',420)*np.exp(-t*3)+.16*saring(r.standard_normal(len(t)),'band',[600,5000])*np.exp(-t*9)
def mesin(d,putaran,silinder,nyaring): # tiap letupan memukul knalpot: letupan pendek, badan knalpot, dan sedikit derau rantai
    n=n_(d); rpm=putaran(np.linspace(0,d,n)); rpm=rpm*(1+.012*np.convolve(r.standard_normal(n),np.ones(2400)/2400,'same')*49); ph=np.cumsum(rpm/60/2*silinder/R); i=np.flatnonzero(np.diff(np.floor(ph))>0); x=np.zeros(n); x[i]=r.lognormal(0,.16,len(i)); t=w(.06)
    k=sum(g*np.exp(-t/s)*np.sin(2*np.pi*f*t) for f,s,g in ((92,.012,1),(178,.008,.8),(365,.005,.6*nyaring),(740,.003,.45*nyaring),(1450,.0016,.3*nyaring)))+.35*r.standard_normal(len(t))*np.exp(-t/.0035)
    y=fftconvolve(x,k)[:n]; y=saring(y,'band',[45,5200]); y+=.05*nyaring*saring(r.standard_normal(n),'band',[1800,6000])*(rpm/rpm.max())**2; e=np.sqrt(np.convolve(y**2,np.ones(4800)/4800,'same'))+.02; return np.tanh(.35*y/e*1.6)
sisi=lambda x,d: x*np.minimum(1,np.minimum(np.arange(len(x))/R/d,(len(x)-np.arange(len(x)))/R/d))[:,None]
Dm,Bb,Fm,C,Gm=[50,57,62,65,69],[46,53,58,62,65],[41,53,57,60,65],[48,55,60,64,67],[43,55,58,62,67]  # D minor: tegang tetapi tetap riang
def buat(nama,T1,kejadian,outro,X=0.):  # X: tambahan detik di dalam rumah; versi lanskap memperlihatkan isi rumah lebih lama, jadi semua sesudahnya mundur
    global N,musik,efek,ruang; N=int(T1*R); musik,efek,ruang=[np.zeros((N,2)) for _ in range(3)]; ta=np.arange(N)/R; E=lambda T,x,g=1.,pan=0.,gema=0.: taruh(efek,T,x,g,pan,gema); M=lambda T,x,g=1.,pan=0.,gema=0.: taruh(musik,T,x,g,pan,gema)
    e=kejadian; BOOM,PULIH=e['hempas']+.35,e['pulih']+.1
    # ---- musik gameplay: 0 langsung masuk; 12 di dalam rumah, hangat dan tenang; 20 mode teknis, naik bertahap; 34 Ki Bayu, genderang berat; dentum lalu melayang tanpa drum; 41,5 balik penuh
    DR,TK,BY,LG=12.,20.+X,34.+X,41.5+X; akhir=S+X
    ak=[(2*i,2*i+2,[Dm,Bb,Fm,C][i%4]) for i in range(6)]+[(DR+2*i,DR+2*i+2,[Fm,C,Dm,Bb][i%4]) for i in range(int((TK-DR)/2))]+[(TK+2*i,TK+2*i+2,[Dm,Fm,Bb,C][i%4]) for i in range(7)]+[(BY,BY+2,Gm),(BY+2,BOOM,Dm),(BOOM,BY+6,Bb),(BY+6,LG,C),(LG,akhir,Dm)]
    for a,b,k in ak: rumah_,ringan_=DR<=a<TK,BOOM<=a<LG; M(a-.03,pad(k[1:],b-a+.4,1500 if rumah_ else 1100 if a<BY else 700 if a<BOOM else 1700),.24 if rumah_ else .10 if a<BOOM else .42 if ringan_ else .12,gema=.3)
    drum=lambda q: q<DR-.1 or TK<=q<BY-.1 or LG-.05<=q<akhir-.01
    for i in range(int(akhir*4)):
        q=i*.25; k=next(k for a,b,k in ak if a<=q<b+1e-6); m=[k[1],k[2],k[4],k[3],k[2],k[4],k[3],k[2]][i%8]
        if DR<=q<TK: # di dalam rumah: petikan, bas panjang, jentik pelan
            M(q,petik(m+(12 if i%4 else 0),1.3,.7),.23*(.8+.4*r.random()),.4*np.sin(i*1.7),.4); i%8==0 and M(q,bas(k[0]-12 if k[0]>45 else k[0],1.5),.2); i%4==2 and M(q,simbal(.05),.07,.2); i%4==0 and M(q,kick(),.26)
        if not drum(q): continue
        z=.72+.28*min(1,(q-TK)/8) if TK<=q<BY else 1.
        if i%2==0: M(q,kick(),.62*z)
        if i%4==2: M(q,tepuk(),.3*z,.05,.2)
        M(q+.004*r.standard_normal()+.005,simbal(.03 if i%2==0 else .055),.09 if i%2 else .05,.25*(-1)**i)
        M(q,bas((k[0]-12 if k[0]>45 else k[0])+(12 if i%8 in (3,6) else 0),.22),.27*z)
        if q>=2: M(q,petik(m+12,.6,1.2),.17*(.8+.4*r.random()),.4*np.sin(i*1.7),.2)
    lagu=[(0,74),(.5,77),(.75,76),(1,74),(1.5,69),(2,70),(2.5,74),(2.75,77),(3,79),(3.5,77),(4,81),(4.5,77),(5,72),(5.5,77),(6,76),(6.5,79),(6.75,77),(7,76),(7.5,72)]
    for a0,a1 in ((0,8),(8,DR),(TK+4,TK+12),(TK+12,BY)): [M(a0+a,nada(m,.42),.15 if a0<DR else .12,-.12,.28) for a,m in lagu if a0+a<a1]
    for a0 in np.arange(DR,TK,8): [M(a0+a,petik(m,1.9,.8),.27,.12,.5) for a,m in ((0,77),(.75,81),(1.5,84),(2,79),(3,76),(4,77),(4.75,74),(5.5,81),(6,82),(7,77)) if a0+a<TK]
    for q in (DR,TK,BY): [M(q-.5+i*.125,tepuk(),.13+.05*i) for i in range(4)]
    for a,m in ((0,74),(.5,77),(.75,79),(1,81),(1.5,84),(2,86)): M(LG+a,nada(m,.45),.16,0,.3)
    for i,q in enumerate(np.arange(BY,BOOM-.4,.5)): M(q,tom(38 if i%4 else 33),.5+.03*i,.2*(-1)**i,.25); i%2 and M(q+.25,tom(43),.26,-.2,.2)
    for i in range(8): M(BOOM-1.05+i*.125,tom(45),.12+.05*i,.3*(-1)**i,.2)
    for a,m in ((0,62),(.75,65),(1.5,69),(2.25,70),(3,74)): M(BY+a,nada(m-12,.8,.3,1500),.24,0,.4)
    M(BOOM,dentum(),.95,0,.35)
    for i in range(13): M(BOOM+.4+i*.25,petik([70,74,77,81,79,77,74,72][i%8]+12,1.8,.6),.34,.55*np.sin(i*2.1),.7)
    M(LG-1.2,F.whoosh(r,1.25,.95),.4); M(LG,dentum(),.42,0,.3)
    # ---- bunyi permainan
    E(0,F.landing_grass(r),.35)
    for q in np.arange(.12,4.9,.30):
        if not any(e[l]<q<e[l]+.75 for l in ('lompat',)): E(q+.012*r.standard_normal(),F.step(r,'paving'),.34,.12*(-1)**int(q/.3))
    for l in ('lompat',): E(e[l],F.whoosh(r,.4,.4),.3); E(e[l]+.74,F.step(r,'paving'),.62); E(e[l]+.76,F.landing_grass(r),.2)
    for i,m in enumerate((81,86)): E(e['sapa']+.05+i*.11,petik(m,.9,.4),.3,.1,.3)
    x=sisi(F.birds(r,8.),.5); E(0,x,.2); x=sisi(F.village(r,11.8),.6); E(0,x,.16)
    a,b=e['naik'],e['turun']; d=b-a+.9; sil,ny,dasar,puncak=e['mesin']; x=mesin(d,lambda t:dasar+(puncak-dasar)*(halus(.5,1.5,t)*(1-.45*halus(1.5,1.8,t))+.5*halus(1.8,3.2,t))*(1-halus(b-a-.9,b-a-.1,t))+140*np.sin(t*2.1),sil,ny); g=np.interp(np.arange(len(x))/R,[0,.2,1.4,b-a-.6,b-a+.2,d],[0,.6,1,.8,.4,0]); E(a+.1,x*g,.34,.08,.06)
    x=mesin(2.2,lambda t:dasar+.4*(puncak-dasar)*np.ones_like(t),sil,ny); E(a-2.2,x*np.linspace(0,1,len(x))**2,.2,.55,.12) # datang mendekat
    E(a+.02,F.slab_thud(r,'frame'),.3); E(b+.2,F.slab_thud(r,'frame'),.3); E(b+.35,F.step(r,'paving'),.4)
    # rumah: terjun ke halaman, pintu, langkah di granit, perabot berganti
    q=e['masuk']; E(q,F.whoosh(r,1.3,.5),.5,0,.2); E(q+1.55,F.landing_grass(r),.34); E(q+2.75,F.slab_thud(r,'board'),.3,.1,.3)
    ketuk=lambda q,g=.2: E(q,saring(F.slab_thud(r,'board'),'high',1500),g,.1)
    for t in KLIK_HP+[t+X for t in KLIK_LAPTOP]: ketuk(t)
    for t in PERABOT: E(t+.08,F.furniture(r),.42,.15,.25); E(t+.1,petik(84,.8,.6),.14,0,.4)
    for t in RUANG: E(t+.1,F.whoosh(r,1.2,.5),.2,0,.2); [E(t+.2+.32*i,F.step(r,LANTAI),.26,.1*(-1)**i,.25) for i in range(4)]
    # mode teknis: rumah terurai lapis demi lapis, dipilih, dipotong, disatukan, lalu ganti gaya
    q=20.4+X; E(q,F.whoosh(r,1.8,.6),.6,0,.25)
    for i,b in enumerate(['roof','steel','board','frame','brick','brick','granite','granite']): E(q+.35+.17*i,F.slab_thud(r,b),.34,.6*np.sin(i*2.1),.25); E(q+.35+.17*i,petik(65+[0,3,5,7,10,12,15,17][i],1.2,.9),.13,.4*np.sin(i),.5)
    for t,b in ((23.45,'steel'),(24.3,'brick'),(25.2,'granite')): E(t+X+.03,F.slab_thud(r,b),.42,0,.2)
    E(26.1+X,F.whoosh(r,.8,.6),.34); E(26.95+X,F.whoosh(r,.6,.4),.26); E(27.8+X,F.whoosh(r,1.,.85),.45)
    for i in range(7): E(28.05+X+.09*i,F.slab_thud(r,['granite','brick','brick','frame','board','steel','roof'][i]),.3,.5*np.sin(i*2),.15)
    for t,m in ((28.95,74),(29.85,77),(30.75,81)): E(t+X,F.whoosh(r,.7,.3),.3); [E(t+X+.04*i,petik(m+[0,7,12][i],1.4,1.),.16,.3*(i-1),.5) for i in range(3)]
    E(31.7+X,F.whoosh(r,1.7,.5),.42)
    q=e['bayu']; E(q-.05,F.whoosh(r,1.3,.45),.75,0,.2); x=F.wind_freefall(r,2.,halus(0,.5,np.linspace(0,2,n_(2.)))*(1-halus(1,2,np.linspace(0,2,n_(2.))))); E(q,x,.4)
    [E(q+.15+i*.045,petik(74+[0,3,7,10,12,15,19][i],1.4,1.),.18,.5*np.sin(i*2),.5) for i in range(7)]
    d=BOOM-e['terbang']; t=np.linspace(0,d,n_(d)); E(e['terbang'],F.wind_freefall(r,d,.3+.4*halus(0,1.5,t)),.42); E(e['terbang'],F.whoosh(r,1.,.5),.5)
    E(e['hempas']-.7,F.whoosh(r,1.1,.95),.7); E(BOOM,F.earth_push(r,4.)[:n_(4.)]*np.linspace(1,0,n_(4.))[:,None]**1.4,.7,0,.2)
    for i in range(16): E(BOOM+.12+3.1*r.random()**1.6,F.slab_thud(r,['brick','board','frame','granite','roof'][i%5]),.16+.14*r.random(),.8*np.sin(i*2.7),.35)
    d=PULIH-BOOM; t=np.linspace(0,d,n_(d)); E(BOOM,F.wind_freefall(r,d,.35+.2*np.sin(t*1.3)),.3)
    E(PULIH-.1,F.whoosh(r,1.4,.7),.6)
    for i in range(14): E(PULIH+.25+1.5*i/14+.04*r.random(),F.slab_thud(r,['roof','brick','granite','board'][i%4]),.2,.7*np.sin(i*1.9),.2)
    if outro: # permainan ternyata bunyi pengeras kecil di meja: musik dan efek menyempit, lalu ruangan, atap, langit, logo
        def L(T,x,g=1.,pan=0.,gema=0.): taruh(luar,T,x,g,pan,gema)
        luar=np.zeros((N,2))
        for i in range(24):  # sisa lagu terus jalan di monitor sampai kamera keluar atap
            q=S+i*.25; k=[Dm,Bb,Fm][i//8]; m=[k[1],k[2],k[4],k[3]][i%4]
            if i%2==0: M(q,kick(),.62)
            if i%4==2: M(q,tepuk(),.3)
            M(q,bas(k[0]-12 if k[0]>45 else k[0],.22),.27); M(q,petik(m+12,.6,1.2),.2,.3*np.sin(i))
        kecil=2.2*saring(musik+efek,'band',[420,3600]); c=(halus(S+.1,S+1.3,ta)*1.)[:,None]; redup=(1-.45*halus(S+.4,S+2.2,ta))*(1-halus(S+4.6,S+5.8,ta)); musik[:]=(musik*(1-c)+kecil*c)*redup[:,None]; efek[:]=(efek*(1-c)+kecil*0)*1
        t=S+1.1
        while t<S+5.2: L(t,saring(F.slab_thud(r,'board'),'high',900),(.30+.2*r.random())*(1-.6*halus(S+3.6,S+5,t)),.15*r.standard_normal(),.10); t+=.085+.09*r.random()+(.42 if r.random()<.09 else 0)
        L(S+.1,F.whoosh(r,1.3,.4),.28); L(S+4.7,F.whoosh(r,1.7,.5),.62,0,.15)
        for i in range(22): L(S+4.95+1.2*i/22,petik(86+[0,3,7,10][i%4]-(i%3)*5,.7,1.4),.075,.7*np.sin(i*2.3),.6)
        L(S+7.7,F.whoosh(r,1.5,.8),.3); [L(S+7.9+1.1*i/12,F.slab_thud(r,'roof'),.15,.6*np.sin(i*2.2),.25) for i in range(12)]
        x=sisi(F.birds(r,6.),1.1); L(S+5.6,x,.42); x=sisi(F.village(r,5.),1.2); L(S+6,x,.24)
        d=6.; t_=np.linspace(0,d,n_(d)); L(S+8.4,sisi(F.wind_freefall(r,d,.3*halus(0,2.4,t_)*(1-.4*halus(4,6,t_))),.8),.42); L(S+10.4,F.whoosh(r,2.4,.8),.42,0,.2)
        for a,b,k,g in ((5.2,7.4,[46,58,62,65,70],.26),(7.4,9.4,[48,55,60,64,67],.26),(9.4,11.3,[53,57,60,65,69],.28),(11.3,13.5,[48,55,60,64,72],.30)): L(S+a-.15,pad(k,b-a+.6,1500),g,gema=.5); L(S+a,bas(k[0]-12,b-a),.12)
        for i,m in enumerate([77,81,84,89,88,84,81,84,86,89,93,91,89,88,84,88]): L(S+5.5+i*.47,petik(m-12,1.8,1.),.2,.4*np.sin(i*1.9),.5)
        J=S+13.5; L(J,dentum(),.34,0,.4); L(J,pad([53,57,60,65,69,72],2.5,2400),.42,gema=.6); [L(J+.05*i,petik(m,2.4,1.1),.3,.35*np.sin(i*2),.6) for i,m in enumerate((53,60,65,69,72,77,81))]
    if True:
        ph=ta%.5; ada=((ta<DR)|((ta>=TK)&(ta<BY-.1))|((ta>=LG)&(ta<akhir))); musik*=np.where(ada,.7+.3*np.minimum(1,ph/.18),1)[:,None]
    ti=w(2.2); ir=saring(r.standard_normal((len(ti),2)),'band',[220,4800])*np.exp(-ti*2.9)[:,None]; ir/=np.sqrt((ir**2).sum(0)); G=np.c_[fftconvolve(ruang[:,0],ir[:,0])[:N],fftconvolve(ruang[:,1],ir[:,1])[:N]]
    if outro: G*=np.interp(ta,[S,S+1,S+4.8,S+5.4],[1,.25,.25,1])[:,None]
    x=saring(musik+.95*efek+.55*G+(1.15*luar if outro else 0),'high',28); x*=(1-halus(T1-(.9 if outro else .8),T1,ta))[:,None]; x=np.tanh(1.1*x/np.percentile(np.abs(x),99.7)); assert np.isfinite(x).all()
    wavfile.write(f'{D}/_m.wav',R,(x*.8*32767).astype(np.int16)); subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/_m.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',f'{D}/{nama}'],check=True); os.remove(f'{D}/_m.wav'); print(nama,T1)
# kejadian di layar gabungan memakai HP dan laptop sekaligus; keduanya hampir serentak, jadi dipakai rata-rata, dan mesinnya mobil (4 silinder) atau motor (1 silinder)
rata={k:(K['laptop'][k]+K['hp'][k])/2 for k in K['hp'] if isinstance(K['hp'][k],(int,float)) and k in K['laptop']}
# ketukan tombol, sama dengan jadwal klik() di main.mjs
KLIK_HP=[11.7,15.7,16.6,17.75,19.6,22.2,25.05,25.9]; KLIK_LAPTOP=[16.7,17.7,18.9,19.6,20.25,23.45,24.3,25.2,28.95,29.85,30.75,31.6,33.5]; PERABOT=[15.7,16.6,17.75,25.05]; RUANG=[13.6,19.6,22.2,25.9]; LANTAI='tile'
buat('suara-gabung.wav',S+16.,{**rata,'mesin':(1,1.,2300,5600)},True)
X=X_LANSKAP; PERABOT.append(16.7+X); buat('suara-gameplay.wav',45.+X,{**{k:v+(X if k in ('bayu','terbang','hempas','pulih') else 0) for k,v in rata.items()},'mesin':(1,1.,2300,5600)},False,X)
