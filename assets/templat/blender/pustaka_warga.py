# Alat tambahan untuk kendaraan dan warga: jala dari medan jarak (SDF), boolean bermaterial, normal dari permukaan halus, gabung dengan normal/warna/bobot tetap utuh.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from dasar import *
from mathutils.bvhtree import BVHTree
def kurva(P):
    """Interpolasi kubik monoton (PCHIP) lewat titik (x,y); aman untuk profil bodi karena tidak melambung."""
    x,y=np.array(P,float).T; h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0: a,b=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(a+b)/(a/d[i-1]+b/d[i])
    def f(q):
        q=np.clip(q,x[0],x[-1]); i=np.clip(np.searchsorted(x,q)-1,0,len(h)-1); t=(q-x[i])/h[i]; t2=t*t; t3=t2*t
        return (2*t3-3*t2+1)*y[i]+(t3-2*t2+t)*h[i]*m[i]+(3*t2-2*t3)*y[i+1]+(t3-t2)*h[i]*m[i+1]
    return f
def halus01(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def bulat(P,r,n=3):
    """Tumpulkan sudut poligon 2D."""
    o=[]; k=len(P)
    for i in range(k):
        p=np.array(P[i],float); a=np.array(P[i-1],float)-p; b=np.array(P[(i+1)%k],float)-p; la,lb=np.linalg.norm(a),np.linalg.norm(b); q=min(r,la*.45,lb*.45)
        A=p+a/la*q; B=p+b/lb*q
        for t in np.linspace(0,1,n+1): o.append(tuple((1-t)**2*A+2*t*(1-t)*p+t*t*B))
    return o
def garis(T,l=.007):
    """Poligon tipis mengikuti garis patah (celah pintu)."""
    T=np.array(T,float); d=np.gradient(T,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1)*l/2
    return [tuple(p) for p in T+n]+[tuple(p) for p in (T-n)[::-1]]
def potong_x(P,a,b):
    """Bagian poligon dengan a <= sumbu pertama <= b."""
    for s,c in ((1,a),(-1,-b)):
        o=[]
        for i in range(len(P)):
            p,q=P[i-1],P[i]; dp,dq=s*p[0]-c,s*q[0]-c
            if dp*dq<0: t=dp/(dp-dq); o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
            if dq>=0: o.append(q)
        P=o
    return P
def cermin(P): return [(-a,b) for a,b in P][::-1]
def putaran(n,prof,seg,m,sumbu='x',pusat=(0,0,0),tajam=35,penuh=2*math.pi):
    """Benda bubut: prof = [(jarak sepanjang sumbu, radius)]."""
    T=np.linspace(0,penuh,seg,endpoint=False); v=[]
    for a,r in prof:
        for t in T: c,s=r*math.cos(t),r*math.sin(t); v.append(V({'x':(a,c,s),'y':(c,a,s),'z':(c,s,a)}[sumbu])+V(pusat))
    f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(prof)-1) for j in range(seg)]
    o=jala(n,v,f,m); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return tajamkan(o,tajam)
def tajamkan(o,sudut=35):
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(sudut)); return o
def terapkan(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); a=o.data; o.modifiers.clear(); o.data=me; bpy.data.meshes.remove(a); return o
def boolean(a,b,cara='DIFFERENCE',buang=True,sendiri=False):
    d=a.modifiers.new('b','BOOLEAN'); d.operation=cara; d.object=b; d.solver='EXACT'; d.material_mode='TRANSFER'; d.use_self=sendiri; terapkan(a)
    if buang: bpy.data.objects.remove(b)
    return a
def bvh(o): o.data.calc_loop_triangles(); return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[t.vertices[:] for t in o.data.loop_triangles]),o
def normal_dari(o,acuan,ambang=.75,hanya=None):
    """Normal sudut diambil dari permukaan halus acuan bila arahnya sejalan; selain itu datar per bidang. Menghapus cacat bayang akibat boolean/decimate."""
    T,ob=bvh(acuan); me=o.data; ra=ob.data; vn=np.zeros(len(ra.vertices)*3,'f'); ra.vertex_normals.foreach_get('vector',vn); vn=vn.reshape(-1,3); N=[None]*len(me.loops); tri=[t.vertices[:] for t in ra.loop_triangles]; ram={}
    from mathutils.interpolate import poly_3d_calc
    for p in me.polygons:
        for l in p.loop_indices:
            i=me.loops[l].vertex_index
            if i not in ram:
                c,_,k,_=T.find_nearest(me.vertices[i].co); t=tri[k]; w=poly_3d_calc([ra.vertices[j].co for j in t],c); n=sum((V(vn[j])*w[q] for q,j in enumerate(t)),V()); ram[i]=n.normalized()
            n=ram[i]; N[l]=n if n.dot(p.normal)>ambang else p.normal.copy()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set(N); return o
def gabung(objs,nama,simpan=False):
    """Seperti satukan(), tetapi normal sudut, warna titik 'warna' dan grup bobot ikut terbawa."""
    dg=bpy.context.evaluated_depsgraph_get(); P=[];Lv=[];Ls=[];N=[];C=[];U=[];Mi=[];W=[];ms=[];n0=0; adaW=False
    for o in objs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); mw=o.matrix_world; R=mw.to_3x3().inverted_safe().transposed()
        cn=np.zeros(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)@np.array(R).T; cn/=np.linalg.norm(cn,axis=1)[:,None]+1e-9
        me.transform(mw); uv_meter(me); co=np.zeros(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co)
        lv=np.zeros(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lv); balik=mw.determinant()<0
        uv=np.zeros(len(me.loops)*2,'f'); me.uv_layers['UVMap'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
        ca=me.color_attributes.get('warna'); c=np.ones((len(me.vertices),4),'f')
        if ca: q=np.zeros(len(me.vertices)*4,'f'); ca.data.foreach_get('color',q); c=q.reshape(-1,4)
        idx=[]
        for m in me.materials:
            if m not in ms: ms.append(m)
            idx.append(ms.index(m))
        for p in me.polygons:
            li=list(p.loop_indices); li=li[::-1] if balik else li; Lv+=[lv[li]+n0]; Ls.append(len(li)); N.append(cn[li]); U.append(uv[li]); Mi.append(idx[min(p.material_index,len(idx)-1)] if idx else 0)
        if o.vertex_groups:
            g=[x.name for x in o.vertex_groups]; adaW=True; W+=[{g[e.group]:e.weight for e in v.groups} for v in me.vertices]
        else: W+=[{}]*len(me.vertices)
        P.append(co.reshape(-1,3)); C.append(c); n0+=len(me.vertices); bpy.data.meshes.remove(me)
    P=np.concatenate(P); Lv=np.concatenate(Lv); me=bpy.data.meshes.new(nama); s=np.concatenate([[0],np.cumsum(Ls)[:-1]]).astype('i')
    me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(len(Lv)); me.loops.foreach_set('vertex_index',Lv.astype('i')); me.polygons.add(len(Ls)); me.polygons.foreach_set('loop_start',s); me.polygons.foreach_set('material_index',np.array(Mi,'i')); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',[True]*len(Ls)); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.concatenate(U).ravel())
    if any(o.data.color_attributes.get('warna') for o in objs): a=me.color_attributes.new('warna','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate(C).ravel()); me.color_attributes.active_color=a
    for m in ms: me.materials.append(m)
    me.normals_split_custom_set([tuple(x) for x in np.concatenate(N)])
    if not simpan:
        for o in objs: bpy.data.objects.remove(o)
    r=benda(nama,me)
    if adaW:
        G={}
        for i,w in enumerate(W):
            for k,x in w.items(): (G.get(k) or G.setdefault(k,r.vertex_groups.new(name=k))).add([i],x,'REPLACE')
    return r
def segitiga(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
# ---- medan jarak. Q = larik titik (...,3) ----
def smin(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def gab(k,*A):
    r=A[0]
    for a in A[1:]: r=smin(r,a,k)
    return r
def elip(Q,c,r): q=(Q-np.array(c))/np.array(r); k0=np.sqrt((q*q).sum(-1)); q=q/np.array(r); k1=np.sqrt((q*q).sum(-1))+1e-9; return k0*(k0-1)/k1
def kapsul(Q,a,b,ra,rb=None,skala=(1,1,1)):
    """Kapsul kerucut dari a ke b; skala memipihkan penampang (mis. (1,.7,1))."""
    rb=ra if rb is None else rb; s=np.array(skala,float); a,b=np.array(a,float)/s,np.array(b,float)/s; p=Q/s-a; d=b-a; t=np.clip((p@d)/(d@d+1e-12),0,1); return (np.sqrt(((p-t[...,None]*d)**2).sum(-1))-(ra+(rb-ra)*t))*s.min()
def balok(Q,c,h,r=.01,R=None):
    q=Q-np.array(c); q=q@np.array(R) if R is not None else q; q=np.abs(q)-(np.array(h)-r); return np.sqrt((np.clip(q,0,None)**2).sum(-1))+np.minimum(q.max(-1),0)-r
def putarX(d): return M.Rotation(math.radians(d),3,'X')
def dari_sdf(n,f,lo,hi,vx,m,target=None):
    """Jala dari fungsi jarak. Mengembalikan (benda ringan, benda rapat acuan normal)."""
    import openvdb as vdb
    lo=np.array(lo,float)-2*vx; k=np.ceil((np.array(hi)+2*vx-lo)/vx).astype(int)+1
    Q=np.stack(np.meshgrid(*[lo[i]+vx*np.arange(k[i]) for i in range(3)],indexing='ij'),-1); A=f(Q).astype('f')
    for s in (0,-1): A[s]=np.maximum(A[s],vx); A[:,s]=np.maximum(A[:,s],vx); A[:,:,s]=np.maximum(A[:,:,s],vx)
    g=vdb.FloatGrid(background=1.); g.copyFromArray(A); p,q=g.convertToQuads(isovalue=0.); p=p*vx+lo
    o=jala(n,p,q[:,::-1],m,True); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
    r=o.copy(); r.data=o.data.copy(); bpy.context.scene.collection.objects.link(r); r.name=n+'_rapat'
    if target: d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,target/segitiga(o)); terapkan(o)
    return o,r
def ekspor2(nama,objs,anim=False):
    """Ekspor GLB meshopt dengan hierarki, kulit dan klip (jalur NLA)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    a=os.path.join(HASIL,nama+'.glb'); b=os.path.join(ASET,nama+'.glb')
    bpy.ops.export_scene.gltf(filepath=a,use_selection=True,export_format='GLB',export_apply=not anim,export_yup=True,export_image_format='NONE',export_animations=anim,export_animation_mode='NLA_TRACKS',export_optimize_animation_size=True,export_skins=anim,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_extras=True,export_def_bones=False,export_force_sampling=True)
    subprocess.run(['cmd','/c','gltf-transform','optimize',a,b,'--compress','meshopt','--texture-compress','false','--simplify','false','--instance','false','--palette','false','--join','false','--flatten','false','--prune-attributes','false'],check=True,stdout=subprocess.DEVNULL)
    print('UKURAN',nama,round(os.path.getsize(b)/1024,1),'KB',{o.name:segitiga(o) for o in objs if o.type=='MESH'})
