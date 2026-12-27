import bpy,bmesh,numpy as np,sys,math
from mathutils import Vector
nm=sys.argv[-1]   # raw/corpo
d=np.load(nm+'.npz'); m=np.load(nm+'_mani.npz'); S,W=m['S'],m['W']
from numpy import interp
def hp(h,sg):
    g=np.where(np.isnan(h),-.03,h*sg); k=np.exp(-.5*(np.arange(-24,25)/8)**2); k/=k.sum()
    return g-np.apply_along_axis(lambda r:np.convolve(np.pad(r,24,'edge'),k,'valid'),1,g)
seed={'b':(-.0262,.0062,.0327),'p':(-.0239,.0037,.0263)}; i0=np.argmin(abs(S+.0026))
bpy.ops.wm.read_factory_settings(use_empty=True)
mc=bpy.data.materials.new('taglio'); slabs=[]
for side in 'LR':
    O,a,p,w=[Vector(x) for x in m[side+'fr']]; T={}
    for k,sg in (('b',1),('p',-1)):
        H=hp(m[side+k],sg)
        for q,s0 in enumerate(seed[k]):
            tr=np.full(len(S),np.nan)
            for rng in (range(i0,len(S)),range(i0-1,-1,-1)):
                x=s0; miss=0
                for i in rng:
                    j=np.where(abs(W-x)<.0014)[0]; r=H[i,j]; jj=j[np.argmin(r)]
                    if r.min()<-.0002 and miss<3 and not np.isnan(m[side+k][i,jj]): x=.5*x+.5*W[jj] if i!=i0 else W[jj]; tr[i]=x; miss=0
                    else: miss+=1
            ok=np.where(~np.isnan(tr))[0]; c=np.polyfit(S[ok],tr[ok],4); y=np.polyval(c,np.clip(S,S[ok[0]],S[ok[-1]])); T[k,q]=(y,S[ok[0]],S[ok[-1]])
            print(side,k,q,'da %.3f a %.3f'%(S[ok[0]],S[ok[-1]]),'scarto mm',round(float(abs(y[ok]-tr[ok]).max()*1000),2))
    for q in range(3):
        s1=max(T['b',q][2],T['p',q][2])+.007; s0=max(-.030,T['p',q][1]+.002); L=np.arange(s0,s1,.0015); bm=bmesh.new(); R=[]
        for s in L:
            yb,yp=interp(s,S,T['b',q][0]),interp(s,S,T['p',q][0]); cb=O+a*s+w*yb; cp=O+a*s+w*yp
            i=np.argmin(abs(S-s)); j=np.argmin(abs(W-(yb+yp)/2)); xb=m[side+'b'][i,j]; xp=m[side+'p'][i,j]
            xb=.02 if np.isnan(xb) else xb; xp=-.02 if np.isnan(xp) else xp
            t=.0007*min(1,math.sqrt(max(.02,(s-s0)/.004))); B=cb+p*(xb+.012); P=cp+p*(xp-.012); u=(B-P).normalized(); nn=u.cross(a).normalized()
            R.append([bm.verts.new(x) for x in (B+nn*t,B-nn*t,P-nn*t,P+nn*t)])
        for A,C in zip(R,R[1:]):
            for k in range(4): bm.faces.new((A[k],C[k],C[(k+1)%4],A[(k+1)%4]))
        bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        me=bpy.data.meshes.new('s'); bm.to_mesh(me); me.materials.append(mc); o=bpy.data.objects.new(f'taglio_{side}{q}',me); bpy.context.scene.collection.objects.link(o); slabs.append(o)
me=bpy.data.meshes.new('Corpo'); me.from_pydata(d['v'].tolist(),[],d['f'].tolist()); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',d['u'].reshape(-1).astype('f4'))
me.materials.append(bpy.data.materials.new('base')); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bm.to_mesh(me); bm.free()
o=bpy.data.objects.new('Corpo',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); print('prima',len(me.polygons))
for s in slabs:
    x=o.modifiers.new('b','BOOLEAN'); x.operation='DIFFERENCE'; x.solver='EXACT'; x.object=s; x.material_mode='TRANSFER'; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(s)
me=o.data; mi=[i for i,k in enumerate(me.materials) if k and k.name=='taglio']; print('materiali',[k.name for k in me.materials])
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
cut={v for f in bm.faces if f.material_index in mi for v in f.verts}; ring=set(cut)
for _ in range(3): ring|={e.other_vert(v) for v in list(ring) for e in v.link_edges}
le=[e for f in bm.faces if f.material_index in mi for e in f.edges if e.calc_length()>.0016]; bmesh.ops.subdivide_edges(bm,edges=list(set(le)),cuts=2)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]); cut={v for f in bm.faces if f.material_index in mi for v in f.verts}
for _ in range(4): cut|={e.other_vert(v) for v in list(cut) for e in v.link_edges}
for _ in range(10): bmesh.ops.smooth_vert(bm,verts=list(cut),factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
nb=sum(e.is_boundary for e in bm.edges); print('dopo',len(bm.faces),'bordi',nb,'nonman',sum(not e.is_manifold for e in bm.edges)); bm.to_mesh(me)
bpy.ops.wm.save_as_mainfile(filepath=nm+'_dita.blend',compress=True)
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; mc=bpy.data.materials.get('taglio'); mc.diffuse_color=(.8,.3,.2,1); s.render.resolution_x=700; s.render.resolution_y=700
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=.19; cam.data.clip_start=.001
for i,(c,q,D) in enumerate([((.4,-.007,.81),(.1,-.2,-1),.3),((.4,-.007,.81),(1,-.3,-.4),.3),((-.4,-.007,.81),(-.1,-.2,-1),.3)]):
    q=Vector(q).normalized(); cam.location=Vector(c)+q*D; cam.rotation_euler=q.to_track_quat('Z','Y').to_euler(); s.render.filepath=f'raw/m{i}.png'; bpy.ops.render.render(write_still=True)
