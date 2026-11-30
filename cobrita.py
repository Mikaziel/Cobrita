import sqlite3
import tkinter as tk
from collections import deque
from contextlib import closing
from math import hypot
from pathlib import Path
from random import choice

import customtkinter as ctk


BOARD_CELLS = 20
CELL_SIZE = 20
BOARD_SIZE = BOARD_CELLS * CELL_SIZE
MOVE_INTERVAL_MS = 150
POINTS_PER_SPEED_INCREASE = 5
SPEED_INCREASE_MS = 15
MIN_MOVE_INTERVAL_MS = 60
WINDOW_COLOR = "#17201b"
RECORD_FILE = Path.home() / ".cobrita" / "recorde.sqlite3"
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
DIRECTIONS = {
    "up": (0, -1),
    "w": (0, -1),
    "down": (0, 1),
    "s": (0, 1),
    "left": (-1, 0),
    "a": (-1, 0),
    "right": (1, 0),
    "d": (1, 0),
}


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


def choose_food_position(snake):
    occupied = set(snake)
    free_cells = [
        (column, row)
        for row in range(BOARD_CELLS)
        for column in range(BOARD_CELLS)
        if (column, row) not in occupied
    ]
    return choice(free_cells) if free_cells else None


def load_record():
    uri = f"{RECORD_FILE.as_uri()}?mode=ro"
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=0.1)) as database:
            row = database.execute("SELECT points FROM record WHERE id = 1").fetchone()
    except sqlite3.Error:
        return 0
    return row[0] if row else 0


def save_record(points):
    RECORD_FILE.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(RECORD_FILE, timeout=0.1)) as database, database:
        database.execute(
            "CREATE TABLE IF NOT EXISTS record (id INTEGER PRIMARY KEY, points INTEGER NOT NULL)"
        )
        updated = database.execute(
            """
            INSERT INTO record (id, points) VALUES (1, ?)
            ON CONFLICT (id) DO UPDATE SET points = excluded.points
            WHERE excluded.points > record.points
            """,
            (points,),
        )
        record = database.execute("SELECT points FROM record WHERE id = 1").fetchone()[0]
        return record, updated.rowcount > 0


def create_game_screen(app, show_menu, update_record):
    game_screen = ctk.CTkFrame(app, fg_color="transparent", corner_radius=0)
    score = ctk.CTkLabel(game_screen, text="0 pontos", anchor="w")
    score.pack(fill="x", padx=16, pady=(12, 8))

    board = tk.Canvas(
        game_screen,
        width=BOARD_SIZE,
        height=BOARD_SIZE,
        background="#0c130f",
        highlightthickness=0,
    )
    board.pack(padx=16, pady=(0, 16))

    footer = ctk.CTkFrame(game_screen, fg_color="transparent")
    footer.pack(fill="x", padx=16, pady=(0, 16))
    status = ctk.CTkLabel(footer, text="", anchor="w")
    status.pack(side="left")

    snake = []
    food = None
    points = 0
    direction = (1, 0)
    pending_directions = deque()
    moving = False
    move_timer = None
    fruit_burst_timer = None
    new_record = False
    paused = False
    space_pressed = False
    space_release_time = None
    uses_x11 = app.tk.call("tk", "windowingsystem") == "x11"
    snake_color: str
    food_kind: str

    def draw_snake():
        board.delete("snake")
        draw_worm(board, snake, direction, snake_color, "snake")

    def draw_food():
        board.delete("food")
        if food is not None:
            column, row = food
            draw_fruit(board, column * CELL_SIZE, row * CELL_SIZE, food_kind)

    def clear_fruit_burst():
        nonlocal fruit_burst_timer
        if fruit_burst_timer is not None:
            app.after_cancel(fruit_burst_timer)
            fruit_burst_timer = None
        board.delete("fruit_burst")

    def draw_fruit_burst(position, frame=0):
        nonlocal fruit_burst_timer
        fruit_burst_timer = None
        board.delete("fruit_burst")
        if frame == 6:
            return

        column, row = position
        center_x = (column + 0.5) * CELL_SIZE
        center_y = (row + 0.5) * CELL_SIZE
        distance = 7 + frame * 2.5
        radius = 2 - frame * 0.25
        colors = FRUIT_BURST_COLORS[food_kind]
        for index, (dx, dy) in enumerate(PARTICLE_DIRECTIONS):
            x = center_x + dx * distance
            y = center_y + dy * distance
            board.create_rectangle(
                x - radius, y - radius, x + radius, y + radius,
                fill=colors[index % len(colors)], outline="", tags="fruit_burst",
            )
        fruit_burst_timer = app.after(30, draw_fruit_burst, position, frame + 1)

    def show_result(title):
        clear_fruit_burst()
        center = BOARD_SIZE / 2
        board.create_rectangle(
            center - 155, center - 72, center + 155, center + 72,
            fill=WINDOW_COLOR, outline="#4b755c", width=2, tags="result",
        )
        board.create_text(
            center, center - 35, text=title, font=("TkDefaultFont", 23, "bold"),
            fill="#f7fbff", tags="result",
        )
        board.create_text(
            center, center + 4, text=f"Pontuação final: {points}",
            font=("TkDefaultFont", 15), fill="#f7fbff", tags="result",
        )
        if new_record:
            board.create_text(
                center, center + 38, text="Novo recorde!",
                font=("TkDefaultFont", 15, "bold"), fill="#73d79a", tags="result",
            )

    def handle_key(event):
        nonlocal move_timer, space_pressed
        if not game_screen.winfo_ismapped():
            return

        key = event.keysym.lower()
        if key == "r":
            restart_game()
            return
        if key == "space":
            if not space_pressed and event.time != space_release_time:
                toggle_pause()
            space_pressed = True
            return "break"

        requested = DIRECTIONS.get(key)
        if move_timer is None or requested is None or len(pending_directions) >= 2:
            return

        last_direction = pending_directions[-1] if pending_directions else direction
        opposite = (-last_direction[0], -last_direction[1])
        if requested == opposite:
            return
        if (moving or pending_directions) and requested == last_direction:
            return

        pending_directions.append(requested)
        if not moving:
            app.after_cancel(move_timer)
            move_timer = None
            move_snake()

    def release_space(event):
        nonlocal space_pressed, space_release_time
        space_pressed = False
        # Older Tk on X11 can report a release and press at the same time for auto-repeat.
        space_release_time = event.time if uses_x11 else None

    def clear_space_on_focus_loss(event):
        nonlocal space_pressed, space_release_time
        if event.widget is app:
            space_pressed = False
            space_release_time = None

    def schedule_move():
        nonlocal move_timer
        speed_level = points // POINTS_PER_SPEED_INCREASE
        move_interval = max(
            MIN_MOVE_INTERVAL_MS, MOVE_INTERVAL_MS - speed_level * SPEED_INCREASE_MS
        )
        move_timer = app.after(move_interval, move_snake)

    def move_snake():
        nonlocal direction, food, move_timer, moving, new_record, points
        move_timer = None
        if pending_directions:
            direction = pending_directions.popleft()
            moving = True

        if moving:
            column, row = snake[0]
            dx, dy = direction
            new_column, new_row = column + dx, row + dy
            new_head = (new_column, new_row)
            if (
                not 0 <= new_column < BOARD_CELLS
                or not 0 <= new_row < BOARD_CELLS
                or new_head in snake[:-1]
            ):
                show_result("Fim de jogo")
                return

            snake.insert(0, new_head)
            ate_fruit = new_head == food
            if ate_fruit:
                points += 1
                score.configure(text="1 ponto" if points == 1 else f"{points} pontos")
                new_record = update_record(points) or new_record
                food = choose_food_position(snake)
                draw_food()
            else:
                snake.pop()
            draw_snake()
            if ate_fruit and food is not None:
                clear_fruit_burst()
                draw_fruit_burst(new_head)

        if food is None:
            show_result("Tabuleiro completo")
            return

        schedule_move()

    def toggle_pause():
        nonlocal move_timer, paused
        if paused:
            paused = False
            status.configure(text="")
            schedule_move()
        elif move_timer is not None:
            app.after_cancel(move_timer)
            move_timer = None
            paused = True
            clear_fruit_burst()
            status.configure(text="Pausado")

    def restart_game():
        nonlocal direction, food, moving, new_record, paused, points
        if move_timer is not None:
            app.after_cancel(move_timer)

        snake[:] = [(9, 10), (8, 10), (7, 10)]
        food = (13, 10)
        points = 0
        new_record = False
        direction = (1, 0)
        pending_directions.clear()
        moving = False
        paused = False
        score.configure(text="0 pontos")
        status.configure(text="")
        clear_fruit_burst()
        board.delete("result")
        draw_food()
        draw_snake()
        board.focus_set()
        schedule_move()

    def open_game(color, fruit):
        nonlocal snake_color, food_kind
        snake_color = color
        food_kind = fruit
        game_screen.pack(fill="both", expand=True)
        restart_game()

    def go_back():
        nonlocal move_timer, paused
        if move_timer is not None:
            app.after_cancel(move_timer)
            move_timer = None
        paused = False
        clear_fruit_burst()
        game_screen.pack_forget()
        show_menu()

    ctk.CTkButton(footer, text="Reiniciar (R)", command=restart_game).pack(side="right")
    ctk.CTkButton(footer, text="Voltar", command=go_back, width=96).pack(
        side="right", padx=(0, 8)
    )
    app.bind("<KeyPress>", handle_key)
    app.bind("<KeyRelease-space>", release_space)
    app.bind("<FocusOut>", clear_space_on_focus_loss, add="+")
    return open_game


def create_menu_frame(app):
    screen = ctk.CTkFrame(
        app,
        width=BOARD_SIZE + 32,
        height=508,
        fg_color=WINDOW_COLOR,
        corner_radius=0,
    )
    screen.grid_propagate(False)
    return screen


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk(fg_color=WINDOW_COLOR)
    app.title("Cobrita")
    app.resizable(False, False)

    menu_screen = create_menu_frame(app)
    menu_screen.grid_columnconfigure(0, weight=1)
    menu_screen.grid_rowconfigure(0, weight=1)
    menu_screen.grid_rowconfigure(4, weight=1)

    selection_screen = create_menu_frame(app)
    selection_screen.grid_rowconfigure(0, weight=1)
    selection_screen.grid_rowconfigure(5, weight=1)

    fruit_screen = create_menu_frame(app)
    fruit_screen.grid_rowconfigure(0, weight=1)
    fruit_screen.grid_rowconfigure(5, weight=1)
    selected_color: str
    open_game = None
    record = 0

    def update_record(points):
        nonlocal record
        if points <= record:
            return False
        try:
            record, is_new_record = save_record(points)
        except (OSError, sqlite3.Error) as error:
            print(f"Não foi possível salvar o recorde do Cobrita: {error}")
            return False
        return is_new_record

    def show_menu():
        nonlocal record
        record = max(record, load_record())
        record_label.configure(text=f"Recorde: {record}")
        menu_screen.pack(fill="both", expand=True)

    def show_selection():
        menu_screen.pack_forget()
        selection_screen.pack(fill="both", expand=True)

    def back_from_selection():
        selection_screen.pack_forget()
        show_menu()

    def show_fruit_selection(color):
        nonlocal selected_color
        selected_color = color
        selection_screen.pack_forget()
        fruit_screen.pack(fill="both", expand=True)

    def back_from_fruit_selection():
        fruit_screen.pack_forget()
        selection_screen.pack(fill="both", expand=True)

    def start_game(fruit):
        nonlocal open_game
        fruit_screen.pack_forget()
        if open_game is None:
            open_game = create_game_screen(app, show_menu, update_record)
        open_game(selected_color, fruit)

    ctk.CTkLabel(
        menu_screen,
        text="Cobrita",
        font=ctk.CTkFont(size=56, weight="bold"),
        text_color="#73d79a",
    ).grid(row=1, column=0, pady=(0, 20))
    ctk.CTkButton(
        menu_screen,
        text="Play",
        command=show_selection,
        width=144,
        height=40,
    ).grid(row=2, column=0)
    record_label = ctk.CTkLabel(menu_screen, text_color="#b8c7bd")
    record_label.grid(row=3, column=0, pady=(12, 0))

    ctk.CTkLabel(
        selection_screen,
        text="Escolha sua cobrita",
        font=ctk.CTkFont(size=26, weight="bold"),
    ).grid(row=1, column=0, columnspan=len(CHARACTERS), pady=(0, 28))

    for column, (name, color) in enumerate(CHARACTERS.items()):
        selection_screen.grid_columnconfigure(column, weight=1)
        preview = tk.Canvas(
            selection_screen,
            width=3 * CELL_SIZE,
            height=CELL_SIZE,
            background=WINDOW_COLOR,
            highlightthickness=0,
        )
        draw_worm(preview, [(2, 0), (1, 0), (0, 0)], (1, 0), color, "character")
        preview.grid(row=2, column=column, pady=(0, 10))

        ctk.CTkButton(
            selection_screen,
            text=name,
            command=lambda color=color: show_fruit_selection(color),
        ).grid(row=3, column=column)

    ctk.CTkButton(
        selection_screen,
        text="Voltar",
        command=back_from_selection,
        width=96,
    ).grid(row=4, column=0, columnspan=len(CHARACTERS), pady=(24, 0))

    ctk.CTkLabel(
        fruit_screen,
        text="Escolha sua fruta",
        font=ctk.CTkFont(size=26, weight="bold"),
    ).grid(row=1, column=0, columnspan=len(FRUITS), pady=(0, 28))

    for column, fruit in enumerate(FRUITS):
        fruit_screen.grid_columnconfigure(column, weight=1)
        preview = tk.Canvas(
            fruit_screen,
            width=80,
            height=80,
            background=WINDOW_COLOR,
            highlightthickness=0,
        )
        draw_fruit(preview, 0, 0, fruit, size=80)
        preview.grid(row=2, column=column, pady=(0, 10))
        ctk.CTkButton(
            fruit_screen,
            text=fruit,
            command=lambda fruit=fruit: start_game(fruit),
        ).grid(row=3, column=column)

    ctk.CTkButton(
        fruit_screen,
        text="Voltar",
        command=back_from_fruit_selection,
        width=96,
    ).grid(row=4, column=0, columnspan=len(FRUITS), pady=(24, 0))

    show_menu()
    app.mainloop()


if __name__ == "__main__":
    main()
