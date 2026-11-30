import customtkinter as ctk

from jogo.configuracao import WINDOW_COLOR
from jogo.menus import show_main_menu
from jogo.partida import create_game_screen


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk(fg_color=WINDOW_COLOR)
    app.title("Cobrita")
    app.resizable(False, False)

    show_main_menu(app, create_game_screen)
    app.mainloop()


if __name__ == "__main__":
    main()
