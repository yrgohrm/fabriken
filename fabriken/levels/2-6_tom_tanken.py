"""Nivå 2-6: Töm tanken. Begrepp: samma beräkning som i 2-5, men åt andra hållet."""
from fabriken.components import Tank, Valve
from fabriken.level import Level

TARGET = 200

level = Level(
    id="2-6",
    title="Töm till rätt nivå",
    description=(
        f"Tappa ur vatten tills det är {TARGET} liter kvar i tanken. Öppna ventilen, vänta lagom länge "
        "och stäng den.\n\n"
        "Ventilens flöde står i level.valve.flow (liter per minut). "
        "Ditt program testas med olika nivåer i tanken."
    ),
)

tank = level.add(Tank("tank", 6, 3, capacity=1000, level=700, size=5))
valve = level.add(Valve("valve", 8, 11, tank, flow=3000))

level.goal(f"Tanken innehåller {TARGET - 15}–{TARGET + 15} liter", lambda: abs(tank._level - TARGET) <= 15)
level.goal("Ventilen är stängd", lambda: not valve.is_open)


def set_level(liters):
    return lambda: tank._set_level(liters)


level.scenario("700 liter", set_level(700))
level.scenario("455 liter", set_level(455))
level.scenario("930 liter", set_level(930))
level.scenario("Nästan klart: 240 liter", set_level(240), stars=2)

level.hint("Hur många liter ska bort? Det är nivån minus 200.")
level.hint("Flödet anges i liter per MINUT. Dela med 60 för att få liter per sekund.")
level.hint("tid = ska_bort / liter_per_sekund. Öppna ventilen, wait(tid), stäng ventilen.")
