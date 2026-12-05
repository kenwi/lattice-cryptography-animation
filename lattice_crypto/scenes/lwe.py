import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    NumberLine,
    RIGHT,
    Scene,
    Text,
    Transform,
    UP,
    VGroup,
    Write,
)

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lattice_crypto.lattice_math import (
    A,
    ERROR,
    Q,
    R,
    SECRET,
    decrypt_remainder,
    encrypt,
    half_modulus,
    noise_dot_randomness,
    noisy_exact_solution,
    public_b,
)
from lattice_crypto.theme import (
    BG,
    ERROR as ERROR_COLOR,
    HOLD,
    HOLD_LONG,
    INK,
    MUTED,
    PUBLIC,
    SECRET as SECRET_COLOR,
    caption,
    column_vector,
    equation_row,
    fit_center,
    linear_polynomial,
    matrix_block,
    title_text,
)


def _noise_sign(value: int) -> str:
    if value > 0:
        return f"+ {value}"
    return f"- {abs(value)}"


def _equation(row, rhs, extra=None, extra_color=INK) -> VGroup:
    parts = [
        (linear_polynomial(row), INK),
        ("=", INK),
        (str(int(rhs)), PUBLIC),
    ]
    if extra is not None:
        parts.append((extra, extra_color))
    return equation_row(parts, font_size=36)


def _stack(*rows, buff=0.28) -> VGroup:
    group = VGroup(*rows)
    group.arrange(DOWN, buff=buff, aligned_edge=LEFT)
    return fit_center(group)


def _decision_line(remainder: int) -> VGroup:
    line = NumberLine(
        x_range=[0, Q, 1],
        length=10,
        include_ticks=False,
        include_numbers=False,
        include_tip=False,
        color=INK,
    )
    marks = VGroup()
    for value, label in ((0, "0"), (half_modulus(), "q/2"), (Q, "q")):
        point = line.n2p(value)
        tick = Line(point + DOWN * 0.14, point + UP * 0.14, color=INK, stroke_width=3)
        tag = Text(label, font_size=26, color=INK).next_to(tick, DOWN, buff=0.12)
        marks.add(VGroup(tick, tag))
    dot = Dot(line.n2p(remainder), color=SECRET_COLOR, radius=0.09)
    value_tag = Text(str(remainder), font_size=26, color=SECRET_COLOR).next_to(dot, UP, buff=0.12)
    group = VGroup(line, marks, dot, value_tag)
    return group


class LearningWithErrors(Scene):
    def construct(self):
        self.camera.background_color = BG
        heading = title_text("Learning With Errors")
        note = caption("Without noise, ordinary elimination recovers the secret.")
        self.play(Write(heading), FadeIn(note), run_time=1.4)
        self.wait(HOLD)

        clean_rhs = A[:2] @ SECRET
        body = _stack(
            _equation(A[0], clean_rhs[0]),
            _equation(A[1], clean_rhs[1]),
        )
        self.play(
            FadeIn(body),
            Transform(note, caption("Two equations, two unknowns. Every product here is exact.")),
            run_time=1.2,
        )
        self.wait(HOLD)

        mult = int(A[1, 1] // A[0, 1])
        scaled = mult * A[0]
        scaled_rhs = mult * int(clean_rhs[0])
        eliminated = _stack(
            Text(f"Multiply the first equation by {mult}.", font_size=26, color=MUTED),
            _equation(scaled, scaled_rhs),
            _equation(A[1], clean_rhs[1]),
        )
        self.play(Transform(body, eliminated), run_time=1.2)
        self.wait(HOLD)

        x_coef = int(scaled[0] - A[1, 0])
        x_rhs = scaled_rhs - int(clean_rhs[1])
        solved_x = _stack(
            equation_row(
                [
                    (f"{x_coef}x", INK),
                    ("=", INK),
                    (str(x_rhs), INK),
                ],
                font_size=40,
            ),
            equation_row(
                [
                    ("x", SECRET_COLOR),
                    ("=", SECRET_COLOR),
                    (str(x_rhs // x_coef), SECRET_COLOR),
                ],
                font_size=40,
            ),
        )
        self.play(
            Transform(body, solved_x),
            Transform(note, caption("Subtract the two equations. The y terms cancel, and x falls out.")),
            run_time=1.2,
        )
        self.wait(HOLD)

        secret_line = _stack(
            equation_row(
                [
                    (f"{int(A[0, 0])}({int(SECRET[0])}) + y", INK),
                    ("=", INK),
                    (str(int(clean_rhs[0])), PUBLIC),
                ],
                font_size=40,
            ),
            equation_row(
                [
                    ("(x, y)", SECRET_COLOR),
                    ("=", SECRET_COLOR),
                    (f"({int(SECRET[0])}, {int(SECRET[1])})", SECRET_COLOR),
                ],
                font_size=40,
            ),
        )
        self.play(
            Transform(body, secret_line),
            Transform(note, caption("Put x back into the first equation. The secret is (1, 2).")),
            run_time=1.2,
        )
        self.wait(HOLD)

        noisy = _stack(
            _equation(A[0], clean_rhs[0], _noise_sign(int(ERROR[0])), ERROR_COLOR),
            _equation(A[1], clean_rhs[1], _noise_sign(int(ERROR[1])), ERROR_COLOR),
            Text(
                f"({int(SECRET[0])}, {int(SECRET[1])}) still gives "
                f"{int(clean_rhs[0])} and {int(clean_rhs[1])}.",
                font_size=28,
                color=MUTED,
            ),
        )
        self.play(
            Transform(body, noisy),
            Transform(
                note,
                caption("Add a shift of +1 and -1. The true secret no longer fits either equation."),
            ),
            run_time=1.2,
        )
        self.wait(HOLD)

        (x_num, x_den), (y_num, y_den) = noisy_exact_solution()
        fraction = _stack(
            equation_row(
                [
                    ("(x, y)", INK),
                    ("=", INK),
                    (f"({x_num}/{x_den}, {y_num}/{y_den})", ERROR_COLOR),
                ],
                font_size=42,
            ),
            Text("Elimination still runs. It no longer returns (1, 2).", font_size=28, color=MUTED),
        )
        self.play(
            Transform(body, fraction),
            Transform(
                note,
                caption("The exact solution is now a fraction. The noise is what hides the secret."),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)

        b = public_b()
        matrices = VGroup(
            column_vector(b, PUBLIC, font_size=28),
            Text("=", font_size=34, color=INK),
            matrix_block(A, PUBLIC, font_size=28),
            column_vector(SECRET, SECRET_COLOR, font_size=28),
            Text("+", font_size=34, color=INK),
            column_vector(ERROR, ERROR_COLOR, font_size=28),
        ).arrange(RIGHT, buff=0.18)
        key = equation_row(
            [
                ("b, A public", PUBLIC),
                ("s secret", SECRET_COLOR),
                ("e noise", ERROR_COLOR),
                ("mod 37", INK),
            ],
            font_size=24,
            buff=0.35,
        )
        toy = Text(
            "Toy numbers. Real LWE uses hundreds of dimensions. The pattern is the same.",
            font_size=24,
            color=MUTED,
        )
        public_key = _stack(key, matrices, toy, buff=0.35)
        self.play(
            Transform(body, public_key),
            Transform(
                note,
                caption(
                    "Alice publishes A and b. Finding s is Learning With Errors,\n"
                    "believed as hard as worst-case lattice problems."
                ),
            ),
        )
        self.wait(HOLD_LONG)
        self.play(
            Transform(
                note,
                caption(
                    "Each row is one product of the secret, shifted by a small error,\n"
                    "then wrapped modulo 37."
                ),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)

        u, v_one = encrypt(1)
        dot_br = int(np.dot(b, R))
        half = half_modulus()
        raw_one = dot_br + half
        s_dot_u = int(np.dot(SECRET, u))
        encrypt_one = _stack(
            equation_row(
                [("bit m", INK), ("=", INK), ("1", SECRET_COLOR)],
                font_size=32,
            ),
            equation_row(
                [
                    ("r", INK),
                    ("=", INK),
                    (f"({int(R[0])}, {int(R[1])}, {int(R[2])})", INK),
                ],
                font_size=32,
            ),
            equation_row(
                [
                    ("u = A^T r", PUBLIC),
                    ("=", PUBLIC),
                    (f"({int(u[0])}, {int(u[1])})", PUBLIC),
                ],
                font_size=32,
            ),
            equation_row(
                [
                    ("v", PUBLIC),
                    ("=", INK),
                    ("b·r + m·⌊q/2⌋", INK),
                    ("=", INK),
                    (f"{dot_br} + {half}", INK),
                    ("=", INK),
                    (f"{raw_one} ≡ {v_one}", PUBLIC),
                    ("(mod 37)", MUTED),
                ],
                font_size=30,
            ),
        )
        self.play(
            Transform(body, encrypt_one),
            Transform(
                note,
                caption("Bob hides the bit near 0 or near q/2, then mixes the rows with a small r."),
            ),
            run_time=1.2,
        )
        self.wait(7.0)
        self.play(
            Transform(
                note,
                caption(
                    f"{raw_one} and {v_one} are the same mod 37, because {raw_one} - 37 = {v_one}.\n"
                    "The published ciphertext keeps the wrapped value."
                ),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)

        remainder_one = decrypt_remainder(u, v_one)
        noise_r = noise_dot_randomness()
        decrypt_one = _stack(
            equation_row(
                [
                    ("v - s·u", SECRET_COLOR),
                    ("=", INK),
                    (f"{v_one} - {s_dot_u}", INK),
                    ("≡", INK),
                    (str(remainder_one), SECRET_COLOR),
                    ("(mod 37)", MUTED),
                ],
                font_size=32,
            ),
            equation_row(
                [
                    ("e·r + ⌊q/2⌋", ERROR_COLOR),
                    ("=", INK),
                    (f"{noise_r} + {half}", INK),
                    ("=", INK),
                    (str(remainder_one), SECRET_COLOR),
                ],
                font_size=32,
            ),
            _decision_line(remainder_one),
            Text(
                f"{remainder_one} sits nearer q/2 than 0, so the bit is 1.",
                font_size=28,
                color=INK,
            ),
            buff=0.32,
        )
        self.play(
            Transform(body, decrypt_one),
            Transform(
                note,
                caption("Alice subtracts s·u. What remains is the bit, plus the small product e·r."),
            ),
            run_time=1.2,
        )
        self.wait(7.0)
        self.play(
            Transform(
                note,
                caption(
                    "The secret terms cancel. What is left is e·r added to the bit.\n"
                    "Both e and r are small, so their product is small too."
                ),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)

        _, v_zero = encrypt(0)
        remainder_zero = decrypt_remainder(u, v_zero)
        decrypt_zero = _stack(
            equation_row(
                [
                    ("bit m", INK),
                    ("=", INK),
                    ("0", SECRET_COLOR),
                    ("so v = b·r", INK),
                    ("=", INK),
                    (str(v_zero), PUBLIC),
                ],
                font_size=32,
            ),
            equation_row(
                [
                    ("v - s·u", SECRET_COLOR),
                    ("=", INK),
                    (f"{v_zero} - {s_dot_u}", INK),
                    ("=", INK),
                    (str(remainder_zero), SECRET_COLOR),
                ],
                font_size=32,
            ),
            _decision_line(remainder_zero),
            Text(
                f"{remainder_zero} sits nearer 0 than q/2, so the bit is 0.",
                font_size=28,
                color=INK,
            ),
            buff=0.32,
        )
        self.play(
            Transform(body, decrypt_zero),
            Transform(note, caption("The same subtraction with bit 0 leaves a remainder near 0.")),
            run_time=1.2,
        )
        self.wait(7.0)
        boundary = Q // 4
        self.play(
            Transform(
                note,
                caption(
                    f"The boundary between the two bits sits near {boundary}.\n"
                    f"e·r is only {noise_r}, so this noise cannot flip the bit."
                ),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)
        self.play(
            Transform(
                note,
                caption(
                    "b is a lattice point plus small noise, like the off-lattice target.\n"
                    "Only s pulls that noise back off the bit."
                ),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)

        summary = None
        recap = (
            (
                "The grid",
                "A lattice is every whole-number combination of a few arrows.\n"
                "Many bases describe the same points. Some are short, and some are long.",
            ),
            (
                "The hard part",
                "With a short basis, the nearest lattice point is obvious.\n"
                "With a long basis, the same rounding lands far away.",
            ),
            (
                "The public key",
                "Learning With Errors publishes those combinations plus a little noise.\n"
                "The noise hides the secret. Removing it is a lattice problem.",
            ),
            (
                "The encrypted bit",
                "A bit is hidden near 0 or near q/2.\n"
                "The secret cancels the public part and leaves the bit readable.",
            ),
        )
        for index, (label, sentence) in enumerate(recap):
            card = VGroup(
                Text(label, font_size=34, color=SECRET_COLOR),
                Text(sentence, font_size=30, color=INK, line_spacing=0.95),
            ).arrange(DOWN, buff=0.4)
            if card.width > 12:
                card.scale(12 / card.width)
            if index == 0:
                self.play(
                    FadeOut(body),
                    FadeOut(note),
                    Transform(heading, title_text("The whole picture")),
                    FadeIn(card),
                    run_time=1.2,
                )
            else:
                self.play(FadeOut(summary), FadeIn(card), run_time=0.8)
            summary = card
            self.wait(HOLD_LONG)

        closing = Text(
            "Public data is a lattice point plus small noise.\n"
            "Only the private key pulls that noise back off the message.",
            font_size=32,
            color=INK,
            line_spacing=1.0,
        )
        self.play(FadeOut(summary), FadeIn(closing), run_time=1.0)
        self.wait(7.0)
