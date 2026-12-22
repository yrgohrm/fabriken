"""Nivå 5-5: Fyll tre tankar. Begrepp: funktion som styr komponenter, while i funktionen."""
from fabriken.components import Pump, Tank
from fabriken.level import Level

TARGETS = (300, 500, 800)

level = Level(
    id="5-5",
    title="Fyll tre tankar",
    order=0.5,
    description=(
        "Fyll tank_1 till 300 liter, tank_2 till 500 liter och tank_3 till 800 liter. "
        "En tank som redan har tillräckligt ska inte fyllas på.\n\n"
        "Skriv en funktion fill(pump, tank, target) och anropa den en gång per tank."
    ),
)

tanks, pumps = [], []
for i, x in enumerate((1, 7, 13), start=1):
    t = level.add(Tank(f"tank_{i}", x, 3, capacity=1000, level=0, size=4))
    tanks.append(t)
    pumps.append(level.add(Pump(f"pump_{i}", x + 1, 9, t, flow=6000)))
expect = {"start": (0, 0, 0)}


def levels(*liters):
    def setup():
        for t, lvl in zip(tanks, liters):
            t._set_level(lvl)
        expect["start"] = liters
    return setup


def right_level(i):
    start, target = expect["start"][i], TARGETS[i]
    if start >= target:
        return abs(tanks[i]._level - start) <= 15
    return target - 1 <= tanks[i]._level <= target + 25  # tank.level avrundas, därav − 1


level.scenario("Tomma tankar", levels(0, 0, 0))
level.scenario("Olika nivåer", levels(120, 340, 510))
level.scenario("tank_1 har redan för mycket", levels(450, 100, 700), stars=2)

level.fail_if("En tank svämmade över!", lambda: any(t.has_overflowed for t in tanks))
for i, target in enumerate(TARGETS):
    level.goal(f"tank_{i + 1} är fylld till {target} liter", lambda i=i: right_level(i))
level.goal("Alla pumpar står still", lambda: not any(p._running for p in pumps))

level.hint("Funktionen är din lösning från 4-5, men med pump, tank och target i stället för fasta namn och tal.")
level.hint("Inuti funktionen: pump.start(), while tank.level < target: wait(0.05), pump.stop()")
level.hint("Anropa: fill(level.pump_1, level.tank_1, 300)")
