"""Планировка школы (одинаковая на всех этажах).

Коридор идёт посередине. Сверху 6 классов. Снизу: столовая, библиотека,
класс и спортзал. Нижний ряд — зеркальное отражение верхнего.
"""
import math

import pygame

from settings import WORLD_H, WORLD_W

T = 24                                    # толщина стен
CORR_TOP, CORR_BOT = 544, 856             # коридор от y=544 до y=856
SPANS = [(24, 400), (424, 800), (824, 1200),
         (1224, 1600), (1624, 2000), (2024, 2376)]
DOOR_W = 120
SPAWN = (170, 700)                        # где появляется герой (у лестницы)
STAIRS = pygame.Rect(24, 560, 90, 280)    # лестница (только картинка)


def mirror(r):
    """Отразить прямоугольник: верхний ряд <-> нижний ряд."""
    return pygame.Rect(r.x, WORLD_H - r.bottom, r.w, r.h)


DOORS_X = [((a + b) // 2 - DOOR_W // 2, (a + b) // 2 + DOOR_W // 2)
           for a, b in SPANS]


def _hwall(y):
    """Горизонтальная стена с дверными проёмами."""
    out, start = [], 0
    for x0, x1 in DOORS_X:
        out.append(pygame.Rect(start, y, x0 - start, T))
        start = x1
    out.append(pygame.Rect(start, y, WORLD_W - start, T))
    return out


HWALLS = _hwall(CORR_TOP - T) + _hwall(CORR_BOT)
WALLS = [
    pygame.Rect(0, 0, WORLD_W, T), pygame.Rect(0, WORLD_H - T, WORLD_W, T),
    pygame.Rect(0, 0, T, WORLD_H), pygame.Rect(WORLD_W - T, 0, T, WORLD_H),
] + HWALLS
for _x in (400, 800, 1200, 1600, 2000):   # перегородки между классами (верх)
    WALLS.append(pygame.Rect(_x, T, T, CORR_TOP - 2 * T))
for _x in (800, 1200, 1600):              # внизу столовая и спортзал сквозные
    WALLS.append(mirror(pygame.Rect(_x, T, T, CORR_TOP - 2 * T)))


def _room(x0, x1, kind, top):
    r = pygame.Rect(x0, T, x1 - x0, CORR_TOP - 2 * T)   # y от 24 до 520
    return {"rect": r if top else mirror(r), "kind": kind, "top": top}


ROOMS = [_room(a, b, "class", True) for a, b in SPANS]
ROOMS += [_room(24, 800, "cafe", False), _room(824, 1200, "library", False),
          _room(1224, 1600, "class", False), _room(1624, 2376, "gym", False)]

# ---------- мебель (на неё нельзя наступать) ----------
FURNITURE = []   # список (Rect, вид)


def _class_desks(rt):
    """Парты класса в 'верхних' координатах: учительский стол + 3 ряда по 4."""
    items = [(pygame.Rect(rt.centerx - 50, 80, 100, 34), "teacher")]
    for y in (190, 280, 370):
        for k in range(4):
            items.append((pygame.Rect(rt.x + 56 + 88 * k - 24, y - 15, 48, 30), "desk"))
    return items


for room in ROOMS:
    if room["kind"] == "class":
        top = room["top"]
        rt = room["rect"] if top else mirror(room["rect"])
        for rect, kind in _class_desks(rt):
            FURNITURE.append((rect if top else mirror(rect), kind))

for _y in (940, 1040, 1140, 1240):                     # столовая: столы
    for _x, _w in ((44, 90), (300, 220), (690, 90)):
        FURNITURE.append((pygame.Rect(_x, _y, _w, 36), "table"))
FURNITURE.append((pygame.Rect(100, 1330, 600, 34), "counter"))   # раздача

for _y in (940, 1020, 1100, 1180):                     # библиотека: стеллажи
    FURNITURE.append((pygame.Rect(848, _y, 100, 30), "shelf"))
    FURNITURE.append((pygame.Rect(1076, _y, 100, 30), "shelf"))
FURNITURE.append((pygame.Rect(930, 1290, 164, 40), "table"))

FURNITURE.append((pygame.Rect(1700, 1320, 600, 40), "bench"))    # спортзал
for _x in (520, 1150, 1780):                                     # коридор
    FURNITURE.append((pygame.Rect(_x, 686, 140, 30), "bench"))

SOLIDS = WALLS + [r for r, _ in FURNITURE]

# ---------- где можно ставить одноклассников ----------
_ZONES = [room["rect"].inflate(-48, -48) for room in ROOMS]
_ZONES.append(pygame.Rect(130, CORR_TOP + 24, WORLD_W - 190, CORR_BOT - CORR_TOP - 48))


def random_free_point(rng, avoid, margin=24):
    """Случайная свободная точка: не у мебели и не рядом с другими."""
    weights = [z.w * z.h for z in _ZONES]
    for _ in range(2000):
        z = rng.choices(_ZONES, weights)[0]
        x, y = rng.randint(z.x, z.right), rng.randint(z.y, z.bottom)
        if pygame.Rect(x - margin, y - margin, 2 * margin, 2 * margin).collidelist(SOLIDS) != -1:
            continue
        if math.hypot(x - SPAWN[0], y - SPAWN[1]) < 220:
            continue
        if any(math.hypot(x - ax, y - ay) < 90 for ax, ay in avoid):
            continue
        return x, y
    return 1200, 700