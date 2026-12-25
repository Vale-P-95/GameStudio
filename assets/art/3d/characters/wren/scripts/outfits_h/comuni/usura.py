"""Seconda UV dei vestiti ('Usura'): corpo srotolato, u = angolo attorno al corpo (o alla gamba), v = quota / 1,8 m.
Vale per ogni vestito, quindi le tinte delle terre si dipingono una volta sola (wren_land_wear.py rolled)."""
import numpy as np
ALTO=1.8
def srotola(me):
    n=len(me.vertices); q=np.empty(n*3,'f4'); me.vertices.foreach_get('co',q); q=q.reshape(-1,3); nl=len(me.loops); vi=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',vi)
    t=np.clip((.92-q[:,2])/.14,0,1); k=t*t*(3-2*t); dx=q[:,0]>0; cx=np.where(dx,.095,-.095)*k; u=np.arctan2(q[:,0]-cx,-(q[:,1]+.01))/(2*np.pi)+.5+np.where(dx,0,.37)*k
    U=np.stack([u[vi],q[vi,2]/ALTO],1); s=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_start',s); c=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',c)
    f=np.repeat(np.arange(len(s)),c); mn=np.full(len(s),9.); np.minimum.at(mn,f,U[:,0]); mx=np.full(len(s),-9.); np.maximum.at(mx,f,U[:,0]); salto=(mx-mn)[f]>.5; U[salto&(U[:,0]<mx[f]-.5),0]+=1
    l=me.uv_layers.get('Usura') or me.uv_layers.new(name='Usura'); l.data.foreach_set('uv',U.astype('f4').ravel())
