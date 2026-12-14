"""Одноклассники."""
import pygame

import school
from settings import NPC_FIRST_FLOOR, NPC_PER_FLOOR, TRAITS

NAMES = ["Вася", "Маша", "Серёга", "Лена", "Ярик", "Даша", "Коля", "Аня",
         "Макс", "Оля", "Дима", "Катя", "Тимур", "Соня", "Игорь", "Вика",
         "Паша", "Юля", "Артём", "Нина", "Гоша", "Таня"]
SHIRTS = [(255, 160, 40), (200, 120, 255), (60, 200, 120), (90, 140, 255),
          (255, 90, 90), (255, 230, 100), (90, 220, 220), (240, 130, 190)]
HAIRS = [(60, 40, 30), (240, 200, 90), (30, 30, 40), (170, 70, 40),
         (90, 60, 40), (20, 20, 30), (200, 200, 210)]


class NPC:
    def __init__(self, name, trait, x, y, shirt, hair):
        self.name = name
        self.trait = trait
        self.pos = pygame.Vector2(x, y)
        self.shirt = shirt          # цвет одежды
        self.hair = hair            # цвет волос
        self.helped = False         # герой ему помог
        self.cd = 0.0               # пауза до новой попытки (злой)
        self.flee_t = 0.0           # сколько ещё убегает (грустный)
        self.needs_math = False     # нужно решить пример (в стрессе)

    @property
    def happy(self):
        return self.helped


def npc_count(floor):
    return NPC_FIRST_FLOOR + NPC_PER_FLOOR * (floor - 1)


def create_npcs(floor, rng):
    """Одноклассники этажа: 5, потом 8, 11, 14, 17. Все характеры встречаются."""
    count = npc_count(floor)
    traits = TRAITS + [rng.choice(TRAITS) for _ in range(count - len(TRAITS))]
    rng.shuffle(traits)
    names = NAMES[:]
    rng.shuffle(names)
    taken, npcs = [], []
    for i in range(count):
        x, y = school.random_free_point(rng, taken)
        taken.append((x, y))
        npcs.append(NPC(names[i % len(names)], traits[i], x, y,
                        rng.choice(SHIRTS), rng.choice(HAIRS)))
    return npcs