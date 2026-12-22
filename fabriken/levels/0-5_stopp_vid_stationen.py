"""Nivå 0-5: Stopp vid stationen. Begrepp: en längre följd av instruktioner, vänta."""
from fabriken.components import Box, Conveyor, TargetZone
from fabriken.level import Level

level = Level(
    id="0-5",
    title="Stopp vid stationen",
    description=(
        "Lådan ska etiketteras på vägen. Kör den till stationen (ETIKETT), låt den stå still där i "
        "2 sekunder och kör den sedan vidare till målområdet (MÅL).\n\n"
        "Bandet går 1 ruta per sekund. Räkna rutorna!"
    ),
)

conveyor = level.add(Conveyor("conveyor", 2, 7, length=14, direction="right", speed=1.0))
station = level.add(TargetZone(6, 7, label="ETIKETT"))
zone = level.add(TargetZone(11, 7))
box = level.add(Box(conveyor, at=0.5))


def stopped_at_station():
    runs = conveyor._runs
    return (len(runs) >= 2 and 3.5 <= runs[0][1] - runs[0][0] <= 4.5
            and runs[1][0] - runs[0][1] >= 1.9)


level.fail_if("Lådan ramlade av bandet!", lambda: box.has_fallen)
level.goal("Lådan stod still på stationen i 2 sekunder", stopped_at_station)
level.goal("Lådan står i målområdet", lambda: zone.contains(box))
level.goal("Bandet står still", lambda: not conveyor.is_running)

level.hint("Börja med din lösning från 0-2. Hur många rutor är det till stationen?")
level.hint("Lådan ska flyttas 4 rutor till stationen och sedan 5 rutor till målet.")
level.hint("Starta, vänta, stoppa – vänta 2 sekunder – starta, vänta, stoppa.")
