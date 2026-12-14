"""Окно общения: показ комбинации, ввод, пример, результат."""
import pygame

from settings import CYAN, GREEN, H, RED, SHOW_TIME, TRAIT_COLORS, W, YEL

pygame.font.init()
font = pygame.font.SysFont("consolas", 18, bold=True)
mid = pygame.font.SysFont("consolas", 28, bold=True)
huge = pygame.font.SysFont("consolas", 64, bold=True)

GREY = (170, 170, 205)
_dim = None


def _center(surf, fnt, s, color, cx, y):
    img = fnt.render(s, True, color)
    surf.blit(img, (cx - img.get_width() / 2, y))


def _caps(surf, items, cx, y, color):
    """Ряд клавиш-квадратов. Пустая строка '' — пустая ячейка."""
    size, gap = 76, 14
    x = cx - (len(items) * size + (len(items) - 1) * gap) / 2
    for ch in items:
        r = pygame.Rect(int(x), y, size, size)
        pygame.draw.rect(surf, (30, 20, 56), r, border_radius=10)
        pygame.draw.rect(surf, color if ch else (80, 70, 120), r, 3, border_radius=10)
        if ch:
            img = huge.render(ch, True, color)
            surf.blit(img, (r.centerx - img.get_width() / 2,
                            r.centery - img.get_height() / 2))
        x += size + gap


def draw_talk(surf, g, accent):
    global _dim
    if _dim is None:
        _dim = pygame.Surface((W, H))
        _dim.set_alpha(175)
    surf.blit(_dim, (0, 0))

    t = g["talk"]
    n = t["npc"]
    panel = pygame.Rect(W // 2 - 360, H // 2 - 190, 720, 380)
    pygame.draw.rect(surf, (16, 9, 30), panel, border_radius=12)
    pygame.draw.rect(surf, accent, panel, 3, border_radius=12)
    surf.blit(mid.render(n.name, True, (255, 255, 255)), (panel.x + 24, panel.y + 16))
    tr = font.render(n.trait, True, TRAIT_COLORS[n.trait])
    surf.blit(tr, (panel.right - 24 - tr.get_width(), panel.y + 22))

    cx, ph, y = panel.centerx, t["phase"], panel.y
    if ph == "show":
        color = CYAN if t["alphabet"] == "WASD" else YEL
        _center(surf, mid, "ЗАПОМНИ КОМБИНАЦИЮ", YEL, cx, y + 70)
        _caps(surf, t["combo"], cx, y + 130, color)
        bar = pygame.Rect(panel.x + 60, y + 250, panel.w - 120, 14)
        pygame.draw.rect(surf, (40, 30, 70), bar)
        fill = bar.copy()
        fill.width = int(bar.w * max(0, t["t"]) / SHOW_TIME)
        pygame.draw.rect(surf, color, fill)
        _center(surf, font, f"осталось {max(0, t['t']):.1f} с   ·   ENTER — я запомнил",
                GREY, cx, y + 280)
        _center(surf, font, "ESC — отмена", GREY, cx, y + 330)
    elif ph == "input":
        color = CYAN if t["alphabet"] == "WASD" else YEL
        slots = t["typed"] + [""] * (len(t["combo"]) - len(t["typed"]))
        _center(surf, mid, "ВВЕДИ КОМБИНАЦИЮ", YEL, cx, y + 70)
        _caps(surf, slots, cx, y + 130, color)
        hint = "клавиши:  W  A  S  D" if t["alphabet"] == "WASD" else "цифры:  1  2  3  4"
        _center(surf, font, hint, color, cx, y + 250)
        _center(surf, font, "BACKSPACE — стереть   ·   ESC — отмена", GREY, cx, y + 330)
    elif ph == "math":
        _center(surf, mid, "РЕШИ ПРИМЕР, ЧТОБЫ ПОПРОБОВАТЬ СНОВА", YEL, cx, y + 70)
        _center(surf, huge, f"{t['question']} = ?", (255, 255, 255), cx, y + 120)
        box = pygame.Rect(cx - 120, y + 210, 240, 56)
        pygame.draw.rect(surf, (30, 20, 56), box, border_radius=8)
        pygame.draw.rect(surf, CYAN, box, 3, border_radius=8)
        _center(surf, mid, t["text"] + "_", CYAN, cx, box.y + 12)
        _center(surf, font, "ENTER — ответить   ·   BACKSPACE — стереть   ·   ESC — отмена",
                GREY, cx, y + 292)
        if t["flash"] > 0:
            _center(surf, font, "НЕВЕРНО — вот другой пример", RED, cx, y + 330)
    else:  # result
        ok = t["ok"]
        _center(surf, huge, "ПРАВИЛЬНО!" if ok else "НЕВЕРНО!", GREEN if ok else RED, cx, y + 90)
        for i, line in enumerate(t["lines"]):
            _center(surf, font, line, (255, 255, 255), cx, y + 210 + i * 34)