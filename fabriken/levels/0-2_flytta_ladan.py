"""Nivå 0-2: Flytta lådan. Begrepp: instruktioner i ordning, att vänta."""
from fabriken.components import Box, Conveyor, TargetZone
from fabriken.level import Level

level = Level(
    id="0-2",
    title="Flytta lådan",
    description=(
        "Flytta lådan till det gröna målområdet och stanna där. "
        "Bandet går 1 ruta per sekund.\n\n"
        "Tips: level.conveyor.start() startar bandet, "
        "level.conveyor.stop() stoppar det och wait(2) väntar i 2 sekunder."
    ),
)

conveyor = level.add(Conveyor("conveyor", 2, 7, length=13, direction="right", speed=1.0))
zone = level.add(TargetZone(5, 7))
box = level.add(Box(conveyor, at=0.5))

level.fail_if("Lådan ramlade av bandet!", lambda: box.has_fallen)
level.goal("Lådan står i målområdet", lambda: zone.contains(box))
level.goal("Bandet står still", lambda: not conveyor.is_running)

level.hint("Räkna rutorna: hur många rutor är det från lådan till målområdet?")
level.hint("Lådan ska flyttas 3 rutor, och bandet går 1 ruta per sekund.")
level.hint("Tre rader: starta bandet, vänta, stoppa bandet.")
