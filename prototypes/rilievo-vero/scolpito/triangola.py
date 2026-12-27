"""PROTOTYPE - NOT FOR PRODUCTION
Greedy insertion (Garland and Heckbert) in a constrained Delaunay triangulation, for a surface
S(s, t) in 3D sampled on a grid. Units of the plane = grid steps, so inner points are whole numbers
and the predicates are exact. Boundary edges have no twin (-1): flips never cross them."""
import heapq

import numpy as np
from numba import njit


@njit(cache=True)
def _add(st, a, b, c, ab, bc, ca, e):
    tri, hal, bout, ver, cnt, pend = st
    if e < 0:
        e = cnt[0] * 3
        cnt[0] += 1
    tri[e], tri[e + 1], tri[e + 2] = a, b, c
    for i, x in enumerate((ab, bc, ca)):
        hal[e + i] = x
        if x >= 0:
            hal[x] = e + i
        elif x == -1:
            bout[tri[e + i]] = e + i
    t = e // 3
    ver[t] += 1
    pend[cnt[1] % len(pend)] = t
    cnt[1] += 1
    return e


@njit(cache=True)
def _orient(P, a, b, c):
    return (P[b, 0] - P[a, 0]) * (P[c, 1] - P[a, 1]) - (P[b, 1] - P[a, 1]) * (P[c, 0] - P[a, 0])


@njit(cache=True)
def _in_circle(P, a, b, c, d):
    ax, ay = P[a, 0] - P[d, 0], P[a, 1] - P[d, 1]
    bx, by = P[b, 0] - P[d, 0], P[b, 1] - P[d, 1]
    cx, cy = P[c, 0] - P[d, 0], P[c, 1] - P[d, 1]
    aa, bb, cc = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
    det = ax * (by * cc - bb * cy) - ay * (bx * cc - bb * cx) + aa * (bx * cy - by * cx)
    return det > 1e-7 * (aa + bb + cc)


@njit(cache=True)
def _legalize(st, P, e0):
    tri, hal = st[0], st[1]
    stack = [e0]
    while stack:
        e = stack.pop()
        h = hal[e]
        if h < 0:
            continue
        b0, h0 = e - e % 3, h - h % 3
        en, ep = b0 + (e + 1) % 3, b0 + (e + 2) % 3
        hn, hp = h0 + (h + 1) % 3, h0 + (h + 2) % 3
        a, b, c, d = tri[e], tri[en], tri[ep], tri[hp]
        if not _in_circle(P, a, b, c, d):
            continue
        if _orient(P, c, a, d) <= 1e-9 or _orient(P, d, b, c) <= 1e-9:
            continue
        ca, bc, ad, db = hal[ep], hal[en], hal[hn], hal[hp]
        t0 = _add(st, c, a, d, ca, ad, -2, b0)
        t1 = _add(st, d, b, c, db, bc, t0 + 2, h0)
        stack.append(t0 + 1)
        stack.append(t1)


@njit(cache=True)
def _split_edge(st, P, p, e):
    tri, hal = st[0], st[1]
    b0 = e - e % 3
    en, ep = b0 + (e + 1) % 3, b0 + (e + 2) % 3
    a, b, c, bc, ca, h = tri[e], tri[en], tri[ep], hal[en], hal[ep], hal[e]
    if h < 0:
        t0 = _add(st, a, p, c, -1, -2, ca, b0)
        t1 = _add(st, p, b, c, -1, bc, t0 + 1, -1)
        _legalize(st, P, t0 + 2)
        _legalize(st, P, t1 + 1)
        return
    h0 = h - h % 3
    hn, hp = h0 + (h + 1) % 3, h0 + (h + 2) % 3
    d, ad, db = tri[hp], hal[hn], hal[hp]
    t0 = _add(st, a, p, c, -2, -2, ca, b0)
    t1 = _add(st, p, b, c, -2, bc, t0 + 1, -1)
    t2 = _add(st, b, p, d, t1, -2, db, h0)
    t3 = _add(st, p, a, d, t0, ad, t2 + 1, -1)
    # The first flips may move the later edges: legalise by looking the edge up again.
    for t in (t0 + 2, t1 + 1, t2 + 2, t3 + 1):
        if tri[t - t % 3 + (t + 2) % 3] == p:
            _legalize(st, P, t)


@njit(cache=True)
def _insert(st, P, p, t):
    tri, hal = st[0], st[1]
    e = t * 3
    a, b, c = tri[e], tri[e + 1], tri[e + 2]
    for i, (x, y) in enumerate(((a, b), (b, c), (c, a))):
        if _orient(P, x, y, p) <= 1e-9:
            _split_edge(st, P, p, e + i)
            return
    h0, h1, h2 = hal[e], hal[e + 1], hal[e + 2]
    t0 = _add(st, a, b, p, h0, -2, -2, e)
    t1 = _add(st, b, c, p, h1, -2, t0 + 1, -1)
    t2 = _add(st, c, a, p, h2, t0 + 2, t1 + 1, -1)
    _legalize(st, P, t0)
    if tri[t1 + 2] == p:
        _legalize(st, P, t1)
    if tri[t2 + 2] == p:
        _legalize(st, P, t2)


@njit(cache=True, fastmath=True)
def _candidate(tri, P, V, t, S, W, crest, ok, eps):
    """Worst grid node of triangle t: (score, x, y), score 0 when every node is within eps."""
    a, b, c = tri[3 * t], tri[3 * t + 1], tri[3 * t + 2]
    ax, ay, bx, by, cx, cy = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]
    area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    best, X, Y = 0.0, -1, -1
    if area <= 1e-9:
        return best, X, Y
    ny, nx = ok.shape
    y0, y1 = max(0, int(np.ceil(min(ay, by, cy)))), min(ny - 1, int(np.floor(max(ay, by, cy))))
    for y in range(y0, y1 + 1):
        lo, hi = -1e30, 1e30
        for px, py, qx, qy in ((ax, ay, bx, by), (bx, by, cx, cy), (cx, cy, ax, ay)):
            # inside: (q-p) x (r-p) >= 0
            g = -(qy - py)
            m = (qx - px) * (y - py) + (qy - py) * px
            if g > 0:
                lo = max(lo, -m / g)
            elif g < 0:
                hi = min(hi, -m / g)
            elif m < 0:
                hi = -1e30
        x0, x1 = max(0, int(np.ceil(lo - 1e-9))) if lo > -1e29 else 0, min(nx - 1, int(np.floor(hi + 1e-9))) if hi > -1e29 else -1
        for x in range(x0, x1 + 1):
            if not ok[y, x]:
                continue
            wb = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / area
            wc = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / area
            wa = 1.0 - wb - wc
            err = 0.0
            for k in range(3):
                err += (S[y, x, k] - wa * V[a, k] - wb * V[b, k] - wc * V[c, k]) * W[y, x, k]
            err = abs(err)
            if err > eps:
                score = err * crest[y, x]
                if score > best:
                    best, X, Y = score, x, y
    return best, X, Y


@njit(cache=True)
def refine(tri_in, hal_in, P, V, n, S, W, crest, ok, new_from, new_prev, eps, cap):
    """One level: first the new boundary points (new_from.. in order, each after vertex new_prev),
    then greedy insertion until every node is within eps. Returns triangles, twins, point count."""
    T = len(tri_in) // 3
    tri = np.zeros(cap * 6, np.int64)
    hal = np.full(cap * 6, -1, np.int64)
    tri[:3 * T] = tri_in
    hal[:3 * T] = hal_in
    bout = np.full(cap, -1, np.int64)
    ver = np.zeros(cap * 2, np.int64)
    pend = np.zeros(4096, np.int64)
    cnt = np.array([T, 0])
    st = (tri, hal, bout, ver, cnt, pend)
    for e in range(3 * T):
        if hal[e] == -1:
            bout[tri[e]] = e
    for i in range(len(new_prev)):
        _split_edge(st, P, new_from + i, bout[new_prev[i]])
    heap = [(0.0, 0, 0, 0, 0)]
    for t in range(cnt[0]):
        s, x, y = _candidate(tri, P, V, t, S, W, crest, ok, eps)
        if s > 0:
            heapq.heappush(heap, (-s, t, ver[t], x, y))
    while len(heap) > 0 and n < cap - 1:
        s, t, v, x, y = heapq.heappop(heap)
        if s == 0.0:
            continue
        if ver[t] != v:
            continue
        P[n, 0], P[n, 1] = x, y
        for k in range(3):
            V[n, k] = S[y, x, k]
        cnt[1] = 0
        _insert(st, P, n, t)
        n += 1
        for i in range(min(cnt[1], len(pend))):
            u = pend[i]
            fresh = True
            for j in range(i + 1, min(cnt[1], len(pend))):
                if pend[j] == u:
                    fresh = False
                    break
            if fresh:
                s2, x2, y2 = _candidate(tri, P, V, u, S, W, crest, ok, eps)
                if s2 > 0:
                    heapq.heappush(heap, (-s2, u, ver[u], x2, y2))
    return tri[:3 * cnt[0]].copy(), hal[:3 * cnt[0]].copy(), n


@njit(cache=True)
def twins(tri):
    """Half-edge twins of a triangle list, -1 on the boundary."""
    where = {(np.int64(-1), np.int64(-1)): np.int64(-1)}
    hal = np.full(len(tri), -1, np.int64)
    for e in range(len(tri)):
        where[(tri[e], tri[e - e % 3 + (e + 1) % 3])] = np.int64(e)
    for e in range(len(tri)):
        k = (tri[e - e % 3 + (e + 1) % 3], tri[e])
        if k in where:
            hal[e] = where[k]
    return hal


@njit(cache=True)
def importance(V):
    """Douglas-Peucker: for each point of a 3D line, the tolerance under which it is kept."""
    n = len(V)
    out = np.zeros(n)
    out[0] = out[n - 1] = 1e9
    stack = [(0, n - 1, 1e9)]
    while stack:
        a, b, top = stack.pop()
        if b - a < 2:
            continue
        d = V[b] - V[a]
        q = max((d * d).sum(), 1e-18)
        best, k = -1.0, a + 1
        for i in range(a + 1, b):
            r = V[i] - V[a]
            u = min(max((r * d).sum() / q, 0.0), 1.0)
            e = np.sqrt(((r - u * d) ** 2).sum())
            if e > best:
                best, k = e, i
        best = min(best, top)
        out[k] = best
        stack.append((a, k, best))
        stack.append((k, b, best))
    return out
