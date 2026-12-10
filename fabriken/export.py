"""Export av elevens framsteg till en fil som lämnas in på lärplattformen.

Eleven kör ``uppgifter/00_exportera_framsteg.py`` (eller ``export_progress()``). Filen
``framsteg_<namn>.json`` hamnar i samma mapp som programmet.
"""

import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from . import __version__, progress
from .errors import FabrikenFel, safe_print

EXPORT_FORMAT = 1


def _safe_filename(name):
    name = re.sub(r"[^\w\- ]", "", name, flags=re.UNICODE).strip()
    return re.sub(r"\s+", "_", name) or "elev"


def _script_dir():
    main = sys.modules.get("__main__")
    path = getattr(main, "__file__", None)
    return Path(path).resolve().parent if path else Path.cwd()


def export_progress(name=None, folder=None):
    """Spara framstegen i en fil att lämna in. Frågar efter namnet om det inte anges.

    Returnerar sökvägen till filen."""
    data = progress.load()
    saved_name = data.get("_name", "")
    if name is None:
        prompt = f"Ditt namn [{saved_name}]: " if saved_name else "Ditt namn (för- och efternamn): "
        name = input(prompt).strip() or saved_name
    name = str(name).strip()
    if not name:
        raise FabrikenFel("Du måste skriva ditt namn så att läraren vet vems framsteg det är.")
    data["_name"] = name
    progress.save(data)

    levels = {k: v for k, v in data.items() if not k.startswith("_")}
    payload = {
        "fabriken_export": EXPORT_FORMAT,
        "version": __version__,
        "name": name,
        "exported": datetime.datetime.now().isoformat(timespec="seconds"),
        "levels": levels,
    }
    target = Path(folder) if folder is not None else _script_dir()
    target.mkdir(parents=True, exist_ok=True)
    path = target / f"framsteg_{_safe_filename(name)}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    stars = sum(min(3, v.get("best_stars", 0)) for v in levels.values())
    done = sum(1 for v in levels.values() if v.get("best_stars", 0) > 0)
    safe_print(f"\nKlart! {done} nivåer klara och {stars} stjärnor.")
    safe_print(f"Filen sparades här:\n  {path}")
    safe_print("Lämna in den filen på lärplattformen.")
    if sys.platform == "win32" and os.environ.get("FABRIKEN_HEADLESS") != "1":
        try:
            subprocess.Popen(["explorer", "/select,", str(path)])
        except OSError:
            pass
    return path
