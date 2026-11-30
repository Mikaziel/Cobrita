import tkinter as tk
from math import hypot

from .configuracao import CELL_SIZE


CHARACTERS = {"Mig": "#bf8cff", "Bibia": "#ef4656"}
FRUITS = {
    "Maçã": (
        ".....t....",
        ".....tll..",
        "..ggg.ggg.",
        ".gGGGGGGg.",
        ".gGhGGGGg.",
        ".gGhGGGGg.",
        ".gGGGGGGg.",
        "..gGGGGg..",
        "...gggg...",
        "..........",
    ),
    "Morango": (
        "...l.l....",
        "..llllll..",
        ".lrrrrrrl.",
        ".rHrYrrrR.",
        ".rrYrrYrR.",
        "..rrYrrR..",
        "..rYrrYR..",
        "...rrrR...",
        "....rR....",
        "..........",
    ),
}
FRUIT_COLORS = {
    "t": "#bc8855",
    "l": "#4a9c58",
    "g": "#3e8d35",
    "G": "#8dd35b",
    "h": "#d8f59a",
    "H": "#ffbdc1",
    "r": "#f25569",
    "R": "#b52d46",
    "Y": "#ffe39c",
}
FRUIT_BURST_COLORS = {
    "Maçã": (FRUIT_COLORS["G"], FRUIT_COLORS["h"]),
    "Morango": (FRUIT_COLORS["r"], FRUIT_COLORS["H"]),
}
PARTICLE_DIRECTIONS = (
    (1, 0), (0.7, 0.7), (0, 1), (-0.7, 0.7),
    (-1, 0), (-0.7, -0.7), (0, -1), (0.7, -0.7),
)


def draw_silver_ring(canvas, x, y, direction, crystal, tag):
    dx, dy = direction
    ring_x, ring_y = x + dx * 3, y + dy * 3
    curve = (
        ring_x + dy * 7,
        ring_y - dx * 7,
        ring_x + dx * 4,
        ring_y + dy * 4,
        ring_x - dy * 7,
        ring_y + dx * 7,
    )
    for width, ring_color in ((3.4, "#748392"), (2.2, "#d9e2e9"), (0.8, "#ffffff")):
        canvas.create_line(
            curve, fill=ring_color, width=width,
            smooth=True, capstyle=tk.ROUND, tags=tag,
        )

    if not crystal:
        return

    crystal_x = ring_x + dy * 3
    crystal_y = ring_y - dx * 3
    top = (crystal_x + dy * 4, crystal_y - dx * 4)
    right = (crystal_x + dx * 3, crystal_y + dy * 3)
    bottom = (crystal_x - dy * 4, crystal_y + dx * 4)
    left = (crystal_x - dx * 3, crystal_y - dy * 3)
    center = (crystal_x, crystal_y)
    canvas.create_polygon(
        top, right, bottom, left,
        fill="#ffffff", outline="#aeb8c1", width=0.8, tags=tag,
    )
    canvas.create_polygon(
        right, bottom, center, fill="#e4e8ec", outline="", tags=tag,
    )
    canvas.create_line(
        top, center, bottom, fill="#bdc6ce", width=0.6, tags=tag,
    )
    canvas.create_line(
        left, center, right, fill="#bdc6ce", width=0.6, tags=tag,
    )


def draw_worm(canvas, snake, direction, color, tag):
    centers = [
        (column * CELL_SIZE + CELL_SIZE / 2, row * CELL_SIZE + CELL_SIZE / 2)
        for column, row in snake
    ]
    shadow_rgb = [round(channel * 0.65) for channel in bytes.fromhex(color[1:])]
    shadow = "#{:02x}{:02x}{:02x}".format(*shadow_rgb)

    canvas.create_line(
        centers, fill=shadow, width=18,
        capstyle=tk.ROUND, joinstyle=tk.ROUND, tags=tag,
    )
    canvas.create_line(
        centers, fill=color, width=16,
        capstyle=tk.ROUND, joinstyle=tk.ROUND, tags=tag,
    )

    for index in range(1, len(centers) - 1):
        x, y = centers[index]
        previous_x, previous_y = centers[index - 1]
        next_x, next_y = centers[index + 1]
        dx, dy = previous_x - next_x, previous_y - next_y
        length = hypot(dx, dy)
        dx, dy = dx / length, dy / length
        canvas.create_line(
            x + dy * 7,
            y - dx * 7,
            x + dx * 4,
            y + dy * 4,
            x - dy * 7,
            y + dx * 7,
            fill=shadow,
            width=1.3,
            smooth=True,
            tags=tag,
        )
        if index == 1:
            draw_silver_ring(
                canvas, x, y, (dx, dy), color == CHARACTERS["Bibia"], tag,
            )

    head_x, head_y = centers[0]
    canvas.create_oval(
        head_x - 9,
        head_y - 9,
        head_x + 9,
        head_y + 9,
        fill=color,
        outline="",
        tags=tag,
    )
    column, row = snake[0]
    draw_eyes(canvas, column, row, direction, tag)


def draw_eyes(canvas, column, row, direction, tag):
    dx, dy = direction
    center_x = column * CELL_SIZE + CELL_SIZE / 2
    center_y = row * CELL_SIZE + CELL_SIZE / 2
    for side in (-1, 1):
        eye_x = center_x + dx * 4 - dy * side * 4
        eye_y = center_y + dy * 4 + dx * side * 4
        canvas.create_oval(
            eye_x - 3,
            eye_y - 3,
            eye_x + 3,
            eye_y + 3,
            fill="#f7fbff",
            outline="",
            tags=tag,
        )
        pupil_x = eye_x + dx * 1.25
        pupil_y = eye_y + dy * 1.25
        canvas.create_oval(
            pupil_x - 1.5,
            pupil_y - 1.5,
            pupil_x + 1.5,
            pupil_y + 1.5,
            fill="#17201b",
            outline="",
            tags=tag,
        )


def draw_fruit(canvas, x, y, fruit, size=CELL_SIZE):
    pixels = FRUITS[fruit]
    pixel_size = size / len(pixels)
    for row, line in enumerate(pixels):
        for column, pixel in enumerate(line):
            if pixel != ".":
                canvas.create_rectangle(
                    x + column * pixel_size,
                    y + row * pixel_size,
                    x + (column + 1) * pixel_size,
                    y + (row + 1) * pixel_size,
                    fill=FRUIT_COLORS[pixel],
                    outline="",
                    tags="food",
                )
