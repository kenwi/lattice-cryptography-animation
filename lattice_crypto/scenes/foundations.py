import sys
from pathlib import Path

import numpy as np
from manim import (
    Create,
    Dot,
    FadeIn,
    FadeOut,
    ORIGIN,
    Scene,
    Text,
    Transform,
    VGroup,
    Write,
)

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lattice_crypto.lattice_math import GOOD_BASIS, bad_basis
from lattice_crypto.theme import (
    BAD,
    BG,
    GOOD,
    SECRET,
    basis_arrows,
    basis_labels,
    caption,
    combination_label,
    integer_plane,
    lattice_dots,
    title_text,
    xyz,
)

GOOD_OFFSETS = (np.array([0.46, -0.02, 0.0]), np.array([-0.08, 0.38, 0.0]))
BAD_OFFSETS = (np.array([-0.5, 0.0, 0.0]), np.array([0.9, -0.55, 0.0]))
FORMULA_HOME = np.array([-5.2, 1.7, 0.0])
STEPS = ((1, 0), (0, 1), (1, 1), (2, -1), (1, -1))


class LatticeBasics(Scene):
    def construct(self):
        self.camera.background_color = BG
        heading = title_text("A lattice is integer combinations")
        plane = integer_plane()
        note = caption("The faint grid is every point with whole-number coordinates.")
        self.play(Write(heading), FadeIn(plane), FadeIn(note))
        self.wait(0.5)

        arrows = basis_arrows(GOOD_BASIS, GOOD)
        labels = basis_labels(GOOD_BASIS, GOOD, GOOD_OFFSETS)
        self.play(
            Create(arrows),
            FadeIn(labels),
            Transform(
                note,
                caption("Two arrows from the origin. Whole-number mixes of them form a lattice."),
            ),
        )

        formula = Text(combination_label(*STEPS[0]), font_size=32, color=SECRET).move_to(FORMULA_HOME)
        highlighted = VGroup()
        for index, (a, b) in enumerate(STEPS):
            point = GOOD_BASIS @ np.array([a, b], dtype=int)
            dot = Dot(xyz(point), radius=0.075, color=SECRET)
            dot.set_z_index(4)
            updated = Text(combination_label(a, b), font_size=32, color=SECRET).move_to(FORMULA_HOME)
            if index == 0:
                self.play(FadeIn(formula), FadeIn(dot, scale=1.4), run_time=0.55)
            else:
                self.play(FadeOut(formula), FadeIn(updated), FadeIn(dot, scale=1.4), run_time=0.45)
                formula = updated
            highlighted.add(dot)
        self.wait(0.3)

        dots = lattice_dots(3)
        self.play(
            FadeOut(highlighted),
            FadeIn(dots),
            FadeOut(formula),
            Transform(
                note,
                caption("Every lit point is a whole-number combination of those arrows."),
            ),
            run_time=1.2,
        )
        self.wait(0.4)

        bad = bad_basis()
        self.play(
            arrows[0].animate.put_start_and_end_on(ORIGIN, xyz(bad[:, 0])).set_color(BAD),
            arrows[1].animate.put_start_and_end_on(ORIGIN, xyz(bad[:, 1])).set_color(BAD),
            labels[0].animate.move_to(xyz(bad[:, 0]) + BAD_OFFSETS[0]).set_color(BAD),
            labels[1].animate.move_to(xyz(bad[:, 1]) + BAD_OFFSETS[1]).set_color(BAD),
            Transform(
                note,
                caption("Another basis reaches the same points, with much longer arrows."),
            ),
            run_time=2.4,
        )
        self.wait(1.4)
