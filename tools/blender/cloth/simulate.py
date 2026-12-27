"""Hangs a cloth in the wind with Blender's cloth solver and saves its points at every frame.

Run: python simulate.py <sheet|banner> <strength> <out.npz>     (bpy 5.x as a module, 1-2 minutes)
sheet: a washed sheet on three pegs, 1.2 x 1.15 m. banner: held along its whole top, 0.9 x 2.5 m.
Strengths used in the game: see README.md. field.py turns the result into the looping fields.
"""
import bpy, sys, math, time, numpy as np
kind, S, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
W, H, NX, NY = dict(sheet=(1.2, 1.15, 37, 35), banner=(0.9, 2.5, 25, 64))[kind]
WARM, LEN = 72, 192 + 36
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = WARM + LEN
rng = np.random.default_rng(3)
q = np.array([((i/(NX-1)-.5)*W, -j/(NY-1)*H) for j in range(NY) for i in range(NX)])
if kind == 'sheet':
    pegs = (-.47*W, 0., .47*W); sl = .90; sag = .02
    P = np.stack([q[:, 0]*sl, .012*np.sin(q[:, 0]*19+1)*np.clip(-q[:, 1]*3, 0, 1), q[:, 1]], 1)
    pinned = [k for k, (x, z) in enumerate(q) if z > -.03 and min(abs(x-p) for p in pegs) < .03]
else:
    P = np.stack([q[:, 0]*.94, (.016*np.sin(q[:, 0]*21)+.01*np.sin(q[:, 0]*9+q[:, 1]*2)), q[:, 1]], 1)
    pinned = [k for k, (x, z) in enumerate(q) if z > -.001]
F = [(j*NX+i, j*NX+i+1, (j+1)*NX+i+1, (j+1)*NX+i) for j in range(NY-1) for i in range(NX-1)]
me = bpy.data.meshes.new('c'); me.from_pydata(P.tolist(), [], F); ob = bpy.data.objects.new('c', me); sc.collection.objects.link(ob)
g = ob.vertex_groups.new(name='pin'); g.add(pinned, 1.0, 'REPLACE')
ob.shape_key_add(name='Basis'); rest = ob.shape_key_add(name='rest'); rest.data.foreach_set('co', np.stack([q[:, 0], 0*q[:, 0], q[:, 1]], 1).astype(np.float32).ravel()); rest.value = 0
m = ob.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.rest_shape_key = rest
s.quality = 8; s.mass = .22 if kind == 'sheet' else .30; s.air_damping = .8
s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = .02 if kind == "sheet" else .05
s.tension_damping = s.compression_damping = 6; s.shear_damping = 4; s.bending_damping = .15
s.vertex_group_mass = 'pin'; m.collision_settings.use_collision = False
m.point_cache.frame_start = 1; m.point_cache.frame_end = sc.frame_end
def field(t, st, **k):
    e = bpy.data.objects.new(t, None); sc.collection.objects.link(e); bpy.context.view_layer.objects.active = e; e.select_set(True)
    bpy.ops.object.forcefield_toggle(); f = e.field; f.type = t; f.strength = st
    for a, b in k.items(): setattr(f, a, b)
    e.select_set(False); return e
w = field('WIND', S, flow=.6, noise=S*.25, seed=4); w.rotation_euler = (math.radians(-90), 0, math.radians(30))
ph = rng.uniform(0, 6, 3)
for f in range(1, sc.frame_end+1, 4):
    t = f/24; w.field.strength = S*(1+.38*math.sin(t*1.25+ph[0])+.24*math.sin(t*2.9+ph[1])+.12*math.sin(t*5.3+ph[2])); w.field.keyframe_insert('strength', frame=f)
tb = field('TURBULENCE', S*(2.6 if kind == "sheet" else 3.0), size=.38, noise=.6, flow=.4, seed=9); tb.location = (0, -1.5, 0)
for f, y in ((1, -1.5), (sc.frame_end, -1.5+.06*S*sc.frame_end/24*4)): tb.location.y = y; tb.keyframe_insert('location', frame=f)
t0 = time.time(); R = []
for f in range(1, sc.frame_end+1):
    sc.frame_set(f); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    a = np.empty(len(e.vertices)*3, np.float32); e.vertices.foreach_get('co', a)
    if f > WARM: R.append(a.reshape(-1, 3))
R = np.array(R); np.savez(out, R=R, q=q, dims=(W, H, NX, NY))
D = R-R.mean(0); low = R[:, -NX:]
print(kind, S, 'sec', round(time.time()-t0), 'mean out bottom', low[..., 1].mean().round(3), 'std', low[..., 1].std().round(3), 'max', np.abs(R[..., 1]).max().round(2), 'jerk', np.abs(np.diff(R, n=2, axis=0)).max().round(3))
