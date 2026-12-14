"""Точка входа: меню -> игра. Запуск: py main.py"""
import sys

import pygame

pygame.init()

from menu import Menu
from render import draw
from settings import FPS, H, TITLE, W
from state import new_game, next_floor, retry_floor, talk_key, update


def main():
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    menu = Menu()
    scene, g, t = "menu", None, 0.0
    pygame.mouse.set_visible(True)

    def go_menu(show_points=False):
        menu.open(show_points)
        pygame.mouse.set_visible(True)
        return "menu"

    while True:
        dt = clock.tick(FPS) / 1000
        t += dt
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if scene == "menu":
                action = menu.handle(e)
                if action == "quit":
                    pygame.quit()
                    sys.exit()
                if action == "play":
                    g, scene = new_game(), "game"
                    pygame.mouse.set_visible(False)   # рисуем свой прицел
            elif e.type == pygame.KEYDOWN:
                if g["talk"] and g["state"] == "play":
                    talk_key(g, e.key)                # все клавиши идут в окно общения
                elif e.key == pygame.K_ESCAPE:
                    scene = go_menu()
                elif e.key == pygame.K_r:
                    g = new_game() if g["state"] == "victory" else retry_floor(g)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if g["state"] == "win":
                        g = next_floor(g)
                    elif g["state"] == "victory":
                        scene = go_menu(show_points=True)
        if scene == "game":
            update(g, dt)
            draw(screen, g, t)
        else:
            menu.draw(screen, t)
        pygame.display.flip()


if __name__ == "__main__":
    main()