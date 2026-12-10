"""Nivå 2-3: Fyll tanken. Begrepp: variabler, beräkningar med enheter, att vänta en beräknad tid."""
from fabriken.components import Pump, Tank
from fabriken.level import Level

TARGET = 800

level = Level(
    id="2-3",
    title="Fyll tanken",
    description=(
        f"Fyll tanken till {TARGET} liter. Tanken rymmer 1000 liter – fyll inte för mycket!\n\n"
        "Pumpens flöde står i level.pump.flow (liter per minut). Läs av nivån med kod, "
        "räkna ut hur många sekunder pumpen ska gå, och använd wait(...).\n\n"
        "Ditt program testas med olika nivåer i tanken."
    ),
)

tank = level.add(Tank("tank", 8, 4, capacity=1000, level=300, size=5))
pump = level.add(Pump("pump", 3, 6, tank, flow=2400))

level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)
level.goal(f"Tanken innehåller {TARGET - 20}–{TARGET + 20} liter", lambda: abs(tank._level - TARGET) <= 20)
level.goal("Pumpen står still", lambda: not pump.is_running)


def set_level(liters):
    return lambda: tank._set_level(liters)


level.scenario("300 liter", set_level(300))
level.scenario("455 liter", set_level(455))
level.scenario("600 liter", set_level(600))
level.scenario("Nästan full: 760 liter", set_level(760), stars=2)

level.hint("Hur många liter fattas? fattas = 800 - level.tank.level")
level.hint("Flödet anges i liter per MINUT. Dela med 60 för att få liter per sekund.")
level.hint("tid = fattas / liter_per_sekund. Starta pumpen, wait(tid), stoppa pumpen.")
