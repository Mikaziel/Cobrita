import sqlite3
import tkinter as tk

import customtkinter as ctk

from .configuracao import BOARD_SIZE, CELL_SIZE, WINDOW_COLOR
from .desenhos import CHARACTERS, FRUITS, draw_fruit, draw_worm
from .recorde import load_record, save_record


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


def show_main_menu(app, create_game_screen):
    menu_screen = create_menu_frame(app)
    menu_screen.grid_columnconfigure(0, weight=1)
    menu_screen.grid_rowconfigure(0, weight=1)
    menu_screen.grid_rowconfigure(5, weight=1)

    selection_screen = create_menu_frame(app)
    selection_screen.grid_rowconfigure(0, weight=1)
    selection_screen.grid_rowconfigure(5, weight=1)

    fruit_screen = create_menu_frame(app)
    fruit_screen.grid_rowconfigure(0, weight=1)
    fruit_screen.grid_rowconfigure(5, weight=1)
    selected_color: str
    duo_mode = False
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
        record_label.configure(text=f"Recorde Solo: {record}")
        menu_screen.pack(fill="both", expand=True)

    def show_selection():
        menu_screen.pack_forget()
        selection_screen.pack(fill="both", expand=True)

    def back_from_selection():
        selection_screen.pack_forget()
        show_menu()

    def show_fruit_selection(color, *, duo=False):
        nonlocal selected_color, duo_mode
        selected_color = color
        duo_mode = duo
        previous_screen = menu_screen if duo else selection_screen
        previous_screen.pack_forget()
        fruit_screen.pack(fill="both", expand=True)

    def back_from_fruit_selection():
        fruit_screen.pack_forget()
        if duo_mode:
            show_menu()
        else:
            selection_screen.pack(fill="both", expand=True)

    def start_game(fruit):
        nonlocal open_game
        fruit_screen.pack_forget()
        if open_game is None:
            open_game = create_game_screen(app, show_menu, update_record)
        open_game(selected_color, fruit, duo=duo_mode)

    ctk.CTkLabel(
        menu_screen,
        text="Cobrita",
        font=ctk.CTkFont(size=56, weight="bold"),
        text_color="#73d79a",
    ).grid(row=1, column=0, pady=(0, 20))
    ctk.CTkButton(
        menu_screen,
        text="Solo",
        command=show_selection,
        width=144,
        height=40,
    ).grid(row=2, column=0)
    ctk.CTkButton(
        menu_screen,
        text="Dupla",
        command=lambda: show_fruit_selection(CHARACTERS["Mig"], duo=True),
        width=144,
        height=40,
    ).grid(row=3, column=0, pady=(8, 0))
    record_label = ctk.CTkLabel(menu_screen, text_color="#b8c7bd")
    record_label.grid(row=4, column=0, pady=(12, 0))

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
