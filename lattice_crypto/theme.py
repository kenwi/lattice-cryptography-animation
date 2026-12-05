"""Shared colors and the picture of the lattice used by the geometry scenes."""

import numpy as np
from manim import (
    Arrow,
    Dot,
    DOWN,
    LEFT,
    Line,
    NumberPlane,
    ORIGIN,
    RIGHT,
    Text,
    UP,
    VGroup,
)

from lattice_crypto.lattice_math import GOOD_BASIS

# One math unit on screen. Long basis vector (7, 11) stays under the title.
SCALE = 0.25

BG = "#0B0E14"
LATTICE = "#7EB6FF"
GOOD = "#2EC4B6"
BAD = "#FF6B4A"
SECRET = "#F2C14E"
ERROR = "#FF5D73"
PUBLIC = "#4CC9F0"
TARGET = "#F4A261"
GRID = "#3D5A73"
INK = "#E8EEF4"
MUTED = "#9BB0C3"

# How long a finished caption stays on screen, so it can be read.
HOLD = 3.6
HOLD_LONG = 5.4


def xyz(vec) -> np.ndarray:
    return np.array([float(vec[0]) * SCALE, float(vec[1]) * SCALE, 0.0])


def title_text(text: str) -> Text:
    return Text(text, font_size=36, color=INK).to_edge(UP, buff=0.28)


def caption(text: str) -> Text:
    return Text(text, font_size=26, color=INK, line_spacing=0.9).to_edge(DOWN, buff=0.28)


def integer_plane(span: int = 12) -> NumberPlane:
    length = 2 * span * SCALE
    return NumberPlane(
        x_range=(-span, span, 1),
        y_range=(-span, span, 1),
        x_length=length,
        y_length=length,
        background_line_style={
            "stroke_color": GRID,
            "stroke_width": 1,
            "stroke_opacity": 0.55,
        },
        axis_config={
            "stroke_color": GRID,
            "stroke_width": 1.6,
            "include_ticks": False,
            "include_numbers": False,
            "include_tip": False,
        },
        faded_line_ratio=0,
    )


def lattice_dots(coeff_range: int = 3, radius: float = 0.05, color: str = LATTICE) -> VGroup:
    dots = VGroup()
    for a in range(-coeff_range, coeff_range + 1):
        for b in range(-coeff_range, coeff_range + 1):
            point = GOOD_BASIS @ np.array([a, b], dtype=int)
            dots.add(Dot(xyz(point), radius=radius, color=color))
    dots.set_z_index(1)
    return dots


def basis_arrows(basis: np.ndarray, color: str) -> VGroup:
    arrows = VGroup()
    for index in range(basis.shape[1]):
        arrows.add(
            Arrow(
                ORIGIN,
                xyz(basis[:, index]),
                buff=0,
                color=color,
                stroke_width=6,
                tip_length=0.16,
                max_tip_length_to_length_ratio=0.28,
                max_stroke_width_to_length_ratio=18,
            )
        )
    arrows.set_z_index(2)
    return arrows


def basis_labels(basis: np.ndarray, color: str, offsets) -> VGroup:
    """Names sit beside the shafts, clear of the arrow tips."""
    labels = VGroup()
    for index, name in enumerate(("v₁", "v₂")):
        label = Text(name, font_size=28, color=color)
        label.move_to(xyz(basis[:, index]) + offsets[index])
        labels.add(label)
    labels.set_z_index(4)
    return labels


def fit_center(mob, max_width: float = 12.0, max_height: float = 5.0):
    if mob.width > max_width:
        mob.scale(max_width / mob.width)
    if mob.height > max_height:
        mob.scale(max_height / mob.height)
    mob.move_to(DOWN * 0.15)
    return mob


def _bracket(height: float, side: str) -> VGroup:
    arm = 0.14
    sign = 1 if side == "left" else -1
    top = np.array([sign * arm, height / 2, 0.0])
    bottom = np.array([sign * arm, -height / 2, 0.0])
    spine_top = np.array([0.0, height / 2, 0.0])
    spine_bottom = np.array([0.0, -height / 2, 0.0])
    return VGroup(
        Line(top, spine_top, color=INK, stroke_width=2),
        Line(spine_top, spine_bottom, color=INK, stroke_width=2),
        Line(spine_bottom, bottom, color=INK, stroke_width=2),
    )


def column_vector(values, color: str, font_size: int = 30) -> VGroup:
    entries = VGroup(
        *[Text(str(int(value)), font_size=font_size, color=color) for value in values]
    )
    entries.arrange(DOWN, buff=0.16)
    height = max(entries.height + 0.28, 0.9)
    left = _bracket(height, "left").next_to(entries, LEFT, buff=0.08)
    right = _bracket(height, "right").next_to(entries, RIGHT, buff=0.08)
    return VGroup(left, entries, right)


def linear_polynomial(row) -> str:
    terms: list[str] = []
    for coef, var in zip(row, ("x", "y")):
        coef = int(coef)
        if coef == 0:
            continue
        magnitude = var if abs(coef) == 1 else f"{abs(coef)}{var}"
        if not terms:
            terms.append(magnitude if coef > 0 else f"-{magnitude}")
        elif coef > 0:
            terms.append(f"+ {magnitude}")
        else:
            terms.append(f"- {magnitude}")
    return " ".join(terms)


def matrix_block(rows, color: str, font_size: int = 30) -> VGroup:
    columns = list(zip(*rows))
    x_positions = []
    cursor = 0.0
    for column in columns:
        width = max(Text(str(int(value)), font_size=font_size).width for value in column)
        x_positions.append(cursor + width / 2)
        cursor += width + 0.32
    row_gap = font_size / 90 + 0.22
    row_mobs = VGroup()
    for row_index, row in enumerate(rows):
        for value, x_pos in zip(row, x_positions):
            entry = Text(str(int(value)), font_size=font_size, color=color)
            entry.move_to(np.array([x_pos, -row_index * row_gap, 0.0]))
            row_mobs.add(entry)
    row_mobs.move_to(ORIGIN)
    height = row_mobs.height + 0.36
    left = _bracket(height, "left").next_to(row_mobs, LEFT, buff=0.1)
    right = _bracket(height, "right").next_to(row_mobs, RIGHT, buff=0.1)
    return VGroup(left, row_mobs, right)


def equation_row(parts: list[tuple[str, str]], font_size: int = 32, buff: float = 0.14) -> VGroup:
    items = VGroup(*[Text(text, font_size=font_size, color=color) for text, color in parts])
    items.arrange(RIGHT, buff=buff)
    return items
