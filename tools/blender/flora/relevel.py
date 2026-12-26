"""Rifa' i modelli leggeri (LOD1 e LOD2) di una pianta partendo da quello ricco, perche' foglie e fiori non compaiano avvicinandosi.

Uso:  python tools/blender/flora/relevel.py [--png <cartella>] [--check] [--procs N] [tree_<nome> ...]
      (servono numpy, scipy, embreex, pillow; non serve Blender. Senza nomi: tutte le piante basse nei dati delle terre)

Perche': parts.py costruisce ogni livello da capo, con foglie messe in altri punti. I tre livelli stanno in una mesh sola
(LodMesh), quindi il cambio e' netto. Qui il livello leggero e' fatto con le carte di quello ricco: si tolgono carte intere,
scelte perche' le rimaste siano sparse dappertutto, punte comprese; le rimaste perdono i lati che si notano meno
(relod.shorten) e si allargano, le strisce solo di traverso, finche' la pianta copre lo stesso pezzo di cielo.

Il giudizio lo danno i raggi, con la texture vera e la sua trasparenza, alla distanza del cambio. Se nessuna prova si nota
meno del modello che c'era, il file resta com'e'. I colori dei vertici dicono allo shader quanto muove il vento e quanta luce
arriva (storybook_leaves.gdshader): seguono i loro vertici e non cambiano mai.
"""

import argparse
import glob
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(f"{HERE}/../village_kit"))
import pop_check  # noqa: E402
import relod  # noqa: E402

ROOT = os.path.normpath(f"{HERE}/../../..")
TREES = f"{ROOT}/assets/art/3d/environments/trees"
TALL = 5.2  # m: da qui in su e' un albero, e il suo cambio si rimescola tra 30 e 90 m
SHRUBS = ("shrub", "alder")  # atlanti di cespugli e di alberi insieme: degli ontani si prende solo il cespuglio
FINE = 2  # raggi per pixel, in largo e in alto
LAYERS = 40  # carte trasparenti che un raggio puo' attraversare
ALPHA_CUT, MIP_BACK = 0.45, 0.22  # come in storybook_leaves.gdshader
BARK = np.array([0.12, 0.10, 0.07])
COVER = 0.10  # quanto puo' cambiare la superficie coperta prima che si noti
GOOD = 1.5  # sotto questo peso un cambio non si nota piu': non si cercano altri triangoli
BETTER = 0.9  # il file si riscrive solo se il cambio pesa almeno questo tanto meno
ROOMS = (1.0, 1.12, 1.25)  # triangoli rispetto al modello di prima
MORE = (1.6, 2.2, 3.0, 4.5)  # e oltre, solo se le copie sono poche
WORTH = 0.93  # altri triangoli si spendono solo se il cambio pesa almeno questo tanto meno
EXTRA_ALL, NEAR_ONES = 60000, 8  # triangoli in piu' contando tutte le copie; una su tante e' abbastanza vicina per il LOD1
LIGHTER = 0.8  # un livello ha al massimo questa parte dei triangoli di quello prima, senno' LodMesh lo scarta
EACH = (2, 3, 4.5, 7, 11)  # triangoli per carta: tante carte semplici o poche carte curve
WIDER, BIGGER = 3.0, 2.0  # quanto puo' allargarsi una striscia, e crescere una carta quadrata
LONG = 1.8  # lunghezza su larghezza: da qui in su una carta e' una striscia
SHEET = 0.7  # quanto guarda da una parte sola: sotto e' uno stelo o un bocciolo
STEM = 2.5  # lunghezza su larghezza di uno stelo: non si allunga mai, al piu' ingrossa
EVEN = (1.0, 0.4)  # quanto pesa la grandezza nella scelta delle carte: con 0.4 conta di piu' che siano sparse
HUE = 0.6  # quanto conta il colore, rispetto al posto, nel dire che una carta puo' coprire per un'altra
TURN = 0.2  # e quanto da che parte guarda: due carte incrociate prendono luce diversa
ROUND = 2.0  # spessore nei due versi: sotto questo uno stelo e' diritto e puo' ingrossarsi, sopra e' una curva
TRUNK, TUBE = 0.14, 6  # parte dei triangoli per i rami di un cespuglio che nel LOD2 non ne aveva; il meno per un ramo


# --- Che piante, a che distanza, quante copie -------------------------------------------------------------------------


def usage():
    """Dai dati delle terre, per pianta: atlante, le due distanze piu' vicine a cui cambia, copie nella terra che ne ha di piu'."""
    found, copies = {}, {}

    def walk(x, land, count):
        if isinstance(x, dict):
            count = x.get("count", count)
            if "model" in x and "atlas" in x and x.get("lod_ends"):
                models = x["model"] if isinstance(x["model"], list) else [x["model"]]
                for name in models:
                    _, ends = found.get(name, (None, x["lod_ends"][:2]))
                    found[name] = x["atlas"].split("@")[0], [float(min(e)) for e in zip(ends, x["lod_ends"])]
                    copies[name, land] = copies.get((name, land), 0) + (count or 1) / len(models)
            x = x.values()
        for y in x if not isinstance(x, (str, int, float, type(None))) else ():
            walk(y, land, count)

    for path in glob.glob(f"{ROOT}/src/levels/*/data/*.json"):
        walk(json.load(open(path)), path.split("/")[-3], None)
    return {n: (*v, max(c for (m, _), c in copies.items() if m == n)) for n, v in found.items()}


def low_plants(used):
    """Le piante basse: quelle degli atlanti *_flora e i cespugli, senza gli alberi."""
    chosen = []
    for name, (atlas, *_) in sorted(used.items()):
        if atlas.endswith("_flora") or (atlas in SHRUBS and "_bush_" in name):
            _, parts = relod.read(level(name, 0))
            if max(a["POSITION"][:, 1].max() for _, _, a in parts) < TALL:
                chosen.append(name)
    return chosen


def level(name, i):
    return f"{TREES}/{name}_LOD{i}.glb"


# --- Come si vede -----------------------------------------------------------------------------------------------------


class Paint:
    """L'atlante delle foglie, rimpicciolito come fa la scheda grafica da lontano."""

    def __init__(self, atlas):
        im = Image.open(f"{TREES}/textures/tree_{atlas}_leaves.png").convert("RGBA")
        self.size, self.mips = im.width, []
        for k in range(6):
            a = np.asarray(im.resize((im.width >> k, im.height >> k), Image.BOX)).astype(np.float32) / 255
            self.mips.append(np.concatenate([a[..., :3] ** 2.2, a[..., 3:]], 2))
        self.dissolve = 0.0 if atlas.endswith("_flora") else 0.7  # le carte viste di taglio svaniscono (edge_dissolve)

    def at(self, uv, mip):
        pic = self.mips[mip]
        x, y = [(np.clip(uv[..., i], 0, 0.99999) * pic.shape[1 - i]).astype(int) for i in (0, 1)]
        return pic[y, x]


class Look:
    """Un livello pronto per i raggi."""

    def __init__(self, info, parts):
        gather = lambda key: np.concatenate([a[key][t] for _, t, a in parts])
        self.place, self.normal, self.uv, self.tint = [gather(k) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0")]
        self.tint = self.tint / 65535
        self.leaf = np.concatenate([np.full(len(t), name_of(info, m) == "leaves") for m, t, _ in parts])
        self.flat = relod.unit(relod.cross(self.place))
        self.scene = rtcore_scene.EmbreeScene()
        TriangleMesh(self.scene, self.place.astype(np.float32))

    def view(self, paint, mip, eye, rays):
        """Il quadro (raggi, 3) in 0-255, dove c'e' la pianta, e quale triangolo si vede (-1 = nessuno)."""
        start, picture = np.broadcast_to(eye, rays.shape).copy(), np.broadcast_to(pop_check.SKY, rays.shape).copy()
        seen, todo = np.full(len(rays), -1), np.arange(len(rays))
        for _ in range(LAYERS):
            found = self.scene.run(start[todo].astype(np.float32), rays[todo].astype(np.float32), output=1)
            met = found["primID"] >= 0
            todo, f, u, v, far = todo[met], found["primID"][met], found["u"][met], found["v"][met], found["tfar"][met]
            if not len(todo):
                break
            w = np.stack([1 - u - v, u, v], 1)[..., None]
            tint, leaf = (self.tint[f] * w).sum(1), self.leaf[f]
            colour = np.concatenate([np.broadcast_to(BARK, (len(f), 3)), np.ones((len(f), 1))], 1)
            colour[leaf] = paint.at((self.uv[f] * w).sum(1)[leaf], mip)
            edge = 1 - np.clip((abs(np.einsum("ij,ij->i", self.flat[f], rays[todo])) - 0.08) / 0.26, 0, 1)
            ok = ~leaf | (colour[:, 3] * (1 + MIP_BACK * mip) - edge * paint.dissolve > ALPHA_CUT)
            n = relod.unit((self.normal[f] * w).sum(1))
            light = 0.42 + 0.16 * n[:, 1] + 0.75 * np.maximum(0, n @ pop_check.SUN)
            light *= np.where(leaf, (0.6 + 0.4 * np.clip((tint[:, 1] - 0.15) / 0.7, 0, 1)) * (1 + (tint[:, 2] - 0.5) * 0.2), 1)
            picture[todo[ok]] = np.clip(colour[ok, :3] * light[ok, None], 0, 1) ** (1 / 2.2) * 255
            seen[todo[ok]] = f[ok]
            start[todo] += rays[todo] * (far[:, None] + 0.0005)
            todo = todo[~ok]
        return picture, seen >= 0, seen


class Judge:
    """Guarda la pianta ricca da otto lati alla distanza del cambio, e dice quanto si nota ogni modello leggero al suo posto."""

    def __init__(self, near, paint, away):
        self.paint = paint
        low, high = near.place.min((0, 1)), near.place.max((0, 1))
        middle, reach = (low + high) / 2, np.linalg.norm(high - low) / 2 * 1.15
        away = max(away, reach + 1.0)
        wide = int(np.ceil(2 * reach / away / pop_check.PIXEL / pop_check.BLOCK)) * pop_check.BLOCK * FINE
        self.wide, step = wide, (np.arange(wide) - (wide - 1) / 2) * pop_check.PIXEL / FINE
        # Quanti punti della texture stanno in un pixel, come li conta la scheda grafica.
        a, b = near.uv[near.leaf], near.place[near.leaf]
        e, g = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]
        cover = abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]).sum() * paint.size**2 / np.linalg.norm(relod.cross(b), axis=1).sum()
        self.mip = int(np.clip(round(np.log2(max(1.0, np.sqrt(cover) * away * pop_check.PIXEL))), 0, len(paint.mips) - 1))
        self.sides, self.hits = [], np.zeros(len(near.place))
        for s in range(pop_check.SIDES):
            turn = 2 * np.pi * (s + 0.35) / pop_check.SIDES
            eye = middle + away * np.array([np.sin(turn), 0, np.cos(turn)])
            eye[1] = low[1] + pop_check.EYE
            ahead = relod.unit(middle - eye)
            right = relod.unit(np.cross(ahead, [0, 1, 0]))
            rays = relod.unit(ahead + step[None, :, None] * right - step[:, None, None] * np.cross(right, ahead)).reshape(-1, 3)
            picture, hit, seen = near.view(paint, self.mip, eye, rays)
            self.hits += np.bincount(seen[hit], minlength=len(self.hits))
            self.sides.append((eye, rays, *self.square(picture, hit)))

    def square(self, picture, hit):
        return picture.reshape(self.wide, self.wide, 3), hit.reshape(self.wide, self.wide)

    def compare(self, far, png=None):
        """Le misure di pop_check senza `buchi` (tra le foglie ce ne sono sempre), piu' `copertura` = lontano diviso vicino."""
        side, tuft, step = pop_check.BLOCK * FINE, pop_check.TUFT, pop_check.STEP
        rows, sheets = [], []
        for eye, rays, p, hp in self.sides:
            q, hq = self.square(*far.view(self.paint, self.mip, eye, rays)[:2])
            shape = pop_check.blocks((hp | hq)[..., None], side)[..., 0]
            change = abs(pop_check.blocks(p, side) - pop_check.blocks(q, side)).max(-1)
            gp, gq = [pop_check.blocks(pop_check.green(*x)[..., None], tuft * side)[..., 0] * tuft**2 for x in ((p, hp), (q, hq))]
            zone, full = [pop_check.blocks(x[..., None], tuft)[..., 0] for x in (change * shape, shape)]
            patch = (full * (zone > full * step * 1.5)).sum() * tuft**2
            rows.append([shape.sum(), (shape * (change > step)).sum(), abs(gp - gq).sum(), gp.sum(), gq.sum(), patch, hp.sum(), hq.sum()])
            sheets.append(np.concatenate([q, p], 1))
        whole, moved, turned, near, far_, patch, cp, cq = np.maximum(np.sum(rows, 0), 1e-6)
        if png:
            worst = int(np.argmax([r[1] / max(r[0], 1e-6) for r in rows]))
            Image.fromarray(sheets[worst].clip(0, 255).astype(np.uint8)).save(png)
        shares = {"mosso": moved, "macchia": patch, "verde_vicino": near, "verde_lontano": far_}
        return {**{k: float(x / whole) for k, x in shares.items()}, "verde": float(2 * turned / (near + far_)), "buchi": 0.0, "copertura": float(cq / cp)}


def weight(row):
    return pop_check.weight(row) + abs(1 - row["copertura"]) / COVER


# --- Come si alleggerisce ---------------------------------------------------------------------------------------------


def name_of(info, material):
    return info["materials"][material]["name"]


def triangles(parts):
    return sum(len(t) for _, t, _ in parts)


class Cards:
    """Le carte (o i rami) di un livello: quali tenere, quanto accorciarle, quanto allargarle."""

    def __init__(self, part, hits, paint=None):
        self.material, t, a = part
        rows = np.concatenate([a["POSITION"], a["NORMAL"], a["COLOR_0"][:, :4]], 1).astype(float)
        _, first, back = np.unique(np.round(rows * ([2e4] * 3 + [50] * 3 + [0.25] * 4)).astype(np.int64), axis=0, return_index=True, return_inverse=True)
        self.place, self.normal, self.tint = rows[first, :3], rows[first, 3:6], rows[first, 6:]
        self.uv, faces = a["TEXCOORD_0"][t].astype(float), back.ravel()[t]
        ok = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])
        faces, self.uv, hits = faces[ok], self.uv[ok], hits[ok]
        label = relod.islands(faces, len(first))
        order = np.argsort(label, kind="stable")
        self.groups = np.split(order, np.flatnonzero(np.diff(label[order])) + 1)
        weight_of = relod.cross(self.place[faces]) / 2
        size = np.linalg.norm(weight_of, axis=1)
        total = lambda x: np.bincount(label, x, len(self.groups))
        self.area = np.maximum(total(size), 1e-12)
        self.sheet = np.linalg.norm([total(weight_of[:, k]) for k in range(3)], axis=0) / self.area > SHEET
        middle = np.stack([total(self.place[faces].mean(1)[:, k] * size) for k in range(3)], 1) / self.area[:, None]
        self.count = np.bincount(label)
        # Conta per la scelta quello che si vede; le carte coperte dalle altre contano un poco, per quando le altre se ne vanno.
        self.worth = total(hits) / max(hits.sum(), 1) + 0.3 * self.area / self.area.sum()
        colour = np.zeros((len(self.groups), 3))
        if paint:
            shade = paint.at(np.concatenate([self.uv, self.uv.mean(1, keepdims=True)], 1), 4)
            shade = (shade[..., :3] * shade[..., 3:]).sum(1) / np.maximum(shade[..., 3:].sum(1), 1e-3)
            colour = np.stack([total(shade[:, k] ** (1 / 2.2) * size) for k in range(3)], 1) / self.area[:, None]
        reach = np.linalg.norm(np.ptp(middle, axis=0)) + 1e-6
        facing = relod.unit(np.stack([total(self.normal[faces].mean(1)[:, k] * size) for k in range(3)], 1))
        self.traits = np.concatenate([middle / reach, colour * HUE, facing * TURN], 1)
        self.jobs = []
        for g in self.groups:
            used, local = np.unique(faces[g], return_inverse=True)
            corners = [[tuple(q) for q in f] for f in np.round(self.uv[g], 5).tolist()]
            self.jobs.append((used, (self.place[used].tolist(), (self.tint[used, :3] / 65535).tolist(), local.reshape(-1, 3).tolist(), corners, [1.0] * len(g))))
        self.stories, self.cuts, self.orders = {}, {}, {}

    def story(self, i):
        if i not in self.stories:
            self.stories[i] = relod.shorten((*self.jobs[i][1], False))
        return self.stories[i]

    def spread(self, even):
        """Le carte in ordine di importanza: ogni volta quella che vale di piu' ed e' piu' lontana, per posto e colore, da quelle
        gia' scelte. Le prime cento sono quindi sparse su tutta la pianta, punte e fiori compresi."""
        if even not in self.orders:
            far, order = np.full(len(self.groups), 4.0), []
            for _ in self.groups:
                score = self.worth**even * far
                score[order] = -1
                order.append(int(np.argmax(score)))
                far = np.minimum(far, ((self.traits - self.traits[order[-1]]) ** 2).sum(1) + 1e-6)
            self.orders[even] = order
        return self.orders[even]

    def shortened(self, kept, goal, least):
        """Accorcia le carte tenute, dai lati che si notano meno, fino a `goal` triangoli; ogni carta ne tiene almeno `least`."""
        moves = []
        for i in kept:
            left = self.count[i]
            for step, (cost, gone, *_) in enumerate(self.story(i)):
                left -= gone
                if left < least:
                    break
                moves.append((cost, i, step + 1, gone))
        moves.sort()
        steps, spare = dict.fromkeys(kept, 0), self.count[kept].sum() - goal
        for _, i, step, gone in moves:
            if spare <= 0:
                break
            steps[i], spare = max(steps[i], step), spare - gone
        cut = []
        for i, step in steps.items():
            if (i, step) not in self.cuts:
                _, _, faces, corners, _ = self.jobs[i][1]
                f, u, _ = relod.replay(faces, corners, self.story(i)[:step])
                self.cuts[i, step] = self.jobs[i][0][np.array(f)], np.array(u)
            cut.append((i, *self.cuts[i, step]))
        return cut, spare <= 0

    def cut(self, goal, each, gain, even=EVEN[0], least=2):
        """La parte con circa `goal` triangoli, `each` per carta. `gain` = quanto della superficie tolta riprendono le rimaste."""
        order, keep = self.spread(even), int(np.clip(goal / each, 1, len(self.groups)))
        cut, fits = self.shortened(order[:keep], goal, least)
        while not fits and keep > 1:
            keep = int(keep * 0.9)
            cut, fits = self.shortened(order[:keep], goal, least)
        kept = order[:keep]
        heir = np.argmin(((self.traits[:, None] - self.traits[kept][None]) ** 2).sum(-1), 1)
        need = np.bincount(heir, self.area, keep)
        points, normals, uvs, tints = [], [], [], []
        for k, (i, f, u) in enumerate(cut):
            p = self.place[f]
            now = np.linalg.norm(relod.cross(p), axis=1).sum() / 2
            if gain:
                p = self.grown(p, f, u, (need[k] / max(now, 1e-12)) ** gain, self.sheet[i])
            points.append(p), normals.append(self.normal[f]), uvs.append(u), tints.append(self.tint[f])
        rows = np.concatenate([np.concatenate(x).reshape(-1, w) for x, w in ((points, 3), (normals, 3), (uvs, 2), (tints, 4))], 1)
        keys = np.round(rows * ([1e4] * 3 + [1e3] * 3 + [1e5] * 2 + [1] * 4)).astype(np.int64)
        _, first, back = np.unique(keys, axis=0, return_index=True, return_inverse=True)
        r = rows[first]
        return self.material, back.reshape(-1, 3), {"POSITION": r[:, :3], "NORMAL": r[:, 3:6], "TEXCOORD_0": r[:, 6:8], "COLOR_0": r[:, 8:]}

    @staticmethod
    def grown(p, f, u, need, sheet):
        """Una carta che deve coprire `need` volte tanto. Una striscia si allarga soltanto, seguendo la sua curva: se si
        allungasse l'erba cambierebbe altezza. Gli steli diritti ingrossano, quelli curvi restano come sono, le altre
        carte crescono tutte intere."""
        if need <= 1.02:
            return p
        a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
        e, g = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
        det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
        ok = abs(det) > 1e-12
        safe = np.where(ok, det, 1.0)
        along = [np.where(ok, d / safe, 0)[:, None] for d in (b[:, 1], -a[:, 1], -b[:, 0], a[:, 0])]
        ways = np.stack([e * along[0] + g * along[1], e * along[2] + g * along[3]])  # quanto ci si sposta per ogni passo di u e di v
        size = np.linalg.norm(relod.cross(p), axis=1)
        reach = [(np.linalg.norm(w, axis=1) * size).sum() / size.sum() * np.ptp(u[..., k]) for k, w in enumerate(ways)]
        short = int(reach[1] < reach[0])
        slim = max(reach) / max(min(reach), 1e-9)
        middle = (p.mean(1) * size[:, None]).sum(0) / size.sum()
        _, box, axes = np.linalg.svd(p.reshape(-1, 3) - middle, full_matrices=False)
        thin = box[0] > box[1] * STEM  # misurato nello spazio: uno stelo curvo o schiacciato ha uv che ingannano
        if not sheet and thin and box[1] < box[2] * ROUND:
            rod = middle + ((p - middle) @ axes[0])[..., None] * axes[0]
            return rod + (p - rod) * min(need, BIGGER)
        if not sheet:
            return p if thin or slim > STEM else middle + (p - middle) * min(np.sqrt(need), BIGGER)
        wide = min(need, slim, WIDER) if slim > LONG else 1.0
        whole = min(np.sqrt(need / wide), BIGGER) if slim <= LONG and not thin else 1.0
        if wide > 1:
            points, back = np.unique(f, return_inverse=True)
            back, way = back.reshape(-1, 3), np.zeros((len(points), 3))
            for c in range(3):
                np.add.at(way, back[:, c], ways[short] * size[:, None])
            way /= np.maximum(np.bincount(back.ravel(), np.repeat(size, 3), len(points)), 1e-12)[:, None]
            off = u[..., short] - (u[..., short].min() + u[..., short].max()) / 2
            p = p + way[back] * (off * (wide - 1))[..., None]
        return middle + (p - middle) * whole


# --- Un cambio, una pianta --------------------------------------------------------------------------------------------


def lighten(source, target, atlas, away, copies, png=None, check=False):
    """Riscrive `target` come versione leggera di `source`, se ce n'e' una che da `away` metri si nota meno."""
    paint = Paint(atlas)
    info, parts = relod.read(source)
    before, old = relod.read(target)
    near = Look(info, parts)
    judge = Judge(near, paint, away)
    goal = before["meshes"][0].get("extras", {}).get(relod.MARK) or triangles(old)
    first = judge.compare(Look(before, old), png and f"{png}_prima.png")
    best, kept = first, None
    if not check and weight(first) > GOOD:
        start, cards = 0, {}
        for part in parts:
            kind = name_of(info, part[0])
            cards[kind] = Cards(part, judge.hits[start : start + len(part[1])], paint if kind == "leaves" else None)
            start += len(part[1])
        wood = {name_of(before, p[0]): p for p in old if name_of(before, p[0]) != "leaves"}
        most = min(max(ROOMS[-1], 1 + EXTRA_ALL / (goal * copies)), MORE[-1], triangles(parts) * LIGHTER / goal)
        rooms = [1.0, *(m for m in (*ROOMS[1:], *MORE) if m < most), *([most] if most > 1 else [])]
        for more, even in [(m, e) for m in rooms for e in EVEN]:
            if weight(best) < GOOD:
                break
            row, made = attempts(judge, info, cards, wood, int(goal * more), even)
            if weight(row) < weight(best) * (BETTER if kept is None else WORTH):
                best, kept = row, made
        if kept:
            relod.write(target, info, kept, {relod.MARK: goal})
            if png:
                judge.compare(Look(info, kept), f"{png}_dopo.png")
    return {
        "cambio": os.path.basename(target)[:-4],
        "metri": away,
        "prima": first,
        "dopo": best,
        "triangoli": [triangles(old), triangles(kept or old)],
        "peso": [weight(first), weight(best)],
        "rifatto": bool(kept),
    }


def attempts(judge, info, cards, wood, goal, even):
    """Le prove con `goal` triangoli e carte scelte con `even`: rende la migliore (misure, parti)."""
    best, kept = None, None
    trunks = [[]]
    if "bark" in cards:
        share = int(max(len(wood["bark"][1]) if "bark" in wood else goal * TRUNK, 2 * TUBE))
        trunks = [[cards["bark"].cut(share, max(TUBE, share / 6), 0, least=TUBE)]]
        if "bark" in wood:
            trunks.append([(cards["bark"].material, *wood["bark"][1:])])
    for trunk in trunks:
        room = goal - triangles(trunk)
        for each in EACH:
            if room / each > len(cards["leaves"].groups) * 1.5 and kept:
                continue
            gain, tried = 0.7, []
            for _ in range(3):  # si cerca la crescita che copre lo stesso cielo
                made = [*trunk, cards["leaves"].cut(room, each, gain, even)]
                row = judge.compare(Look(info, made))
                if best is None or weight(row) < weight(best):
                    best, kept = row, made
                tried.append((gain, row["copertura"]))
                if abs(row["copertura"] - 1) < 0.03:
                    break
                if len(tried) == 1:
                    gain = 1.0 if row["copertura"] < 1 else 0.35
                else:
                    (g0, c0), (g1, c1) = tried[-2:]
                    gain = float(np.clip(g1 + (1 - c1) * (g1 - g0) / (c1 - c0 if abs(c1 - c0) > 1e-3 else 1e-3), 0.0, 1.5))
                if any(abs(gain - g) < 0.03 for g, _ in tried):
                    break
    return best, kept


def relevel(job):
    name, (atlas, ends, copies), png, check = job
    rows = []
    for i, away in enumerate(ends):
        picture = png and f"{png}/{name}_{i}{i + 1}"
        rows.append(lighten(level(name, i), level(name, i + 1), atlas, away, copies / (1 if i else NEAR_ONES), picture, check))
    if any(r["rifatto"] for r in rows):
        note(name)
    return rows


def note(name):
    """Aggiorna i triangoli nella scheda della pianta."""
    path = f"{TREES}/{name}.json"
    if not os.path.exists(path):
        return
    report = json.load(open(path))
    for i, row in enumerate(report["lods"]):
        info, parts = relod.read(level(name, i))
        count = {name_of(info, m): len(t) for m, t, _ in parts}
        row.update(bark_tris=count.get("bark", 0), leaf_tris=count.get("leaves", 0), bytes=os.path.getsize(level(name, i)))
    with open(path, "w") as out:
        out.write(json.dumps(report, indent=1) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plants", nargs="*")
    parser.add_argument("--png", help="cartella dove salvare lontano | vicino, prima e dopo")
    parser.add_argument("--json", help="file dove salvare le misure")
    parser.add_argument("--check", action="store_true", help="misura e basta")
    parser.add_argument("--procs", type=int, default=2)
    args = parser.parse_args()
    used = usage()
    plants = args.plants or low_plants(used)
    if args.png:
        os.makedirs(args.png, exist_ok=True)
    done = []
    with Pool(args.procs) as pool:
        for rows in pool.imap_unordered(relevel, [(n, used[n], args.png, args.check) for n in plants]):
            for r in rows:
                a, b = r["prima"], r["dopo"]
                told = [f"{what} {a[what]:.2f} -> {b[what]:.2f}" for what in ("mosso", "copertura")]
                told += ["triangoli {} -> {}".format(*r["triangoli"]), "peso {:.1f} -> {:.1f}".format(*r["peso"])]
                print(f"{r['cambio']:32} a {r['metri']:3.0f} m ", "  ".join(told), flush=True)
            done += rows
            if args.json:
                json.dump(done, open(args.json, "w"), indent=1)


if __name__ == "__main__":
    main()
