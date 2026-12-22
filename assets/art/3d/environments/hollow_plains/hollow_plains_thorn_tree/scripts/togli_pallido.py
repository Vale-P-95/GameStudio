"""Toglie le facce vicino a terra il cui colore (base color al centro UV) e' chiaro e poco saturo: la lastra d'ombra della tavola cotta come geometria.
Uso: blender -b prop.blend --python togli_pallido.py -- --objects a a_LOD1 a_LOD2 --bc tex.png [--z 0.3] [--l 0.62] [--sat 0.25] --save"""
import bpy, bmesh, sys, argparse, numpy as np
ap=argparse.ArgumentParser(); ap.add_argument("--objects",nargs="+",required=True); ap.add_argument("--bc",required=True)
ap.add_argument("--z",type=float,default=0.3); ap.add_argument("--l",type=float,default=0.62); ap.add_argument("--sat",type=float,default=0.25)
ap.add_argument("--save",action="store_true")
a=ap.parse_args(sys.argv[sys.argv.index("--")+1:])
im=bpy.data.images.load(a.bc); W,H=im.size; px=np.array(im.pixels[:]).reshape(H,W,4)
for n in a.objects:
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); mw=o.matrix_world; uv=bm.loops.layers.uv.active
    kill=[]
    for f in bm.faces:
        if (mw@f.calc_center_median()).z>a.z: continue
        u=sum(l[uv].uv.x for l in f.loops)/len(f.loops); v=sum(l[uv].uv.y for l in f.loops)/len(f.loops)
        c=px[min(H-1,max(0,int(v*H))),min(W-1,max(0,int(u*W))),:3]
        mx,mn=c.max(),c.min(); sat=(mx-mn)/mx if mx>0 else 0
        if mx>a.l and sat<a.sat: kill.append(f)
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); print("TOLTE",n,len(kill),len(o.data.polygons))
if a.save: bpy.ops.wm.save_mainfile()
