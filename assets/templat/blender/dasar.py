# Pustaka bersama semua aset 3D Perumahan Contoh. Di skrip aset: import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from dasar import *
# Alur: mulai() -> buat benda dengan kotak()/prisma()/tabung()/jala() -> lod=satukan(benda,'L0') -> panggang(lod,'azalea-L0',1024) -> ekspor('azalea',[lod0,lod1])
import bpy, bmesh, math, os, sys, subprocess
import numpy as np
from mathutils import Vector as V, Matrix as M
D=os.path.dirname(os.path.abspath(__file__)); AKAR=os.path.dirname(D); HASIL=os.path.join(D,'hasil'); ASET=os.path.join(AKAR,'web','aset')
# nama material: (warna sRGB, kasar, logam). Daftar tetap; web menukar material menurut nama ini. Tambahan harus dicatat di KONTRAK.md
WARNA={
 'cat_putih':(.86,.85,.81,.8,0),'cat_abu':(.27,.29,.32,.65,0),'bata':(.45,.23,.18,.85,0),'roster_merah':(.42,.12,.11,.7,0),'roster_terakota':(.50,.22,.10,.8,0),
 'alu_hitam':(.055,.055,.06,.4,.3),'kaca':(.10,.13,.15,.06,0),'kayu_pintu':(.36,.20,.13,.5,0),'granit':(.62,.62,.60,.35,0),'beton_carport':(.62,.59,.54,.8,0),
 'pijakan':(.60,.59,.55,.8,0),'kanstin':(.62,.62,.60,.8,0),'tanah':(.33,.27,.19,.95,0),'rumput':(.24,.34,.12,.95,0),'atap_merah':(.52,.17,.14,.6,.1),
 'genteng':(.30,.31,.33,.75,0),'logam_gelap':(.13,.15,.16,.5,.6),'logam_terang':(.72,.73,.74,.35,.9),'paving':(.55,.52,.46,.85,0),'aspal':(.25,.25,.26,.95,0),
 'plafon':(.92,.92,.90,.9,0),'lampu':(1,.93,.78,.5,0),'batu':(.47,.44,.39,.9,0),'karet':(.05,.05,.05,.9,0),'cat_mobil':(.80,.81,.82,.25,.1),'krom':(.8,.8,.82,.15,1),
 'lampu_merah':(.55,.03,.03,.3,0),'kain':(.55,.52,.47,.95,0),'kulit':(.55,.36,.26,.7,0),'rambut':(.05,.04,.035,.8,0),'emas':(.80,.62,.24,.35,.8),'hijau_pesona':(.05,.28,.21,.5,0),
 'cat_hitam':(.075,.078,.085,.7,0),'seng_hitam':(.17,.18,.20,.6,.2),'seng_biru':(.045,.06,.17,.55,.2),'kayu_oranye':(.72,.38,.13,.55,0),'kuning_apri':(.96,.80,.12,.5,0),'roster_oranye':(.62,.25,.09,.8,0),'kerikil':(.55,.56,.58,.95,0)}
lin=lambda c:tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def mulai():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=d.type!='CPU'
    s.cycles.device='GPU'; s.view_settings.view_transform='AgX'; os.makedirs(HASIL,exist_ok=True); os.makedirs(ASET,exist_ok=True); return s
def mat(n):
    m=bpy.data.materials.get(n)
    if m: return m
    r,g,b,k,l=WARNA[n]; m=bpy.data.materials.new(n); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs
    I['Base Color'].default_value=(*lin((r,g,b)),1); I['Roughness'].default_value=k; I['Metallic'].default_value=l; m.diffuse_color=(*lin((r,g,b)),1)
    if n=='lampu': I['Emission Color'].default_value=(*lin((r,g,b)),1); I['Emission Strength'].default_value=3
    return m
def benda(n,me,m=None,halus=False):
    if m: me.materials.append(mat(m))
    if halus: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); return o
def jala(n,v,f,m,halus=False):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]); me.update(); return benda(n,me,m,halus)
def _rapikan(me):
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
def prisma(n,P,a,b,m,sumbu='y',tumpul=0):
    """Poligon P ditarik dari a ke b. sumbu y: P=(x,z); z: P=(x,y); x: P=(y,z). tumpul = lebar bevel (m)."""
    k=len(P); q={'y':lambda u,w,t:(u,t,w),'z':lambda u,w,t:(u,w,t),'x':lambda u,w,t:(t,u,w)}[sumbu]
    v=[q(u,w,a) for u,w in P]+[q(u,w,b) for u,w in P]; f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); _rapikan(me); o=benda(n,me,m)
    if tumpul: d=o.modifiers.new('b','BEVEL'); d.width=tumpul; d.segments=1; d.limit_method='ANGLE'
    return o
def kotak(n,x0,x1,y0,y1,z0,z1,m,tumpul=0): return prisma(n,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m,'y',tumpul)
def tabung(n,titik,r,m,sisi=8,tutup=True):
    """Pipa mengikuti daftar titik; r angka atau daftar radius per titik."""
    T=[V(p) for p in titik]; R=r if hasattr(r,'__len__') else [r]*len(T); v=[]; f=[]; up=None
    for i,p in enumerate(T):
        d=(T[min(i+1,len(T)-1)]-T[max(i-1,0)]).normalized(); a=(d.orthogonal() if up is None else (up-d*up.dot(d))).normalized(); up=a; b=d.cross(a)
        v+=[p+(a*math.cos(t)+b*math.sin(t))*R[i] for t in (2*math.pi*j/sisi for j in range(sisi))]
    for i in range(len(T)-1): f+=[(i*sisi+j,i*sisi+(j+1)%sisi,(i+1)*sisi+(j+1)%sisi,(i+1)*sisi+j) for j in range(sisi)]
    if tutup: f+=[tuple(range(sisi))[::-1],tuple(range((len(T)-1)*sisi,len(T)*sisi))]
    return jala(n,v,f,m,True)
def uv_meter(me):
    """UV0: proyeksi kotak, 1 satuan UV = 1 meter. Dinding: u mendatar, v = z. Bidang datar: u=x, v=y."""
    u=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); vs=me.vertices
    for p in me.polygons:
        n=p.normal; a=max(range(3),key=lambda i:abs(n[i]) + (1e-4 if i==2 else 0))
        for l in p.loop_indices:
            c=vs[me.loops[l].vertex_index].co; u.data[l].uv=(c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y)
def satukan(objs,nama,uv_sendiri=()):
    """Terapkan modifier + transform, gabung jadi satu mesh bermaterial banyak. Benda di uv_sendiri mempertahankan UVMap-nya."""
    dg=bpy.context.evaluated_depsgraph_get(); b=bmesh.new(); ms=[]
    for o in objs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        if o.matrix_world.determinant()<0: me.flip_normals()
        if o not in uv_sendiri: uv_meter(me)
        idx=[]
        for m in me.materials:
            if m not in ms: ms.append(m)
            idx.append(ms.index(m))
        for p in me.polygons: p.material_index=idx[p.material_index] if idx else 0
        b.from_mesh(me); bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(nama)
    b.to_mesh(me); b.free()
    for m in ms: me.materials.append(m)
    for o in objs: bpy.data.objects.remove(o)
    return benda(nama,me)
def dunia(warna=(1,1,1),kuat=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*warna,1); b.inputs[1].default_value=kuat
def panggang(o,berkas,ukuran=1024,tetangga=(),sampel=256,alas=.38,margin=6):
    """Cahaya langit (tanpa matahari) + pantulan ke UV1 'cahaya'. Nilai 1 = bidang datar di bawah langit terbuka. tetangga: geseran x rumah sebelah sebagai penghalang."""
    s=bpy.context.scene; me=o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    u=me.uv_layers.get('cahaya') or me.uv_layers.new(name='cahaya'); me.uv_layers.active=u
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.003,area_weight=0,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.003,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    T=[]
    for dx in tetangga: q=bpy.data.objects.new('ttg',me); s.collection.objects.link(q); q.location.x=dx; T.append(q)
    g=jala('alasbake',[(-60,-60,-.06),(60,-60,-.06),(60,60,-.06),(-60,60,-.06)],[(0,1,2,3)],'paving'); T.append(g)
    dunia(); im=bpy.data.images.new(berkas,ukuran,ukuran,float_buffer=True); im.colorspace_settings.name='Non-Color'
    N=[]
    for m in me.materials:
        nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; N.append((nt,t))
        e=nt.nodes['Principled BSDF'].inputs['Emission Strength'] if 'Principled BSDF' in nt.nodes else None
        if e: e.default_value=0
    s.cycles.samples=sampel; s.cycles.use_denoising=False; s.render.bake.margin=margin; s.render.bake.use_pass_direct=True; s.render.bake.use_pass_indirect=True; s.render.bake.use_pass_color=False
    bpy.ops.object.bake(type='DIFFUSE'); a=np.array(im.pixels[:],dtype='f').reshape(ukuran,ukuran,4)[::-1,:,:3]
    from scipy_mini import halus
    a=halus(a); np.save(os.path.join(HASIL,berkas+'.npy'),a); simpan_gambar(np.clip(a,0,1)**(1/2.2),os.path.join(HASIL,berkas+'.png'))
    for nt,t in N: nt.nodes.remove(t)
    for q in T: bpy.data.objects.remove(q)
    webp(os.path.join(HASIL,berkas+'.png'),os.path.join(ASET,berkas+'.webp'),86); me.uv_layers.active=me.uv_layers['UVMap']; print('PANGGANG',berkas,'rata-rata',float(a.mean()))
def simpan_gambar(a,p):
    h,w=a.shape[:2]; im=bpy.data.images.new('tmp',w,h,alpha=a.shape[2]==4); im.colorspace_settings.name='Non-Color'; b=np.ones((h,w,4),'f'); b[...,:a.shape[2]]=a; im.pixels.foreach_set(b[::-1].ravel()); im.filepath_raw=p; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
def webp(a,b,q=86): subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-c:v','libwebp','-quality',str(q),b],check=True)
def ekspor(nama,objs,kompres=True):
    """Tulis web/aset/<nama>.glb (meshopt). objs: benda bernama L0, L1, ... Material hanya nama; tekstur dipasang web."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    a=os.path.join(HASIL,nama+'.glb'); b=os.path.join(ASET,nama+'.glb')
    bpy.ops.export_scene.gltf(filepath=a,use_selection=True,export_format='GLB',export_apply=True,export_yup=True,export_image_format='NONE',export_animations=False)
    if kompres: subprocess.run(['cmd','/c','gltf-transform','optimize',a,b,'--compress','meshopt','--texture-compress','false','--simplify','false','--instance','false','--palette','false','--join','false','--flatten','false','--prune-attributes','false'],check=True,stdout=subprocess.DEVNULL)
    else:
        import shutil; shutil.copy(a,b)
    for o in objs: o.data.calc_loop_triangles(); print('EKSPOR',nama,o.name,'segitiga',len(o.data.loop_triangles),'material',len(o.data.materials))
    print('UKURAN',nama,os.path.getsize(b)//1024,'KB')
def foto(berkas,dari,ke,lensa=35,uk=(1200,900),sampel=64,matahari=(-.45,-.62,.64),kuat=4.2,langit=(.62,.76,1.0),alas=True):
    """Render periksa siang netral ke bukti/<berkas>.png"""
    s=bpy.context.scene; dunia(langit,.9); L=bpy.data.lights.new('m','SUN'); L.energy=kuat; L.angle=.01; L.color=(1,.97,.92); l=bpy.data.objects.new('m',L); s.collection.objects.link(l); l.rotation_euler=V(matahari).to_track_quat('Z','Y').to_euler()
    c=bpy.data.cameras.new('c'); c.lens=lensa; k=bpy.data.objects.new('c',c); s.collection.objects.link(k); k.location=dari; k.rotation_euler=(V(ke)-V(dari)).to_track_quat('-Z','Y').to_euler(); s.camera=k
    g=jala('alasfoto',[(-60,-60,-.07),(60,-60,-.07),(60,60,-.07),(-60,60,-.07)],[(0,1,2,3)],'paving') if alas else None
    s.render.resolution_x,s.render.resolution_y=uk; s.cycles.samples=sampel; s.cycles.use_denoising=True; s.render.filepath=os.path.join(AKAR,'bukti',berkas+'.png'); bpy.ops.render.render(write_still=True)
    for q in (l,k,g):
        if q: bpy.data.objects.remove(q)
