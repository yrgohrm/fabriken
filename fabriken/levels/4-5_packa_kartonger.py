"""Nivå 4-5: Packa kartonger. Begrepp: loop i loop (nästlade loopar)."""
from fabriken.components import BoxFeeder, Carton, Conveyor
from fabriken.level import Level

level = Level(
    id="4-5",
    title="Packa kartonger",
    description=(
        "Packa 3 kartonger med exakt 6 lådor i varje. När en kartong är full: "
        "stoppa bandet, byt kartong med level.carton.replace() och starta bandet igen."
    ),
    time_limit=90,
)

conveyor = level.add(Conveyor("conveyor", 2, 6, length=11, speed=1.5))
feeder = level.add(BoxFeeder(conveyor, count=30, intervals=1.0))
carton = level.add(Carton("carton", 13, 6, capacity=6))
conveyor.ends_in(carton)


def timing(intervals):
    return lambda: feeder._set(intervals=intervals)


level.scenario("Jämn takt", timing(1.0))
level.scenario("Ojämn takt", timing([1.0, 2.5, 1.0, 1.8]), stars=2)

level.fail_if("För många lådor i kartongen!", lambda: carton._overfull)
level.fail_if("En kartong skickades med fel antal lådor!", lambda: any(n != 6 for n in carton._shipped))
level.fail_if("En låda hamnade på golvet!",
              lambda: any(b.has_fallen for b in conveyor._boxes))
level.goal("3 kartonger med 6 lådor i varje har skickats", lambda: carton._shipped == [6, 6, 6])
level.goal("Bandet står still när du är klar", lambda: not conveyor.is_running, optional=True)

level.hint("level.carton.wait_for_box() väntar tills en låda har landat i kartongen.")
level.hint("Du behöver två loopar i varandra: en som går 3 varv (kartonger) och en som går 6 varv (lådor).")
level.hint("Efter den inre loopen: stoppa bandet, byt kartong, starta bandet.")
