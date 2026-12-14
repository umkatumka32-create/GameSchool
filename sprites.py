"""Пиксельные спрайты вид сверху. Рисуются из текстовых шаблонов, картинки не нужны.

Шаблон смотрит ВПРАВО, потом поворачивается в нужную сторону.
D контур · T одежда · A рукава · S кожа (руки) · H голова/волосы/маска · L блик
"""
import math

import pygame

SCALE = 3  # 1 пиксель шаблона = 3x3 на экране

BODY = [
    "............",
    "...DDDD.....",
    "..DTTTTDDD..",
    "..DTTTTAAAS.",
    "..DTTHHHD...",
    "..DTHHLHHD..",
    "..DTHHHHHD..",
    "..DTTHHHD...",
    "..DTTTTAAAS.",
    "..DTTTTDDD..",
    "...DDDD.....",
    "............",
]

OUTLINE = (20, 10, 30)
SKIN = (255, 205, 160)

_cache = {}


def darker(c, k=0.7):
    return tuple(int(v * k) for v in c)


def lighter(c, add=70):
    return tuple(min(255, v + add) for v in c)


def _build(shirt, sleeve, hair, shine):
    palette = {"D": OUTLINE, "T": shirt, "A": sleeve,
               "S": SKIN, "H": hair, "L": shine}
    size = len(BODY)
    small = pygame.Surface((size, size), pygame.SRCALPHA)
    for y, row in enumerate(BODY):
        for x, ch in enumerate(row):
            if ch in palette:
                small.set_at((x, y), palette[ch])
    return pygame.transform.scale(small, (size * SCALE, size * SCALE))


def get_sprite(shirt, hair, facing, sleeve=None, shine=None):
    """Спрайт, повёрнутый по вектору facing."""
    sleeve = sleeve or darker(shirt)
    shine = shine or lighter(hair)
    key = (shirt, sleeve, hair, shine)
    if key not in _cache:
        _cache[key] = _build(*key)
    angle = -math.degrees(math.atan2(facing.y, facing.x))
    return pygame.transform.rotate(_cache[key], angle)


def draw_sprite(surf, spr, pos):
    """Тень под ногами + сам спрайт по центру pos."""
    x, y = round(pos.x), round(pos.y)
    shadow = pygame.Rect(0, 0, 30, 22)
    shadow.center = (x + 3, y + 5)
    pygame.draw.ellipse(surf, (8, 4, 16), shadow)
    surf.blit(spr, spr.get_rect(center=(x, y)))