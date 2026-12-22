"""Nivå 1-5: Fyll på tid. Begrepp: instruktioner i ordning, räkna ut en väntetid i huvudet."""
from fabriken.components import Lamp, Pump, Tank
from fabriken.level import Level

level = Level(
    id="1-5",
    title="Fyll på tid",
    description=(
        "Tanken är tom. Fyll den med 500 liter. Pumpen ger 100 liter per sekund.\n"
        "Tänd done_lamp när pumpen har stannat.\n\n"
        "Tanken rymmer bara 600 liter – glöm inte att stoppa pumpen!"
    ),
)

tank = level.add(Tank("tank", 8, 4, capacity=600, level=0, size=5))
pump = level.add(Pump("pump", 3, 6, tank, flow=6000))
lamp = level.add(Lamp("done_lamp", 3, 11, color="green", label="Klar"))

level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)
level.fail_if("done_lamp tändes medan pumpen gick!", lambda: lamp._on and pump._running)
level.goal("Tanken innehåller 490–510 liter", lambda: abs(tank._level - 500) <= 10)
level.goal("Pumpen står still", lambda: not pump.is_running)
level.goal("done_lamp lyser", lambda: lamp.is_on)

level.hint("100 liter tar 1 sekund. Hur lång tid tar 500 liter?")
level.hint("Fyra rader: starta pumpen, vänta, stoppa pumpen, tänd lampan.")
