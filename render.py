"""Вся отрисовка: камера, школа, пиксельные персонажи, HUD, миникарта."""
import math
import random

import pygame

import mapdraw
import save
import ui
from settings import (CYAN, FLOOR_COLORS, FLOORS, GREEN, H, HOLD_TIME, INTERACT_R,
                      PINK, PLAYER_HP, RED, TRAIT_COLORS, W, WORLD_H, WORLD_W, YEL)
from sprites import draw_sprite, get_sprite

pygame.font.init()
font = pygame.font.SysFont("consolas", 18, bold=True)
small = pygame.font.SysFont("consolas", 13, bold=True)
mid = pygame.font.SysFont("consolas", 28, bold=True)
big = pygame.font.SysFont("consolas", 56, bold=True)

_map = {"floor": None, "world": None, "mini": None}
_cache = {}


def accent_for(floor):
    return FLOOR_COLORS[(floor - 1) % len(FLOOR_COLORS)]


def get_map(floor):
    """Карта рисуется один раз на этаж."""
    if _map["floor"] != floor:
        world = mapdraw.build_map(floor, accent_for(floor))
        _map.update(floor=floor, world=world, mini=mapdraw.build_minimap(world))
    return _map["world"], _map["mini"]


def text(s, fnt, color):
    """Надписи, которые не меняются (имена), рисуем один раз."""
    key = (s, id(fnt), color)
    if key not in _cache:
        _cache[key] = fnt.render(s, True, color)
    return _cache[key]


def glow(color, radius, alpha):
    key = ("glow", color, radius, alpha)
    if key not in _cache:
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*color, alpha), (radius, radius), radius)
        _cache[key] = s
    return _cache[key]


def tint(color, alpha):
    """Заливка всего экрана полупрозрачным цветом."""
    key = ("tint", color)
    if key not in _cache:
        s = pygame.Surface((W, H))
        s.fill(color)
        _cache[key] = s
    _cache[key].set_alpha(alpha)
    return _cache[key]


def camera(p):
    x = max(0, min(WORLD_W - W, p.x - W / 2))
    y = max(0, min(WORLD_H - H, p.y - H / 2))
    return pygame.Vector2(int(x), int(y))


def facing_to(src, dst):
    v = pygame.Vector2(dst) - src
    return v if v.length() > 0 else pygame.Vector2(1, 0)


def draw_ring(surf, center, radius, progress, color, width=5):
    """Кольцо, которое заполняется по часовой стрелке (зажатие Q)."""
    n = max(2, int(80 * progress))
    pts = [(center[0] + radius * math.sin(2 * math.pi * progress * i / n),
            center[1] - radius * math.cos(2 * math.pi * progress * i / n))
           for i in range(n + 1)]
    pygame.draw.lines(surf, color, False, pts, width)


def trait_label(n):
    if n.flee_t > 0:
        return n.trait + " · убегает!"
    if n.needs_math:
        return n.trait + " · пример"
    if n.cd > 0:
        return n.trait + " · злится"
    return n.trait


def draw_npcs(surf, g, cam, accent):
    p = g["player"]
    for n in g["npcs"]:
        sp = n.pos - cam
        if not (-120 < sp.x < W + 120 and -120 < sp.y < H + 120):
            continue
        c = (int(sp.x), int(sp.y))
        dist = n.pos.distance_to(p)
        ready = not n.helped and n.cd <= 0 and dist < INTERACT_R
        if not n.helped and dist < INTERACT_R + 130:       # круг взаимодействия
            pygame.draw.circle(surf, accent if ready else (90, 80, 130), c, INTERACT_R, 2)
        if ready:
            tip = text("ЗАЖМИ Q — 2 СЕК", font, YEL)
            surf.blit(tip, (c[0] - tip.get_width() / 2, c[1] - 62))
        if g["hold_npc"] is n and g["hold"] > 0:
            draw_ring(surf, c, INTERACT_R, min(1, g["hold"] / HOLD_TIME), YEL)
        if n.happy:  # тот, кому помогли, светится
            surf.blit(glow(CYAN, 34, 60), (sp.x - 34, sp.y - 34))
        look = facing_to(n.pos, p)
        if n.flee_t > 0:
            look = -look                                    # убегающий смотрит в сторону бегства
        draw_sprite(surf, get_sprite(n.shirt, n.hair, look), sp)

        mark = text("OK", font, GREEN) if n.helped else (
            text("!!", font, RED) if n.flee_t > 0 else text("!", font, YEL))
        surf.blit(mark, (c[0] - mark.get_width() / 2, c[1] - 40))
        name = text(n.name, font, (230, 230, 250))
        surf.blit(name, (sp.x - name.get_width() / 2, sp.y + 24))
        trait = text(trait_label(n), small, TRAIT_COLORS[n.trait])
        surf.blit(trait, (sp.x - trait.get_width() / 2, sp.y + 42))


def draw_player(surf, p, cam):
    sp = p - cam
    surf.blit(glow(PINK, 44, 60), (sp.x - 44, sp.y - 44))
    # белая куртка, розовые рукава и розовая маска с жёлтым бликом
    mouse_world = pygame.Vector2(pygame.mouse.get_pos()) + cam
    spr = get_sprite((235, 235, 245), PINK, facing_to(p, mouse_world),
                     sleeve=PINK, shine=YEL)
    draw_sprite(surf, spr, sp)


def draw_hp(surf, hp):
    x, y, w, h = 30, H - 86, 220, 18
    pygame.draw.rect(surf, (40, 20, 40), (x, y, w, h))
    col = GREEN if hp > 50 else YEL if hp > 25 else RED
    pygame.draw.rect(surf, col, (x, y, int(w * hp / PLAYER_HP), h))
    pygame.draw.rect(surf, (255, 255, 255), (x, y, w, h), 2)
    surf.blit(font.render(f"HP {hp}", True, (255, 255, 255)), (x + w + 10, y - 1))


def draw_minimap(surf, g, mini, cam, accent):
    mx, my = W - mapdraw.MM_W - 16, 70
    kx, ky = mapdraw.MM_W / WORLD_W, mapdraw.MM_H / WORLD_H
    surf.blit(mini, (mx, my))
    pygame.draw.rect(surf, (255, 255, 255),
                     (mx + cam.x * kx, my + cam.y * ky, W * kx, H * ky), 1)
    for n in g["npcs"]:
        pygame.draw.circle(surf, CYAN if n.happy else YEL,
                           (mx + n.pos.x * kx, my + n.pos.y * ky), 3)
    p = g["player"]
    pygame.draw.circle(surf, PINK, (mx + p.x * kx, my + p.y * ky), 4)
    pygame.draw.rect(surf, accent, (mx, my, mapdraw.MM_W, mapdraw.MM_H), 2)


def draw_banner(surf, g):
    if g["banner_t"] <= 0:
        return
    back = pygame.Surface((W, 36 * len(g["banner"]) + 14))   # тёмная подложка
    back.set_alpha(160)
    surf.blit(back, (0, 150))
    for i, line in enumerate(g["banner"]):
        s = mid.render(line, True, YEL if i == 0 else CYAN)
        surf.blit(s, (W / 2 - s.get_width() / 2, 160 + i * 36))


def draw_hud(surf, g, mini, cam, accent):
    rep = g["rep"]
    col = CYAN if rep >= 70 else YEL if rep >= 40 else RED
    surf.blit(mid.render(f"РЕПУТАЦИЯ {rep}", True, col), (30, 28))
    surf.blit(font.render(f"ЭТАЖ {g['floor']}/{FLOORS}", True, accent), (30, 64))
    helped = sum(n.helped for n in g["npcs"])
    surf.blit(font.render(f"ПОМОГЛИ: {helped}/{len(g['npcs'])}", True, CYAN), (30, 88))
    pts = save.fmt(save.run_points(g["rep_log"]))
    surf.blit(font.render(f"ОЧКИ ЗА ЗАБЕГ: {pts}", True, (200, 200, 230)), (30, 112))
    tm = mid.render(f"{max(0, g['time']):05.1f}", True, CYAN if g["time"] > 15 else PINK)
    surf.blit(tm, (W - 30 - tm.get_width(), 28))
    draw_minimap(surf, g, mini, cam, accent)
    draw_hp(surf, g["hp"])
    tip = font.render("WASD ходить · SHIFT бежать · Q (2 сек) говорить · "
                      "R рестарт · ESC меню", True, (150, 150, 190))
    surf.blit(tip, (30, H - 48))
    if g["state"] == "play":
        draw_banner(surf, g)


def _center(surf, fnt, s, color, y):
    img = fnt.render(s, True, color)
    surf.blit(img, (W / 2 - img.get_width() / 2, y))


def draw_end_screen(surf, g):
    surf.blit(tint((0, 0, 0), 170), (0, 0))
    st = g["state"]
    if st == "victory":
        _center(surf, big, "ШКОЛА ПРОЙДЕНА!", YEL, 40)
        for i, rep in enumerate(g["rep_log"]):
            row = f"ЭТАЖ {i + 1}:  репутация {rep:>3}  =  {save.fmt(save.points_for(rep)):>4} очк."
            _center(surf, mid, row, (230, 230, 250), 140 + i * 42)
        _center(surf, big, f"ИТОГО: {save.fmt(g['run_points'])} ОЧКОВ", GREEN, 375)
        _center(surf, font, "очки сохранены и видны в меню", (150, 150, 190), 445)
        _center(surf, mid, "ENTER — в меню  ·  R — играть заново", (255, 255, 255), 500)
        return
    if st == "win":
        rep = g["rep"]
        title, color = f"ЭТАЖ {g['floor']} ПРОЙДЕН", GREEN
        lines = [f"репутация {rep}  =  {save.fmt(save.points_for(rep))} очков",
                 "ENTER — на следующий этаж"]
    elif st == "lose":
        title, color, lines = "ВРЕМЯ ВЫШЛО", PINK, ["R — этаж заново  ·  ESC — меню"]
    else:
        title, color, lines = "ТЕБЕ ДОСТАЛОСЬ", RED, ["R — этаж заново  ·  ESC — меню"]
    _center(surf, big, title, color, H / 2 - 70)
    for i, line in enumerate(lines):
        _center(surf, mid, line, (255, 255, 255), H / 2 + 10 + i * 40)


def draw_crosshair(screen):
    mx, my = pygame.mouse.get_pos()
    pygame.draw.line(screen, CYAN, (mx - 10, my), (mx + 10, my), 2)
    pygame.draw.line(screen, CYAN, (mx, my - 10), (mx, my + 10), 2)
    pygame.draw.rect(screen, PINK, (mx - 2, my - 2, 4, 4))


def draw(screen, g, t):
    world, mini = get_map(g["floor"])
    accent = accent_for(g["floor"])
    cam = camera(g["player"])

    surf = pygame.Surface((W, H))
    surf.blit(world, (0, 0), pygame.Rect(int(cam.x), int(cam.y), W, H))
    surf.blit(tint(accent, int(14 + 10 * math.sin(t * 3))), (0, 0))  # неоновая пульсация

    draw_npcs(surf, g, cam, accent)
    draw_player(surf, g["player"], cam)
    for text_, pos, col, _ in g["floats"]:
        s = font.render(text_, True, col)
        sp = pos - cam
        surf.blit(s, (sp.x - s.get_width() / 2, sp.y))
    if g["hurt"] > 0:                                   # красная вспышка при ударе
        surf.blit(tint(RED, int(120 * g["hurt"] / 0.4)), (0, 0))
    draw_hud(surf, g, mini, cam, accent)
    if g["talk"] and g["state"] == "play":
        ui.draw_talk(surf, g, accent)
    if g["state"] != "play":
        draw_end_screen(surf, g)

    sh = g["shake"]
    sx = random.uniform(-sh, sh) if sh else 0
    sy = random.uniform(-sh, sh) if sh else 0
    screen.fill((0, 0, 0))
    screen.blit(surf, (sx, sy))
    draw_crosshair(screen)