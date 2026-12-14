"""Сохранение очков в файл save.json рядом с игрой и подсчёт очков."""
import json
import os

from settings import POINTS_PER_100_REP

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")
DEFAULT = {"total": 0.0, "best": 0.0, "last": []}


def points_for(rep):
    """100 репутации = 10 очков."""
    return rep * POINTS_PER_100_REP / 100


def run_points(rep_log):
    return round(sum(points_for(r) for r in rep_log), 1)


def fmt(x):
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def load():
    try:
        with open(PATH, encoding="utf-8") as f:
            return {**DEFAULT, **json.load(f)}
    except (OSError, ValueError, TypeError):
        return dict(DEFAULT)


def add_run(rep_log, points):
    """Записать результат пройденной игры (5 этажей)."""
    data = load()
    data["total"] = round(data["total"] + points, 1)
    data["best"] = max(data["best"], points)
    data["last"] = list(rep_log)
    try:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        pass
    return data