# Musik dan efek suara video promo, seluruhnya disintesis di sini (tanpa sampel, tanpa lisensi pihak lain). python promo/suara.py -> promo/suara.wav
# Waktu = waktu video (detik), dihitung dari tabel BIDIKAN di promo/adegan.js: W('b', 7) = saat T = 7 di bidikan b. Bunyi benda (angin, mesin, batu, kaki) ada di promo/bunyi.py. 120 ketukan per menit.
import re, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
from scipy.io import wavfile
sys.path.insert(0,'promo'); import bunyi as F
B=[(k,float(a),float(b)) for k,a,b in re.findall(r"(\w): \[(-?[\d.]+), (-?[\d.]+)\]",re.search(r"window\.BIDIKAN = (.*);",open('promo/adegan.js',encoding='utf8').read())[1])]
AWAL={}; T1=0.
for k,a,b in B: AWAL[k]=T1-a; T1+=b-a
W=lambda k,T: AWAL[k]+T
R=48000; T0=0.; N=int(round(T1*R)); r=np.random.default_rng(7); musik=np.zeros((N,2)); efek=np.zeros((N,2)); ruang=np.zeros((N,2)); t_all=np.arange(N)/R
n_=lambda d:int(d*R); w=lambda d:np.arange(n_(d))/R
def saring(x,j,f,o=2): return sosfilt(butter(o,np.array(f)/(R/2),j,output='sos'),x,axis=0)
def taruh(bus,T,x,g=1.,pan=0.,gema=0.):
    i=int(round((T-T0)*R)); x=np.asarray(x); x=x if x.ndim==2 else np.c_[x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)]*1.414
    a=max(0,-i); b=min(len(x),N-i)
    if b>a: bus[i+a:i+b]+=g*x[a:b]; ruang[i+a:i+b]+=g*gema*x[a:b]
hz=lambda m:440*2**((m-69)/12); halus=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
# ---- alat musik
def gergaji(f,t,cacah=5,lebar=.006): return sum(((t*f*(1+lebar*(k-cacah//2)/cacah)+r.random())%1)*2-1 for k in range(cacah))/cacah
def pad(nada,d,terang=1400):
    t=w(d); L=sum(gergaji(hz(m),t) for m in nada); K=sum(gergaji(hz(m),t) for m in nada); x=saring(np.c_[L,K]/len(nada),'low',terang); e=np.minimum(1,t/.35)*np.minimum(1,(d-t)/.5); return x*e[:,None]
def petik(m,d=.9,terang=1.): # senar gitar dipetik: derau pendek yang berputar di dalam senar (Karplus-Strong), dengan badan kayu
    f=hz(m); P=max(8,int(R/f)); n=n_(d); e=np.zeros(int(n*1.05)+2); q=saring(r.standard_normal(P),'low',min(2200+2600*terang,9000)); e[:P]=q-np.roll(q,int(P*.21)); c=np.zeros(P+2); c[0]=1; g=10**(-3/(f*(d*1.15))); c[P]=-.5*g; c[P+1]=-.5*g; y=lfilter([1],c,e); y=np.interp(np.arange(n)*(P+.5)*f/R,np.arange(len(y)),y); y=y+.35*saring(y,'band',[95,260]); y/=np.abs(y).max()+1e-9; return .8*y*np.minimum(1,(n-np.arange(n))/(.08*R))
def bas(m,d): t=w(d); f=hz(m); x=np.sin(2*np.pi*f*t)+.45*saring(gergaji(f,t,3),'low',420); return np.tanh(1.5*x)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.04)
def kick(): t=w(.34); return np.tanh(2.2*np.sin(2*np.pi*(46*t+ (150-46)/38*(1-np.exp(-38*t))))*np.exp(-t*11))+.25*saring(r.standard_normal(len(t)),'high',3000)*np.exp(-t*260)
def tepuk(): t=w(.3); e=sum(np.where(t>=q,np.exp(-(t-q)*(55 if q<.02 else 17)),0) for q in (0,.011,.023)); return saring(r.standard_normal(len(t)),'band',[900,5200])*e
def simbal(d=.05): t=w(d*4); return saring(r.standard_normal(len(t)),'high',7500)*np.exp(-t/d*1.2)
# ---- akor: D mayor, hangat. (awal, akhir, nada)
D,Bm,G,A=[50,57,62,66,69],[47,54,62,66,71],[43,55,59,62,67],[45,57,61,64,69]
PUKUL,DIAM,NAIK,RUMAH_,AJAK=W('b',6),W('s',0),W('c',12.5),W('g',22.5),W('h',27)
AK=[(0,2,Bm),(2,4,G),(4,5.5,A),(5.5,7.5,G),(7.5,9.5,D),(9.5,12,Bm),(12,14.5,G),(14.5,16,A)]
AK+=[(PUKUL+2*i,min(PUKUL+2*i+2,RUMAH_-.5),[D,Bm,G,A][i%4]) for i in range(int((RUMAH_-.5-PUKUL)/2+.99))]+[(RUMAH_-.5,RUMAH_+2,G),(RUMAH_+2,AJAK,A),(AJAK,AJAK+2,D),(AJAK+2,AJAK+4,G),(AJAK+4,T1,D)]
for a,b,k in AK: taruh(musik,a-.05,pad(k[1:],b-a+.45,900 if a<PUKUL else 1500),.15 if a<PUKUL or a>=RUMAH_-.5 else .11,gema=.35)
for i,m in enumerate([78,74,71,74]): taruh(musik,.5+i*.5,petik(m-12,1.6,.5),.16,.4*(-1)**i,.6)
for i,m in enumerate([86,81,78,81,83,78,76]): taruh(musik,5.5+i*.5,petik(m-12,1.6,.8),.22,.4*(-1)**i,.5)
# alat berat bekerja: tom berat di bawah deru mesin
for i in range(9): taruh(musik,W('r',.5)+i*.5,kick(),.26+.03*i,gema=.15)
# tubuh lagu; saat benih ditabur gendang berhenti dan hanya senar yang tinggal
q=PUKUL; i=0
while q<RUMAH_-.6:
    sepi=DIAM-.01<=q<NAIK-.01
    if not sepi:
        taruh(musik,q,kick(),.58)
        if i%2: taruh(musik,q,tepuk(),.22,.05,.18)
        for h in (0,.25): taruh(musik,q+h+(.012 if h else 0)+.004*r.standard_normal()+.005,simbal(.045 if h else .025),(.085 if h else .045)*(.85+.3*r.random()),.25 if h else -.2)
    q+=.5; i+=1
for a,b,k in AK:
    if PUKUL<=a<RUMAH_-.6: [taruh(musik,a+p,bas(k[0]-12 if k[0]>45 else k[0],.42),.27 if not DIAM<=a+p<NAIK else .12) for p in (0,.75,1.,1.5) if a+p<b]
    if a>=PUKUL:
        for i in range(int((b-a)/.25+.01)):
            q=a+i*.25; m=[k[1],k[2],k[3],k[4],k[3],k[2]][i%6]+12
            if q<T1-1: taruh(musik,q+.006*r.random(),petik(m-(12 if i%6==0 else 0),1.1,.9),(.13 if q<RUMAH_-.5 or q>=AJAK else .10)*(.8+.35*r.random()),.35*np.sin(i*1.7),.22)
for a,urut in ((NAIK,[81,81,83,86,85,83,81]),(W('k',.5),[78,81,83,81,78]),(W('d',16.5),[78,81,83,81,78,76,78]),(AJAK,[81,83,86,None,90,88,86,None,83,86])): [taruh(musik,a+i*.5,petik(m-12,1.8,1.1),.24,.1,.4) for i,m in enumerate(urut) if m]
[taruh(musik,AJAK+4+i*.018,petik(m,3,.7),.2,.3*(i-2),.5) for i,m in enumerate([50,62,66,69,74])]
# ---- bunyi benda, mengikuti gambar
E=lambda T,x,g=1.,pan=0.,gema=.0: taruh(efek,T,x,g,pan,gema)
kurva=lambda d,f: f(np.linspace(0,d,n_(d),endpoint=False))
E(0,F.wind_freefall(r,W('t',.75),kurva(W('t',.75),lambda t:(.25+.75*halus(0,3.4,t))*(1-halus(W('t',.42),W('t',.7),t)))),.62)
E(W('t',.42),F.canopy_open(r),.8,0,.15); E(W('t',.9),F.canopy_flutter(r,3.1),.24); E(W('a',4),F.landing_grass(r),.6)
# mesin sudah terdengar jauh sebelum terlihat, lalu mendekat ke kamera, lalu menjauh ke bawah saat kamera naik
m0,m1=W('a',3.2),W('b',7.6); d=m1-m0; x=F.diesel(r,d,kurva(d,lambda t:.45+.5*halus(1.2,3,t)*(1-halus(6,8,t)))); g_=kurva(d,lambda t:(.05+.16*halus(0,1.4,t)+.6*halus(1.2,2.3,t))*(1-.62*halus(3.6,5.4,t))*(1-.75*halus(6.2,7.4,t))*(1-halus(d-1.2,d,t))); x=x[:len(g_)]; g_=g_[:len(x)]; E(m0,x*g_[:,None],.75,-.1,.06)
x=F.diesel(r,W('l',4.5)-W('r',.4),kurva(W('l',4.5)-W('r',.4),lambda t:.5+.3*np.sin(t*1.1))); E(W('r',.4),saring(x,'low',900)*np.hanning(len(x))[:,None],.34,.5)
E(W('r',.2),F.tracks(r,4.4,kurva(4.4,lambda t:.5+.5*halus(0,1,t)))*kurva(4.4,lambda t:halus(0,.7,t)*(1-.7*halus(2.4,3.8,t))*(1-halus(3.9,4.4,t)))[:,None],.42); E(W('r',.5),F.earth_push(r,4.)*kurva(4.,lambda t:halus(0,.6,t)*(1-.7*halus(2,3.5,t))*(1-halus(3.5,4,t)))[:,None],.42)
for q,g,p in ((.55,.42,-.5),(1.35,.6,.35),(2.15,.5,-.15),(2.9,.34,.5),(3.5,.24,-.4)): E(W('r',q),F.tree_fall(r),g,p,.12)
E(W('b',8.9),saring(F.excavator_dig(r),'low',1800),.12,.6,.2); E(W('l',4.6),F.whoosh(r,1.5,.85),.5,0,.1)
E(W('b',5.98),F.stone_drop(r,1.),.85,0,.2)
for T,j,g in ((7,'granite',.55),(8,'brick',.62),(9,'frame',.5),(9.5,'board',.42),(10,'steel',.5),(11.5,'roof',.85)): E(W('b',T),F.slab_thud(r,j),g,.15*r.standard_normal(),.2); E(W('b',T)-.3,F.whoosh(r,.36,.85),.16)
E(W('b',7.4),F.paver_run(r,4.4,16.)*kurva(4.4,lambda t:halus(0,.5,t)*(1-halus(3.7,4.4,t)))[:,None],.36,0,.08)
for q in np.arange(10.55,11.9,.26): E(W('b',q),F.step(r,'paving'),.24,.3)
u=F.birds(r,8.2); E(W('s',-.6),u*np.hanning(len(u))[:,None]**.35,.3)
for i in range(4): E(W('s',.55+.55*i),F.seed_scatter(r),.55,-.15,.08)
for q in np.arange(.4,2.4,.52): E(W('s',q),F.step(r,'paving'),.15,-.2)
E(W('s',1.1),F.grass_grow(r,2.3),.5)
for q in (1.5,1.72,1.9,2.02,2.2,2.33,2.5,2.62): E(W('s',q+.04*r.random()),F.plant_pop(r),.3*(.7+.5*r.random()),.5*r.standard_normal(),.08)
E(W('c',12.5),F.whoosh(r,1.5,.35),.34)
for i in range(30): q=12.75+2.35*(i/30)**.8+.05*r.random(); x=F.slab_thud(r,['brick','board','frame','granite'][i%4]) if i%3 else F.plant_pop(r); E(W('c',q),saring(x,'low',2600),.15+.1*r.random(),.8*np.sin(i*2.7),.3)
E(W('k',0),F.whoosh(r,1.3,.55),.42); E(W('k',2.7),F.gate_metal(r,1.3),.3,-.2,.1)
u=F.village(r,W('d',22.2)-W('k',.6)); E(W('k',.6),u*np.minimum(1,np.minimum(np.arange(len(u))/R/.8,(len(u)-np.arange(len(u)))/R/.8))[:,None],.24); u=F.birds(r,5.); E(W('k',.6),u*np.hanning(len(u))[:,None]**.4,.18)
for q in np.arange(16.75,22.2,.27): lambat=18.3<q<19.75; (lambat and int((q-16.75)/.27)%2) or E(W('d',q+.015*r.standard_normal()),F.step(r,'paving' if q<21.6 else 'tile'),.34 if q>16.95 else .2,.12*(-1)**int(q*4),.04)
E(W('d',16),F.whoosh(r,1.1,.6),.26); E(W('d',21.8),F.whoosh(r,.9,.75),.24)
for i in range(12): E(W('g',22.62+1.75*i/12+.03*r.random()),F.furniture(r),.32*(.75+.4*r.random()),.6*np.sin(i*2),.12)
for q in (25.1,25.42,25.74,26.02): E(W('g',q),F.step(r,'tile'),.16)
E(W('g',26.3),F.whoosh(r,.85,.85),.3); E(W('h',28.3),F.whoosh(r,2.2,.35),.36,0,.1); x=F.wind_freefall(r,4.6,kurva(4.6,lambda t:.28*halus(0,2,t))); E(W('h',29.2),x*kurva(4.6,lambda t:halus(0,1.6,t)*(1-halus(3.6,4.6,t)))[:,None],.2); u=F.birds(r,2.6); E(W('h',27),u*np.hanning(len(u))[:,None],.24)
# denyut: musik menunduk tiap ketukan kick, dan di bawah mesin
ph=(t_all-PUKUL)%.5; pukulan=(t_all>=PUKUL)&(t_all<RUMAH_-.5)&~((t_all>=DIAM)&(t_all<NAIK)); musik*=np.where(pukulan,.66+.34*np.minimum(1,ph/.2),1)[:,None]*(1-.3*halus(W('r',0),W('r',1),t_all)*(1-halus(W('l',4.5),W('l',5.2),t_all)))[:,None]
# imbangan: saat gendang diam (terjun, taman, isi rumah, penutup) senar dinaikkan; saat rumah dibangun bunyi benda yang maju
aut=lambda p: np.interp(t_all,*zip(*p))[:,None]
musik*=aut([(0,1.7),(W('r',0),1.5),(W('l',4.5),1.7),(PUKUL-.05,1.7),(PUKUL,.72),(DIAM,.72),(DIAM+.3,1.35),(NAIK-.05,1.35),(NAIK,.75),(RUMAH_-.55,.75),(RUMAH_-.2,2.7),(T1,2.9)]); mk=aut([(0,1),(PUKUL-.1,1),(PUKUL,1.75),(DIAM,1.6),(DIAM+.5,1.3),(NAIK,1.6),(T1,1.6)]); efek*=mk; ruang*=mk
t=w(1.9); ir=saring(r.standard_normal((len(t),2)),'band',[220,4800])*np.exp(-t*3.2)[:,None]; ir/=np.sqrt((ir**2).sum(0)); G_=np.c_[fftconvolve(ruang[:,0],ir[:,0])[:N],fftconvolve(ruang[:,1],ir[:,1])[:N]]
# narator: promo/narasi/NN.wav (dibuat promo/narasi.py). Musik harus tetap terdengar saat ia bicara: efek yang mengalah banyak, musik hanya dibuka celah di rentang bicara 300 sampai 4000 Hz.
from narasi import NASKAH; from pathlib import Path; from math import gcd; from scipy.signal import resample_poly
CELAH,TURUN,akhir=.55,.25,-9.  # bagian musik yang dipotong saat narator bicara: rentang bicara, dan sisanya
if '--tanpa-narasi' not in sys.argv and Path('promo/narasi/01.wav').exists():
    V=np.zeros(N); tunduk=np.zeros(N); akhir=-9.
    for i,(k,T,batas,ucapan) in enumerate(NASKAH,1):
        sr,v=wavfile.read(f'promo/narasi/{i:02d}.wav'); v=v.astype(float)/32768; g=gcd(R,sr); v=saring(resample_poly(v,R//g,sr//g),'high',75)
        e=np.sqrt(np.convolve(v**2,np.ones(960)/960,'same')); ada=np.flatnonzero(e>.06*e.max()); v=v[max(0,ada[0]-1200):ada[-1]+4800]; e=e[max(0,ada[0]-1200):ada[-1]+4800]
        v*=.1/np.sqrt((v[e>.2*e.max()]**2).mean()); v=np.tanh(v*1.6)/1.6; m=min(480,len(v)//4); v[:m]*=np.linspace(0,1,m); v[-4800:]*=np.linspace(1,0,4800)
        t=W(k,T); assert t>=akhir+.1 and len(v)/R<=batas+.15 and t+len(v)/R<T1-.4,(i,round(t,2),round(len(v)/R,2),batas,round(akhir,2)); akhir=t+len(v)/R; j=int(t*R); V[j:j+len(v)]+=v; tunduk[max(0,j-9600):j+len(v)+4800]=1; print(f'narasi {i:02d} {t:5.2f}-{akhir:5.2f} {ucapan}')
    tunduk=np.convolve(tunduk[::48],np.hanning(420)/np.hanning(420).sum(),'same').repeat(48)[:N]; efek*=(1-.6*tunduk)[:,None]; G_*=(1-.6*tunduk)[:,None]
x=saring(musik+efek+.55*G_,'high',28); x*=(halus(0,.08,t_all)*(1-halus(T1-.9,T1,t_all)))[:,None]; x=np.tanh(1.15*x/np.percentile(np.abs(x),99.8))
if akhir>0:
    dasar=x*.8; tengah=saring(dasar,'band',[300,4000]); dasar=dasar-(CELAH*tunduk)[:,None]*tengah-(TURUN*tunduk)[:,None]*(dasar-tengah); suara_=V[:,None]+.05*np.c_[fftconvolve(V,ir[:,0])[:N],fftconvolve(V,ir[:,1])[:N]]
    aktif=np.abs(V)>.02; rms=lambda y: np.sqrt((y[aktif]**2).mean()); db=lambda p,q: round(20*np.log10(rms(p)/rms(q)),1); print('musik+efek turun',db(x*.8,dasar),'dB; narator di atas musik',db(1.25*V[:,None],dasar),'dB, di rentang bicara',db(1.25*saring(V,'band',[300,4000])[:,None],saring(dasar,'band',[300,4000])),'dB'); x=(dasar+1.25*suara_)/.8; x=np.where(np.abs(x)>1,np.sign(x),x)
wavfile.write('promo/suara-mentah.wav',R,(x*.8*32767).astype(np.int16)); assert np.isfinite(x).all() and abs(len(x)/R-T1)<.01
import subprocess; subprocess.run(['ffmpeg','-v','error','-y','-i','promo/suara-mentah.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000','promo/suara.wav'],check=True); __import__('os').remove('promo/suara-mentah.wav'); print('suara',T1,'detik')
if '--stem' in sys.argv: [wavfile.write(f'promo/{n}.wav',R,(np.clip(v,-1,1)*32767*.7).astype(np.int16)) for n,v in (('efek',efek),('musik',musik))]
