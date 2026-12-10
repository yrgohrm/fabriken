"""Nivå 2-2: Skala givarsignalen. Begrepp: variabler, aritmetik, skalning av analog signal."""
from fabriken.components import Display, LevelTransmitter, Tank
from fabriken.level import Level

CAPACITY = 2000

level = Level(
    id="2-2",
    title="Skala givarsignalen",
    description=(
        "Nivågivaren ger 4 mA när tanken är tom och 20 mA när den är full. "
        "Läs signalen (level.level_sensor.ma), räkna om den till procent och visa "
        "resultatet på displayen percent_display.\n\n"
        f"Extra: tanken rymmer {CAPACITY} liter – visa även volymen på liters_display."
    ),
)

tank = level.add(Tank("tank", 3, 4, capacity=CAPACITY, level=500, size=5,
                      show_value=False))
level.add(LevelTransmitter("level_sensor", tank))
percent = level.add(Display("percent_display", 11, 5, label="Nivå", unit="%", width=4))
liters = level.add(Display("liters_display", 11, 9, label="Volym", unit="l", decimals=0, width=4))

level.goal("percent_display visar nivån i procent", lambda: percent.shows(tank.fraction() * 100, 0.5))
level.goal("liters_display visar volymen i liter", lambda: liters.shows(tank._level, 10), optional=True)


def set_level(liters):
    return lambda: tank._set_level(liters)


level.scenario("500 liter", set_level(500))
level.scenario("1234 liter", set_level(1234))
level.scenario("1777 liter", set_level(1777))
level.scenario("Tom tank (4 mA)", set_level(0), stars=2)
level.scenario("Full tank (20 mA)", set_level(2000), stars=2)

level.hint("Börja med att dra bort 4: då går signalen från 0 till 16 mA.")
level.hint("Signalen minus 4, delat med 16, ger en andel mellan 0 och 1. Gånger 100 ger procent.")
level.hint("procent = (ma - 4) / 16 * 100")
