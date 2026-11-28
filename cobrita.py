import tkinter as tk
from collections import deque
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


def draw_cell(board, column, row, color, tag):
    x = column * CELL_SIZE
    y = row * CELL_SIZE
    board.create_rectangle(
        x + 1,
        y + 1,
        x + CELL_SIZE - 1,
        y + CELL_SIZE - 1,
        fill=color,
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


def create_game_screen(app, show_menu):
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
    paused = False
    snake_color: str
    food_kind: str

    def draw_snake():
        board.delete("snake")
        for column, row in snake:
            draw_cell(board, column, row, snake_color, "snake")

    def draw_food():
        board.delete("food")
        if food is not None:
            column, row = food
            draw_fruit(board, column * CELL_SIZE, row * CELL_SIZE, food_kind)

    def handle_key(event):
        nonlocal move_timer
        if not game_screen.winfo_ismapped():
            return

        key = event.keysym.lower()
        if key == "r":
            restart_game()
            return
        if key == "space":
            toggle_pause()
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

    def schedule_move():
        nonlocal move_timer
        speed_level = points // POINTS_PER_SPEED_INCREASE
        move_interval = max(
            MIN_MOVE_INTERVAL_MS, MOVE_INTERVAL_MS - speed_level * SPEED_INCREASE_MS
        )
        move_timer = app.after(move_interval, move_snake)

    def move_snake():
        nonlocal direction, food, move_timer, moving, points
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
                status.configure(text="Fim de jogo")
                return

            snake.insert(0, new_head)
            if new_head == food:
                points += 1
                score.configure(text="1 ponto" if points == 1 else f"{points} pontos")
                food = choose_food_position(snake)
                draw_food()
            else:
                snake.pop()
            draw_snake()

        if food is None:
            status.configure(text="Tabuleiro completo")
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
            status.configure(text="Pausado")

    def restart_game():
        nonlocal direction, food, moving, paused, points
        if move_timer is not None:
            app.after_cancel(move_timer)

        snake[:] = [(9, 10), (8, 10), (7, 10)]
        food = (13, 10)
        points = 0
        direction = (1, 0)
        pending_directions.clear()
        moving = False
        paused = False
        score.configure(text="0 pontos")
        status.configure(text="")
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
        game_screen.pack_forget()
        show_menu()

    ctk.CTkButton(footer, text="Reiniciar (R)", command=restart_game).pack(side="right")
    ctk.CTkButton(footer, text="Voltar", command=go_back, width=96).pack(
        side="right", padx=(0, 8)
    )
    app.bind("<KeyPress>", handle_key)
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
    menu_screen.grid_rowconfigure(3, weight=1)

    selection_screen = create_menu_frame(app)
    selection_screen.grid_rowconfigure(0, weight=1)
    selection_screen.grid_rowconfigure(5, weight=1)

    fruit_screen = create_menu_frame(app)
    fruit_screen.grid_rowconfigure(0, weight=1)
    fruit_screen.grid_rowconfigure(5, weight=1)
    selected_color: str
    open_game = None

    def show_menu():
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
            open_game = create_game_screen(app, show_menu)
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
        for segment in range(3):
            draw_cell(preview, segment, 0, color, "character")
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
