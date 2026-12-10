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


def record(level_id, stars):
    """Spara resultatet av ett snabbtest. Returnerar nivåns post."""
    data = load()
    entry = data.setdefault(level_id, {"best_stars": 0, "attempts": 0, "failed": 0})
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
