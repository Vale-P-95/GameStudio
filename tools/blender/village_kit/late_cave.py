# ---------- Narrows: la grotta-approdo della riva ovest (tavola "tre angoli", primo riquadro; design/levels/narrows/extra_cave.py)
# Tre pezzi con la stessa origine: roccia, approdo (scala, pontile, reti) e belvedere. Quota 0 = pelo dell'acqua; -Y = mare (est), +X = nord, +Y = rupe.
# La roccia porta il materiale M_NR_CliffRock, lo stesso shader delle pareti (rosso = tinta, verde = fessure, blu = muschio): coast_cove_cliffrock.tres, legato nei .import.
import os, sys
if os.path.basename(sys.argv[0]) == "late_cave.py":
    # Lanciato da solo installa la roccia: install.py non conosce il materiale esterno e lo perderebbe nell'importazione.
    #   python3 tools/blender/village_kit/late_cave.py          (approdo e belvedere si installano con install.py)
    import pathlib, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tempfile, re, install as _inst
    _k = "coast_cove_rock"; _to = _inst.ROOT/f"assets/art/3d/environments/narrows/{_k}"; _tres = _to/"coast_cove_cliffrock.tres"
    _res = "res://"+str(_tres.relative_to(_inst.ROOT)); _to.mkdir(parents=True, exist_ok=True)
    _wall, _mat = "res://assets/art/shaders/gorge_rock.gdshader", "res://assets/art/environments/materials/gorge/"
    if not _tres.exists():                                          # gli stessi valori di ROCK_LOOK e `patches` del livello, stesse texture delle pareti
        import base64, random as _r
        _rnd = _r.Random(41); _px = base64.b64encode(bytes(_rnd.randrange(256) for _ in range(65536))).decode()
        _look = {"rock_tint": "Vector3(1.92, 1.68, 1.16)", "moss_gain": "0.22", "moss_light": 'Color("#98A050")', "moss_deep": 'Color("#56703A")', "ink_color": 'Color("#3A2A2C")', "skip_unseen": "true",
                 "patch_metres": "34.0", "patch_strength": "1.0", "patch_saturation": "1.0", "zone_strength": "0.0", "bare_strength": "0.2"}
        _tex = {"rock_albedo": "gorge_rock_albedo_height", "rock_normal": "gorge_rock_normal_rough", "moss_albedo": "cedar_moss_albedo_height"}
        _hex = lambda v: re.sub(r'Color\("#(..)(..)(..)"\)', lambda m: "Color(%s, 1)" % ", ".join(str(round(int(q, 16)/255, 4)) for q in m.groups()), v)
        _tres.write_text('[gd_resource type="ShaderMaterial" format=4]\n\n[ext_resource type="Shader" path="%s" id="s"]\n' % _wall + "".join('[ext_resource type="Texture2D" path="%s%s.webp" id="%s"]\n' % (_mat, f, k) for k, f in _tex.items())
                         + '\n[sub_resource type="Image" id="i"]\ndata = {\n"data": PackedByteArray("%s"),\n"format": "R8",\n"height": 256,\n"mipmaps": false,\n"width": 256\n}\n\n[sub_resource type="ImageTexture" id="n"]\nimage = SubResource("i")\n\n[resource]\nresource_name = "M_NR_CliffRock"\nshader = ExtResource("s")\n' % _px
                         + 'shader_parameter/patch_noise_tex = SubResource("n")\n' + "".join('shader_parameter/%s = ExtResource("%s")\n' % (k, k) for k in _tex) + "".join("shader_parameter/%s = %s\n" % (k, _hex(v)) for k, v in _look.items()))
    def _import(files):
        # come install.godot_import, ma col materiale, lo shader e le texture nel progetto temporaneo
        root = _inst.ROOT
        for f in files:
            imp = pathlib.Path(str(f)+".import")
            if not imp.exists() or "use_external" not in imp.read_text():
                bare = "_collision" in f.name
                like = (root/"assets/art/3d/environments/narrows/coast_rowboat_teal/coast_rowboat_teal.glb.import").read_text()
                params = like[like.index("[params]"):].replace("_subresources={}", "_subresources=%s" % ("{}" if bare else '{\n"materials": {\n"M_NR_CliffRock": {\n"use_external/enabled": true,\n"use_external/path": "%s"\n}\n}\n}' % _res))
                imp.write_text('[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\n\n[deps]\n\nsource_file="res://%s"\n\n' % f.relative_to(root)+params)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp); (tmp/"project.godot").write_text('config_version=5\n[application]\nconfig/name="kit"\nconfig/features=PackedStringArray("4.7", "Forward Plus")\n')
            wanted = {_tres, *files}
            for f in files:
                if f.suffix == ".glb": wanted |= {pathlib.Path(os.path.normpath(q)) for q in _inst.linked_images(f)}
            wanted |= set((root/"assets/art/shaders").glob("*.gdshaderinc")) | {root/_wall[6:]} | {root/(_mat[6:]+n) for n in ("gorge_rock_albedo_height.webp", "gorge_rock_normal_rough.webp", "cedar_moss_albedo_height.webp")}
            for f in wanted:
                for one in (f, pathlib.Path(str(f)+".import"), pathlib.Path(str(f)+".uid")):
                    if one.exists(): q = tmp/one.relative_to(root); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy(one, q)
            import subprocess, glob
            for _ in (0, 1): log = subprocess.run([os.environ.get("GODOT") or shutil.which("godot") or os.path.expanduser("~/bin/godot"), "--headless", "--path", str(tmp), "--import"], capture_output=True, text=True, timeout=600)
            print("\n".join(q for q in (log.stdout+log.stderr).splitlines() if "ERROR" in q)[:1500])
            for f in files:
                for one in glob.glob(f"{tmp}/.godot/imported/{f.name}-*"): shutil.copy(one, root/".godot/imported")
                shutil.copy(tmp/(str(f.relative_to(root))+".import"), str(f)+".import")
    _inst.godot_import = _import; sys.argv[1:] = ["--kind", '{"visible_to": 420, "steps": [55, 130]}', _k]; _inst.main(); raise SystemExit
_cave_O = (-33., -84., 10.)                                       # origine nel livello: x, z, pelo dell'acqua
_CAVE_F, _CAVE_TOP, _CAVE_SX = .60, 4.90, 6.2                      # calpestio della grotta e del belvedere, asse della scala
_CAVE_Y0, _CAVE_Y1, _CAVE_N = 3.0, -5.1, 25                        # piede e testa della scala, scalini
_CAVE_WET, _CAVE_ROOT = '#8A6442', '#6B5240'
_cave_slot = len(MATS)
MATS.append(bpy.data.materials.new("M_NR_CliffRock"))
_cave_land = None


def _cave_ground(x, y):
    """Quota del terreno del livello sotto un punto del pezzo (metri sul pelo dell'acqua)."""
    global _cave_land
    import numpy as np
    from scipy import ndimage as nd
    if _cave_land is None:
        raw = np.fromfile(f"{HERE}/../../../design/levels/narrows/narrows_height.r16", "<u2").reshape(512, 512)
        info = json.load(open(f"{HERE}/../../../design/levels/narrows/narrows_layout.json"))["terrain"]["height_range"]
        _cave_land = info[0]+raw/65535.*(info[1]-info[0])
    wx, wz = _cave_O[0]-np.asarray(y, float), _cave_O[1]-np.asarray(x, float)
    out = nd.map_coordinates(_cave_land, [np.atleast_1d(wz)+256, np.atleast_1d(wx)+256], order=1)-_cave_O[2]
    return out if np.ndim(x) else out[0]


def _cave_noise(seed, cell, P):
    """Rumore di valori morbido in metri, uguale a ogni passo della griglia."""
    import numpy as np
    from scipy import ndimage as nd
    g = np.random.default_rng(seed).uniform(-1, 1, (32, 32, 32))
    q = [p/c+9.3 for p, c in zip(P, cell if isinstance(cell, tuple) else (cell,)*3)]
    k = [np.floor(a)+(lambda f: f*f*(3-2*f))(a-np.floor(a)) for a in q]
    return nd.map_coordinates(g, np.broadcast_arrays(*k), order=1, mode='wrap')


def _cave_step(a, b, x):
    import numpy as np
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def _cave_stair(y):
    import numpy as np
    return np.clip(_CAVE_F+(_CAVE_Y0-y)*(_CAVE_TOP-_CAVE_F)/(_CAVE_Y0-_CAVE_Y1), _CAVE_F, _CAVE_TOP)


def _cave_field(step):
    """Campo della roccia (positivo dentro) con tinta, fessure e vano: contrafforte a lastre bucato dalla grotta, dalla scala e dalla porta a sud."""
    import numpy as np
    from scipy.spatial import cKDTree
    from scipy import ndimage as nd
    ax = [np.arange(a, b, step) for a, b in ((-12.5, 15.5), (-13.0, 14.0), (-2.6, 18.5))]
    X, Y, Z = np.meshgrid(*ax, indexing='ij'); P = (X, Y, Z); S = _cave_step
    broad, mid, fine = _cave_noise(3, (5.5, 5.5, 4.), P), _cave_noise(4, (2.0, 2.0, 2.6), P), _cave_noise(5, (.75, .75, 1.0), P)
    # contrafforte: piano, sale verso la rupe, spalle che cadono, ciglio che sporge sul mare
    top = 10.0+.20*Y+.42*np.maximum(Y-1.5, 0)-np.abs((X-1.6)/12.)**4*7.*S(9, 3, Y)-.10*np.maximum(np.abs(X+1)-4, 0)**1.4+1.3*broad+.55*mid-1.3*S(3.6, 5.2, X)*S(-3, -6, Y)
    front = -9.7+np.abs((X-1.2)/11.)**2.4*3.4-.8*np.exp(-((Z-8.4)/1.5)**2)-.55*np.exp(-((Z-.2)/1.3)**2)+1.3*broad+.35*mid
    south = -9.5+.12*(Z-4)-.6*np.exp(-(Z/1.6)**2)+.9*_cave_noise(6, 5., P); north = 12.6-.16*(Z-3)+.9*_cave_noise(7, 5., P)
    d = [top-Z, Y-front, X-south, north-X]; k = .9
    body = -k*np.log(sum(np.exp(-np.clip(a, -9, 30)/k) for a in d))
    # vani
    jag = _cave_noise(21, (1.9, 7., 1.9), P)
    cx, w, r = -1.0+.35*mid-.09*(Z-3), 4.5+.55*broad+.45*jag, 5.3+.7*broad+.55*jag+.05*Y
    hall = (1-np.hypot((X-cx)/w, np.maximum(Z-2.1, 0)/r))*np.minimum(w, r)
    hall = np.minimum(hall, 5.5-.22*np.maximum(Z-1, 0)-Y+.5*mid)
    nook = (1-np.sqrt(((X-4.4)/3.3)**2+(np.maximum(Z-1.7, 0)/3.0)**2+(np.maximum(np.abs(Y-2.7)-1.2, 0)/1.7)**2))*3.0
    zs = _cave_stair(Y); half = 1.0+.10*np.clip(Z-zs, 0, 6)
    flight = np.minimum.reduce([half-np.abs(X-_CAVE_SX), Z-zs+.26, 3.4-Y, Y+5.6, zs+2.75+16*S(.9, -.9, Y)-Z])
    look = np.minimum.reduce([X-5.0, 11.2-X, -4.95-Y, Z-_CAVE_TOP+.20])
    door = np.minimum((1-np.hypot((Y-4.05-.12*mid)/(1.45+.18*jag), np.maximum(Z-1.7, 0)/(1.6+.25*mid)))*1.4, np.minimum(-3.2-X, Z-.1))
    rough = .16*fine+.20*mid
    void = np.maximum.reduce([hall+rough, nook+rough, flight+.05*fine, look+.05*fine, door+.5*rough]); inner = np.maximum(hall, nook)
    # lastre verticali spezzate in mensole, come nelle pareti del livello
    near = np.minimum(body, -void); band = np.abs(near) < 1.9
    x, y, z = X[band], Y[band], Z[band]; bend = broad[band]
    def cells(side, seed, tilt):
        rng = np.random.default_rng(seed); n = int(44/side); a, b = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
        pts = (np.stack([a.ravel(), b.ravel()], 1)+rng.uniform(-.42, .42, (n*n, 2)))*side-22
        dist, ids = cKDTree(pts).query(np.stack([x+bend*1.1+tilt*z, y+bend*.8-tilt*.6*z], 1), k=2, workers=2)
        return ids[:, 0], dist[:, 1]-dist[:, 0], rng, n*n
    slab, edge, rng, n = cells(1.9, 11, .10); ends = rng.uniform(1, 11, n)[slab]+.25*(x-np.round(x/3)*3); reach = rng.uniform(.0, 1.45, n)[slab]
    shelf = np.floor((z+.5*bend)/1.7).astype(int); jut = rng.uniform(-.35, .42, (n, 16))[slab, np.clip(shelf+3, 0, 15)]
    split = 1-S(.04, .36, edge); push = reach*(.25+.75*S(-.25, .25, 9.5-z-ends))+jut-.95*split; tone = rng.random(n)[slab]
    chip, edge, rng, n = cells(.8, 12, -.16); fine_split = 1-S(.02, .2, edge); push += rng.uniform(-.14, .40, n)[chip]-.32*fine_split; tone = .7*tone+.3*rng.random(n)[chip]
    out = np.zeros_like(X); out[band] = push
    out = nd.gaussian_filter(out, .09/step)
    quiet = np.clip(np.maximum.reduce([flight, look, door])+1.1, 0, 1)          # lisce le pareti di scala, belvedere e porta
    body = body+out*(1-.7*quiet)+.10*fine; void = void-out*np.clip(.55-.45*quiet, 0, 1)
    field = np.minimum(body, -void)
    # suolo della grotta, sponda di roccia e soglia a sud
    shore = np.minimum.reduce([Y-.55-.35*mid-.5*S(-3.5, -5, X), _CAVE_F-.16+.05*fine-Z, 8-Y, 9-X, X+5.5]); sill = np.minimum.reduce([lerp(.0, .42, S(-9.5, -5.2, X))-Z, 1.8-np.abs(Y-4.05), -4.5-X])
    under = np.minimum.reduce([X-4.4, 11.7-X-.08*Z, Y+10.15-.07*Z, -3-Y, _cave_stair(Y)-.24-Z])+np.minimum(out, .5)*.6*S(_CAVE_TOP-.2, 3.6, Z)      # lo sperone che regge il belvedere
    field = np.maximum.reduce([field, shore, sill, np.minimum(under, 3)])
    # scogli ai piedi dell'arco e denti di roccia, corti e storti, sotto il ciglio
    for a, b, c, q, h in ((-5.3, -8.9, -.4, 1.7, 1.5), (-4.6, -5.6, -.5, 1.0, 1.0), (-6.8, -10.2, -.6, 1.5, 1.0), (4.5, -9.6, -.5, 1.6, 1.4), (6.9, -10.6, -.7, 1.5, 1.1), (-4.9, -2.2, -.5, .9, .9), (11.6, -8.4, -.5, 1.6, 1.3), (3.9, -5.2, -.6, .7, .8), (-9.4, -6.4, -.6, 1.4, 1.2)):
        rock_ = (1-np.sqrt(((X-a)/q)**2+((Y-b)/(q*.85))**2+((Z-c)/(h+.6))**2))*q+.25*mid+.12*fine; field = np.maximum(field, np.minimum(rock_, 3))
    for a, b, q, h in ((-4.2, -8.7, .5, 1.5), (-2.9, -9.3, .42, .9), (-1.3, -8.2, .46, 1.2), (.7, -9.2, .5, .8), (2.1, -8.0, .4, 1.3), (-3.4, -5.0, .4, .9), (.2, -4.1, .5, 1.1), (1.7, -1.4, .4, .7), (-2.3, -.6, .45, 1.0)):
        c = 2.1+5.3*math.sqrt(max(.05, 1-((a+1)/4.6)**2))+.5; t = (c-Z)/(h+.8); tooth = q*np.clip(1-t, 0, 1)**.8-np.hypot(X-a-.3*t*t, Y-b)+.10*mid
        field = np.maximum(field, np.minimum.reduce([tooth, (t+.3)*(h+.8), (1-t)*(h+.8)]))
    field = np.minimum.reduce([field, X+12.2, 15.2-X, Y+12.7, 13.7-Y, Z+2.3, 18.1-Z])   # chiuso ai bordi della griglia
    field = nd.gaussian_filter(field, .42)
    parts, n = nd.label(field > 0)                                              # via i sassi rimasti sospesi
    if n > 1: big = np.bincount(parts.ravel())[1:].argmax()+1; field[(parts > 0) & (parts != big)] = -.05
    maps = [np.zeros_like(X, dtype=np.float32) for _ in range(2)]; maps[0][band] = tone; maps[1][band] = np.clip(split+.55*fine_split, 0, 1)
    return ax, field, maps, inner


def _cave_mesh(step):
    """Superficie della roccia: vertici, normali, facce e i tre canali del colore. Le facce dentro la rupe cadono."""
    import numpy as np
    from scipy import ndimage as nd
    from skimage.measure import marching_cubes
    ax, field, (tone, split), inner = _cave_field(step); S = _cave_step
    pos, F, _, _ = marching_cubes(field.astype(np.float32), 0.)
    at = lambda m: nd.map_coordinates(m, pos.T, order=1)
    N = -np.stack([at(g) for g in np.gradient(field)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
    V = pos*step+[a[0] for a in ax]; h = _cave_ground(V[:, 0], V[:, 1]); buried = (V[:, 2] < h-.55) | (V[:, 1] > 13.2) | (V[:, 2] < -2.0)
    F = F[~buried[F].all(1)]
    a, b, c = (V[F[:, i]] for i in range(3)); flip = np.einsum('ij,ij->i', np.cross(b-a, c-a), N[F].mean(1)) < 0; F[flip] = F[flip][:, ::-1]
    s = 1.0/step; hollow = S(.05, .42, at(nd.gaussian_filter(field, .55*s)))
    dark = S(.3, 1.4, at(inner)+.9)*S(-7.5, -1.5, V[:, 1])                    # in fondo alla grotta la pietra e' piu' cupa
    tide = S(.55, .15, V[:, 2]+.12*_cave_noise(8, .8, V.T))                   # fascia bagnata sul pelo dell'acqua
    seep = S(.25, .8, _cave_noise(9, (.7, .7, 9.), V.T))*S(9., 2., V[:, 2])*(np.abs(N[:, 2]) < .6)
    red = np.clip(at(tone)*(1-.45*dark)-.25*tide-.3*seep, 0, 1); green = np.clip(.75*at(split)+.5*hollow+.45*tide+.32*dark, 0, 1)
    up = S(.35, .8, N[:, 2]); damp = _cave_noise(10, 1.8, V.T)
    blue = np.clip(up*(.85-.35*dark)+.40*seep+.30*S(.1, .7, damp)*(V[:, 2] > .4)+.12*S(7.4, 9.5, V[:, 2])-.9*tide, 0, 1)
    path = np.maximum(S(1.2, .8, np.abs(V[:, 0]-_CAVE_SX))*(V[:, 1] < 3.2)*(V[:, 1] > -5.2), 0); blue *= 1-.7*path*up
    ids, inv = np.unique(F, return_inverse=True)
    return V[ids], N[ids], inv.reshape(-1, 3), np.stack([red, green, blue], 1)[ids], dark[ids]


def _cave_strand(mb, R, p, l, col, n=3, w=.05):
    """Ciuffo di muschio che pende: nastri sottili che si assottigliano, foglie a doppia faccia."""
    p = Vector(p); o = getattr(mb, 't', None); mb.t = None; c = hx(col)
    for i in range(L3(n, 2, 1)):
        a = R.uniform(0, 3.14); s_ = Vector((math.cos(a), math.sin(a), 0))*w*L3(1, 1.5, 2.6)*R.uniform(.7, 1.3); q = p+Vector((R.gauss(0, w*1.6), R.gauss(0, w*1.6), .06)); L = l*R.uniform(.45, 1.1); m = L3(4, 3, 2)
        vs, cs = [], []
        for j in range(m+1):
            t = j/m; e = q-Vector((0, 0, L*t))+s_*.5*math.sin(t*5+i)*t; k = (1-t)**.7+.06
            vs += [e-s_*k, e+s_*k]; cs += [tuple(z*lerp(.75, 1.25, t)*g for z in c) for g in (.88, 1.08)]
        mb.add(vs, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2)
    mb.t = o


def _cave_drip(mb, R, p, z1, w):
    """Rivolo che cade: nastro chiaro che si spezza in gocce e l'anello d'increspatura dove tocca l'acqua."""
    x, y, z0 = p; o = getattr(mb, 't', None); mb.t = None; m = L3(9, 5, 2); sd = R.uniform(0, 9)
    for a in ((.3, 1.9) if C.lod < 2 else (.3,)):
        s_ = Vector((math.cos(a), math.sin(a), 0)); vs, cs = [], []
        for j in range(m+1):
            t = j/m; k = .38*w*lerp(1, .30, t)*max(.12, 1+.9*math.sin(t*17+sd)); e = Vector((x+.03*math.sin(t*4+sd), y+.03*math.sin(t*5+sd), lerp(z0, z1+(z0-z1)*.16, t)))
            vs += [e-s_*k, e+s_*k]; g = lerp(.80, 1.15, t); cs += [(.66*g, .86*g, .90*g), (.86*g, 1.0*g, 1.0*g)]
        mb.add(vs, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2)
    for i in range(L3(7, 3, 0)):
        c = Vector((x+R.gauss(0, w), y+R.gauss(0, w), lerp(z1+.05, z1+(z0-z1)*.2, R.random()))); q = R.uniform(.014, .03)
        mb.add([c+Vector((0, 0, q*2.4)), c+Vector((q, 0, 0)), c+Vector((-q*.5, q*.8, 0)), c+Vector((-q*.5, -q*.8, 0)), c-Vector((0, 0, q))], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3)], [uv(PLASTER, .5, .5)]*5, [(.9, 1., 1.)]*5, mat=2)
    for r in L3((.16, .34), (.3,), ()):
        n = 14; vs = [Vector((x+math.cos(6.2832*i/n)*q, y+math.sin(6.2832*i/n)*q, z1+.035)) for q in (r, r+.035) for i in range(n)]
        mb.add(vs, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), [(.75, .92, .94)]*len(vs), mat=2)
    mb.t = o


def _cave_growth(mb, R, V, N, dark):
    """Quel che cresce sulla roccia: cuscini, felci e ciuffi sulle mensole, muschio che pende da ciglio e volta, radici, rivoli."""
    import numpy as np
    x, y, z = V.T; green = ('#7E8F3C', '#6B7F36', '#93A04A', '#5C7034')
    walk = (np.abs(x-_CAVE_SX) < 1.15) & (y < 3.4) & (y > -5.4) | (x > 4.8) & (x < 11.2) & (y < -4.7) & (z < 5.6) | (np.abs(y-4.05) < 1.5) & (x < -3) & (z < 2.2) | (z < .75) & (y > 0) & (y < 5.6) & (x > -5.4) & (x < 7.6)
    free = ~walk & (z > .35)
    def pick(mask, k, gap):
        ids = np.nonzero(mask)[0].tolist(); R.shuffle(ids); got = []
        for i in ids:
            p = Vector(V[i])
            if all((p-q).length > gap for q, _ in got): got.append((p, Vector(N[i])))
            if len(got) >= k: break
        return got
    seen = _cave_ground(x, y) < z-.1; up = N[:, 2]
    for p, n in pick(free & seen & (up > .55) & (dark < .5), 30, 1.1): moss(mb, R, p-Vector((0, 0, .05)), R.uniform(.17, .36), R.choice(green), .34, .25, .35) if C.lod < 2 else None
    for p, n in pick(free & seen & (up > .25) & (up < .9) & (z < 8.8), 40, 1.0):
        s = R.uniform(.35, .75); fern(mb, R, p.x+n.x*.05, p.y+n.y*.05, p.z-.04, s, 8)
    for p, n in pick(free & seen & (up > .7) & (z > 5.5), 60, .55):
        for _ in range(L3(7, 3, 1)): blade(mb, R, (p.x+R.gauss(0, .12), p.y+R.gauss(0, .12), p.z-.04), R.uniform(.14, .42), L3(.03, .06, .14), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    lip = seen & (up < -.15) & (z > 3.6) & ((y < -7.2) | (np.abs(x-5.1) < .8))
    for p, n in pick(lip, 85, .30): _cave_strand(mb, R, p, R.uniform(.35, 1.5)*(1.15 if p.x < 0 else .9), R.choice(green), 4, .055)
    for p, n in pick(seen & (up < -.3) & (z > 4.2) & (y > -7) & (y < 2), 34, .8): _cave_strand(mb, R, p, R.uniform(.2, .7), R.choice(green), 3, .045)
    for p, n in pick(free & seen & (np.abs(up) < .35) & (z > 6) & (y < -8), 26, .6): _cave_strand(mb, R, p+n*.08, R.uniform(.5, 1.3), R.choice(green), 4, .07)
    for p, n in pick(seen & (up < -.2) & (z > 5) & (y < -5.5), L3(9, 6, 3), 1.0):          # radici dei pini di sopra
        l = R.uniform(.8, 2.0); q = Vector((R.uniform(-.35, .35), R.uniform(-.4, .2), 0)); limb(mb, R, [p+Vector((0, 0, .3)), p+q*.5-Vector((0, 0, l*.3)), p+q-Vector((0, 0, l*.65)), p+q*.7-Vector((0, 0, l))], lambda t: lerp(.05, .012, t), _CAVE_ROOT, 6, .25, .12, .4, R.uniform(0, 9), WOODS[1])
    for p, n in pick(seen & (up < -.3) & (z > 4) & (y < -6.6) & (x < -.6), L3(8, 8, 4), .55) + pick(seen & (up < -.3) & (z > 4) & (y > -5) & (y < -.5) & (x < -1), 4, 1.): _cave_drip(mb, R, (p.x, p.y, p.z+.05), 0., R.uniform(.018, .05))


def _cave_rock(R):
    """Arco di roccia muschiosa addossato alla rupe: grotta di 9 x 15 m alta 7, fessura della scala aperta al cielo, ripiano a 4,9 m, porta a sud."""
    mb = MB(); V, N, F, col, dark = _cave_mesh(L3(.38, .56, .85))
    mb.add([Vector(v) for v in V], F.tolist(), [uv(PLASTER, .5, .5)]*len(V), [tuple(float(q) for q in c) for c in col], mat=_cave_slot)
    _cave_growth(mb, R, V, N, dark)
    v, _, f, _, _ = _cave_mesh(.5)                                              # collisione: la stessa roccia a maglia larga
    return mb, [('mesh', [tuple(map(float, p)) for p in v], [tuple(t) for t in f.tolist()])]


LATE['coast_cove_rock'] = _cave_rock; BARE.add('coast_cove_rock')


def _cave_flags(mb, R, x0, x1, y0, y1, z, size=.62, keep=None):
    """Lastricato di pietre a pianta irregolare (celle sfalsate), ognuna un poco diversa di quota, erba nei giunti."""
    cols = ('#B9AC98', '#A89E92', '#C4B59A', '#9C968C'); ny = max(1, round((y1-y0)/size)); nodes = {}
    def node(i, j, nx):
        if (i, j) not in nodes: nodes[i, j] = Vector((lerp(x0, x1, i/nx)+(R.uniform(-.13, .13) if 0 < i < nx else R.uniform(-.05, .05))+(.24*size if j % 2 else -.24*size)*(0 < i < nx), lerp(y0, y1, j/ny)+(R.uniform(-.12, .12) if 0 < j < ny else R.uniform(-.05, .05)), 0))
        return nodes[i, j]
    nx = max(1, round((x1-x0)/(size*1.35)))
    for j in range(ny):
        for i in range(nx):
            Q = [node(i, j, nx), node(i+1, j, nx), node(i+1, j+1, nx), node(i, j+1, nx)]; c = sum(Q, Vector())/4
            if keep and not keep(c.x, c.y): continue
            O = []
            for a, b in zip(Q, Q[1:]+Q[:1]): O += [a.lerp(b, .14), a.lerp(b, .5)+Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), 0)), a.lerp(b, .86)] if C.lod == 0 else [a.lerp(b, .1), a.lerp(b, .9)] if C.lod == 1 else [a]
            n = len(O); h = z+R.uniform(-.022, .012); tx, ty = R.uniform(-.012, .012), R.uniform(-.012, .012); rs = S_PAINT[R.choice((0, 3, 4, 7))]; q = R.uniform(.86, 1.08)
            ring = lambda s_, dz: [Vector((c.x+(p.x-c.x)*s_, c.y+(p.y-c.y)*s_, h+dz+tx*(p.x-c.x)+ty*(p.y-c.y))) for p in O]
            vs = ring(.985, -.14)+ring(.975, -.03)+ring(.90, 0)+[Vector((c.x, c.y, h+.004))]
            with tint(mb, R.choice(cols)): mb.add(vs, [(e*n+t, e*n+(t+1) % n, (e+1)*n+(t+1) % n, (e+1)*n+t) for e in (0, 1) for t in range(n)]+[(2*n+t, 2*n+(t+1) % n, 3*n) for t in range(n)], [uv(rs, .5+.42*(p.x-c.x)/size, .5+.42*(p.y-c.y)/size) for p in vs], [.36]*n+[.74*q]*n+[1.02*q]*n+[1.05*q], smooth=False)
            if R.random() < .55:
                p = Q[R.randrange(4)]
                for _ in range(L3(6, 2, 0)): blade(mb, R, (p.x+R.gauss(0, .05), p.y+R.gauss(0, .05), z-.05), R.uniform(.06, .16), L3(.02, .04, .1), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), .75)


def _cave_post(mb, R, x, y, z0, z1, r=.075, rope=True):
    cl_post(mb, R, x, y, z0, z1, r, rope)
    return Vector((x, y, z1-.16))


def _cave_plank(mb, R, a, b, w, t, col=None):
    """Asse da a a b, larga w: un poco storta."""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length; e = d.normalized(); s_ = e.cross(Vector((0, 0, 1))).normalized(); n = s_.cross(e); M_ = Matrix((e, s_, n)).transposed().to_4x4()
    with tint(mb, col or R.choice(('#8F6B48', '#7E5C3E', '#9C7850', '#86684C'))): plank(mb, R, (a+b)/2, (L, w, t), M_ @ Matrix.Rotation(R.uniform(-.012, .012), 4, 'Z'), bev=.012)


def _cave_flight(mb, R):
    """Scala scavata: venticinque scalini di pietra consumati al centro, 0,17 x 0,32 m, con pali e corda sul lato aperto e corda ad anelli lungo la roccia."""
    n = _CAVE_N; rise, run = (_CAVE_TOP-_CAVE_F)/n, (_CAVE_Y0-_CAVE_Y1)/n; X = _CAVE_SX
    for i in range(n):
        z, y = _CAVE_F+rise*(i+1), _CAVE_Y0-run*(i+.5); w = 1.95+R.uniform(-.06, .10); m = L3(6, 3, 1); rs = S_PAINT[R.choice((0, 3, 4, 7))]; q = R.uniform(.86, 1.06); d = run+.07; vs, us, cs = [], [], []; cx = X+R.uniform(-.04, .04); j0 = R.uniform(0, 9)
        for k in range(m+1):                                                   # profilo: piede dell'alzata, naso smussato, pedata incavata, dietro
            t = k/m; x = cx+(t-.5)*w; worn_ = -.022*math.sin(math.pi*t)**2; e = .025*math.sin(t*7+j0)
            for yy, zz, sh in ((-d/2+.035+e, -rise-.05, .42), (-d/2+e, -.045+worn_, .80), (-d/2+.04+e, worn_, 1.10), (d/2, worn_*.6, .92)): vs.append(Vector((x, y-yy, z+zz))); us.append(uv(rs, .08+.84*t, .1+.75*(yy/d+.5)-zz*.6)); cs.append(sh*q)
        F = [(k*4+a, k*4+a+1, (k+1)*4+a+1, (k+1)*4+a) for k in range(m) for a in range(3)]
        with tint(mb, R.choice(('#A9A093', '#B7AB98', '#9C968E'))): mb.add(vs, F, us, cs, smooth=False)
        for sg in (-1, 1):                                                     # muschio e ciuffi negli angoli
            if R.random() < .5 and C.lod < 2: moss(mb, R, (X+sg*R.uniform(.80, .92), y+R.uniform(-.08, .08), z-.01), R.uniform(.08, .15), None, .3)
            for _ in range(L3(3, 1, 0)): blade(mb, R, (X+sg*R.uniform(.72, .95), y+R.uniform(-.1, .1), z-.01), R.uniform(.08, .2), .022, R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 2)), .75)
    P_ = []
    for y in (2.85, 1.35, -.15):
        z = float(_cave_stair(y)); P_.append(_cave_post(mb, R, X-1.02, y, z-.45, z+1.0, .07))
    P_.append(Vector((X-1.12, -1.5, float(_cave_stair(-1.5))+.92))); cl_rail(mb, R, P_, .10)
    Q = [Vector((X+1.03+.03*(k % 2), y, float(_cave_stair(y))+.95)) for k, y in enumerate((2.3, .5, -1.3, -3.1, -4.7))]; cl_rail(mb, R, Q, .10)
    for q in Q:
        with put(mb, q.x+.02, q.y, 0, 90): cl_ring(mb, R, (0, 0, q.z-.02), .065, .016)


def _cave_pier(mb, R):
    """Pontile di assi su sei coppie di pali che arrivano al fondale; scaletta di pioli fino all'acqua."""
    x0, x1, z = 1.55, 3.25, .55; ys = [.55, -.95, -2.45, -3.95, -5.45, -6.95]; tops = []
    for k, y in enumerate(ys):
        for x in (x0+.06, x1-.06):
            foot = float(_cave_ground(x, y))-.7; tall = 1.0 if (x < 2 and k in (1, 3, 5)) or (x > 3 and k in (3, 5)) else -.03
            with tint(mb, CL_WOOD2): log(mb, R, (x+R.uniform(-.04, .04), y, foot), (x, y, z+.02), .115, .10, wob=.12, seg=4)
            if tall > 0: tops.append((x, y, _cave_post(mb, R, x, y, z-.1, z+tall, .085)))
            cl_wrap(mb, x, y, z-.24, .125, 3)
        with tint(mb, CL_WOOD): log(mb, R, (x0-.22, y+.13, z-.16), (x1+.22, y+.13, z-.15), .075, wob=.1, seg=2)
        if k: a = ys[k-1]; [_cave_plank(mb, R, (x, a, -.05 if k % 2 else .32), (x, y, .32 if k % 2 else -.05), .10, .045, CL_WOOD2) for x in (x0-.06, x1+.06)]
    for x in (x0+.22, (x0+x1)/2, x1-.22):
        with tint(mb, CL_WOOD2): log(mb, R, (x, ys[0]+.4, z-.085), (x, ys[-1]-.2, z-.085), .055, wob=.1, seg=3)
    y = ys[0]+.45
    while y > ys[-1]-.22:
        w = R.uniform(.17, .25); j = R.uniform(-.05, .05); _cave_plank(mb, R, (x0-.12+j, y-w/2, z-.01+R.uniform(-.008, .008)), (x1+.12+j*.5+R.uniform(-.04, .04), y-w/2+R.uniform(-.012, .012), z-.01+R.uniform(-.008, .008)), w-.014, .055); y -= w
    left = [t for *_, t in [q for q in tops if q[0] > 3]]; cl_rail(mb, R, left, .14)
    for x in (x0+.35, x0+.75):                                                 # scaletta sul lato della barca
        with tint(mb, CL_WOOD2): log(mb, R, (x, ys[-1]-.27, -.75), (x, ys[-1]-.24, z+.55), .042, wob=.08, seg=2)
    for zz in (-.45, -.15, .15, .42):
        with tint(mb, CL_WOOD): log(mb, R, (x0+.29, ys[-1]-.27, zz), (x0+.81, ys[-1]-.27, zz), .028, wob=.06, seg=1)
    lantern(mb, R, x1+.21, ys[-1]+.02, z+.72); _cave_arm(mb, R, (x1-.06, ys[-1], z+.90), (x1+.24, ys[-1]+.02, z+.92))
    rope_coil(mb, R, 2.75, -6.35, z+.03, .22, 3); coast_basket(mb, R, 2.85, -4.4, z+.03, .27, .30)
    for a, b, s_ in (((x0+.0, -3.95, z+.62), (.30, -3.62, .50), .22), ((x0+.0, -6.95, z+.55), (.28, -7.05, .48), .18)): cord(mb, sag(a, b, s_), .024); cl_wrap(mb, a[0]+.06, a[1], a[2], .10, 4)   # cime d'ormeggio di prua e di poppa


def _cave_arm(mb, R, a, b):
    with tint(mb, '#4A4446'): log(mb, R, a, b, .018, .016, wob=.03, seg=1)


def _cave_drape(mb, R, f, nu, nv, col, r=.010):
    """Rete a maglie a rombi stesa su una superficie f(u, v), con la ralinga di corda sull'orlo."""
    m = L3(nv, max(3, nv//2), 2)
    for i in range(L3(nu, nu//2, max(2, nu//5))):
        n = L3(nu, nu//2, max(2, nu//5))
        for sg in (-1, 1): cl_tube(mb, [f(tri_wave(2*(i+.5)/n+sg*1.1*t/m), t/m) for t in range(m+1)], r*L3(1, 1.8, 3.4), col, 3)
    for E_ in ([f(t/10, 0) for t in range(11)], [f(t/10, 1) for t in range(11)], [f(0, t/6) for t in range(7)], [f(1, t/6) for t in range(7)]): cl_tube(mb, E_, .020, '#B89258', 4)


def _cave_shed(mb, R):
    """Riparo di legno sulla parete di fondo: due pali, trave, gronda di assi, reti appese ai pioli e la lanterna (a sinistra nella tavola)."""
    F = _CAVE_F
    for x in (-.55, 2.05, 4.35):
        with tint(mb, CL_WOOD2):
            log(mb, R, (x, 4.85, F-.1), (x+.03, 4.82, F+2.72), .13, .115, wob=.12); log(mb, R, (x+.02, 5.2, F+2.70), (x, 3.72, F+2.38), .085, .075, wob=.1); log(mb, R, (x, 4.76, F+1.80), (x, 4.10, F+2.42), .062, .055, wob=.1, seg=2)
        cl_wrap(mb, x+.03, 4.82, F+2.46, .13, 4)
    with tint(mb, CL_WOOD2): log(mb, R, (-.95, 3.86, F+2.46), (4.75, 3.88, F+2.44), .085, wob=.1); log(mb, R, (-.8, 4.72, F+1.98), (4.6, 4.72, F+2.0), .06, wob=.1)
    slope = math.degrees(math.atan2(.32, 1.48))
    with put(mb, 0, 3.55, F+2.44, 0, slope):
        for row in range(4):
            x = -1.05
            while x < 4.85:
                w = R.uniform(.22, .40)
                with tint(mb, R.choice(('#66605E', '#73675E', '#5A565A', '#7A6450'))): plank(mb, R, (x+w/2, .22+row*.40+R.uniform(-.03, .03), .026*(3-row)), (w-.016, .50, .045), Matrix.Rotation(R.uniform(-.03, .03), 4, 'Z'), long=1)
                x += w
    for i, x in enumerate((-.25, .45, 1.05)): cl_net(mb, R, x, 4.66, F+1.98, (CL_OCRA, CL_GREEN, '#5F8FA0')[i], R.uniform(.34, .42), R.uniform(1.35, 1.6))
    cl_net(mb, R, 2.75, 4.66, F+1.98, CL_GREEN, .36, 1.3); cl_net(mb, R, 3.6, 4.66, F+1.98, CL_OCRA, .34, 1.45)
    lantern(mb, R, 1.55, 3.86, F+2.02)
    for x, y, r, h in ((-.15, 4.15, .30, .78), (.62, 4.28, .27, .68), (3.95, 4.25, .30, .76)): cl_barrel(mb, R, x, y, F, r, h, R.uniform(0, 90))
    coast_basket(mb, R, .05, 3.42, F, .31, .34); coast_basket(mb, R, 3.25, 4.15, F, .30, .30, 'weed'); coast_basket(mb, R, 3.35, 3.5, F, .24, .24)
    with put(mb, .05, 3.42, F+.22): rope_coil(mb, R, 0, 0, 0, .21, 2)
    with put(mb, 3.35, 3.5, F+.12): rope_coil(mb, R, 0, 0, 0, .17, 2)
    with put(mb, 2.45, 4.2, F, 8): crate(mb, R, .60, .42)
    rope_coil(mb, R, 2.45, 4.2, F+.42, .20, 3); rope_coil(mb, R, .95, 3.45, F+.01, .24, 3)
    with tint(mb, CL_WOOD):                                                     # remi e mezzomarinaio appoggiati alla parete
        for x in (4.62, 4.82):
            log(mb, R, (x, 4.05, F), (x+.10, 4.88, F+2.25), .028, .025, wob=.04); plank(mb, R, (x+.012, 4.14, F+.24), (.14, .035, .50), long=2)


def _cave_landing(R):
    """Approdo della grotta: lastricato, scalini nell'acqua, scala scavata con pali e corde, pontile su pali, riparo con reti e lanterna."""
    mb = MB(); F = _CAVE_F; sn = C.stone_n; C.stone_n = L3(8, 6, 4)
    _cave_flags(mb, R, -5.0, 7.2, .95, 5.3, F, .74)
    _cave_flags(mb, R, -9.4, -5.0, 3.1, 5.0, .47, .62)                          # soglia a sud: scende alla spiaggia
    for i in range(3):                                                           # scalini larghi verso l'acqua, davanti alla barca
        z = F-.17*(i+1); y = .92-.36*i; w = 1.35-.10*i; m = L3(5, 3, 2)
        for k in range(m):
            a, b = -1.9-w+2*w*k/m, -1.9-w+2*w*(k+1)/m; worn(mb, R, ((a+b)/2, y-.10+R.uniform(-.04, .04), z), (b-a-.015, .52, .42), R.uniform(-3, 3), (R.uniform(-1.2, 1.2), R.uniform(-1.2, 1.2)), .035, R.choice(('#A39A8C', '#B2A693', '#96908A')))
    for x in [q for q in (-4.7, -3.95, .15, .85, 3.75, 4.5, 5.2)]:               # ciglio irregolare di massi squadrati
        worn(mb, R, (x, .74+R.uniform(-.08, .08), F+R.uniform(-.02, .03)), (R.uniform(.62, .82), R.uniform(.46, .62), .55), R.uniform(-9, 9), (0, 0), .06, R.choice(('#A39A8C', '#8F8A84', '#B2A693')))
    _cave_flight(mb, R); _cave_pier(mb, R); _cave_shed(mb, R)
    # ringhiera di pali e corda sull'orlo, palo grosso con l'anello come nella tavola
    big = _cave_post(mb, R, -.42, .86, F-.7, F+1.15, .145); cl_wrap(mb, -.42, .86, F+.52, .165, 5); cl_ring(mb, R, (-.42, .68, F+.55), .15, .028)
    cl_rail(mb, R, [big, _cave_post(mb, R, 1.25, .86, F-.7, F+.95)], .16)
    side = [_cave_post(mb, R, x, y, F-.6, F+.95) for x, y in ((3.52, .86), (4.55, .92))]; cl_rail(mb, R, side+[Vector((5.18, 2.85, F+.95))], .12)
    end = _cave_post(mb, R, -3.45, .82, F-.7, F+.95); cl_rail(mb, R, [end, _cave_post(mb, R, -4.75, 1.0, F-.6, F+.95)], .13)
    down = _cave_post(mb, R, -3.28, -.35, -.9, F+.45, .08); cl_rail(mb, R, [end-Vector((0, 0, .06)), down], .14)
    rope_coil(mb, R, -.95, 1.35, F+.01, .25, 3)
    # parete a sud: lanterna su braccio, rete stesa fra due rocce, ceste
    lantern(mb, R, -4.35, 1.62, F+1.72); _cave_arm(mb, R, (-4.35, 1.62, F+1.89), (-5.5, 1.62, F+1.98))
    coast_basket(mb, R, -4.3, 2.35, F, .33, .36); cl_barrel(mb, R, -4.45, 1.6, F, .27, .7)
    _cave_drape(mb, R, lambda u, v: Vector((lerp(-4.55, -3.0, u)-.25*v, lerp(-4.6, -3.0, u)+.10*math.sin(v*5+u*4), lerp(5.4, 6.1, u)-.55*4*u*(1-u)*(1-v)-v*(2.0+.35*math.sin(u*9)))), 12, 8, CL_OCRA)
    with put(mb, -4.3, 2.35, F+.24): rope_coil(mb, R, 0, 0, 0, .22, 2)
    flowers(mb, R, [(-2.9, 1.15), (4.95, 1.35), (-4.8, 2.95)], '#F4F0DA'); tufts(mb, R, [(-4.9, 1.3), (5.0, 1.0), (7.0, 1.5), (-5.2, 5.0), (.5, 5.1)], .7)
    C.stone_n = sn; zt = _CAVE_TOP
    boxes = [((-5.0, .62, -.4), (7.3, 5.4, F)), ((-9.4, 3.0, -.4), (-5.0, 5.1, F), .02, F, 'x'), ((-3.25, -.22, -.6), (-.55, .62, F), .0, F),
             ((_CAVE_SX-1., _CAVE_Y1, -.3), (_CAVE_SX+1., _CAVE_Y0, zt), zt, F), ((1.4, -7.2, .30), (3.4, 1.0, .57)),
             ((-.75, 3.95, F), (4.95, 5.3, F+1.1)), ((-.75, 4.55, F), (4.95, 5.3, F+2.2)), ((-.62, .68, F), (-.22, 1.04, F+1.2)), ((-.42, .76, F), (1.35, .96, F+1.0)), ((3.45, .76, F), (4.65, 1.0, F+1.0)), ((-4.85, .76, F), (-3.35, 1.04, F+1.0)),
             ((_CAVE_SX-1.1, -1.4, F), (_CAVE_SX-.96, 2.95, 4.2)), ((3.12, -7.05, .57), (3.28, -3.85, 1.5)), ((-4.75, 1.3, F), (-3.95, 2.7, F+.7))]
    return mb, boxes


def _cave_lookout(R):
    """Belvedere in cima alla scala: ripiano lastricato, ringhiera di corda, panca con vista sullo stretto e deposito reti sotto una tettoia."""
    mb = MB(); T = _CAVE_TOP; sn = C.stone_n; C.stone_n = L3(8, 6, 4)
    _cave_flags(mb, R, 5.1, 11.0, -9.35, -4.95, T, .70)
    P_ = [_cave_post(mb, R, x, y, T-.7, T+1.0, .075) for x, y in ((6.75, -9.28), (8.1, -9.36), (9.5, -9.32), (10.85, -9.15), (10.95, -7.75), (10.9, -6.3))]; cl_rail(mb, R, P_, .12); cl_rail(mb, R, [p-Vector((0, 0, .42)) for p in P_], .08)
    # panca con schienale contro la roccia, coperta e cuscini
    with put(mb, 8.75, -5.45, T, 0):
        for x in (-.95, .95):
            with tint(mb, CL_WOOD2): log(mb, R, (x, -.26, -.05), (x, -.26, .44), .06, wob=.1, seg=2); log(mb, R, (x, .22, -.05), (x+.01, .30, 1.02), .06, wob=.1, seg=2); log(mb, R, (x, -.36, .43), (x, .28, .43), .05, wob=.08, seg=1); log(mb, R, (x, -.36, .68), (x, .29, .72), .04, wob=.08, seg=1); log(mb, R, (x, -.30, .40), (x, -.30, .70), .035, wob=.08, seg=1)
        for y in (-.26, -.09, .08): _cave_plank(mb, R, (-1.12, y, .475), (1.12, y+.01, .475), .155, .05)
        for z in (.68, .90): _cave_plank_up(mb, R, (-1.1, .235+(z-.6)*.08, z), (1.1, .235+(z-.6)*.08, z), .16, .04)
        for x, c, a in ((-.72, '#3F8F90', -14), (-.35, '#C4533A', 10), (.75, '#EBDDBA', 8)): tc_cushion(mb, (x, .08, .68), (.36, .13, .32), c, a, -14)
    with put(mb, 7.25, -5.7, T, 12): crate(mb, R, .46, .40)
    with put(mb, 7.25, -5.7, T+.40):
        with tint(mb, '#C0684A'): lathe(mb, [(.07, 0, .7), (.11, .05, 1), (.115, .11, 1.05), (.06, .17, 1), (.04, .19, .9), (0, .205, 1)], PLASTER, n=L3(12, 8, 6))
    tc_plant(mb, R, 10.35, -5.4, T, .24, .30)
    # deposito reti: tettoia appoggiata alla parete a sud
    for y in (-9.0, -6.75):
        with tint(mb, CL_WOOD2):
            log(mb, R, (6.22, y, T-.05), (6.24, y, T+2.02), .085, .075, wob=.1); log(mb, R, (5.24, y, T-.05), (5.22, y, T+2.46), .085, .075, wob=.1); log(mb, R, (5.0, y, T+2.55), (6.62, y, T+1.95), .07, .06, wob=.1); log(mb, R, (6.23, y, T+1.45), (5.75, y, T+2.2), .045, wob=.1, seg=2)
        cl_wrap(mb, 6.24, y, T+1.86, .09, 3)
    with tint(mb, CL_WOOD2): log(mb, R, (6.24, -9.3, T+2.04), (6.24, -6.45, T+2.06), .07, wob=.1); log(mb, R, (5.22, -9.2, T+1.72), (5.22, -6.6, T+1.74), .05, wob=.08)
    with put(mb, 6.92, -7.88, T+1.90, 90, 20.3):                              # falda di scandole: gronda verso il ripiano
        roof_face(mb, R, lambda u, v: Vector((lerp(-1.5, 1.5, 1-u), 1.95*v, .05+.03*math.sin(u*6)*(1-v))), 'shingle', '#5F6070', T=.08, sv=.34, su=.30)
    for i, y in enumerate((-8.75, -8.05, -7.3)): cl_net(mb, R, 5.36, y, T+1.72, (CL_GREEN, CL_OCRA, '#5F8FA0')[i], .32, R.uniform(1.0, 1.25), 90)
    cl_barrel(mb, R, 5.55, -6.95, T, .26, .66); coast_basket(mb, R, 5.7, -8.75, T, .28, .28); coast_basket(mb, R, 5.68, -8.75, T+.27, .25, .22); rope_coil(mb, R, 5.75, -7.85, T+.01, .24, 4)
    for k in range(5):                                                          # galleggianti di sughero appesi alla trave
        z = T+1.72-.10*k; y = -6.62
        with tint(mb, R.choice(('#C9A06A', '#D77F68', '#EBDDBA'))): lathe(mb, [(0, -.045, .7), (.055, -.03, .9), (.07, 0, 1.05), (.055, .03, 1), (0, .045, .9)], PLASTER, c=(6.30, y+.02*math.sin(k*2), z), n=L3(10, 7, 5))
    lantern(mb, R, 6.42, -6.50, T+1.62); _cave_arm(mb, R, (6.24, -6.52, T+1.80), (6.45, -6.50, T+1.80))
    tufts(mb, R, [(5.2, -5.2), (7.6, -5.15), (10.8, -5.2)], .7) if False else [blade(mb, R, (x+R.gauss(0, .12), y+R.gauss(0, .10), T-.03), R.uniform(.10, .3), L3(.024, .05, .12), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), .75) for x, y in ((5.3, -5.15), (7.7, -5.1), (9.9, -5.1), (10.8, -5.3), (10.9, -8.4), (5.2, -9.2)) for _ in range(L3(16, 7, 2))]
    C.stone_n = sn
    boxes = [((5.0, -9.45, T-.5), (11.1, -4.9, T)), ((6.65, -9.45, T), (11.05, -9.2, T+1.05)), ((10.8, -9.4, T), (11.05, -6.2, T+1.05)), ((7.6, -5.85, T), (9.9, -5.1, T+.9)), ((7.0, -5.95, T), (7.5, -5.45, T+.45)), ((5.0, -9.2, T), (6.05, -6.6, T+1.9)), ((6.14, -9.1, T), (6.34, -8.9, T+2)), ((6.14, -6.85, T), (6.34, -6.65, T+2)), ((10.1, -5.65, T), (10.6, -5.15, T+.6))]
    return mb, boxes


def _cave_plank_up(mb, R, a, b, w, t):
    """Asse di schienale, con la faccia larga in verticale."""
    a, b = Vector(a), Vector(b)
    with tint(mb, R.choice(('#8F6B48', '#9C7850'))): plank(mb, R, (a+b)/2, ((b-a).length, t, w), Matrix.Rotation(R.uniform(-.01, .01), 4, 'Y'))


for _cave_k, _cave_f in (('coast_cove_landing', _cave_landing), ('coast_cove_lookout', _cave_lookout)): LATE[_cave_k] = _cave_f; BARE.add(_cave_k)
