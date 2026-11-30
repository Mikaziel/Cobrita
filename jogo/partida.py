import tkinter as tk
from collections import deque
from random import choice

import customtkinter as ctk

from .configuracao import (
    BOARD_CELLS,
    BOARD_SIZE,
    CELL_SIZE,
    DIRECTIONS,
    MIN_MOVE_INTERVAL_MS,
    MOVE_INTERVAL_MS,
    POINTS_PER_SPEED_INCREASE,
    SPEED_INCREASE_MS,
    WINDOW_COLOR,
)
from .desenhos import FRUIT_BURST_COLORS, PARTICLE_DIRECTIONS, draw_fruit, draw_worm


def choose_food_position(snake):
    occupied = set(snake)
    free_cells = [
        (column, row)
        for row in range(BOARD_CELLS)
        for column in range(BOARD_CELLS)
        if (column, row) not in occupied
    ]
    return choice(free_cells) if free_cells else None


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
