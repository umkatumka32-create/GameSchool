"""Главное меню: ИГРАТЬ / КАК ИГРАТЬ / ОЧКИ / ВЫХОД."""
import math

import pygame

import save
from settings import BLUE, CYAN, FLOORS, GREEN, H, PINK, RED, W, YEL

pygame.font.init()
f_title = pygame.font.SysFont("consolas", 92, bold=True)
f_big = pygame.font.SysFont("consolas", 40, bold=True)
f_mid = pygame.font.SysFont("consolas", 28, bold=True)
f_txt = pygame.font.SysFont("consolas", 20, bold=True)

ITEMS = ["ИГРАТЬ", "КАК ИГРАТЬ", "ОЧКИ", "ВЫХОД"]
WHITE, GREY = (230, 230, 250), (150, 150, 190)

HOWTO = [
    ("1. Подойди к человеку и зажми Q на 2 секунды.", WHITE),
    ("2. Тебе покажут комбинацию на 3 секунды: запомни её.", WHITE),
    ("3. Введи её: клавиши W A S D или цифры 1 2 3 4.", WHITE),
    ("Ошибся? Зависит от характера:", YEL),
    ("   ЗЛОЙ: бьёт на 10 HP, репутация -5. Можно ещё раз.", RED),
    ("   ГРУСТНЫЙ: репутация -10 и убегает. Догони, зажми Q.", BLUE),
    ("   В СТРЕССЕ: репутация -10. Реши пример и пробуй снова.", YEL),
    ("Репутация на этаже 100, повысить её нельзя.", CYAN),
    ("100 репутации = 10 очков. Помоги всем, чтобы пройти этаж.", CYAN),
    ("SHIFT — бежать  ·  R — этаж заново  ·  ESC — меню", GREY),
]


class Menu:
    def __init__(self):
        self.sel = 0
        self.screen = "main"        # main / howto / points
        self.rects = []
        self.data = save.load()

    def open(self, show_points=False):
        self.data = save.load()
        self.screen = "points" if show_points else "main"

    def _activate(self):
        if self.sel == 0:
            return "play"
        if self.sel == 1:
            self.screen = "howto"
        elif self.sel == 2:
            self.data = save.load()
            self.screen = "points"
        else:
            return "quit"
        return None

    def handle(self, e):
        """Возвращает 'play', 'quit' или None."""
        if self.screen != "main":
            back = (e.type == pygame.KEYDOWN and e.key in (
                pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE, pygame.K_BACKSPACE))
            if back or e.type == pygame.MOUSEBUTTONDOWN:
                self.screen = "main"
            return None
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(ITEMS)
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(ITEMS)
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                return self._activate()
        elif e.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(e.pos):
                    self.sel = i
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(e.pos):
                    self.sel = i
                    return self._activate()
        return None

    # ---------- рисование ----------
    def _bg(self, screen, t):
        screen.fill((14, 8, 26))
        c = int(40 + 25 * math.sin(t * 2))
        col = (c, 10, c + 40)
        for x in range(0, W, 40):
            pygame.draw.line(screen, col, (x, 0), (x, H))
        for y in range(0, H, 40):
            pygame.draw.line(screen, col, (0, y), (W, y))

    def _center(self, screen, fnt, s, color, y):
        img = fnt.render(s, True, color)
        screen.blit(img, (W / 2 - img.get_width() / 2, y))
        return img

    def draw(self, screen, t):
        self._bg(screen, t)
        if self.screen == "howto":
            self._draw_howto(screen)
        elif self.screen == "points":
            self._draw_points(screen)
        else:
            self._draw_main(screen, t)

    def _draw_main(self, screen, t):
        off = int(4 + 3 * math.sin(t * 3))          # неоновый "разъезд" цветов
        for dx, color in ((off, PINK), (-off, CYAN), (0, (255, 255, 255))):
            img = f_title.render("UNIWERSALEN", True, color)
            screen.blit(img, (W / 2 - img.get_width() / 2 + dx, 70))
        self._center(screen, f_txt, "помогай одноклассникам · запоминай комбинации", GREY, 175)
        self.rects = []
        for i, label in enumerate(ITEMS):
            chosen = i == self.sel
            s = f"> {label} <" if chosen else label
            img = f_big.render(s, True, YEL if chosen else WHITE)
            pos = (W / 2 - img.get_width() / 2, 250 + i * 66)
            screen.blit(img, pos)
            self.rects.append(img.get_rect(topleft=pos).inflate(40, 10))
        d = self.data
        self._center(screen, f_txt,
                     f"ВСЕГО ОЧКОВ: {save.fmt(d['total'])}    ЛУЧШИЙ ЗАБЕГ: "
                     f"{save.fmt(d['best'])} из {FLOORS * 10}", CYAN, H - 60)
        self._center(screen, f_txt, "W/S или стрелки — выбор · ENTER — ок", GREY, H - 32)

    def _draw_howto(self, screen):
        self._center(screen, f_big, "КАК ИГРАТЬ", YEL, 40)
        for i, (line, color) in enumerate(HOWTO):
            img = f_txt.render(line, True, color)
            screen.blit(img, (150, 130 + i * 40))
        self._center(screen, f_txt, "ESC / ENTER — назад", GREY, H - 50)

    def _draw_points(self, screen):
        d = self.data
        self._center(screen, f_big, "ОЧКИ", YEL, 40)
        self._center(screen, f_mid, f"ВСЕГО: {save.fmt(d['total'])}", GREEN, 120)
        self._center(screen, f_mid, f"ЛУЧШИЙ ЗАБЕГ: {save.fmt(d['best'])} из {FLOORS * 10}",
                     CYAN, 165)
        self._center(screen, f_txt, "ПОСЛЕДНИЙ ПРОЙДЕННЫЙ ЗАБЕГ", GREY, 230)
        if not d["last"]:
            self._center(screen, f_txt, "пока ни одного — пройди все 5 этажей", WHITE, 290)
        for i, rep in enumerate(d["last"]):
            row = f"ЭТАЖ {i + 1}:  репутация {rep:>3}  =  {save.fmt(save.points_for(rep)):>4} очк."
            self._center(screen, f_mid, row, WHITE, 275 + i * 42)
        self._center(screen, f_txt, "100 репутации = 10 очков", GREY, H - 80)
        self._center(screen, f_txt, "ESC / ENTER — назад", GREY, H - 50)