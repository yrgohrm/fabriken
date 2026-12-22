"""Nivå 2-7: Rätt sträcka. Begrepp: tid = sträcka / hastighet, enheter (mm och m)."""
from fabriken.components import Box, Conveyor, Display, TargetZone
from fabriken.level import Level

SPEED = 1.25  # rutor per sekund, 1 ruta = 1 meter
TARGET_S = 11.5

level = Level(
    id="2-7",
    title="Rätt sträcka",
    description=(
        "Lådan står på olika ställen varje gång. Flytta den till målområdet och stanna där.\n\n"
        "distance_display visar avståndet till målet i MILLIMETER och speed_display visar bandets "
        "hastighet i METER per sekund. Läs av dem med .value och räkna ut hur länge bandet ska gå."
    ),
)

conveyor = level.add(Conveyor("conveyor", 2, 7, length=14, direction="right", speed=SPEED))
zone = level.add(TargetZone(13, 7))
box = level.add(Box(conveyor, at=1.5))
distance = level.add(Display("distance_display", 3, 3, label="Avstånd", unit="mm", decimals=0, width=4))
speed = level.add(Display("speed_display", 9, 3, label="Hastighet", unit="m/s", decimals=2, width=4))


def meters(m):
    def setup():
        box._s = TARGET_S - m
        distance._value = round(m * 1000)
        speed._value = SPEED
    return setup


level.scenario("10 000 mm", meters(10))
level.scenario("6 500 mm", meters(6.5))
level.scenario("3 200 mm", meters(3.2))
level.scenario("Nära: 1 000 mm", meters(1), stars=2)

level.fail_if("Lådan ramlade av bandet!", lambda: box.has_fallen)
level.goal("Lådan står i målområdet", lambda: zone.contains(box))
level.goal("Bandet står still", lambda: not conveyor.is_running)

level.hint("Gör om millimeter till meter först: meter = level.distance_display.value / 1000")
level.hint("Tid = sträcka / hastighet. Båda måste använda samma längdenhet.")
level.hint("tid = meter / level.speed_display.value. Starta bandet, wait(tid), stoppa bandet.")
