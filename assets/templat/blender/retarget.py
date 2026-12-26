# Memindahkan gerak dari rangka lain (Meshy, juga Mixamo bila nama tulangnya disamakan) ke tulang tokoh tur.
# Sumber: blender/gerak/<klip>.glb, rangka dan gerak saja, menghadap -y, berjalan di tempat.
import bpy,math,os
import numpy as np
from mathutils import Vector as V, Quaternion as Qt
PETA=dict(pinggul='Hips',perut='Spine01',dada='Spine',leher='neck',kepala='Head')
UJUNG={}
for k,S_ in (('ki','Left'),('ka','Right')):
    for n,a,b in (('lengan','Arm','ForeArm'),('hasta','ForeArm','Hand'),('tangan','Hand',None),('paha','UpLeg','Leg'),('betis','Leg','Foot'),('kaki','Foot',None)): PETA[n+'_'+k]=S_+a; UJUNG[n+'_'+k]=b and S_+b
def baca(berkas,N=48):
    """Contoh gerak satu putaran: selisih putaran dunia tiap tulang terhadap pose dasarnya, dan geser pinggul."""
    lama=set(bpy.data.objects); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=berkas); baru=[o for o in bpy.data.objects if o not in lama]; A=next(o for o in baru if o.type=='ARMATURE')
    act=A.animation_data.action or A.animation_data.nla_tracks[0].strips[0].action; f0,f1=act.frame_range; W=A.matrix_world; R0={b.name:(W@b.matrix_local).to_quaternion() for b in A.data.bones}; T0={b.name:W@b.head_local for b in A.data.bones}
    d=dict(T0=T0,dur=(f1-f0)/sc.render.fps,q=[],h=[])
    for i in range(N):
        f=f0+(f1-f0)*i/N; sc.frame_set(int(f),subframe=f-int(f)); P=A.pose.bones; d['q'].append({n:(W@P[s].matrix).to_quaternion()@R0[s].inverted() for n,s in PETA.items()}); d['h'].append(W@P['Hips'].head)
    m=sum(d['h'],V())/N; d['h']=[h-m for h in d['h']]
    for o in baru: bpy.data.objects.remove(o)
    bpy.data.actions.remove(act); return d
def pasang(g,c,J,TL,Pose,ayun=1.,buka=0.,lengan=None):
    """Mengembalikan (fungsi pose, panjang langkah). ayun<1 mengecilkan ayunan kaki dan tangan, misalnya untuk rok panjang.
    buka = derajat tambahan bukaan kaki ke samping; telapak harus jatuh di bawah pinggul, bukan segaris di tengah.
    lengan(p,k,t) = ayunan lengan sendiri pada putaran t (0 = kaki kiri mendarat); rekaman aslinya menyilangkan tangan di depan perut."""
    H=c['H']; N=len(g['q']); T0=g['T0']; pj=lambda n:(TL[n][2]-TL[n][1]).length
    skala=(pj('paha_ki')+pj('betis_ki'))/((T0['LeftLeg']-T0['LeftUpLeg']).length+(T0['LeftFoot']-T0['LeftLeg']).length)
    lurus={}
    for n,(_,A,B,_) in TL.items():
        lurus[n]=Qt()
        if UJUNG.get(n):
            a=(B-A).normalized(); b=(T0[UJUNG[n]]-T0[PETA[n]]).normalized()
            lurus[n]=a.rotation_difference(b)
    for k in ('ki','ka'): lurus['tangan_'+k]=lurus['hasta_'+k]
    ah=J['kaki_ki'].z
    def telapak(p,k): # tinggi terendah telapak (tumit atau bola kaki) dan letak majunya
        a=p.pos('kaki_'+k); return min((a+p.q['kaki_'+k]@V((0,y*H,-ah))).z for y in (.035,-.0765)),a.y
    def mentah(i):
        p=Pose(TL)
        for n in PETA:
            if n in TL: q=g['q'][i%N][n]; p.q[n]=(Qt().slerp(q,ayun) if n.split('_')[0] in ('paha','betis','kaki','lengan') else q)@lurus[n]
        for k,s in (('ki',-1),('ka',1)):
            for n in ('paha_','betis_'): p.q[n+k]=Qt((0,1,0),math.radians(s*buka))@p.q[n+k]
            p.q['kaki_'+k]=Qt((0,0,1),math.radians(-s*(4+buka)))@p.q['kaki_'+k] # ujung kaki sedikit keluar
        p.geser=V(g['h'][i%N])*skala; return p
    P=[mentah(i) for i in range(N)]; Z={k:np.array([telapak(p,k) for p in P]) for k in ('ki','ka')}; low=np.minimum(Z['ki'][:,0],Z['ka'][:,0])
    lantai=np.percentile(low,30); tol=.018*H; napak={k:Z[k][:,0]<lantai+tol for k in Z}
    L=float(np.median(np.concatenate([(np.roll(Z[k][:,1],-1)-Z[k][:,1])[napak[k]&np.roll(napak[k],-1)] for k in Z])))*N
    maju=int(np.argmin(Z['ki'][:,1])); awal=next(maju+i for i in range(N) if napak['ki'][(maju+i)%N]) # kaki kiri mendarat = putaran 0
    for i,p in enumerate(P):
        p.geser.z-=lantai
        if lengan: [lengan(p,k,((i-awal)/N+f0)%1) for k,f0 in (('ki',0.),('ka',.5))]
    sasar={} # telapak yang menapak dikunci ke tanah: tinggi nol dan mundur dengan laju tetap; bobotnya mengecil saat telapak terangkat supaya tidak menyentak
    for k in Z:
        mulai_=next(i for i in range(N) if napak[k][i] and not napak[k][i-1]); run=[mulai_+i for i in range(N) if napak[k][(mulai_+i)%N]]; b=float(np.median([Z[k][i%N,1]-L/N*i for i in run])); tg=(run[0]+run[-1])/2
        for i in range(N):
            j=min((i-N,i,i+N),key=lambda x:abs(x-tg)); sasar[k,i]=(b+L/N*j,max(0,1-max(run[0]-j,j-run[-1],0)/4)) # kaki yang sedang mengayun rendah tidak ikut dikunci
    geser=[]
    for i,p in enumerate(P):
        for k in Z:
            z,y=telapak(p,k); w=max(0,1-max(z,0)/(2*tol)); w=w*w*(3-2*w); u,dekat=sasar[k,i]; w*=dekat
            if w>0: q=p.q['kaki_'+k].copy(); t=p.pos('kaki_'+k); t.z-=z*w; t.y+=(u-y)*w; geser.append(abs(u-y)*w); p.kaki_ke(k,t,0,p.q['paha_'+k]@V((0,-1,0)),engsel=True); p.q['kaki_'+k]=q
    Z={k:np.array([telapak(p,k) for p in P]) for k in Z}; tapak={k:Z[k][:,0]<.004*H for k in Z}; selip=[abs(Z[k][(i+1)%N,1]-Z[k][i,1]-L/N) for k in Z for i in range(N) if tapak[k][i] and tapak[k][(i+1)%N]]
    slip=max(selip); assert min(v[:,0].min() for v in Z.values())>-.006*H,'telapak tenggelam'
    print('koreksi kaki maks mm',round(max(geser)*1000,1),'melayang',round(float((~(tapak['ki']|tapak['ka'])).mean()),2),'lutut luput mm',round(max(getattr(p,'luput',0) for p in P)*1000,1))
    print('retarget skala',round(skala,2),'langkah',round(L,3),'napak',{k:round(float(v.mean()),2) for k,v in napak.items()},'mendarat',round(awal/N%1,2),'slip maks mm/contoh',round(slip*1000,1),'tenggelam mm',round(float(lantai-low.min())*1000,1))
    jarak=np.array([p.pos('kaki_ki').x-p.pos('kaki_ka').x for p in P]); pinggul=TL['paha_ki'][1].x-TL['paha_ka'][1].x; print('jarak telapak cm: rata',round(jarak.mean()*100,1),'tersempit',round(jarak.min()*100,1),'lebar pinggul',round(pinggul*100,1)); assert jarak.min()>.5*pinggul,'kaki terlalu rapat'
    def f(c_,J_,TL_,t):
        x=(t*N+awal)%N; i=int(x); w=x-i; a,b=P[i%N],P[(i+1)%N]
        if w<1e-6: return a
        p=Pose(TL); p.q={n:a.q[n].slerp(b.q[n],w) for n in TL}; p.geser=a.geser.lerp(b.geser,w); return p
    return f,L
