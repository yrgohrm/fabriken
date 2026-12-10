"""Elevens framsteg: sparas lokalt i en JSON-fil.

Var filen ligger: mappen i miljövariabeln FABRIKEN_DATA, annars %APPDATA%\\Fabriken (Windows).
"""

import datetime
import json
import os
from pathlib import Path

FILENAME = "framsteg.json"


def data_dir():
    env = os.environ.get("FABRIKEN_DATA")
    if env:
        return Path(env)
    base = os.environ.get("APPDATA")
    return Path(base) / "Fabriken" if base else Path.home() / ".fabriken"


def load():
    try:
        with open(data_dir() / FILENAME, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save(data):
    folder = data_dir()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        tmp = folder / (FILENAME + ".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, folder / FILENAME)
    except OSError:
        pass  # framsteg är trevligt men får aldrig stoppa eleven


def record(level_id, stars, score=None, score_def=None):
    """Spara resultatet av ett snabbtest. Returnerar nivåns post.

    ``score`` är ett rekordvärde (se Level.score). ``entry["new_record"]`` blir True om det slog
    det gamla rekordet."""
    data = load()
    entry = data.setdefault(level_id, {"best_stars": 0, "attempts": 0, "failed": 0})
    entry.pop("new_record", None)
    if score is not None and score_def is not None and stars > 0:
        best = entry.get("best_score")
        lower = score_def.get("lower_is_better", True)
        if best is None or (score < best if lower else score > best):
            entry["new_record"] = best is not None
            entry["best_score"] = score
        entry["last_score"] = score
        entry["score_name"] = score_def["name"]
        entry["score_unit"] = score_def["unit"]
        entry["lower_is_better"] = lower
    entry["attempts"] = entry.get("attempts", 0) + 1
    if stars == 0:
        entry["failed"] = entry.get("failed", 0) + 1
    entry["last_stars"] = stars
    entry["best_stars"] = max(entry.get("best_stars", 0), stars)
    entry["last_run"] = datetime.datetime.now().isoformat(timespec="seconds")
    if stars > 0 and "first_completed" not in entry:
        entry["first_completed"] = entry["last_run"]
    save(data)
    return entry
