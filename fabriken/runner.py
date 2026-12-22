"""Det eleven använder: ``start_level()``, ``wait()`` och (i scanläget) ``run_plc()``."""

import os
import random
import sys
import threading

from . import __version__, progress, quicktest
from .engine import COMPLETED, Simulation
from .errors import FabrikenFel, safe_print
from .level import compute_stars, load_level
from .plc import WATCHDOG, Plc, check_scan_function
from .rerun import Rerunner

_handle = None
_rerunner = None  # kör om programmet vid klick (se rerun.py)


class LevelHandle:
    """Det ``start_level()`` returnerar. Komponenterna nås som ``level.namn``."""

    def __init__(self, sim):
        object.__setattr__(self, "_sim", sim)

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        comp = self._sim.level.component(name)
        if comp is None or not comp.listed:
            names = ", ".join(self._names()) or "(inga)"
            raise AttributeError(f"Nivån har ingen komponent som heter '{name}'. Det här finns: {names}")
        return comp

    def __setattr__(self, name, value):
        raise FabrikenFel(
            f"Du kan inte ändra level.{name}. Spara värden i en egen variabel istället, t.ex. {name} = ..."
        )

    def __dir__(self):
        return self._names() + ["wait", "time"]

    def _names(self):
        return [c.name for c in self._sim.level.components if c.name and c.listed]

    def wait(self, seconds):
        """Vänta ett antal sekunder medan fabriken fortsätter att gå."""
        _check_seconds(seconds)
        self._sim.wait(seconds)

    @property
    def time(self):
        """Hur många sekunder nivån har varit igång."""
        return round(self._sim.time, 2)

    def __repr__(self):
        return f"<Nivå {self._sim.level.full_name}>"


def _check_seconds(seconds):
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise FabrikenFel(f"wait() vill ha ett tal i sekunder, t.ex. wait(3). Du skickade {seconds!r}.")
    if seconds < 0:
        raise FabrikenFel("Det går inte att vänta en negativ tid.")


def _script_path():
    """Sökvägen till elevens program, om den går att hitta (behövs för snabbtestet)."""
    main = sys.modules.get("__main__")
    path = getattr(main, "__file__", None)
    if path and os.path.isfile(path) and path.endswith(".py"):
        return path
    return None


def _prepare(level):
    """Kör snabbtestet (om det går) och välj vilket testfall fönstret ska visa.

    Returnerar (index, rader för panelen, stjärnor, tips)."""
    env = os.environ.get
    safe_print(f"Fabriken {__version__} – Nivå {level.id}: {level.title}")
    scenarios = level.all_scenarios()
    script = _script_path()
    rows = stars = record = None
    hints = []
    if env("FABRIKEN_SCENARIO") is not None:
        index = int(env("FABRIKEN_SCENARIO"))
    elif script and env("FABRIKEN_QUICKTEST", "1") != "0" and not _is_sandbox(level):
        safe_print(f"Testar ditt program mot {len(scenarios)} testfall …")
        results = quicktest.run_quick_test(level, script)
        stars = compute_stars(level, results)
        sd = level.score_def
        score = results[sd["scenario"]].get("score") if sd is not None and sd["scenario"] < len(results) else None
        entry = progress.record(level.id, stars, score, sd)
        if score is not None and stars > 0:
            record = {"name": sd["name"], "unit": sd["unit"], "value": score,
                      "best": entry.get("best_score"), "new": entry.get("new_record", False)}
        hints = level.hints[:min(len(level.hints), entry.get("failed", 0))]
        rows = quicktest.summarize(level, results)
        quicktest.print_report(level, rows, stars, hints, record)
        failed = [i for i, r in enumerate(results) if r.get("state") != COMPLETED]
        index = failed[0] if failed else random.randrange(len(scenarios))
    else:
        index = 0
    if len(scenarios) > 1:
        safe_print(f'\nFönstret visar testfallet "{scenarios[index % len(scenarios)].name}".')
    return index, rows, stars, hints, record


def _is_sandbox(level):
    """En sandlåda har inga mål eller testfall – då finns inget att testa."""
    return not (level.goals or level.scenarios or level.fail_rules)


def _new_sim(level, index, rows, stars, hints, record=None):
    sim = Simulation(level, index)
    sim.record = record
    sim.test_results = rows
    sim.stars = stars
    sim.hints = hints
    return sim


def start_level(name):
    """Starta en nivå, t.ex. ``level = start_level("0-1")``. Öppnar fabriksfönstret.

    Först körs ett snabbtest där programmet provas mot alla nivåns testfall. Sedan visas
    ett av testfallen i fönstret – det första som misslyckades, annars ett slumpvis valt."""
    global _handle, _rerunner
    if _rerunner is not None and _rerunner.thread is threading.current_thread() and not _rerunner.started:
        _rerunner.started = True  # programmet körs om efter ett klick – fönstret är redan öppet
        _handle = LevelHandle(_rerunner.sim)
        return _handle
    if _handle is not None:
        raise FabrikenFel("start_level() får bara anropas en gång per program.")
    level = load_level(name)
    if level.mode == "plc":
        raise FabrikenFel(
            f"Nivå {level.id} är en PLC-nivå. Skriv en funktion def scan(io, mem): och starta den med "
            f'run_plc("{level.id}", scan).'
        )

    if os.environ.get("FABRIKEN_TESTMODE") == "1":  # vi är en testprocess i snabbtestet
        sim = Simulation(level, int(os.environ.get("FABRIKEN_SCENARIO", "0")), quiet=True)
        quicktest.enter_test_mode(sim)
        _handle = LevelHandle(sim)
        return _handle

    sim = _new_sim(level, *_prepare(level))
    from .app import App

    script = _script_path()
    if level.on_rerun is not None and script:
        _rerunner = Rerunner(sim, script)
    App(sim, _rerunner).start()
    _handle = LevelHandle(sim)
    return _handle


def run_plc(name, scan):
    """Kör en PLC-nivå: ``scan(io, mem)`` anropas var 50:e millisekund tills fönstret stängs.

    ``io``  – in- och utgångar, t.ex. ``io.start_button`` och ``io.conveyor = True``
    ``mem`` – ditt eget minne som finns kvar mellan scanningarna, t.ex. ``mem.motor``"""
    global _handle
    if _handle is not None:
        raise FabrikenFel("run_plc() får bara anropas en gång per program.")
    check_scan_function(scan)
    level = load_level(name)
    if level.mode != "plc":
        raise FabrikenFel(
            f"Nivå {level.id} är ingen PLC-nivå. Starta den med level = start_level(\"{level.id}\")."
        )
    _handle = True

    if os.environ.get("FABRIKEN_TESTMODE") == "1":
        sim = Simulation(level, int(os.environ.get("FABRIKEN_SCENARIO", "0")), quiet=True)
        sim.plc = Plc(sim, scan)
        quicktest.enter_test_mode(sim)
        sim.plc.serve()  # testprocessen avslutas av TestRunner
        return

    sim = _new_sim(level, *_prepare(level))
    # I Thonnys debugger får en scan ta hur lång tid som helst (man stegar ju rad för rad).
    sim.plc = Plc(sim, scan, watchdog=None if sys.gettrace() is not None else WATCHDOG)
    from .app import App

    App(sim).start()
    sim.plc.serve()


def wait(seconds):
    """Vänta ett antal sekunder medan fabriken fortsätter att gå, t.ex. ``wait(3)``."""
    if _handle is None:
        raise FabrikenFel('Starta en nivå först: level = start_level("...")')
    _handle.wait(seconds)
