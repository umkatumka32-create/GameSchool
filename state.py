"""Логика игры: этажи, движение, общение, репутация, победа/поражение."""
import random

import pygame

import save
import school
import talk as dialog
from npc import create_npcs
from settings import (ANGRY_COOLDOWN, ANGRY_HP, ANGRY_REP, FLEE_SPEED, FLEE_TIME,
                      FLOORS, GREEN, HEAL_ON_CLEAR, HOLD_TIME, INTERACT_R, PINK,
                      PLAYER_HP, RED, REP_START, RETRY_MIN_HP, RUN_SPEED, SAD_REP,
                      SPEED, STRESSED_REP, TIME_BASE, TIME_PER_NPC)


def start_floor(floor, hp, rep_log):
    rng = random.Random(floor * 7919)   # одинаковая расстановка при повторе этажа
    npcs = create_npcs(floor, rng)
    return {
        "floor": floor,
        "player": pygame.Vector2(school.SPAWN),
        "npcs": npcs,
        "time": TIME_BASE + TIME_PER_NPC * len(npcs),
        "hp": hp, "start_hp": hp,
        "rep": REP_START,                 # репутация этажа: только падает
        "rep_log": list(rep_log),         # репутация с уже пройденных этажей
        "base_log": list(rep_log),        # то же на начало этажа (для повтора)
        "talk": None,                     # открытое окно общения
        "hold": 0.0, "hold_npc": None,    # зажатие Q
        "need_release": False,
        "shake": 0.0, "hurt": 0.0,
        "banner": [f"ЭТАЖ {floor}  ·  ЛЮДЕЙ: {len(npcs)}",
                   "Подойди к человеку и зажми Q на 2 секунды"],
        "banner_t": 5.0,
        "floats": [],
        "run_points": 0.0,
        "state": "play",  # play / win / lose / dead / victory
    }


def new_game():
    return start_floor(1, PLAYER_HP, [])


def retry_floor(g):
    return start_floor(g["floor"], max(g["start_hp"], RETRY_MIN_HP), g["base_log"])


def next_floor(g):
    hp = min(PLAYER_HP, g["hp"] + HEAL_ON_CLEAR)
    return start_floor(g["floor"] + 1, hp, g["rep_log"])


def move(pos, delta):
    """Двигаем по осям отдельно, чтобы скользить вдоль стен."""
    for axis in (0, 1):
        new = pos.copy()
        new[axis] += delta[axis]
        r = pygame.Rect(new.x - 12, new.y - 12, 24, 24)
        if r.collidelist(school.SOLIDS) == -1:
            pos[axis] = new[axis]


def add_float(g, text, pos, color):
    g["floats"].append([text, pygame.Vector2(pos), color, 1.4])


def lose_rep(g, amount):
    """Репутацию можно только потерять, повысить её нельзя."""
    g["rep"] = max(0, g["rep"] - amount)
    add_float(g, f"-{amount} РЕП", g["player"] + (0, -56), PINK)


def hit(g, n, dmg):
    p = g["player"]
    g["hp"] = max(0, g["hp"] - dmg)
    g["hurt"] = 0.4
    g["shake"] = 14
    away = p - n.pos
    if away.length() > 0:
        move(p, away.normalize() * 40)   # отбрасывает назад
    add_float(g, f"-{dmg} HP", p + (0, -34), RED)


def _punish(g, n):
    """Что делает человек за неверную комбинацию — зависит от характера."""
    if n.trait == "злой":
        lose_rep(g, ANGRY_REP)
        hit(g, n, ANGRY_HP)
        n.cd = ANGRY_COOLDOWN
        return [f"{n.name} злится: -{ANGRY_HP} HP и репутация -{ANGRY_REP}",
                "Можно подойти и попробовать ещё раз"]
    if n.trait == "грустный":
        lose_rep(g, SAD_REP)
        n.flee_t = FLEE_TIME
        return [f"{n.name} расстроился: репутация -{SAD_REP}",
                "Он убегает! Догони и зажми Q на 2 секунды"]
    lose_rep(g, STRESSED_REP)            # в стрессе
    n.needs_math = True
    return [f"{n.name} в стрессе: репутация -{STRESSED_REP}",
            "Реши пример, чтобы попробовать снова"]


def talk_key(g, key):
    """Клавиша нажата, пока открыто окно общения."""
    t = g["talk"]
    if not t or t["phase"] == "result":
        return
    outcome = dialog.handle_key(t, key)
    if outcome == "cancel":
        g["talk"] = None
        g["need_release"] = True
    elif outcome == "success":
        n = t["npc"]
        n.helped, n.needs_math, n.flee_t = True, False, 0.0
        add_float(g, "ПОМОГ!", n.pos + (0, -40), GREEN)
        dialog.finish(t, True, [f"{n.name} доволен — спасибо!"])
    elif outcome == "fail":
        dialog.finish(t, False, _punish(g, t["npc"]))


def nearest_available(g):
    p = g["player"]
    near = [n for n in g["npcs"]
            if not n.helped and n.cd <= 0 and n.pos.distance_to(p) < INTERACT_R]
    return min(near, key=lambda n: n.pos.distance_to(p)) if near else None


def _update_hold(g, keys):
    n = nearest_available(g)
    if n and keys[pygame.K_q] and not g["need_release"]:
        if g["hold_npc"] is not n:
            g["hold_npc"], g["hold"] = n, 0.0
    else:
        g["hold_npc"], g["hold"] = None, 0.0


def _flee(n, p, dt):
    """Убегает от героя; если упёрся в стену — пробует обойти."""
    away = n.pos - p
    away = away.normalize() if away.length() > 0 else pygame.Vector2(1, 0)
    for angle in (0, 60, -60, 120, -120):
        before = n.pos.copy()
        move(n.pos, away.rotate(angle) * FLEE_SPEED * dt)
        if n.pos != before:
            return


def update(g, dt):
    if g["state"] != "play":
        return
    keys = pygame.key.get_pressed()
    if not keys[pygame.K_q]:
        g["need_release"] = False

    g["time"] -= dt
    g["banner_t"] = max(0, g["banner_t"] - dt)
    g["hurt"] = max(0, g["hurt"] - dt)
    g["shake"] = max(0, g["shake"] - 40 * dt)

    t = g["talk"]
    if t:                                   # идёт общение: герой стоит
        dialog.tick(t, dt)
        if t["phase"] == "result" and t["t"] <= 0:
            g["talk"] = None
            g["need_release"] = True
    else:
        d = pygame.Vector2(keys[pygame.K_d] - keys[pygame.K_a],
                           keys[pygame.K_s] - keys[pygame.K_w])
        if d.length() > 0:
            speed = RUN_SPEED if keys[pygame.K_LSHIFT] else SPEED
            move(g["player"], d.normalize() * speed * dt)
        _update_hold(g, keys)
        if g["hold_npc"]:                   # держим Q в круге человека
            g["hold"] += dt
            if g["hold"] >= HOLD_TIME:
                g["talk"] = dialog.start(g["hold_npc"], g["floor"])
                g["hold"], g["hold_npc"] = 0.0, None

    t = g["talk"]
    for n in g["npcs"]:
        n.cd = max(0, n.cd - dt)
        if n.flee_t > 0 and not n.helped:
            n.flee_t -= dt
            if not (t and t["npc"] is n and t["phase"] != "result"):
                _flee(n, g["player"], dt)
    for f in g["floats"]:
        f[1].y -= 30 * dt
        f[3] -= dt
    g["floats"] = [f for f in g["floats"] if f[3] > 0]

    if g["hp"] <= 0:
        g["state"] = "dead"
    elif g["talk"] is None and all(n.helped for n in g["npcs"]):
        g["rep_log"].append(g["rep"])       # репутация этого этажа записана
        if g["floor"] >= FLOORS:
            g["run_points"] = save.run_points(g["rep_log"])
            save.add_run(g["rep_log"], g["run_points"])
            g["state"] = "victory"
        else:
            g["state"] = "win"
    elif g["time"] <= 0:
        g["state"] = "lose"