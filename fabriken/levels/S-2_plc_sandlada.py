"""PLC-sandlådan: alla komponenter i scanläge, inga mål. För fri lek och genomgångar."""
from fabriken.components import (
    Bin, BoxFeeder, Button, Cabinet, Conveyor, Display, Lamp, LevelTransmitter, PhotoSensor, Pump, Tank, Valve,
)
from fabriken.level import Level

level = Level(
    id="S-2",
    title="PLC-sandlådan",
    mode="plc",
    description="Fri lek i scanläget. Alla signaler syns i PLC:n till höger.",
)

level.add(Cabinet(1, 1, 9, 5, label="Manöverpanel"))
level.add(Lamp("green_lamp", 2, 2, color="green", label="Grön"))
level.add(Lamp("red_lamp", 5, 2, color="red", label="Röd"))
level.add(Lamp("yellow_lamp", 8, 2, color="yellow", label="Gul"))
level.add(Button("start_button", 2, 4, color="green", label=""))
level.add(Button("stop_button", 5, 4, color="red", label=""))
level.add(Button("blue_button", 8, 4, color="blue", label=""))
conveyor = level.add(Conveyor("conveyor", 1, 7, length=9))
level.add(BoxFeeder(conveyor, intervals=2.0))
conveyor.ends_in(level.add(Bin("bin", 10, 7)))
level.add(PhotoSensor("sensor", conveyor, at=6))
tank = level.add(Tank("tank", 3, 10, capacity=1000, level=400, size=4))
level.add(Pump("pump", 1, 11, tank, flow=1200))
level.add(Valve("valve", 8, 13, tank, flow=900))
level.add(LevelTransmitter("tank_sensor", tank))
level.add(Display("display", 8, 10, label="Display", decimals=1, width=3))
