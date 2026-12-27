#!/usr/bin/env python3
"""Trova le scale a pioli nei modelli del kit e scrive dove poggiano e dove arrivano.

Uso, dalla radice (servono numpy e scipy, e i .glb scaricati da LFS; 20 secondi):
  python3 tools/audit/find_ladders.py            rifa' la tabella
  python3 tools/audit/find_ladders.py pezzo ...  stampa le scale di questi pezzi, senza scrivere

La tabella (tools/godot/access_audit/ladders.json) serve al controllo degli accessi, che la prova
in ogni posto dove il pezzo e' messo. Va rifatta quando si aggiunge o si cambia un pezzo con una
scala: `sha` e' l'impronta del .glb letto e il test si accorge se il modello non e' piu' quello.
Coordinate del modello in Godot, in metri. Una scala e' una fila di almeno cinque pioli uguali
fra due montanti, con il vuoto in mezzo: persiane, doghe e ringhiere non passano.
"""

import glob
import hashlib
import json
import multiprocessing
import os
import re
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

CT = {
    5120: np.int8,
    5121: np.uint8,
    5122: np.int16,
    5123: np.uint16,
    5125: np.uint32,
    5126: np.float32,
}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20 : 20 + n])
    B = b[28 + n :]

    def acc(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        t = np.dtype(CT[a["componentType"]])
        c = NC[a["type"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        s = v.get("byteStride", 0)
        if s and s != t.itemsize * c:
            r = np.frombuffer(B, np.uint8, count=s * (a["count"] - 1) + t.itemsize * c, offset=o)
            r = np.lib.stride_tricks.as_strided(r, (a["count"], t.itemsize * c), (s, 1))
            r = np.ascontiguousarray(r).view(t).reshape(-1, c)
        else:
            r = np.frombuffer(B, t, a["count"] * c, o).reshape(-1, c)
        if a.get("normalized"):
            r = r / np.iinfo(t).max
        return r

    V = []
    F = []
    k = 0

    def walk(i, M):
        nonlocal k
        nd = j["nodes"][i]
        if "matrix" in nd:
            L = np.array(nd["matrix"]).reshape(4, 4).T
        else:
            L = np.eye(4)
            x, y, z, w = nd.get("rotation", [0, 0, 0, 1])
            R = np.array(
                [
                    [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                    [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
                ]
            )
            L[:3, :3] = R * np.array(nd.get("scale", [1, 1, 1]))
            L[:3, 3] = nd.get("translation", [0, 0, 0])
        M = M @ L
        if "mesh" in nd:
            for p in j["meshes"][nd["mesh"]]["primitives"]:
                v = acc(p["attributes"]["POSITION"]).astype(float) @ M[:3, :3].T + M[:3, 3]
                f = (
                    acc(p["indices"]).reshape(-1, 3).astype(np.int64)
                    if "indices" in p
                    else np.arange(len(v)).reshape(-1, 3)
                )
                V.append(v)
                F.append(f + k)
                k += len(v)
        for c in nd.get("children", []):
            walk(c, M)

    for i in j["scenes"][j.get("scene", 0)]["nodes"]:
        walk(i, np.eye(4))
    return np.vstack(V), np.vstack(F)


def open_frame(V, F, R):
    """Vero se fra un piolo e l'altro ci sono i due montanti e in mezzo niente."""
    if not 0.19 < np.diff(R[:, 1]).mean() < 0.44:
        return False
    T = V[F]
    lo, hi = T.min(1), T.max(1)
    mid = (R[1:] + R[:-1]) / 2
    mid[:, 3:5] = R[1:, 3:5]  # il verso dell'asse puo' cambiare da un piolo all'altro
    full = lambda p, r: bool(((lo < p + r) & (hi > p - r)).all(1).any())
    ends = []
    empty = 0
    for m in mid:
        a = np.array([m[3], 0, m[4]])
        c = m[:3]
        h = m[5] / 2
        ends.append(
            all(
                any(
                    full(c + a * g * (h - k), np.array([0.035, 0.03, 0.035]))
                    for k in (0.0, 0.03, 0.06, 0.1)
                )
                for g in (-1, 1)
            )
        )
        empty += not full(c, np.array([0.05, 0.03, 0.05]))
    return np.mean(ends) > 0.8 and empty / len(mid) > 0.7


def ladders(V, F):
    q = np.round(V * 500).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.ravel()
    f = inv[F]
    n = inv.max() + 1
    e = np.vstack([f[:, :2], f[:, 1:]])
    _, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)
    cv = c[inv]
    o = np.argsort(cv, kind="stable")
    cs = cv[o]
    P = V[o]
    st = np.r_[0, np.flatnonzero(np.diff(cs)) + 1]
    lo = np.minimum.reduceat(P, st)
    hi = np.maximum.reduceat(P, st)
    d = hi - lo
    m = (lo + hi) / 2
    w = np.hypot(d[:, 0], d[:, 2])
    r = np.flatnonzero((w > 0.26) & (w < 1.1) & (d[:, 1] < 0.16) & (d[:, 1] > 0.012))
    # asse orizzontale vero e sottigliezza
    R = []
    en = np.r_[st[1:], len(P)]
    for i in r:
        p = P[st[i] : en[i]][:, [0, 2]]
        p = p - p.mean(0)
        u, s, vt = np.linalg.svd(p, full_matrices=False)
        a = vt[0]
        L = np.ptp(p @ a)
        T = np.ptp(p @ vt[1])
        if L > 0.24 and T < 0.14 and T < L * 0.4:
            R.append((*m[i], a[0] * (1 if a[0] >= 0 else -1), a[1] * (1 if a[0] >= 0 else -1), L))
    if len(R) < 4:
        return []
    R = np.array(R)
    R = R[np.argsort(R[:, 1])]
    used = np.zeros(len(R), bool)
    out = []
    for i in range(len(R)):
        if used[i]:
            continue
        for j in range(i + 1, len(R)):
            dy = R[j, 1] - R[i, 1]
            if dy > 0.5:
                break
            if used[j] or dy < 0.15:
                continue
            s = R[j, :3] - R[i, :3]
            h = np.hypot(s[0], s[2])
            if (
                h > dy * 0.75
                or abs(R[i, 3] * R[j, 3] + R[i, 4] * R[j, 4]) < 0.93
                or abs(R[i, 5] - R[j, 5]) > 0.15
            ):
                continue
            if abs(s[0] * R[i, 3] + s[2] * R[i, 4]) > 0.08 + 0.12 * dy:
                continue
            ch = [i, j]
            while True:
                pr = R[ch[-1], :3] + s
                g = np.flatnonzero(
                    (np.linalg.norm(R[:, :3] - pr, axis=1) < 0.13)
                    & ~used
                    & (R[:, 1] > R[ch[-1], 1] + 0.1)
                    & (abs(R[:, 5] - R[i, 5]) < 0.2)
                )
                if not len(g):
                    break
                ch.append(g[np.argmin(np.linalg.norm(R[g, :3] - pr, axis=1))])
                s = (R[ch[-1], :3] - R[ch[0], :3]) / (len(ch) - 1)
            if len(ch) >= 5 and open_frame(V, F, R[ch]):
                used[ch] = True
                a, b = R[ch[0], :3], R[ch[-1], :3]
                out.append(
                    dict(
                        foot=(a - s / 2).round(2).tolist(),
                        head=(b + s / 2).round(2).tolist(),
                        rungs=len(ch),
                        width=round(float(R[ch, 5].mean()), 2),
                    )
                )
                break
    return out


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KITS = ROOT + "/assets/art/3d/environments/"
TABLE = ROOT + "/tools/godot/access_audit/ladders.json"


def used():
    """I pezzi che le sette terre mettono davvero: nomi citati nei dati dei livelli."""
    names = set()
    for path in glob.glob(ROOT + "/src/levels/**/*.json", recursive=True):
        names |= set(re.findall(r'"(?:kit|piece)": ?"(\w+)"', open(path).read()))
    return names


def read(path):
    raw = open(path, "rb").read()
    if raw[:4] != b"glTF":
        sys.exit(f"{path} non e' un .glb: scaricare i file LFS")
    return ladders(*load(path)), hashlib.sha256(raw).hexdigest()


if __name__ == "__main__":
    wanted = set(sys.argv[1:]) or used()
    paths = {os.path.basename(p)[:-4]: p for p in glob.glob(KITS + "*/*/*.glb")}
    paths = {n: paths[n] for n in sorted(wanted) if n in paths}
    with multiprocessing.get_context("fork").Pool() as pool:
        found = dict(zip(paths, pool.map(read, paths.values(), 8)))
    table = {
        n: {"file": os.path.relpath(paths[n], ROOT), "sha": sha, "ladders": rows}
        for n, (rows, sha) in found.items()
        if rows
    }
    if len(sys.argv) > 1:
        print(json.dumps(table, indent=1))
    else:
        rows = ",\n".join(f"  {json.dumps(n)}: {json.dumps(t)}" for n, t in table.items())
        open(TABLE, "w").write("{\n" + rows + "\n}\n")
        print(f"{len(paths)} pezzi letti, {len(table)} con scale")
