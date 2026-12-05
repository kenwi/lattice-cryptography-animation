import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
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

from lattice_crypto.lattice_math import CHANGE_OF_BASIS, GOOD_BASIS, bad_basis
from lattice_crypto.theme import (
    BAD,
    BG,
    GOOD,
    HOLD,
    HOLD_LONG,
    INK,
    SECRET,
    basis_arrows,
    basis_labels,
    caption,
    integer_plane,
    lattice_dots,
    title_text,
    xyz,
)

GOOD_OFFSETS = (np.array([0.46, -0.02, 0.0]), np.array([-0.08, 0.38, 0.0]))
BAD_OFFSETS = (np.array([-0.5, 0.0, 0.0]), np.array([0.9, -0.55, 0.0]))
FORMULA_HOME = np.array([-5.2, 1.7, 0.0])
STEPS = ((1, 0), (0, 1), (1, 1), (2, -1), (1, -1))


def _step_label(a: int, b: int) -> Text:
    point = GOOD_BASIS @ np.array([a, b], dtype=int)
    return Text(
        f"a = {a},    b = {b}\npoint = ({int(point[0])}, {int(point[1])})",
        font_size=30,
        color=SECRET,
        line_spacing=0.9,
    )


class LatticeBasics(Scene):
    def construct(self):
        self.camera.background_color = BG
        heading = title_text("Lattice-based cryptography")
        note = caption("A secret is hidden inside a grid of points.")
        self.play(Write(heading), FadeIn(note), run_time=1.4)
        self.wait(HOLD)

        intro = VGroup(
            Text("The public key is a grid point, shifted by a little noise.", font_size=32, color=INK),
            Text("The private key is a short description of that grid.", font_size=32, color=INK),
            Text("It finds the original point again. Without it, the search is hard.", font_size=32, color=INK),
        ).arrange(DOWN, buff=0.32)
        if intro.width > 12:
            intro.scale(12 / intro.width)
        self.play(
            FadeIn(intro),
            Transform(
                note,
                caption("This film builds that picture: the grid, the hard search, then one encrypted bit."),
            ),
            run_time=1.3,
        )
        self.wait(HOLD_LONG)

        plane = integer_plane()
        self.play(
            FadeOut(intro),
            FadeIn(plane),
            Transform(heading, title_text("A lattice is integer combinations")),
            Transform(note, caption("The faint grid is every point with whole-number coordinates.")),
            run_time=1.4,
        )
        self.wait(HOLD)

        arrows = basis_arrows(GOOD_BASIS, GOOD)
        labels = basis_labels(GOOD_BASIS, GOOD, GOOD_OFFSETS)
        self.play(
            Create(arrows),
            FadeIn(labels),
            Transform(
                note,
                caption("Two arrows from the origin. Whole-number mixes of them form a lattice."),
            ),
            run_time=1.6,
        )
        self.wait(HOLD)

        formula = _step_label(*STEPS[0]).move_to(FORMULA_HOME)
        highlighted = VGroup()
        for index, (a, b) in enumerate(STEPS):
            point = GOOD_BASIS @ np.array([a, b], dtype=int)
            dot = Dot(xyz(point), radius=0.075, color=SECRET)
            dot.set_z_index(4)
            updated = _step_label(a, b).move_to(FORMULA_HOME)
            if index == 0:
                self.play(FadeIn(formula), FadeIn(dot, scale=1.4), run_time=0.6)
            else:
                self.play(FadeOut(formula), FadeIn(updated), FadeIn(dot, scale=1.4), run_time=0.55)
                formula = updated
            highlighted.add(dot)
            self.wait(1.8)

        dots = lattice_dots(3)
        self.play(
            FadeOut(highlighted),
            FadeIn(dots),
            FadeOut(formula),
            Transform(
                note,
                caption("Every lit point is a whole-number combination of those arrows."),
            ),
            run_time=1.6,
        )
        self.wait(HOLD)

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
            run_time=3.2,
        )
        self.wait(HOLD)

        mix = CHANGE_OF_BASIS[:, 0]
        short_one = GOOD_BASIS[:, 0]
        short_two = GOOD_BASIS[:, 1]
        long_one = bad[:, 0]
        mix_label = Text(
            f"{int(mix[0])}·({int(short_one[0])}, {int(short_one[1])})"
            f" + {int(mix[1])}·({int(short_two[0])}, {int(short_two[1])})\n"
            f"= ({int(long_one[0])}, {int(long_one[1])})",
            font_size=28,
            color=BAD,
            line_spacing=0.9,
        ).move_to(FORMULA_HOME)
        self.play(
            FadeIn(mix_label),
            Transform(
                note,
                caption(
                    "The long arrows are lattice points too.\n"
                    "Each one is a whole-number mix of the short arrows."
                ),
            ),
            run_time=1.4,
        )
        self.wait(HOLD_LONG)
