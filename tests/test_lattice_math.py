import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lattice_crypto.lattice_math import (
    A,
    CHANGE_OF_BASIS,
    CHANGE_OF_BASIS_INVERSE,
    CVP_TARGET,
    ERROR,
    GOOD_BASIS,
    Q,
    R,
    SECRET,
    babai,
    bad_basis,
    closer_bit,
    decrypt_remainder,
    encrypt,
    half_modulus,
    nearest_lattice_point,
    noise_dot_randomness,
    noisy_exact_solution,
    public_b,
)


def test_bad_basis_is_the_planned_unimodular_change():
    np.testing.assert_array_equal(bad_basis(), np.array([[7, 3], [11, 4]]))
    assert int(round(np.linalg.det(CHANGE_OF_BASIS))) == -1
    np.testing.assert_array_equal(
        CHANGE_OF_BASIS @ CHANGE_OF_BASIS_INVERSE,
        np.eye(2, dtype=int),
    )


def test_bad_basis_spans_the_same_lattice():
    bad = bad_basis()
    for a in range(-3, 4):
        for b in range(-3, 4):
            coeffs = np.array([a, b], dtype=int)
            np.testing.assert_array_equal(
                bad @ coeffs,
                GOOD_BASIS @ (CHANGE_OF_BASIS @ coeffs),
            )
            np.testing.assert_array_equal(
                GOOD_BASIS @ coeffs,
                bad @ (CHANGE_OF_BASIS_INVERSE @ coeffs),
            )


def test_good_basis_vectors_are_orthogonal_and_shortest():
    first = GOOD_BASIS[:, 0]
    second = GOOD_BASIS[:, 1]
    assert int(first @ second) == 0
    assert int(first @ first) == 5
    assert int(second @ second) == 5

    winners = []
    best = None
    for a in range(-4, 5):
        for b in range(-4, 5):
            if a == 0 and b == 0:
                continue
            point = GOOD_BASIS @ np.array([a, b], dtype=int)
            length_squared = int(point @ point)
            if best is None or length_squared < best:
                best = length_squared
                winners = [(a, b)]
            elif length_squared == best:
                winners.append((a, b))
    assert best == 5
    assert set(winners) == {(1, 0), (-1, 0), (0, 1), (0, -1)}


def test_babai_on_the_short_basis_hits_and_the_long_basis_misses():
    nearest = nearest_lattice_point(CVP_TARGET)
    np.testing.assert_array_equal(nearest, np.array([-1, 2]))

    good_point, good_rounded, good_coords = babai(GOOD_BASIS, CVP_TARGET)
    np.testing.assert_array_equal(good_point, nearest)
    np.testing.assert_array_equal(good_rounded, np.array([0, 1]))
    assert abs(good_coords[0] + 0.2) < 1e-9
    assert abs(good_coords[1] - 0.6) < 1e-9

    bad_point, bad_rounded, bad_coords = babai(bad_basis(), CVP_TARGET)
    np.testing.assert_array_equal(bad_point, np.array([-5, -5]))
    np.testing.assert_array_equal(bad_rounded, np.array([1, -4]))
    assert abs(bad_coords[0] - 1.4) < 1e-9
    assert abs(bad_coords[1] + 3.6) < 1e-9
    assert not np.array_equal(bad_point, nearest)


def test_lwe_public_vector_and_both_bits():
    np.testing.assert_array_equal(public_b(), np.array([6, 12, 15]))
    np.testing.assert_array_equal((A @ SECRET) % Q, np.array([5, 13, 14]))
    assert half_modulus() == 18
    assert noise_dot_randomness() == 2

    u, v = encrypt(1)
    np.testing.assert_array_equal(u, np.array([5, 7]))
    assert v == 2
    assert decrypt_remainder(u, v) == 20
    assert closer_bit(20) == 1
    assert decrypt_remainder(u, v) == (noise_dot_randomness() + half_modulus()) % Q

    u0, v0 = encrypt(0)
    np.testing.assert_array_equal(u0, u)
    assert v0 == 21
    assert decrypt_remainder(u0, v0) == 2
    assert closer_bit(2) == 0

    mult = int(A[1, 1] // A[0, 1])
    assert mult == 4
    x_coef = mult * int(A[0, 0]) - int(A[1, 0])
    x_rhs = mult * int(A[0] @ SECRET) - int(A[1] @ SECRET)
    assert (x_coef, x_rhs) == (7, 7)
    assert x_rhs // x_coef == int(SECRET[0])


def test_noisy_equations_solve_to_a_fraction():
    (x_num, x_den), (y_num, y_den) = noisy_exact_solution()
    assert (x_num, x_den) == (12, 7)
    assert (y_num, y_den) == (6, 7)
