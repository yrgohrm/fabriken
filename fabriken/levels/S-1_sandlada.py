"""Sandlådan: alla komponenter, inga mål. Bra för att prova och för lärarens demonstrationer."""
from fabriken.components import (
    Box, Button, Cabinet, Conveyor, Display, Lamp, LevelTransmitter, PhotoSensor, Pump, Tank, Valve,
)
from fabriken.level import Level

level = Level(
    id="S-1",
    title="Sandlådan",
    description=(
        "Fri lek! Här finns alla komponenter som finns hittills. "
        "Prova olika kommandon och se vad som händer.\n\n"
        "Knapparna trycks med musen."
    ),
)

conveyor = level.add(Conveyor("conveyor", 1, 3, length=10, direction="right"))
for at in (0.5, 2.5, 4.5):
    level.add(Box(conveyor, at=at))
level.add(PhotoSensor("sensor", conveyor, at=8))

level.add(Cabinet(11, 1, 6, 6, label="Manöverpanel"))
level.add(Lamp("green_lamp", 12, 3, color="green", label="Drift"))
level.add(Lamp("red_lamp", 15, 3, color="red", label="Fel"))
level.add(Button("start_button", 12, 5, color="green", label="Start"))
level.add(Button("stop_button", 15, 5, color="red", label="Stopp"))

tank = level.add(Tank("tank", 5, 9, capacity=1000, level=200, size=4))
level.add(Pump("pump", 1, 10, tank, flow=1200))
level.add(LevelTransmitter("tank_sensor", tank))
level.add(Display("display", 12, 11, label="Nivå", unit="l", decimals=0, width=4))
level.add(Valve("valve", 10, 13, tank, flow=600))
