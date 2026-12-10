import tkinter as tk

import customtkinter as ctk

from .configuracao import (
    BOARD_CELLS,
    BOARD_SIZE,
    CELL_SIZE,
    DIRECTIONS,
    DUO_COLUMNS,
    DUO_GOAL,
    MIN_MOVE_INTERVAL_MS,
    MOVE_INTERVAL_MS,
    POINTS_PER_SPEED_INCREASE,
    SPEED_INCREASE_MS,
    WINDOW_COLOR,
)
from .desenhos import CHARACTERS, FRUIT_BURST_COLORS, PARTICLE_DIRECTIONS, draw_fruit, draw_worm
from .movimento import Worm, advance, choose_food_position


def create_game_screen(app, show_menu, update_record):
    game_screen = ctk.CTkFrame(app, fg_color="transparent", corner_radius=0)
    header = ctk.CTkFrame(game_screen, fg_color="transparent")
    header.pack(fill="x", padx=16, pady=(12, 8))
    score = ctk.CTkLabel(header, text="0 pontos", anchor="w")
    score.pack(side="left")
    player_scores = ctk.CTkLabel(header, text="")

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

    worms = []
    colors = ()
    duo_mode = False
    columns = BOARD_CELLS
    food = None
    moving = False
    finished = False
    move_timer = None
    fruit_burst_timer = None
    new_record = False
    paused = False
    space_pressed = False
    space_release_time = None
    uses_x11 = app.tk.call("tk", "windowingsystem") == "x11"
    food_kind: str

    def draw_snakes():
        board.delete("snake")
        for worm, color in zip(worms, colors):
            draw_worm(board, worm.body, worm.direction, color, "snake")

    def total_points():
        return sum(worm.fruits_eaten for worm in worms)

    def update_score():
        points = total_points()
        if duo_mode:
            mig, bibia = worms
            player_scores.configure(text=f"Mig: {mig.fruits_eaten} · WASD     Bibia: {bibia.fruits_eaten} · Setas")
            text = f"Frutas: {points}/{DUO_GOAL}"
        else:
            text = "1 ponto" if points == 1 else f"{points} pontos"
        score.configure(text=text)

    def update_status():
        text = ""
        if paused:
            text = "Pausado"
        elif duo_mode and not moving and not finished:
            if worms[0].pending:
                text = "Aguardando Bibia (setas)"
            elif worms[1].pending:
                text = "Aguardando Mig (WASD)"
            else:
                text = "Cada jogador escolhe uma direção"
        status.configure(text=text)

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
        nonlocal finished
        finished = True
        points = total_points()
        clear_fruit_burst()
        center_x = columns * CELL_SIZE / 2
        center_y = BOARD_SIZE / 2
        board.create_rectangle(
            center_x - 155, center_y - 72, center_x + 155, center_y + 72,
            fill=WINDOW_COLOR, outline="#4b755c", width=2, tags="result",
        )
        board.create_text(
            center_x, center_y - 35, text=title, font=("TkDefaultFont", 23, "bold"),
            fill="#f7fbff", tags="result",
        )
        board.create_text(
            center_x, center_y + 4,
            text=f"Frutas: {points}/{DUO_GOAL}" if duo_mode else f"Pontuação final: {points}",
            font=("TkDefaultFont", 15), fill="#f7fbff", tags="result",
        )
        if duo_mode:
            mig, bibia = worms
            board.create_text(
                center_x, center_y + 34,
                text=f"Mig: {mig.fruits_eaten}    ·    Bibia: {bibia.fruits_eaten}",
                font=("TkDefaultFont", 12), fill="#cbd6d0", tags="result",
            )
        elif new_record:
            board.create_text(
                center_x, center_y + 38, text="Novo recorde!",
                font=("TkDefaultFont", 15, "bold"), fill="#73d79a", tags="result",
            )

    def handle_key(event):
        nonlocal moving, space_pressed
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

        if paused or finished or key not in DIRECTIONS:
            return
        worm = worms[1] if duo_mode and key in ("up", "down", "left", "right") else worms[0]
        if not worm.queue_direction(DIRECTIONS[key], moving):
            return
        if not moving:
            moving = all(player.pending for player in worms)
            update_status()
            if moving:
                move_snakes()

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
        speed_level = total_points() // POINTS_PER_SPEED_INCREASE
        move_interval = max(
            MIN_MOVE_INTERVAL_MS, MOVE_INTERVAL_MS - speed_level * SPEED_INCREASE_MS
        )
        move_timer = app.after(move_interval, move_snakes)

    def move_snakes():
        nonlocal food, move_timer, new_record
        move_timer = None
        if not advance(worms, food, columns, BOARD_CELLS):
            show_result("Fim de jogo")
            return

        draw_snakes()
        if any(worm.body[0] == food for worm in worms):
            eaten = food
            points = total_points()
            update_score()
            if not duo_mode:
                new_record = update_record(points) or new_record
            won_duo = duo_mode and points == DUO_GOAL
            food = None if won_duo else choose_food_position(worms, columns, BOARD_CELLS)
            draw_food()
            if food is None:
                show_result("Vitória da dupla!" if won_duo else "Tabuleiro completo")
                return
            clear_fruit_burst()
            draw_fruit_burst(eaten)

        schedule_move()

    def stop_timer():
        nonlocal move_timer
        if move_timer is not None:
            app.after_cancel(move_timer)
            move_timer = None

    def toggle_pause():
        nonlocal paused
        if finished:
            return
        paused = not paused
        if paused:
            stop_timer()
            clear_fruit_burst()
        elif moving:
            schedule_move()
        update_status()

    def restart_game():
        nonlocal food, moving, finished, new_record, paused
        stop_timer()
        if duo_mode:
            worms[:] = [
                Worm([(6, 10), (5, 10), (4, 10)], (1, 0)),
                Worm([(21, 10), (22, 10), (23, 10)], (-1, 0)),
            ]
            food = choose_food_position(worms, columns, BOARD_CELLS)
        else:
            worms[:] = [Worm([(9, 10), (8, 10), (7, 10)], (1, 0))]
            food = (13, 10)
        new_record = False
        moving = finished = paused = False
        update_score()
        update_status()
        clear_fruit_burst()
        board.delete("result")
        draw_food()
        draw_snakes()
        board.focus_set()

    def open_game(color, fruit, *, duo=False):
        nonlocal colors, columns, duo_mode, food_kind
        duo_mode = duo
        colors = (CHARACTERS["Mig"], CHARACTERS["Bibia"]) if duo else (color,)
        columns = DUO_COLUMNS if duo else BOARD_CELLS
        board.configure(width=columns * CELL_SIZE)
        if duo:
            player_scores.pack(side="right")
        else:
            player_scores.pack_forget()
        food_kind = fruit
        game_screen.pack(fill="both", expand=True)
        restart_game()

    def go_back():
        stop_timer()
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
