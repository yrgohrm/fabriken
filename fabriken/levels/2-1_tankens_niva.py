"""Nivå 2-1: Tankens nivå. Begrepp: variabler och beräkningar."""
from fabriken.components import Display, Tank
from fabriken.level import Level

CAPACITY = 500

level = Level(
    id="2-1",
    title="Tankens nivå i procent",
    description=(
        f"Tanken rymmer {CAPACITY} liter. Läs av hur många liter som finns i den "
        "(level.tank.level), räkna ut hur många procent det är och visa det på displayen.\n\n"
        "Ditt program testas med olika nivåer i tanken.\n\n"
        "Tips: level.level_display.show(42) visar 42 på displayen."
    ),
)

tank = level.add(Tank("tank", 3, 4, capacity=CAPACITY, level=125, size=5,
                      show_value=False))
display = level.add(Display("level_display", 11, 6, label="Nivå", unit="%", width=4))

level.goal("Displayen visar nivån i procent", lambda: display.shows(tank._level / CAPACITY * 100, 0.5))


def set_level(liters):
    return lambda: tank._set_level(liters)


level.scenario("125 liter", set_level(125))
level.scenario("347 liter", set_level(347))
level.scenario("480 liter", set_level(480))
level.scenario("Tom tank", set_level(0), stars=2)
level.scenario("Full tank", set_level(500), stars=2)

level.hint("Procent = del / helhet * 100. Här är delen tankens nivå och helheten 500 liter.")
level.hint("Spara nivån i en variabel först: liter = level.tank.level")
level.hint("Glöm inte att visa resultatet: level.level_display.show(procent)")
