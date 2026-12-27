"""Small rotation helpers shared by the solver and the constraints."""
import numpy as np
from scipy.spatial.transform import Rotation


def slerp(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    """Rotation matrix a part k of the way to b."""
    step = Rotation.from_matrix(a.T @ b).as_rotvec()
    return a @ Rotation.from_rotvec(step * k).as_matrix()


def rate_limit(R: np.ndarray, step: float, order) -> None:
    """Walk [T,3,3] rotations `R` along `order` (frame indices), in place: no frame may be more
    than `step` radians from the one before it in that walk."""
    for a, b in zip(order, order[1:]):
        turn = Rotation.from_matrix(R[a].T @ R[b]).as_rotvec()
        size = np.linalg.norm(turn)
        if size > step:
            R[b] = R[a] @ Rotation.from_rotvec(turn * (step / size)).as_matrix()


def unwrapped(R: np.ndarray) -> np.ndarray:
    """[T,3] rotation vectors of [T,3,3] rotations, each the branch nearest the frame before, so
    that scaling them never jumps to the other way round."""
    out = Rotation.from_matrix(R).as_rotvec()
    for t in range(1, len(out)):
        size = np.linalg.norm(out[t])
        if size > 1e-9:
            options = out[t] * (1 + 2 * np.pi * np.array([-1.0, 0.0, 1.0]) / size)[:, None]
            out[t] = options[np.argmin(np.linalg.norm(options - out[t - 1], axis=1))]
    return out
