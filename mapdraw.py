"""Рисуем школу один раз в большую картинку, потом просто вырезаем кусок под камеру."""
import pygame

import school
from settings import WALL_FILL, WORLD_H, WORLD_W

pygame.font.init()
_label = pygame.font.SysFont("consolas", 16, bold=True)
_floor_font = pygame.font.SysFont("consolas", 120, bold=True)

MM_W, MM_H = 192, 112   # размер миникарты

TILE_A, TILE_B = (30, 22, 52), (36, 27, 60)
ROOM_FLOOR = {"class": (40, 28, 60), "cafe": (52, 38, 54),
              "library": (30, 36, 62), "gym": (66, 40, 36)}
FURNITURE_COLORS = {"desk": (96, 66, 50), "teacher": (140, 100, 62),
                    "table": (112, 114, 150), "shelf": (110, 70, 42),
                    "counter": (176, 92, 72), "bench": (122, 92, 60)}
BOOKS = [(220, 70, 90), (70, 160, 220), (240, 200, 80), (110, 200, 120)]
OUTLINE = (20, 10, 28)


def _floors(surf):
    for x in range(24, WORLD_W - 24, 40):                # плитка в коридоре
        for y in range(school.CORR_TOP, school.CORR_BOT, 40):
            c = TILE_A if (x // 40 + y // 40) % 2 == 0 else TILE_B
            pygame.draw.rect(surf, c, (x, y, 40, 40))
    for room in school.ROOMS:                            # пол комнат
        r = room["rect"]
        base = ROOM_FLOOR[room["kind"]]
        pygame.draw.rect(surf, base, r)
        line = tuple(v + 8 for v in base)
        for x in range(r.x, r.right, 60):
            pygame.draw.line(surf, line, (x, r.y), (x, r.bottom))
        for y in range(r.y, r.bottom, 60):
            pygame.draw.line(surf, line, (r.x, y), (r.right, y))
    for x0, x1 in school.DOORS_X:                        # пороги дверей
        pygame.draw.rect(surf, (70, 52, 48), (x0, school.CORR_TOP - school.T, x1 - x0, school.T))
        pygame.draw.rect(surf, (70, 52, 48), (x0, school.CORR_BOT, x1 - x0, school.T))


def _gym_court(surf):
    gym = next(r for r in school.ROOMS if r["kind"] == "gym")["rect"]
    court = pygame.Rect(gym.x + 50, gym.y + 50, gym.w - 100, gym.h - 140)
    col = (220, 220, 240)
    pygame.draw.rect(surf, col, court, 3)
    pygame.draw.line(surf, col, (court.centerx, court.y), (court.centerx, court.bottom), 3)
    pygame.draw.circle(surf, col, court.center, 60, 3)


def _stairs(surf, accent):
    s = school.STAIRS
    for i, y in enumerate(range(s.y, s.bottom, 14)):
        pygame.draw.rect(surf, (70, 60, 110) if i % 2 == 0 else (50, 40, 90),
                         (s.x, y, s.w, 14))
    cx = s.centerx
    pygame.draw.polygon(surf, accent, [(cx, s.centery - 40), (cx - 24, s.centery - 5),
                                       (cx + 24, s.centery - 5)])
    pygame.draw.rect(surf, accent, (cx - 8, s.centery - 5, 16, 30))


def _walls(surf, accent):
    for w in school.WALLS:
        pygame.draw.rect(surf, WALL_FILL, w)
        pygame.draw.rect(surf, accent, w, 2)


def _lockers(surf):
    for s in school.HWALLS:
        for i, x in enumerate(range(s.x + 2, s.right - 20, 20)):
            col = (66, 74, 140) if i % 2 == 0 else (84, 64, 130)
            pygame.draw.rect(surf, col, (x, s.y + 3, 18, s.h - 6))
            pygame.draw.rect(surf, OUTLINE, (x, s.y + 3, 18, s.h - 6), 1)
            pygame.draw.rect(surf, (230, 230, 250), (x + 13, s.y + 10, 2, 5))


def _boards_and_windows(surf):
    for room in school.ROOMS:
        if room["kind"] != "class":
            continue
        r = room["rect"]
        y = r.y if room["top"] else r.bottom - 12
        board = pygame.Rect(r.centerx - 110, y, 220, 12)
        pygame.draw.rect(surf, (18, 70, 58), board)
        pygame.draw.rect(surf, (200, 200, 220), board, 2)
    for x in range(100, WORLD_W - 100, 140):             # окна во внешних стенах
        for y in (6, WORLD_H - 18):
            pygame.draw.rect(surf, (70, 170, 210), (x, y, 70, 12))
            pygame.draw.rect(surf, (20, 40, 60), (x, y, 70, 12), 1)


def _furniture(surf):
    for rect, kind in school.FURNITURE:
        if kind == "desk":                               # стул
            top = rect.centery < WORLD_H // 2
            cy = rect.bottom + 1 if top else rect.y - 15
            pygame.draw.rect(surf, (50, 60, 120),
                             (rect.centerx - 11, cy, 22, 14), border_radius=4)
        pygame.draw.rect(surf, FURNITURE_COLORS[kind], rect, border_radius=3)
        pygame.draw.rect(surf, OUTLINE, rect, 2, border_radius=3)
        if kind == "shelf":                              # корешки книг
            for i, x in enumerate(range(rect.x + 4, rect.right - 6, 8)):
                pygame.draw.rect(surf, BOOKS[i % len(BOOKS)], (x, rect.y + 4, 6, rect.h - 8))


def _labels(surf, floor):
    big = _floor_font.render(f"ЭТАЖ {floor}", True, (255, 255, 255))
    big.set_alpha(22)
    surf.blit(big, (WORLD_W // 2 - big.get_width() // 2, 700 - big.get_height() // 2))
    top = [f"{floor}0{i + 1}" for i in range(6)]
    bottom = ["СТОЛОВАЯ", "СТОЛОВАЯ", "БИБЛИОТЕКА", f"{floor}07", "СПОРТЗАЛ", "СПОРТЗАЛ"]
    for i, (a, b) in enumerate(school.SPANS):
        cx = (a + b) // 2
        t = _label.render(top[i], True, (255, 230, 0))
        surf.blit(t, (cx - t.get_width() // 2, school.CORR_TOP + 4))
        t = _label.render(bottom[i], True, (0, 240, 255))
        surf.blit(t, (cx - t.get_width() // 2, school.CORR_BOT - 22))


def build_map(floor, accent):
    surf = pygame.Surface((WORLD_W, WORLD_H))
    surf.fill((14, 8, 26))
    _floors(surf)
    _gym_court(surf)
    _stairs(surf, accent)
    _walls(surf, accent)
    _lockers(surf)
    _boards_and_windows(surf)
    _furniture(surf)
    _labels(surf, floor)
    return surf


def build_minimap(world):
    try:
        return pygame.transform.smoothscale(world, (MM_W, MM_H))
    except ValueError:
        return pygame.transform.scale(world, (MM_W, MM_H))