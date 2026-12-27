import time
import numpy as np
from campo import *
from verita import Scene, AZ, disk
T0 = time.time()
CELL = 1.5  # Hollow Plains: 1536 m / 1024 celle


def build(sc, size=256, crown_mesh=True):
    f = Field(size, CELL, sc.ground)
    for faces, crown in sc.meshes():
        f.stamp(cloud(faces), crown)
    return f


print("== A. scena intera, soglia 0,5 (raggi esatti), percento di area; celle da 1,5 m ==")
sc = Scene()
f = build(sc)
g = np.arange(-120, 120, .9) + .13
X, Z = np.meshgrid(g, g)
Y = sc.ground(X, Z)
inside = np.zeros(X.shape, bool)
for x, z, a, b, h, ang in sc.boxes:
    c, k = np.cos(ang), np.sin(ang)
    inside |= (abs((X-x)*c+(Z-z)*k) < a+.3) & (abs(-(X-x)*k+(Z-z)*c) < b+.3)
ok = ~inside
# correzione proposta per i tronchi: la base si prende dai soli punti di chioma
nt = Field(256, CELL, sc.ground)
for (faces, crown), i in zip(sc.meshes(), range(999)):
    nt.stamp(cloud(faces[:256] if crown else faces), crown)
variants = [("com'e'", f, {}, {}), ("solo penombra corretta", f, dict(fix_penumbra=True), {}),
            ("solo filtro dopo il confronto", f, {}, dict(pcf=True)),
            ("solo tronchi fuori dalla chioma", nt, {}, {}),
            ("solo scarto 0,10 invece di 0,35", f, {}, dict(bias=.10)),
            ("solo solidi dal texel vicino", f, dict(solid_near=True), {}),
            ("tutte tranne scarto e texel vicino", nt, dict(fix_penumbra=True), dict(pcf=True))]
for el in (11, 25, 62):
    s = sun_param(AZ, el)
    h = sc.shadow(X, Y, Z, *s)
    big = h["g"] | h["b"] | h["c"]
    true = big | h["t"]
    soft = np.mean([np.any(list(sc.shadow(X, Y, Z, *q).values()), 0) for q in disk(s)], 0) if el == 11 else None
    print(f"elevazione {el}: ombra vera {true[ok].mean()*100:.1f}% dell'area (suolo {h['g'][ok].mean()*100:.1f}, case {h['b'][ok].mean()*100:.1f}, chiome {h['c'][ok].mean()*100:.1f}, tronchi {h['t'][ok].mean()*100:.1f})")
    for name, fl, mk, lk in variants:
        o, cd = march(fl, s, **mk)
        L = lit(fl, o, cd, s, X, Y, Z, **lk)
        dark = L < .5
        extra = f"  errore medio contro sole a disco {abs((1-L)-soft)[ok].mean():.3f}" if soft is not None else ""
        print(f"  {name:36s} ombra falsa {(dark&~true)[ok].mean()*100:5.2f}  ombra persa {(~dark&big)[ok].mean()*100:5.2f}{extra}")
print(f"[{time.time()-T0:.1f} s]")

print("\n== A2. ombra falsa/persa per tipo di oggetto a 11 gradi (altri tolti) ==")
s = sun_param(AZ, 11)
for name, keep in (("solo suolo", ""), ("solo case, piano", "b"), ("solo alberi, piano", "c")):
    q = Scene(hills=not keep)
    if keep != "b": q.boxes = []
    if keep != "c": q.crowns, q.trunks = [], []
    fl = build(q); o, cd = march(fl, s)
    yy = q.ground(X, Z)
    t = np.any(list(q.shadow(X, yy, Z, *s).values()), 0)
    m = ok if keep == "b" else np.ones_like(ok)
    dk = lit(fl, o, cd, s, X, yy, Z) < .5
    print(f"  {name:20s} vera {t[m].mean()*100:5.2f}%  falsa {(dk&~t)[m].mean()*100:5.2f}  persa {(~dk&t)[m].mean()*100:5.2f}  rapporto area {dk[m].sum()/t[m].sum():.2f}")

print("\n== B. penombra: bordo dell'ombra di un muro lungo alto H, terreno piano, 11 gradi ==")
for H in (6, 20, 60):
    fl = Field(512, CELL, lambda x, z: 0*x)
    wall = 480
    fl.data[:, wall-3:wall, 1] = H; fl.max_height = H
    s = sun_param(0, 11)
    edge = (wall-3)*CELL - 384 - H/s[2]         # il raggio dal suolo sfiora la faccia piu' vicina
    x = edge + np.arange(-24, 24, .05); z = 0*x + .3
    row = (np.arange(512)[None].repeat(4, 0), np.arange(254, 258)[:, None].repeat(512, 1))
    dt, e = np.radians(.265), np.radians(11)
    # sole vero: frazione di disco coperta
    p = np.clip((np.arctan2(H, (wall-3)*CELL - 384 - x) - e)/dt, -1, 1)
    truth = .5 - (p*np.sqrt(1-p*p) + np.arcsin(p))/np.pi
    print(f"  H={H} m, distanza {H/s[2]:.0f} m; sole vero: fascia {np.ptp(x[(truth>.02)&(truth<.98)]):.1f} m")
    for name, k in (("com'e'", {}), ("penombra corretta", dict(fix_penumbra=True)), ("penombra + texel vicino", dict(fix_penumbra=True, solid_near=True))):
        o, cd = march(fl, s, cells=row, **k)
        full = np.zeros((512, 512, 4), F); full[..., [0, 2, 3]] = -4; full[254:258] = o
        fc = np.zeros((512, 512), F); fc[254:258] = cd
        L = lit(fl, full, fc, s, x, 0*x, z)
        mid = (L > .02) & (L < .98)
        cross = x[1:][(L[1:] > .5) != (L[:-1] > .5)] - edge
        print(f"    {name:24s} salto massimo su 1,5 m {np.abs(L[30:]-L[:-30]).max():.2f}, fascia {np.ptp(x[mid]):4.1f} m, attraversamenti di 0,5 a {np.round(cross, 1).tolist()} m; luce a -8,-6..+8 m {np.round(np.interp(np.arange(-8, 9, 2.), x-edge, L), 2).tolist()}")
print("  blocco spesso 45 m, H=60 (toglie l'effetto del muro sottile): luce appena fuori dal bordo e salto fra celle vicine")
fl = Field(512, CELL, lambda x, z: 0*x); fl.data[:, 477:507, 1] = 60; fl.max_height = 60
row1 = (np.arange(200, 330)[None], np.full((1, 130), 256))
for name, k in (("com'e'", {}), ("penombra corretta", dict(fix_penumbra=True)), ("penombra + texel vicino", dict(fix_penumbra=True, solid_near=True))):
    o, cd = march(fl, s, cells=row1, **k)
    L = coverage(o, cd, .35, .012, 1., 0.)[0]
    i = np.abs(np.diff(L)).argmax(); print(f"    {name:24s} salto {np.abs(np.diff(L)).max():.2f} (luce {L[i]:.2f} -> {L[i+1]:.2f})")
print("  parte dell'ombra persa per muri sottili (10 m .. bordo - 5 m):")
for thick in (1, 2, 3, 4):
    for H in (20, 40, 60):
        fl = Field(512, CELL, lambda x, z: 0*x); fl.data[:, 480:480+thick, 1] = H; fl.max_height = H
        n = np.arange(480-int((H/s[2]-5)/CELL), 480-7); out = []
        for k in ({}, dict(solid_near=True)):
            o, _ = march(fl, s, cells=(n[None], np.full((1, len(n)), 256)), **k); out.append((o[0, :, 0] < .35).mean()*100)
        print(f"    spesso {thick*CELL:.1f} m, H={H}: persa {out[0]:4.1f}%  col texel vicino {out[1]:4.1f}%")

print("\n== C. anello falso: chioma sospesa 3-8 m, sole a 62 gradi, terreno piano ==")
fl = Field(64, CELL, lambda x, z: 0*x)
fl.data[30:34, 30:34, 2] = 8; fl.data[30:34, 30:34, 3] = 3; fl.max_height = 8
for el in (11, 30, 62):
    s = sun_param(0, el)
    o, cd = march(fl, s)
    o4 = np.repeat(np.repeat(o, 1, 0), 1, 1)
    gg = np.arange(-40, 40, .1); xx, zz = np.meshgrid(gg, gg)
    a = 1 - lit(fl, o, cd, s, xx, 0*xx, zz); b = 1 - lit(fl, o, cd, s, xx, 0*xx, zz, pcf=True)
    w = 40.; bad = (a > .1) & (b < .02)
    print(f"  {el:2d} gradi: ombra su punti dove nessuna delle 4 celle ne ha: {bad.sum()*.01:.1f} m2, fino a {a[bad].max() if bad.any() else 0:.2f} di buio (ombra giusta {(b>.5).sum()*.01:.0f} m2)")
m = np.array([[-.2, 1.5, 8-1.2, 3-1.2]]); n0 = np.array([[-.2, 1.5, -4, -4]])
t = np.linspace(0, 1, 101)[:, None]
q = 1-coverage(m*(1-t)+n0*t, (6*(1-t))[:, 0], .35, .012, 1., 0.)
print(f"  tra due celle (banda 1,8-6,8 m e vuota): buio agli estremi {q[0]:.2f}/{q[-1]:.2f}, massimo in mezzo {q.max():.2f}")

print("\n== D. passaggio con l'ombra di Godot (60 m, fade_start 0,85), caster vicino (<25 m) ==")
v = np.arange(38, 64, .01)
godot = 1 - ss(.85*60, 60., v); hm = ss(60*.67, 60*.97, v)
dark = np.maximum(godot, hm*1.0); i = dark.argmin()
tone = lambda L: ss(.08, .34, np.clip(L*.95, 0, 1))
print(f"  sull'asse: buio minimo {dark.min():.2f} a {v[i]:.1f} m; nella luce a toni t1={tone(1-dark[i]):.2f} (0 = ombra piena)")
for ang in (30, 45):
    r = v/np.cos(np.radians(ang)); hm2 = ss(40.2, 58.2, r); dd = np.maximum(godot, hm2)
    print(f"  a {ang} gradi dall'asse: buio minimo {dd.min():.2f}")

print("\n== E. punti campionati: celle vuote sotto un tetto piano ==")
for a, b, h, scale in ((6, 5, 6, 1), (15, 10, 8, 1), (30, 20, 8, 1), (3, 2, 1, 10), (100, 50, 10, 1)):
    q = Scene(hills=False); q.crowns = []; q.trunks = []; q.boxes = [(.2, .1, a, b, h, .4)]
    faces = next(q.meshes())[0]; p = cloud(faces)*scale
    fl = Field(256, CELL, lambda x, z: 0*x); fl.stamp(p, False)
    c = (np.arange(256)+.5)*CELL-192; x, z = np.meshgrid(c, c)
    A, B = a*scale, b*scale; u, w = (x-.2*scale)*np.cos(.4)+(z-.1*scale)*np.sin(.4), -(x-.2*scale)*np.sin(.4)+(z-.1*scale)*np.cos(.4)
    inn = (abs(u) < A-1.1) & (abs(w) < B-1.1)
    print(f"  {2*A}x{2*B} m (mesh in scala x{scale}): {len(p)} punti, celle senza tetto {(fl.data[...,1][inn] < h*scale*.9).mean()*100:.1f}%")

print("\n== F. passi: torre stretta e muro sottile, altezza d'ombra letta / vera ==")
s = sun_param(0, 11)
for wide, H in ((1, 30), (2, 30), (4, 60), (4, 90)):
    r, r2 = [], []
    for off in range(0, 24):
        fl = Field(512, CELL, lambda x, z: 0*x)
        x0 = 460+off % 8
        fl.data[256-wide//2:256-wide//2+wide, x0:x0+wide, 1] = H; fl.max_height = H
        frac = .5
        dist = int(frac*H/s[2]/CELL) + off//8*3
        o, _ = march(fl, s, cells=(np.array([[x0-dist]]), np.array([[256]])))
        true_h = H-(dist)*CELL*s[2]; r.append(o[0, 0, 0]/true_h)
        o, _ = march(fl, s, solid_near=True, cells=(np.array([[x0-dist]]), np.array([[256]]))); r2.append(o[0, 0, 0]/true_h)
    print(f"  larga {wide} celle, H={H} m, letta a {dist*CELL:.0f} m: rapporto min {min(r):.2f} medio {np.mean(r):.2f} max {max(r):.2f}; col texel vicino min {min(r2):.2f} max {max(r2):.2f}")
print("  bordo laterale (larghezza dell'ombra a terra / vera):")
for H in (15, 30, 60):
    fl = Field(512, CELL, lambda x, z: 0*x); fl.data[252:260, 460:468, 1] = H; fl.max_height = H
    dist = int(.7*H/s[2]/CELL)
    o, _ = march(fl, s, cells=(np.full((200, 1), 460-dist), np.arange(156, 356)[:, None]))
    o2, _ = march(fl, s, solid_near=True, cells=(np.full((200, 1), 460-dist), np.arange(156, 356)[:, None]))
    print(f"    torre 12 m, H={H}, a {dist*CELL:.0f} m: {(o[:,0,0] > .35).sum()*CELL:.1f} m contro 12,0; col texel vicino {(o2[:,0,0] > .35).sum()*CELL:.1f}")

print("\n== G. parametri limite ==")
fl = Field(1024, CELL, lambda x, z: 0*x); fl.data[:, 1000:1003, 1] = 200; fl.max_height = 200
one = (np.array([[1000-460]]), np.array([[512]]))
for gr in (.025, 0.):
    o, _ = march(fl, s, growth=gr, cells=one); print(f"  growth={gr}: muro da 200 m a 690 m, ombra {o[0,0,0]:.1f} m (vera {200-690*s[2]:.1f}), passi {march.steps}")
fl = Field(256, CELL, lambda x, z: 0*x)
for el in (-2, 0, 90):
    q = sun_param(0, el); q[2] = np.sin(np.radians(el))/max(np.cos(np.radians(el)), 1e-4)
    if el == 90: q[:2] = 0
    o, _ = march(fl, q, cells=(np.array([[128]]), np.array([[128]]))); print(f"  sole a {el} gradi, piano vuoto: ombra {o[0,0,0]:.2f} m, passi {march.steps}, luce {coverage(o, 0*o[...,0], .35, .012, 1., 0.)[0,0]:.2f}")

print("\n== H. mezza precisione: errore massimo di luce, RGBA16F contro 32 bit ==")
s = sun_param(AZ, 11); a, ac = march(f, s); b, bc = march(f, s, half=False)
for up in (0, 10):
    print(f"  a {up:2d} m dal suolo: {abs(lit(f,a,ac,s,X,Y+up,Z)-lit(f,b,bc,s,X,Y+up,Z)).max():.4f}")

print("\n== I. ritmo degli aggiornamenti (day_minutes 24, soglia 0,25 gradi) ==")
def to_light(hour, noon=62.):
    d = ((hour-6) % 24)/13; h = np.sin(np.pi*d); e = max(np.radians(noon)*h, np.radians(11)); a = np.pi*d
    v = np.array([np.cos(a), 0, .35+np.sin(a)*.65]); v /= np.linalg.norm(v)
    return np.array([v[0]*np.cos(e), np.sin(e), v[2]*np.cos(e)])
ang = lambda a, b: np.degrees(np.arccos(np.clip(a@b, -1, 1)))
for hour in (7., 9., 12.5, 17.8):
    k = ang(to_light(hour-.05), to_light(hour+.05))/.1/60   # 1 ora = 60 s
    print(f"  ore {hour:4.1f}: sole {k:.2f} gradi/s, soglia ogni {.25/k:.2f} s; un giro dura 16+30 fotogrammi = 0,77 s a 60/s, 1,53 s a 30/s")
print(f"\ntotale {time.time()-T0:.1f} s")
