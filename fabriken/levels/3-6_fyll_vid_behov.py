"""Nivå 3-6: Fyll vid behov. Begrepp: if/else kombinerat med beräkningar från pass 2."""
from fabriken.components import Cabinet, Lamp, Pump, Tank
from fabriken.level import Level

level = Level(
    id="3-6",
    title="Fyll vid behov",
    description=(
        "Om tanken innehåller mindre än 400 liter ska den fyllas till 800 liter. "
        "Annars ska ok_lamp tändas och pumpen inte startas.\n\n"
        "Pumpens flöde står i level.pump.flow (liter per minut)."
    ),
)

tank = level.add(Tank("tank", 8, 4, capacity=1000, level=250, size=5))
pump = level.add(Pump("pump", 3, 6, tank, flow=2400))
level.add(Cabinet(2, 10, 3, 3, label="Status"))
lamp = level.add(Lamp("ok_lamp", 3, 11, color="green", label="OK"))

expect = {"fill": True, "start": 250}


def tank_level(liters):
    def setup():
        tank._set_level(liters)
        expect["fill"] = liters < 400
        expect["start"] = liters
    return setup


level.scenario("250 liter", tank_level(250))
level.scenario("650 liter", tank_level(650))
level.scenario("399 liter", tank_level(399), stars=2)
level.scenario("Precis 400 liter", tank_level(400), stars=2)


def right_level():
    if expect["fill"]:
        return abs(tank._level - 800) <= 20
    return abs(tank._level - expect["start"]) <= 1


level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)
level.goal("Tanken har rätt nivå", right_level)
level.goal("Pumpen står still", lambda: not pump.is_running)
level.goal("ok_lamp lyser bara när ingen påfyllning behövs", lambda: lamp.is_on == (not expect["fill"]))

level.hint("Börja med din lösning från 2-5 och lägg den inuti en if-sats.")
level.hint("if level.tank.level < 400:  … fyll …  else:  level.ok_lamp.on()")
