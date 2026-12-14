"""Общение: запомнить комбинацию и ввести её (и решить пример для 'в стрессе')."""
import random

import pygame

from settings import COMBO_BASE_LEN, RESULT_TIME, SHOW_TIME

WASD_KEYS = {pygame.K_w: "W", pygame.K_a: "A", pygame.K_s: "S", pygame.K_d: "D"}
DIGIT_KEYS = {pygame.K_1: "1", pygame.K_2: "2", pygame.K_3: "3", pygame.K_4: "4",
              pygame.K_KP1: "1", pygame.K_KP2: "2", pygame.K_KP3: "3", pygame.K_KP4: "4"}
NUM_KEYS = {getattr(pygame, f"K_{i}"): str(i) for i in range(10)}
NUM_KEYS.update({getattr(pygame, f"K_KP{i}"): str(i) for i in range(10)})
ENTER = (pygame.K_RETURN, pygame.K_KP_ENTER)


def combo_length(floor):
    return COMBO_BASE_LEN + (floor - 1) // 2


def new_combo(floor):
    """Комбинация из клавиш WASD или из цифр 1-4."""
    alphabet = random.choice(["WASD", "1234"])
    return alphabet, [random.choice(alphabet) for _ in range(combo_length(floor))]


def new_math():
    """Пример не слишком лёгкий и не слишком сложный: (текст, ответ)."""
    op = random.choice("+-*/")
    if op == "+":
        a, b = random.randint(12, 79), random.randint(12, 79)
        ans = a + b
    elif op == "-":
        a = random.randint(40, 99)
        b = random.randint(12, a - 10)
        ans = a - b
    elif op == "*":
        a, b = random.randint(3, 12), random.randint(3, 12)
        ans = a * b
    else:
        b, ans = random.randint(3, 12), random.randint(3, 12)
        a = b * ans
    sign = {"+": "+", "-": "-", "*": "×", "/": "÷"}[op]
    return f"{a} {sign} {b}", ans


def start(npc, floor):
    talk = {"npc": npc, "floor": floor, "phase": "show", "t": 0.0, "flash": 0.0,
            "typed": [], "text": "", "ok": False, "lines": []}
    if npc.needs_math:
        _begin_math(talk)
    else:
        _begin_show(talk)
    return talk


def _begin_show(talk):
    alphabet, combo = new_combo(talk["floor"])
    talk.update(phase="show", alphabet=alphabet, combo=combo, t=SHOW_TIME, typed=[])


def _begin_input(talk):
    talk.update(phase="input", typed=[])


def _begin_math(talk):
    question, answer = new_math()
    talk.update(phase="math", question=question, answer=answer, text="")


def finish(talk, ok, lines):
    talk.update(phase="result", ok=ok, lines=lines, t=RESULT_TIME)


def tick(talk, dt):
    talk["flash"] = max(0, talk["flash"] - dt)
    if talk["phase"] == "show":
        talk["t"] -= dt
        if talk["t"] <= 0:           # время вышло: комбинацию прячем
            _begin_input(talk)
    elif talk["phase"] == "result":
        talk["t"] -= dt


def handle_key(talk, key):
    """Нажатие клавиши в окне общения. Возвращает 'success' / 'fail' / 'cancel' / None."""
    ph = talk["phase"]
    if key == pygame.K_ESCAPE and ph != "result":
        return "cancel"
    if ph == "show":
        if key in ENTER or key == pygame.K_SPACE:      # "я запомнил"
            _begin_input(talk)
    elif ph == "input":
        if key == pygame.K_BACKSPACE:
            if talk["typed"]:
                talk["typed"].pop()
            return None
        keys = WASD_KEYS if talk["alphabet"] == "WASD" else DIGIT_KEYS
        if key in keys:
            talk["typed"].append(keys[key])
            if len(talk["typed"]) == len(talk["combo"]):
                return "success" if talk["typed"] == talk["combo"] else "fail"
    elif ph == "math":
        if key == pygame.K_BACKSPACE:
            talk["text"] = talk["text"][:-1]
        elif key in NUM_KEYS and len(talk["text"]) < 4:
            talk["text"] += NUM_KEYS[key]
        elif key in ENTER and talk["text"]:
            if int(talk["text"]) == talk["answer"]:
                _begin_show(talk)                      # пример решён: новая попытка
            else:
                _begin_math(talk)                      # неверно: другой пример, без штрафа
                talk["flash"] = 1.2
    return None