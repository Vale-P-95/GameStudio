"""Trova i triangoli che si coprono nelle UV e li mette in isole proprie."""
import bpy,numpy as np,math,sys
from numpy.lib.stride_tricks import sliding_window_view
bpy.ops.wm.open_mainfile(filepath='v2_basso.blend'); o=bpy.data.objects['Alto']; me=o.data
def coperti(k,N=2048):
    uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2)*N; mi=np.empty(len(me.polygons),int); me.polygons.foreach_get('material_index',mi); I=np.full((N,N),-1,int); cop=set()
    for t in np.where(mi==k)[0]:
        a,b,c=uv[t]; x0,y0=np.floor(uv[t].min(0)).astype(int); x1,y1=np.ceil(uv[t].max(0)).astype(int); x,y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-9: continue
        w1=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/D; w2=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/D; m=(np.minimum(np.minimum(w1,w2),1-w1-w2)>.02); xi=np.clip(x[m].astype(int),0,N-1); yi=np.clip(y[m].astype(int),0,N-1); old=I[yi,xi]; q=old[old>=0]
        if len(q): cop.add(t)
        I[yi,xi]=t
    return cop
for giro in range(3):
    tot=0
    for k in (0,1):
        c=coperti(k); tot+=len(c); print('giro',giro,'atlante',k,'coperti',len(c),flush=True)
        if not c: continue
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        for t in c: me.polygons[t].select=True
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(40 if giro else 60),island_margin=0)
        bpy.ops.mesh.select_all(action='DESELECT'); o.active_material_index=k; bpy.ops.object.material_slot_select(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0007,rotate=True,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    if not tot: break
bpy.ops.wm.save_as_mainfile(filepath='/home/user/work/n3d2/v2_basso.blend',compress=True)
cl=np.empty(len(me.polygons),int); me.polygons.foreach_get('material_index',cl)
src=open('pezzi2.py').read(); exec(src[src.index("uv_=np.empty"):])
