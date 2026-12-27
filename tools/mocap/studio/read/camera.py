"""A static camera fitted to 3D joints and their pixels (DLT)."""
from __future__ import annotations

import numpy as np


def fit(points: np.ndarray, pixels: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """[3,4] projection from [N,3] points to [N,2] pixels, weighted, normalised DLT."""
    keep = weight > 0.05
    p, q, w = points[keep], pixels[keep], weight[keep]
    if len(p) < 8:
        raise ValueError("too few visible joints to fit a camera")
    mp, sp = p.mean(0), np.sqrt(((p - p.mean(0)) ** 2).sum(1).mean()) + 1e-9
    mq, sq = q.mean(0), np.sqrt(((q - q.mean(0)) ** 2).sum(1).mean()) + 1e-9
    h = np.column_stack([(p - mp) / sp, np.ones(len(p))])
    u = (q - mq) / sq
    rows = np.zeros((len(p), 2, 12))
    rows[:, 0, 0:4], rows[:, 0, 8:12] = h, -u[:, :1] * h
    rows[:, 1, 4:8], rows[:, 1, 8:12] = h, -u[:, 1:] * h
    rows *= w[:, None, None]
    matrix = np.linalg.svd(rows.reshape(-1, 12), full_matrices=False)[2][-1].reshape(3, 4)
    to3 = np.eye(4) / sp
    to3[:3, 3], to3[3, 3] = -mp / sp, 1
    from2 = np.array([[sq, 0, mq[0]], [0, sq, mq[1]], [0, 0, 1.0]])
    return from2 @ matrix @ to3


def project(matrix: np.ndarray, points: np.ndarray) -> np.ndarray:
    """[...,2] pixels of [...,3] points."""
    h = points @ matrix[:, :3].T + matrix[:, 3]
    return h[..., :2] / h[..., 2:]


def robust_fit(points, pixels, weight, rounds: int = 3):
    """Fit, then lower the weight of far-off joints and fit again. Returns (matrix, errors px)."""
    points, pixels = points.reshape(-1, 3), pixels.reshape(-1, 2)
    w = weight.reshape(-1).astype(float)
    base = w.copy()
    for _ in range(rounds):
        matrix = fit(points, pixels, w)
        err = np.linalg.norm(project(matrix, points) - pixels, axis=1)
        scale = 2 * np.median(err[base > 0.5]) + 1e-6 if (base > 0.5).any() else 10.0
        w = base / (1 + (err / scale) ** 2)
    return matrix, err
