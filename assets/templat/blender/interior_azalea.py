# Interior rumah contoh Azalea 36/66: satu cangkang berpeta cahaya + perabot per rencana interior.
# Pakai: bash blender/gpu.sh -b -P blender/interior_azalea.py -- [cangkang] [keluarga] [minimalis] [kerja]
#   cangkang  -> web/aset/interior-azalea.glb + interior-azalea-L0.webp + interior-material.json, dan bagian ruang di web/data/interior.json
#   <rencana> -> web/aset/interior-<rencana>.glb: cahaya ruangan tersimpan di COLOR_0 (gamma 2,2), bayangan kontak di node 'teduh'. Kotak halangnya masuk ke web/data/interior.json
# Rencana baru: tulis fungsi di interior_perabot.py, daftarkan di RENCANA, lalu jalankan dengan id-nya.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import interior_ruang as IR
from interior_perabot import *
from scipy_mini import halus
from mathutils.bvhtree import BVHTree
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; MATA=1.55; DATA=os.path.join(AKAR,'web','data','interior.json')
RUANG=[('tamu','Ruang tamu',(.55,5.02),(2.0,7.0)),('dapur','Dapur',(.75,7.25),(1.95,9.2)),('utama','Kamar utama',(-1.02,6.35),(-2.9,5.67)),('kedua','Kamar kedua',(-1.10,7.52),(-1.62,9.7)),('mandi','Kamar mandi',(1.60,9.80),(2.40,10.62)),('taman','Taman belakang',(.95,9.85),(-2.4,10.42))]
def ruang():
    IR.HAL.clear(); dinding_halang(); dinding_ruang(); lantai(); plafon_semua(); bukaan(); pintu_dalam(); sanitair(); taman(); return ambil()
def jangkau(H,r=.17,g=.04): # telusur dari teras ke semua ruang
    X=lambda x,y:any(a-r<x<b+r and c-r<y<d+r for a,b,c,d in H); st=(round(.45/g),round(3.5/g)); A={st}; Q=deque([st])
    while Q:
        i,j=Q.popleft()
        for k in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if k not in A and -3<k[0]*g<3 and 3.2<k[1]*g<11 and not X(k[0]*g,k[1]*g): A.add(k); Q.append(k)
    return [(i*g,j*g) for i,j in A],[n for _,n,p,_ in RUANG if not any(abs(i*g-p[0])<g and abs(j*g-p[1])<g for i,j in A)]
def tulis(ubah):
    try: d=json.load(open(DATA,encoding='utf8'))
    except FileNotFoundError: d={'template':[{'id':'kosong','nama':'Kosong','aset':None,'halang':[]}]}
    ubah(d); d['template'].sort(key=lambda t:['kosong',*RENCANA].index(t['id'])); os.makedirs(os.path.dirname(DATA),exist_ok=True)
    teks=json.dumps(d,ensure_ascii=False,indent=1); teks=__import__('re').sub(r'\[\s+([-\d.,\s]+?)\s+\]',lambda m:'['+' '.join(m[1].split())+']',teks); open(DATA,'w',encoding='utf8').write(teks+'\n')
kot=lambda H:[[a,c,b,d] for a,b,c,d in H]   # x0,y0,x1,y1
def cahaya():
    s=bpy.context.scene; dunia((1,1,1),1); T_=[]
    for (x,y,z),(a,b),ar in(((-2.495,3.86,1.68),(.63,1.78),(0,1,0)),((.45,3.86,1.3),(.9,2.2),(0,1,0)),((1.33,3.86,1.63),(.5,1.8),(0,1,0)),((2.48,3.86,1.59),(.70,1.9),(0,1,0)),((-1.11,9.87,1.65),(.6,1.4),(0,-1,0)),((.49,9.44,1.2),(.7,2.1),(0,-1,0))): # langit yang masuk lewat bukaan, dilebihkan agar arah cahayanya terbaca
        l=bpy.data.lights.new('buka','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=a,b; l.energy=4.2*math.pi*a*b; l.color=(.95,.98,1); l.spread=math.radians(150); T_.append((l,(x,y,z),ar))
    for x,y,z,w in LAMPU: l=bpy.data.lights.new('plafon','AREA'); l.shape='DISK'; l.size=.20; l.energy=w; l.color=(1,.985,.965); T_.append((l,(x,y,z-.02),(0,0,-1)))
    for l,p,ar in T_: o=bpy.data.objects.new('lampu',l); s.collection.objects.link(o); o.location=p; o.rotation_euler=V(ar).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=l.name.startswith('plafon')
    K('atapbake',-3.05,3.05,3.85,9.86,PL+.01,PL+.06,'cat_abu'); K('atapbake',1.25,3.05,9.3,11,PKM+.01,PKM+.06,'cat_abu'); K('sisibake',-3.1,-3.02,3.85,11,0,3.3,'cat_abu'); K('sisibake',3.02,3.1,3.85,11,0,3.3,'cat_abu'); K('depanbake',-3,JU[0],3.93,4.10,0,PL,'cat_abu')
    jala('tanahbake',[(-40,-40,0),(40,-40,0),(40,3.9,0),(-40,3.9,0)],[(0,1,2,3)],'paving'); alfa()
def redup(): # lampu dan logam tidak ikut menyumbang saat memanggang (logam tidak punya cahaya baur)
    for m in bpy.data.materials:
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes: I=m.node_tree.nodes['Principled BSDF'].inputs; I['Emission Strength'].default_value=0; I['Metallic'].default_value=0
def panggang_ke(o,target,sampel):
    s=bpy.context.scene; s.cycles.samples=sampel; s.cycles.use_denoising=False; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=6; b=s.render.bake; b.target=target; b.margin=5; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE')
def berTekstur(): d=json.load(open(os.path.join(ASET,'material.json'),encoding='utf8')); return {n for n,v in d.items() if v.get('tekstur')}|set(TKS)
def uv_hemat(me): # material tanpa tekstur tidak butuh UV0: nolkan supaya titiknya menyatu dan berkas mengecil
    ada=berTekstur(); u=me.uv_layers['UVMap'].data
    for p in me.polygons:
        if me.materials[p.material_index].name.replace('bk_','') not in ada:
            for l in p.loop_indices: u[l].uv=(0,0)
def ekspor_warna(nama,objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    a=os.path.join(HASIL,nama+'.glb'); b=os.path.join(ASET,nama+'.glb')
    bpy.ops.export_scene.gltf(filepath=a,use_selection=True,export_format='GLB',export_yup=True,export_image_format='NONE',export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
    subprocess.run(['cmd','/c','gltf-transform','optimize',a,b,'--compress','meshopt','--texture-compress','false','--simplify','false','--instance','false','--palette','false','--join','false','--flatten','false','--prune-attributes','false'],check=True,stdout=subprocess.DEVNULL)
    for o in objs: o.data.calc_loop_triangles(); print('EKSPOR',nama,o.name,'segitiga',len(o.data.loop_triangles),'material',len(o.data.materials))
    print('UKURAN',nama,round(os.path.getsize(b)/1024),'KB')
RT={'granit':(.3419,.3436,.332),'kayu':(.6041,.6052,.6031),'plester':(.8504,.8504,.8504)}   # rata-rata linear tekstur web: warna = target / rata-rata
TKS={'kayu_muda':('kayu',[1,2]),'kayu_abu':('kayu',[1,2]),'cat_biru':('plester',[2,2]),'granit_terang':('granit',[1.2,1.2]),'bata_ringan':('plester',[1,1]),'plester':('plester',[1.4,1.4])}
def tulis_material():
    bagi=lambda v,t:[round((lambda x:x*12.92 if x<=.0031308 else 1.055*x**(1/2.4)-.055)(q/k),3) for q,k in zip(lin(v[:3]),t)]
    json.dump({n:{'tekstur':TKS[n][0] if n in TKS else None,'warna':bagi(v,RT[TKS[n][0]]) if n in TKS else list(v[:3]),'kasar':v[3],'logam':v[4],'ukuran':TKS[n][1] if n in TKS else [1,1],'normal':1 if n in TKS else 0,**({'alfa':ALFA[n]} if n in ALFA else {})} for n,v in BARU.items()},open(os.path.join(ASET,'interior-material.json'),'w'),indent=1)
def cangkang(sampel=640):
    s=mulai(); L0=satukan(ruang(),'L0'); cahaya(); A,g=jangkau(IR.HAL); print('UJI JALAN kosong gagal:',g or 'tidak ada'); assert not g
    U=2048; me=L0.data; bpy.context.view_layer.objects.active=L0; L0.select_set(True); u=me.uv_layers.new(name='cahaya'); me.uv_layers.active=u; ir=[m.name for m in me.materials].index('rumput')
    H={p.index for p in me.polygons if p.material_index==ir and len(p.vertices)==3}
    for p in me.polygons: p.select=p.index not in H
    bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0,area_weight=0,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin_method='FRACTION',margin=.0016,rotate=True,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    u=me.uv_layers['cahaya'].data; vs=me.vertices; tanah=[p for p in me.polygons if p.material_index==ir and len(p.vertices)==4][0]
    C=np.linalg.lstsq(np.array([[*vs[me.loops[l].vertex_index].co[:2],1] for l in tanah.loop_indices]),np.array([u[l].uv[:] for l in tanah.loop_indices]),rcond=None)[0]
    for i in H: # helai rumput memakai cahaya tanah di bawahnya
        for l in me.polygons[i].loop_indices: c=vs[me.loops[l].vertex_index].co; u[l].uv=np.array([min(max(c.x,-2.86),-.06),min(max(c.y,9.86),10.86),1])@C
    uv_hemat(me)
    def saring(simpan,nama): # salinan jala berisi muka tertentu
        q=me.copy(); q.name=nama; b=bmesh.new(); b.from_mesh(q); bmesh.ops.delete(b,geom=[f for f in b.faces if not simpan(f)],context='FACES'); b.to_mesh(q); b.free(); return q
    helai=lambda f:f.material_index==ir and len(f.verts)==3; bk={i for i,m in enumerate(me.materials) if m.name.startswith('bk_')}
    tanpa=bpy.data.objects.new('bakar',saring(lambda f:not helai(f),'bakar')); s.collection.objects.link(tanpa); dl=bpy.data.objects.new('ruang',saring(lambda f:f.material_index not in bk,'ruang')); bkn=bpy.data.objects.new('bukaan',saring(lambda f:f.material_index in bk,'bukaan'))
    bpy.data.objects.remove(L0); redup(); im=bpy.data.images.new('petacahaya',U,U,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for m in tanpa.data.materials: nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t
    tanpa.data.uv_layers.active=tanpa.data.uv_layers['cahaya']; panggang_ke(tanpa,'IMAGE_TEXTURES',sampel); a=halus(np.array(im.pixels[:],dtype='f').reshape(U,U,4)[::-1,:,:3]); np.save(os.path.join(HASIL,'interior-azalea-L0.npy'),a); f=os.path.join(HASIL,'interior-azalea-L0.png'); simpan_gambar(np.clip(a,0,1)**(1/2.2),f); w=os.path.join(ASET,'interior-azalea-L0.webp')
    for q in(84,78,72,66,60):
        webp(f,w,q); kb=os.path.getsize(w)/1024; print('PETA mutu',q,round(kb),'KB')
        if kb<200: break
    print('PETA rata',float(a[a>0].mean()),'p50',float(np.median(a[a>0]))); P=[]
    bpy.data.objects.remove(tanpa)
    for o,nm in((dl,'L0'),(bkn,'bukaan')): # rapikan daftar material, buang awalan bk_
        q=o.data; ms=[m.name.replace('bk_','') for m in q.materials]; pk=sorted({p.material_index for p in q.polygons}); idx=[pk.index(p.material_index) for p in q.polygons]; q.materials.clear()
        for i in pk: q.materials.append(mat(ms[i]))
        q.polygons.foreach_set('material_index',idx); q.uv_layers.active=q.uv_layers['UVMap']; s.collection.objects.link(o); o.name=q.name=nm; P.append(o)
    for m in bpy.data.materials: nt=m.node_tree; nt and [nt.nodes.remove(t) for t in list(nt.nodes) if t.type=='TEX_IMAGE']
    ekspor('interior-azalea',P); tulis_material()
    def isi(d):
        d.update({'rumah':'azalea','cangkang':'interior-azalea','lantai':[[-3,3.9,3,9.38,LT],[-.04,9.38,1.38,11,.10],[1.38,9.38,3,11,.06],[-3,9.84,-.04,11,.02]],'dinding':kot(IR.HAL),'pintuMasuk':{'x':.545,'y':3.92,'engsel':[.085,3.96],'ayun':88},'ruang':[{'id':i,'nama':n,'x':p[0],'y':p[1],'yaw':round(math.degrees(math.atan2(p[0]-q[0],q[1]-p[1])))} for i,n,p,q in RUANG]}); d['template']=d.pop('template')
    tulis(isi)
def rencana(id,sampel=192):
    s=mulai(); random.seed(36); R=satukan(ruang(),'ruang'); IR.HAL_=IR.HAL[:]; IR.HAL.clear(); nama,F=RENCANA[id]
    for f in F: f()
    H=IR.HAL[:]; P=satukan(ambil(),'L0'); A,g=jangkau(IR.HAL_+H); print('UJI JALAN',id,'gagal:',g or 'tidak ada'); assert not g; cahaya(); redup(); me=P.data; me.calc_loop_triangles(); n0=len(me.loop_triangles)
    # buang muka yang tidak pernah terlihat dari tempat berdiri atau dari atas
    vs=[v.co.copy() for o in(R,P) for v in o.data.vertices]; k=len(R.data.vertices); bening={i for i,m in enumerate(me.materials) if m.name in ALFA}; bk={i for i,m in enumerate(R.data.materials) if m.name.replace('bk_','') in ALFA}
    t=BVHTree.FromPolygons(vs,[list(p.vertices) for p in R.data.polygons if p.material_index not in bk]+[[v+k for v in p.vertices] for p in me.polygons if p.material_index not in bening]); rg=random.Random(3); mata=[V((x,y,LT+z)) for z,n in((MATA,70),(2.9,26),(1.0,24)) for x,y in rg.sample([q for q in A if q[1]>4.1],n)]
    b=bmesh.new(); b.from_mesh(me); buang=[]
    for f in b.faces:
        L=[v.co for v in f.verts]; c=f.calc_center_median(); n=f.normal; T_=[c]+[c.lerp(v,.93) for v in L[:4]]; lihat=False
        for e in sorted(mata,key=lambda e:(e-c).length_squared):
            if (e-c).dot(n)<=0 and max((e-q).dot(n) for q in L)<=0: continue
            for q in T_:
                q=q+n*.0008; d=e-q; h=t.ray_cast(q,d.normalized(),d.length-.001)
                if h[0] is None: lihat=True; break
            if lihat: break
        if not lihat: buang.append(f)
    for ring in(0,): # sisakan muka di tepi bagian yang terlihat supaya bantal dan kain tidak tergigit
        S_=set(buang); buang=[f for f in buang if not any(g not in S_ and (g.smooth and f.smooth) for v in f.verts for g in v.link_faces)]
    bmesh.ops.delete(b,geom=buang,context='FACES'); b.to_mesh(me); b.free(); me.calc_loop_triangles(); print('BUANG',id,n0,'->',len(me.loop_triangles))
    c=me.color_attributes.new('cahaya','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=c; me.color_attributes.render_color_index=0; panggang_ke(P,'VERTEX_COLORS',sampel)
    a=np.zeros(len(c.data)*4,'f'); c.data.foreach_get('color',a); a=a.reshape(-1,4)[:,:3].mean(1); lv=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',lv); lp=np.concatenate([[p.index]*len(p.loop_indices) for p in me.polygons]); hl=np.array([p.use_smooth for p in me.polygons])[lp]
    rt=np.bincount(lp,a)/np.bincount(lp); a=np.where(hl,a,.62*a+.38*rt[lp]); w=np.bincount(lv[hl],a[hl],minlength=len(me.vertices))/np.maximum(np.bincount(lv[hl],minlength=len(me.vertices)),1); a=np.where(hl,w[lv],a); a=np.clip(np.maximum(a,.035),0,1)**(1/2.2)
    c.data.foreach_set('color',np.column_stack([a,a,a,np.ones_like(a)]).astype('f').ravel()); uv_hemat(me); print('CAHAYA',id,'rata',float((a**2.2).mean()))
    # bayangan kontak di lantai: perbandingan cahaya lantai dengan dan tanpa perabot; dipasang web sebagai lapisan perkalian
    g=.115; v,fs=[],[]
    for x0,x1,y0,y1 in((-2.87,-.17,4.13,7.09),(-2.87,-.17,7.23,9.71),(-.03,2.87,4.13,9.25)):
        nx,ny=round((x1-x0)/g),round((y1-y0)/g); o=len(v); v+=[(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,LT+.004) for j in range(ny+1) for i in range(nx+1)]; fs+=[(o+j*(nx+1)+i,o+j*(nx+1)+i+1,o+(j+1)*(nx+1)+i+1,o+(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    D=jala('teduh',v,fs,'kain_putih'); q=D.data.color_attributes.new('teduh','FLOAT_COLOR','POINT'); D.data.color_attributes.active_color=q; redup(); B=[]
    for sembunyi in(False,True): P.hide_render=sembunyi; panggang_ke(D,'VERTEX_COLORS',sampel*2); z=np.zeros(len(v)*4,'f'); q.data.foreach_get('color',z); B.append(z.reshape(-1,4)[:,:3].mean(1))
    P.hide_render=False; r=np.clip(B[0]/np.maximum(B[1],.02),.12,1); r=np.where(r>.93,1,r/.93); q.data.foreach_set('color',np.column_stack([r**(1/2.2)]*3+[np.ones_like(r)]).astype('f').ravel())
    b=bmesh.new(); b.from_mesh(D.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[f for f in b.faces if min(r[v.index] for v in f.verts)>.985],context='FACES'); b.to_mesh(D.data); b.free(); D.data.materials.clear(); m=bpy.data.materials.new('teduh'); D.data.materials.append(m); D.data.uv_layers and D.data.uv_layers.remove(D.data.uv_layers[0])
    P.name=me.name='L0'; tulis_material(); ekspor_warna('interior-'+id,[P,D])
    tulis(lambda d:d.update(template=[t for t in d['template'] if t['id']!=id]+[{'id':id,'nama':nama,'aset':'interior-'+id,'halang':kot(H)}]))
if 'cangkang' in arg: cangkang()
for i in RENCANA:
    if i in arg: rencana(i)
