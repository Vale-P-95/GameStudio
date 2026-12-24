"""Small rotation helpers shared by the solver and the constraints."""
import numpy as np
from scipy.spatial.transform import Rotation


def slerp(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    """Rotation matrix a part k of the way to b."""
    step = Rotation.from_matrix(a.T @ b).as_rotvec()
    return a @ Rotation.from_rotvec(step * k).as_matrix()
