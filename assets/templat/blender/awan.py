# Gumpalan awan volumetrik -> blender/hasil/awan-<bentuk>-<pandang>.exr. Lanjutkan dengan: python blender/awan_atlas.py
# Kanal bukan warna: R = matahari kiri, G = matahari kanan, B = langit. Albedo awan putih, jadi satu render memuat tiga cahaya terpisah.
# Pakai: bash blender/gpu.sh -b -P blender/awan.py -- [ukuran] [sampel] [bentuk,bentuk]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dasar import *
import openvdb, time
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
UK=int(A[0]) if A else 512; SP=int(A[1]) if len(A)>1 else 96; PILIH=[int(i) for i in A[2].split(',')] if len(A)>2 else range(4)
N=(288,288,176); H=2.7/N[0]; PUSAT=np.array([N[0]/2,N[1]/2,30.])   # sel, ukuran sel, dasar awan
s=mulai(); s.view_settings.view_transform='Standard'
def derau(r,p,k0):
    f=np.meshgrid(*[np.fft.fftfreq(n)*N[0] for n in N[:2]],np.fft.rfftfreq(N[2])*N[0],indexing='ij'); k=np.sqrt(sum(q*q for q in f))
    a=np.fft.irfftn(np.fft.rfftn(r.standard_normal(N))*np.where(k<k0,0,(k+1e-3)**-p),N); return (a/a.std()).astype('f')
def bentuk(i):
    """Kembang kol: bola besar, anak bola di kulitnya, cucu bola; lalu dirobek derau."""
    r=np.random.default_rng(40+i); lebar,dalam,tinggi,n=[(1.0,.74,.26,30),(.86,.80,.42,30),(1.05,.62,.12,30),(.92,.70,.20,20)][i]
    B=[]
    for _ in range(n):
        a=r.uniform(0,6.283); q=r.uniform(0,1)**.6; c=1-q*q*.75; R=r.uniform(.13,.30)*(.55+.45*c)
        B.append((np.array([math.cos(a)*q*lebar,math.sin(a)*q*dalam,R*.55+tinggi*c*r.uniform(0,1)]),R))
    S=list(B); L=B
    for jml,kecil in ((13,(.30,.55)),(9,(.28,.5))):
        L2=[]
        for c,R in L:
            for _ in range(jml):
                d=r.standard_normal(3); d[2]=abs(d[2])*.9-.15; d/=np.linalg.norm(d); L2.append((c+d*R*r.uniform(.72,.98),R*r.uniform(*kecil)))
        S+=L2; L=L2
    D=np.full(N,.5,'f')
    for c,R in S:
        g=c/H+PUSAT; m=(R+.12)/H; lo=np.maximum(np.floor(g-m).astype(int),0); hi=np.minimum(np.ceil(g+m).astype(int),N)
        if (hi<=lo).any(): continue
        ax=[(np.arange(lo[j],hi[j])-g[j])*H for j in range(3)]; d=np.sqrt(ax[0][:,None,None]**2+ax[1][None,:,None]**2+ax[2][None,None,:]**2)-R
        t=tuple(slice(lo[j],hi[j]) for j in range(3)); D[t]=np.minimum(D[t],d)
    z=(np.arange(N[2])-PUSAT[2])*H; besar=derau(r,2.6,3); halus=derau(r,2.1,14)
    D=D+besar*.045+halus*.020
    D=np.maximum(D,(-z-.02)[None,None,:]*.8+besar*.03)       # dasar hampir rata
    d=np.clip(-D/.11,0,1); d=d*d*(3-2*d)
    sobek=np.clip((.09-D)/.16,0,1)*np.clip(halus*.6+besar*.5-.25,0,1)*.16   # serabut tipis di tepi
    d=np.maximum(d,sobek); tepi=np.ones(N,'f')
    for j in range(3):
        x=np.minimum(np.arange(N[j]),N[j]-1-np.arange(N[j]))/12.; tepi*=np.clip(x,0,1).reshape([-1 if q==j else 1 for q in range(3)])
    return (d*tepi).astype('f')
# dunia: langit dari atas, pantulan bumi redup dari bawah, hanya di kanal B
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; T=w.node_tree; tc=T.nodes.new('ShaderNodeTexCoord'); sx=T.nodes.new('ShaderNodeSeparateXYZ'); mr=T.nodes.new('ShaderNodeMapRange')
mr.inputs[1].default_value=-.5; mr.inputs[2].default_value=.6; mr.inputs[3].default_value=.32; mr.inputs[4].default_value=1
T.links.new(tc.outputs['Generated'],sx.inputs[0]); T.links.new(sx.outputs[2],mr.inputs[0]); bg=T.nodes['Background']; bg.inputs[0].default_value=(0,0,1,1); T.links.new(mr.outputs[0],bg.inputs[1])
for x,c in ((-.72,(1,0,0)),(.72,(0,1,0))):
    L=bpy.data.lights.new('m','SUN'); L.energy=3.1416; L.angle=.03; L.color=c; o=bpy.data.objects.new('m',L); s.collection.objects.link(o); o.rotation_euler=V((x,-.45,.62)).to_track_quat('Z','Y').to_euler()
m=bpy.data.materials.new('awan'); m.use_nodes=True; T=m.node_tree; T.nodes.remove(T.nodes['Principled BSDF']); sc=T.nodes.new('ShaderNodeVolumeScatter'); at=T.nodes.new('ShaderNodeAttribute'); at.attribute_name='density'; k=T.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=34
sc.inputs['Color'].default_value=(1,1,1,1); sc.inputs['Anisotropy'].default_value=.25; T.links.new(at.outputs['Fac'],k.inputs[0]); T.links.new(k.outputs[0],sc.inputs['Density']); T.links.new(sc.outputs[0],T.nodes['Material Output'].inputs['Volume'])
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.5; K=bpy.data.objects.new('c',c); s.collection.objects.link(K); s.camera=K
s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=UK; s.cycles.samples=SP; s.cycles.use_denoising=True; s.cycles.max_bounces=48; s.cycles.volume_bounces=48; s.cycles.volume_step_rate=2; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'
for i in PILIH:
    t0=time.time(); g=openvdb.FloatGrid(); g.copyFromArray(bentuk(i),tolerance=.002); g.name='density'; g.transform=openvdb.createLinearTransform(voxelSize=H); g.gridClass=openvdb.GridClass.FOG_VOLUME
    p=os.path.join(HASIL,f'awan-{i}.vdb'); openvdb.write(p,grids=[g]); v=bpy.data.volumes.new('v'); v.filepath=p; o=bpy.data.objects.new('v',v); s.collection.objects.link(o); o.location=-PUSAT*H; v.materials.append(m)
    print('BENTUK',i,round(time.time()-t0,1))
    for j,sudut in enumerate((6,40,78)):
        a=math.radians(sudut); K.location=V((0,-math.cos(a)*6,math.sin(a)*6+.26)); K.rotation_euler=(math.pi/2-a,0,0); s.render.filepath=os.path.join(HASIL,f'awan-{i}-{j}.exr'); t0=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',i,j,round(time.time()-t0,1))
    bpy.data.objects.remove(o)
