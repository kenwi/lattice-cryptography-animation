import sys
from pathlib import Path

import numpy as np
from manim import (
    Circle,
    Create,
    DOWN,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    ORIGIN,
    RIGHT,
    RoundedRectangle,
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

from lattice_crypto.lattice_math import CVP_TARGET, GOOD_BASIS, babai, bad_basis
from lattice_crypto.theme import (
    BAD,
    BG,
    GOOD,
    HOLD,
    HOLD_LONG,
    LATTICE,
    MUTED,
    TARGET,
    basis_arrows,
    basis_labels,
    caption,
    lattice_dots,
    title_text,
    xyz,
)

GOOD_OFFSETS = (np.array([0.46, -0.02, 0.0]), np.array([-0.08, 0.38, 0.0]))
BAD_OFFSETS = (np.array([-0.5, 0.0, 0.0]), np.array([0.9, -0.55, 0.0]))
ZOOM_SHIFT = np.array([4.55, 0.05, 0.0])
ZOOM = 3.9


def _panel(coords, rounded, point, color: str) -> Text:
    body = (
        f"coordinates  ({coords[0]:.1f}, {coords[1]:.1f})\n"
        f"rounded      ({int(rounded[0])}, {int(rounded[1])})\n"
        f"lands on     ({int(point[0])}, {int(point[1])})"
    )
    return Text(
        body,
        font="Liberation Mono",
        font_size=22,
        color=color,
        line_spacing=0.8,
    )


def _zoomed(math_point) -> np.ndarray:
    return (xyz(math_point) - xyz(CVP_TARGET)) * ZOOM + ZOOM_SHIFT


def _close_up(good_point, bad_point, include_miss: bool) -> VGroup:
    nearby = VGroup()
    for a in range(-4, 5):
        for b in range(-4, 5):
            point = GOOD_BASIS @ np.array([a, b], dtype=int)
            if np.linalg.norm(point.astype(float) - CVP_TARGET) > 1.7:
                continue
            nearby.add(Dot(_zoomed(point), radius=0.055, color=LATTICE))
    target = VGroup(
        Circle(radius=0.16, color=TARGET, stroke_width=2).move_to(_zoomed(CVP_TARGET)),
        Dot(_zoomed(CVP_TARGET), radius=0.07, color=TARGET),
    )
    target_label = Text("t", font_size=24, color=TARGET).next_to(target, LEFT, buff=0.08)
    hop = Line(_zoomed(CVP_TARGET), _zoomed(good_point), color=GOOD, stroke_width=5)
    hit = Dot(_zoomed(good_point), radius=0.07, color=GOOD)
    hit_label = Text("closest", font_size=22, color=GOOD).next_to(hit, RIGHT, buff=0.08)
    content = VGroup(nearby, hop, hit, hit_label, target, target_label)
    if include_miss:
        start = _zoomed(CVP_TARGET)
        direction = _zoomed(bad_point) - start
        direction = direction / np.linalg.norm(direction) * 1.35
        content.add(Line(start, start + direction, color=BAD, stroke_width=5))
    box = RoundedRectangle(
        width=3.35,
        height=3.15,
        corner_radius=0.12,
        color=MUTED,
        stroke_width=2,
    ).move_to(ZOOM_SHIFT)
    label = Text("close-up", font_size=22, color=MUTED).next_to(box, UP, buff=0.08)
    return VGroup(box, content, label)


class HardProblems(Scene):
    def construct(self):
        self.camera.background_color = BG
        heading = title_text("Shortest vector")
        dots = lattice_dots(3)
        arrows = basis_arrows(GOOD_BASIS, GOOD)
        labels = basis_labels(GOOD_BASIS, GOOD, GOOD_OFFSETS)
        note = caption("Shortest vector: find a nonzero lattice point as close to the origin as possible.")
        self.play(Write(heading), FadeIn(dots), Create(arrows), FadeIn(labels), FadeIn(note), run_time=1.6)
        self.wait(HOLD)
        self.play(
            Transform(
                note,
                caption("These arrows are perpendicular, and no nonzero lattice vector is shorter."),
            ),
            run_time=1.2,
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
                caption("The long basis hides that short vector. The points themselves did not move."),
            ),
            run_time=2.6,
        )
        self.wait(HOLD)

        short = VGroup()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            tip = GOOD_BASIS @ np.array([a, b], dtype=int)
            short.add(DashedLine(ORIGIN, xyz(tip), color=GOOD, stroke_width=3))
        short.set_z_index(2)
        self.play(
            FadeIn(short),
            Transform(
                note,
                caption("The short vectors are still here. This basis just does not point along them."),
            ),
            run_time=1.2,
        )
        self.wait(HOLD)
        self.play(
            FadeOut(short),
            Transform(
                note,
                caption(
                    "In hundreds of dimensions, searching for one short vector\n"
                    "is the hard problem these schemes rely on."
                ),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)

        self.play(
            Transform(heading, title_text("Closest vector")),
            arrows[0].animate.put_start_and_end_on(ORIGIN, xyz(GOOD_BASIS[:, 0])).set_color(GOOD),
            arrows[1].animate.put_start_and_end_on(ORIGIN, xyz(GOOD_BASIS[:, 1])).set_color(GOOD),
            labels[0].animate.move_to(xyz(GOOD_BASIS[:, 0]) + GOOD_OFFSETS[0]).set_color(GOOD),
            labels[1].animate.move_to(xyz(GOOD_BASIS[:, 1]) + GOOD_OFFSETS[1]).set_color(GOOD),
            Transform(
                note,
                caption("Closest vector: a target sits just off the lattice. Which lattice point is nearest?"),
            ),
            run_time=2.2,
        )
        self.wait(HOLD)

        good_point, good_rounded, good_coords = babai(GOOD_BASIS, CVP_TARGET)
        bad_point, bad_rounded, bad_coords = babai(bad, CVP_TARGET)

        target = VGroup(
            Circle(radius=0.11, color=TARGET, stroke_width=2).move_to(xyz(CVP_TARGET)),
            Dot(xyz(CVP_TARGET), radius=0.055, color=TARGET),
        )
        target.set_z_index(4)
        panel = _panel(good_coords, good_rounded, good_point, GOOD)
        panel.to_edge(LEFT, buff=0.35).shift(DOWN * 0.15)
        hop = Line(xyz(CVP_TARGET), xyz(good_point), color=GOOD, stroke_width=4).set_z_index(3)
        close_up = _close_up(good_point, bad_point, include_miss=False)

        self.play(
            FadeIn(target),
            FadeIn(panel),
            FadeIn(close_up),
            Transform(
                note,
                caption("Write t in the short basis, then round each coordinate to a whole number."),
            ),
            run_time=1.4,
        )
        self.play(Create(hop), run_time=1.0)
        self.wait(HOLD_LONG)

        miss_panel = _panel(bad_coords, bad_rounded, bad_point, BAD)
        miss_panel.to_edge(LEFT, buff=0.35).shift(DOWN * 0.15)
        miss = Dot(xyz(bad_point), radius=0.08, color=BAD).set_z_index(4)
        miss_label = Text("rounded here", font_size=22, color=BAD).next_to(miss, RIGHT, buff=0.1)
        miss_line = Line(xyz(CVP_TARGET), xyz(bad_point), color=BAD, stroke_width=4).set_z_index(3)
        close_up_miss = _close_up(good_point, bad_point, include_miss=True)

        self.play(
            arrows[0].animate.put_start_and_end_on(ORIGIN, xyz(bad[:, 0])).set_color(BAD),
            arrows[1].animate.put_start_and_end_on(ORIGIN, xyz(bad[:, 1])).set_color(BAD),
            labels[0].animate.move_to(xyz(bad[:, 0]) + BAD_OFFSETS[0]).set_color(BAD),
            labels[1].animate.move_to(xyz(bad[:, 1]) + BAD_OFFSETS[1]).set_color(BAD),
            Transform(panel, miss_panel),
            Transform(close_up, close_up_miss),
            Transform(
                note,
                caption("The same rounding in the long basis lands far from the closest point."),
            ),
            run_time=2.6,
        )
        self.play(Create(miss_line), FadeIn(miss), FadeIn(miss_label), run_time=1.2)
        self.wait(HOLD_LONG)
        self.play(
            Transform(
                note,
                caption(
                    "Learning With Errors hides a secret the same way.\n"
                    "Public data is a lattice point plus a little noise, like t."
                ),
            ),
            run_time=1.2,
        )
        self.wait(HOLD_LONG)
