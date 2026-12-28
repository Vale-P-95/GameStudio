"""Lettura di un file BVH e cinematica diretta in numpy (matrici del mondo, Y in alto, unita' del file)."""

import numpy as np


def leggi(percorso):
    """Restituisce nomi, padri, scostamenti, canali, durata del fotogramma e valori."""
    nomi, padri, scostamenti, canali, pila = [], [], [], [], []
    righe = open(percorso, errors="replace").read().split("\n")
    i = 0
    while "MOTION" not in righe[i]:
        t = righe[i].split()
        if t:
            if t[0] in ("ROOT", "JOINT"):
                nomi.append(t[1])
                padri.append(pila[-1] if pila else -1)
                corrente = len(nomi) - 1
            elif t[0] == "End":
                nomi.append(nomi[pila[-1]] + "_fine")
                padri.append(pila[-1])
                corrente = len(nomi) - 1
                canali.append([])
            elif t[0] == "{":
                pila.append(corrente)
            elif t[0] == "}":
                pila.pop()
            elif t[0] == "OFFSET":
                scostamenti.append([float(x) for x in t[1:4]])
            elif t[0] == "CHANNELS":
                canali.append(t[2:])
        i += 1
    dt = float(righe[i + 2].split()[-1])
    valori = np.array([[float(x) for x in r.split()] for r in righe[i + 3:] if r.strip()])
    return nomi, padri, np.array(scostamenti), canali, dt, valori


def _giro(asse, gradi):
    a = np.radians(gradi)
    c, s = np.cos(a), np.sin(a)
    m = np.zeros((len(a), 3, 3))
    m[:] = np.eye(3)
    j, k = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[asse]
    m[:, j, j] = m[:, k, k] = c
    m[:, j, k], m[:, k, j] = -s, s
    return m


def cinematica(percorso):
    """Rotazioni (T, ossa, 3, 3) e posizioni (T, ossa, 3) nel mondo."""
    nomi, padri, scostamenti, canali, dt, valori = leggi(percorso)
    t, q = len(valori), 0
    rot, pos = np.zeros((t, len(nomi), 3, 3)), np.zeros((t, len(nomi), 3))
    for j, padre in enumerate(padri):
        locale = np.repeat(np.eye(3)[None], t, 0)
        posto = np.repeat(scostamenti[j][None], t, 0)
        for c in canali[j]:
            if "position" in c:
                posto[:, "XYZ".index(c[0])] = valori[:, q]
            else:
                locale = locale @ _giro(c[0], valori[:, q])
            q += 1
        if padre < 0:
            rot[:, j], pos[:, j] = locale, posto
        else:
            rot[:, j] = rot[:, padre] @ locale
            pos[:, j] = pos[:, padre] + np.einsum("tij,tj->ti", rot[:, padre], posto)
    return nomi, dt, rot, pos
