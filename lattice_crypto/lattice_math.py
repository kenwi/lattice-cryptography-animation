"""Lattice bases, Babai rounding, and the toy Learning With Errors numbers.

Basis matrices are stored with basis vectors as columns.
"""

import numpy as np

# Short, equal, and perpendicular. Their integer combinations are the lattice.
GOOD_BASIS = np.array(
    [
        [2, -1],
        [1, 2],
    ],
    dtype=int,
)

# det = -1, so this change of basis hits exactly the same points.
CHANGE_OF_BASIS = np.array(
    [
        [5, 2],
        [3, 1],
    ],
    dtype=int,
)

CHANGE_OF_BASIS_INVERSE = np.array(
    [
        [-1, 2],
        [3, -5],
    ],
    dtype=int,
)

# Off the lattice, one unit below the lattice point (-1, 2).
CVP_TARGET = np.array([-1, 1], dtype=int)

Q = 37
SECRET = np.array([1, 2], dtype=int)
A = np.array(
    [
        [3, 1],
        [5, 4],
        [2, 6],
    ],
    dtype=int,
)
ERROR = np.array([1, -1, 1], dtype=int)
R = np.array([1, 0, 1], dtype=int)


def bad_basis() -> np.ndarray:
    return GOOD_BASIS @ CHANGE_OF_BASIS


def babai(basis: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Round target coordinates in this basis. Returns point, coefficients, raw coordinates."""
    basis_i = np.asarray(basis, dtype=int)
    coords = np.linalg.solve(basis_i.astype(float), np.asarray(target, dtype=float))
    rounded = np.rint(coords).astype(int)
    point = basis_i @ rounded
    return point, rounded, coords


def nearest_lattice_point(target: np.ndarray, coeff_range: int = 6) -> np.ndarray:
    target_f = np.asarray(target, dtype=float)
    best = None
    best_distance = None
    for a in range(-coeff_range, coeff_range + 1):
        for b in range(-coeff_range, coeff_range + 1):
            point = GOOD_BASIS @ np.array([a, b], dtype=int)
            delta = point.astype(float) - target_f
            distance = float(delta @ delta)
            if best_distance is None or distance < best_distance:
                best_distance = distance
                best = point
    return best


def public_b() -> np.ndarray:
    return (A @ SECRET + ERROR) % Q


def half_modulus() -> int:
    return Q // 2


def encrypt(bit: int) -> tuple[np.ndarray, int]:
    """Regev encryption of one bit. Returns (u, v) mod q."""
    u = (A.T @ R) % Q
    raw = int(np.dot(public_b(), R) + int(bit) * half_modulus())
    return u.astype(int), raw % Q


def decrypt_remainder(u: np.ndarray, v: int) -> int:
    return int((int(v) - int(np.dot(SECRET, u))) % Q)


def circular_distance(left: int, right: int, modulus: int = Q) -> int:
    gap = abs(int(left) - int(right)) % modulus
    return min(gap, modulus - gap)


def closer_bit(remainder: int) -> int:
    """0 when remainder is nearer 0, 1 when it is nearer q/2."""
    to_zero = circular_distance(remainder, 0)
    to_half = circular_distance(remainder, half_modulus())
    if to_zero == to_half:
        raise ValueError(f"remainder {remainder} is on the decision boundary")
    return 0 if to_zero < to_half else 1


def noise_dot_randomness() -> int:
    return int(np.dot(ERROR, R))


def noisy_exact_solution() -> tuple[tuple[int, int], tuple[int, int]]:
    """Exact solution of the first two noisy equations, as unreduced fractions.

    Returns ((x numerator, x denominator), (y numerator, y denominator)).
    """
    rhs = public_b()[:2]
    mult = int(A[1, 1] // A[0, 1])
    x_coef = mult * int(A[0, 0]) - int(A[1, 0])
    x_rhs = mult * int(rhs[0]) - int(rhs[1])
    y_num = int(rhs[0]) * x_coef - int(A[0, 0]) * x_rhs
    y_den = int(A[0, 1]) * x_coef
    return (x_rhs, x_coef), (y_num, y_den)
