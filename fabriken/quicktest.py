"""Snabbtestet: kör elevens program mot alla testfall, utan fönster och snabbare än verklig tid.

Varje testfall körs i en egen process (samtidigt). I processen startar ``start_level()`` i
testläge (miljövariabeln FABRIKEN_TESTMODE=1): simuleringen går så fort den kan, och när nivån
är avgjord skrivs resultatet ut som en rad ``FABRIKEN-RESULT {...}`` och processen avslutas.
"""

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from .errors import safe_print
from .level import compute_stars

RESULT_PREFIX = "FABRIKEN-RESULT "
REAL_TIMEOUT = 45  # sekunder verklig tid för hela snabbtestet


# ======================================================================  i testprocessen

def enter_test_mode(sim):
    """Starta simuleringen i testläge (anropas från start_level i testprocessen)."""
    from .app import TestRunner

    def excepthook(exc_type, value, tb):
        sim.student_error = f"{exc_type.__name__}: {value}"

    sys.excepthook = excepthook

    real_sleep = time.sleep

    def sleep(seconds):
        if threading.current_thread() is threading.main_thread() and seconds > 0:
            sim.wait(seconds)
        else:
            real_sleep(seconds)

    time.sleep = sleep  # time.sleep(3) i elevens kod går också i simulerad tid
    TestRunner(sim).start()


# ======================================================================  i elevens process

def run_quick_test(level, script):
    """Kör alla testfall och returnera en lista med resultat (en dict per testfall)."""
    scenarios = level.all_scenarios()
    script = Path(script).resolve()
    env = dict(os.environ, FABRIKEN_TESTMODE="1", PYTHONIOENCODING="utf-8")
    for key in ("FABRIKEN_HEADLESS", "FABRIKEN_AUTOCLOSE", "FABRIKEN_SCREENSHOT"):
        env.pop(key, None)
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    procs = []
    for i in range(len(scenarios)):
        procs.append(subprocess.Popen(
            [sys.executable, str(script)], cwd=str(script.parent),
            env=dict(env, FABRIKEN_SCENARIO=str(i)),
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            creationflags=flags,
        ))
    deadline = time.monotonic() + REAL_TIMEOUT
    results = []
    for i, p in enumerate(procs):
        try:
            out, err = p.communicate(timeout=max(0.1, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
            results.append({"scenario": i, "state": "timeout",
                            "message": "Testet tog för lång tid. Har programmet en loop som aldrig tar slut?"})
            continue
        results.append(_parse(i, out.decode("utf-8", "replace"), err.decode("utf-8", "replace")))
    return results


def _parse(i, out, err):
    for line in reversed(out.splitlines()):
        if line.startswith(RESULT_PREFIX):
            try:
                return json.loads(line[len(RESULT_PREFIX):])
            except ValueError:
                break
    lines = [ln.strip() for ln in err.splitlines() if ln.strip()]
    return {"scenario": i, "state": "error", "error": lines[-1] if lines else "Okänt fel"}


def explain(result):
    """Kort förklaring på svenska av varför ett testfall inte klarades ('' om det klarades)."""
    why = _explain(result)
    if why and result.get("busy_loop") and not result.get("error"):
        why += " (Din loop saknar wait() – lägg wait(0.05) sist i loopen, så att fabriken hinner med.)"
    return why


def _explain(result):
    state = result.get("state")
    if state == "completed":
        return ""
    error = result.get("error")
    if error:
        if error.startswith("EOFError"):
            return "Programmet använder input() – det går inte att svara på frågor i snabbtestet."
        return f"Programmet kraschade: {error}"
    if state == "failed":
        return result.get("message", "Misslyckades")
    if state == "timeout":
        return result.get("message", "Testet tog för lång tid.")
    unmet = result.get("unmet") or []
    if unmet:
        return "Inte uppfyllt: " + "; ".join(unmet)
    return "Målen var inte uppfyllda tillräckligt länge."


def summarize(level, results):
    """Lista med (namn, klarat, förklaring, kantfall) för panelen och utskriften."""
    rows = []
    for sc, r in zip(level.all_scenarios(), results):
        rows.append((sc.name, r.get("state") == "completed", explain(r), sc.stars >= 2))
    return rows


def stars_text(stars):
    return "★" * stars + "☆" * (3 - stars)


def _num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def record_text(record):
    txt = f"{record['name']}: {_num(record['value'])} {record['unit']}"
    if record["new"]:
        return txt + "  – NYTT REKORD!"
    if record["best"] is not None and record["best"] != record["value"]:
        return txt + f"  (ditt rekord: {_num(record['best'])} {record['unit']})"
    return txt


def print_report(level, rows, stars, hints, record=None):
    safe_print(f"\nSnabbtest av nivå {level.id} – {len(rows)} testfall:")
    for name, ok, why, edge in rows:
        tag = " (kantfall)" if edge else ""
        safe_print(f"  {'✅' if ok else '❌'} {name}{tag}" + ("" if ok else f"\n       {why}"))
    safe_print(f"\nStjärnor: {stars_text(stars)}")
    if stars == 0:
        safe_print("Inte klar än – ändra koden och kör igen.")
    elif stars < 3:
        what = "kantfallen" if stars == 1 else "extrauppgiften"
        safe_print(f"Nivån är klar! Vill du ha fler stjärnor: klara även {what}.")
    else:
        safe_print("Full pott – snyggt jobbat!")
    if record is not None:
        safe_print(("🏆 " if record["new"] else "⏱ ") + record_text(record))
    if hints and stars == 0:
        safe_print("")
        for i, h in enumerate(hints, 1):
            safe_print(f"💡 Tips {i}: {h}")


__all__ = ["run_quick_test", "summarize", "print_report", "compute_stars", "enter_test_mode"]
