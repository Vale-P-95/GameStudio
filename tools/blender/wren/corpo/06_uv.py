"""un solo atlante 4K per gli abiti"""
import bpy,numpy as np,math
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/pezzi.blend');sc=bpy.context.scene;T=[]
for o in bpy.data.objects:
    m=o.data;a=m.attributes.new('pezzo','INT','FACE');k=['w_giacca','w_farsetto','w_braghe','w_stivali','w_bracciale','w_avambraccio','w_farsetto_sotto','fodera','w_lacci','w_colletto','w_colletto_bordo','w_colletto_camicia','w_lacci_farsetto','w_occhielli_farsetto'].index(o.name.replace('_sx',''));fo=np.zeros(len(m.polygons),'i')
    if 'fodera' in m.attributes:m.attributes['fodera'].data.foreach_get('value',fo)
    a.data.foreach_set('value',np.where(fo==1,7,k).astype('i'))
bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=bpy.data.objects['w_giacca']
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(88),island_margin=0,area_weight=.6,correct_aspect=False,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
for o in bpy.data.objects:   # nascosti: meta' densita'
    m=o.data;p=np.empty(len(m.polygons),'i');m.attributes['pezzo'].data.foreach_get('value',p);u=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',u);u=u.reshape(-1,2);k=np.repeat(p,3);s=np.where(k==7,.35,np.where(k==6,.55,1.));u*=s[:,None];m.uv_layers.active.data.foreach_set('uv',u.ravel());m.uv_layers.active.name='UV'
def area(o):
    m=o.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);f=np.empty(len(m.polygons)*3,'i');m.polygons.foreach_get('vertices',f);f=f.reshape(-1,3);u=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',u);u=u.reshape(-1,3,2);a,b=u[:,1]-u[:,0],u[:,2]-u[:,0];return np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).sum()
k=math.sqrt(area(bpy.data.objects['w_braghe']))*1.25;o=bpy.data.objects['w_bracciale'];m=o.data;NS,NT=22,57;ul=m.uv_layers.active.data
for p in m.polygons:
    vs=list(p.vertices);r=[x//(NS*NT) for x in vs]
    for l,x in zip(p.loop_indices,vs):
        i,j=divmod(x%(NS*NT),NT);la=r[0] if len(set(r))==1 else 2+x//(NS*NT)
        s_=1 if la==0 else .45;y=i/(NS-1)*.167*k*s_;xx=j/(NT-1)*.25*k*s_
        if la>=2:   # bordo: striscia a parte
            y=(la-2)*.003*k;xx=(j/(NT-1)*.25+i/(NS-1)*.167+(0 if i==0 else .3 if i==NS-1 else .6 if j==0 else .8))*k
        ul[l].uv=(xx+{0:5,1:7}.get(la,9),y+5)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',scale=True,margin_method='FRACTION',margin=.0005,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
tot=0;V=[];F=[];U=[];P=[];N=[];n=0
for o in bpy.data.objects:
    m=o.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);f=np.empty(len(m.polygons)*3,'i');m.polygons.foreach_get('vertices',f);u=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',u);p=np.empty(len(m.polygons),'i');m.attributes['pezzo'].data.foreach_get('value',p);nn=np.empty(len(m.loops)*3,'f');m.corner_normals.foreach_get('vector',nn)
    V.append(v.reshape(-1,3));F.append(f.reshape(-1,3)+n);n+=len(V[-1]);U.append(u.reshape(-1,3,2));P.append(p);N.append(nn.reshape(-1,3,3))
V,F,U,P,N=[np.concatenate(x) for x in(V,F,U,P,N)];e1,e2=U[:,1]-U[:,0],U[:,2]-U[:,0];au=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2;a3=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2
print('uv usata',au.sum(),'texel/mm visibili',math.sqrt(au[P<6].sum()/a3[P<6].sum())*4096/1000);np.savez('/tmp/wren-corpo/low.npz',v=V,f=F,u=U,p=P,n=N);bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/uvb.blend')
