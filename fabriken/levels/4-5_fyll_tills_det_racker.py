"""Nivå 4-5: Fyll tills det räcker. Begrepp: while-loop som väntar på ett villkor."""
from fabriken.components import Pump, Tank
from fabriken.level import Level

TARGET = 750

level = Level(
    id="4-5",
    title="Fyll tills det räcker",
    order=1.5,
    description=(
        f"Fyll tanken till {TARGET} liter. Den här gången vet du inte pumpens flöde – det är olika varje "
        "gång. Titta i stället på nivån medan pumpen går, och stoppa när det räcker.\n\n"
        "Är det redan tillräckligt mycket i tanken behövs ingen påfyllning."
    ),
)

tank = level.add(Tank("tank", 8, 4, capacity=1000, level=200, size=5))
pump = level.add(Pump("pump", 3, 6, tank, flow=3000))
expect = {"start": 200}


def situation(liters, flow):
    def setup():
        tank._set_level(liters)
        pump._flow = flow
        expect["start"] = liters
    return setup


def right_level():
    if expect["start"] >= TARGET:
        return abs(tank._level - expect["start"]) <= 15
    return TARGET - 1 <= tank._level <= TARGET + 25  # tank.level avrundas, därav − 1


level.scenario("200 liter, snabb pump", situation(200, 6000))
level.scenario("200 liter, långsam pump", situation(200, 2400))
level.scenario("615 liter", situation(615, 3000))
level.scenario("Redan 800 liter", situation(800, 3000), stars=2)

level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)
level.goal(f"Tanken är fylld till {TARGET} liter (högst 25 liter för mycket)", right_level)
level.goal("Pumpen står still", lambda: not pump.is_running)

level.hint("Starta pumpen, vänta MEDAN nivån är för låg, stoppa pumpen.")
level.hint(f"while level.tank.level < {TARGET}:  – inuti loopen väntar du en liten stund: wait(0.05)")
level.hint("Stoppa pumpen efter loopen, utan indrag. Väntar du för länge i varje varv hinner det bli för mycket.")
