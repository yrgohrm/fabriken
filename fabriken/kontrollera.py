"""Lärarverktyg: kontrollera en egen nivåfil (och eventuellt en lösning till den).

    python -m fabriken.kontrollera <nivåfil> [lösning.py]

Kontrollerar att nivån går att ladda, att komponenterna ligger på golvet, att det finns mål,
testfall och tips, och att testfallen går att starta. Med en lösning körs även snabbtestet.
"""

import os
import sys
from pathlib import Path

from .level import GRID_H, GRID_W, _level_id_from_file, load_level

PLC_EDGE = 12.2  # i scanläget ritas PLC:n från ruta 12,25 och åt höger


def check(level_path, solution=None):
    """Returnerar (fel, varningar, info) som listor med text."""
    errors, warnings, info = [], [], []
    path = Path(level_path).resolve()
    if not path.is_file():
        return [f"Hittar ingen fil: {path}"], [], []
    level_id = _level_id_from_file(path)
    try:
        level = load_level(level_id, levels={level_id: path})
    except Exception as e:  # noqa: BLE001
        return [f"Nivån går inte att ladda: {type(e).__name__}: {e}"], [], []
    if level.id != level_id:
        errors.append(f"Filnamnet börjar med '{level_id}' men nivån har id '{level.id}'. De måste vara samma.")
    info.append(f"Nivå {level.id}: {level.title} ({'scanläge' if level.mode == 'plc' else 'skriptläge'}, "
                f"pass {level.session if level.session is not None else '– (övrigt)'})")

    for c in level.components:
        x, y, w, h = c.tiles()
        where = c.name or type(c).__name__
        if x < 0 or y < 0 or x + w > GRID_W or y + h > GRID_H:
            errors.append(f"{where} ligger utanför golvet (rutor {x}–{x + w}, {y}–{y + h}; golvet är "
                          f"{GRID_W} × {GRID_H}).")
        elif level.mode == "plc" and x + w > PLC_EDGE:
            warnings.append(f"{where} ligger under PLC:n (x + bredd = {x + w}). Håll x + bredd ≤ 12 i scanläget.")

    from .sequence import TestSequence
    has_seq = any(isinstance(c, TestSequence) for c in level.components)
    if not (level.goals or level.fail_rules or has_seq):
        warnings.append("Nivån har inga mål, inga fail_if och ingen testsekvens – den blir en sandlåda utan rättning.")
    if not level.scenarios:
        warnings.append("Nivån har inga testfall (level.scenario). Ett testfall räcker, men flera testar bättre.")
    if level.scenarios and all(sc.stars >= 2 for sc in level.scenarios):
        errors.append("Alla testfall är kantfall (stars=2). Minst ett testfall måste vara vanligt.")
    if not level.hints:
        warnings.append("Nivån har inga tips (level.hint). Tips hjälper elever som fastnar.")
    if not level.description:
        warnings.append("Nivån saknar beskrivning.")

    for i, sc in enumerate(level.all_scenarios()):
        try:
            fresh = load_level(level_id, levels={level_id: path})
            from .engine import Simulation
            Simulation(fresh, i, quiet=True)
        except Exception as e:  # noqa: BLE001
            errors.append(f"Testfallet '{sc.name}' går inte att starta: {type(e).__name__}: {e}")
    info.append(f"{len(level.all_scenarios())} testfall, {len(level.hints)} tips, "
                f"{sum(1 for g in level.goals if g.optional)} extramål")

    if level.mode == "plc":
        from .plc import assign_addresses, auto_signals, Signal
        sigs = auto_signals(level) + [Signal(n, d, num) for n, d, num, _ in level.custom_signals]
        sigs = [s for s in sigs if s.direction == "in"] + [s for s in sigs if s.direction == "out"]
        assign_addresses(sigs)
        info.append("Signaler: " + ", ".join(f"{s.address} {s.name}" for s in sigs))

    if solution is not None and not errors:
        os.environ["FABRIKEN_NIVAER"] = str(path.parent)
        from .level import compute_stars
        from .quicktest import run_quick_test, summarize
        results = run_quick_test(level, solution)
        stars = compute_stars(level, results)
        info.append(f"Lösningen fick {stars} stjärnor.")
        for name, ok, why, edge in summarize(level, results):
            if not ok:
                warnings.append(f"Lösningen klarar inte testfallet '{name}': {why}")
        if stars < 3:
            warnings.append("En lösning bör få 3 stjärnor – annars är nivån kanske för svår eller felaktig.")
    return errors, warnings, info


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or len(argv) > 2:
        print(__doc__)
        return 2
    errors, warnings, info = check(argv[0], argv[1] if len(argv) > 1 else None)
    for line in info:
        print("  " + line)
    for line in warnings:
        print("⚠ " + line)
    for line in errors:
        print("✖ " + line)
    print("\nNivån ser bra ut!" if not errors and not warnings else
          "\nInga fel, men titta på varningarna." if not errors else "\nRätta felen ovan.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
