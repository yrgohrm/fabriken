"""Nivå 6-4: Färglistan. Begrepp: tom lista, append, räkna i en lista."""
import random

from fabriken.components import Bin, BoxFeeder, ColorSensor, Conveyor, Display
from fabriken.level import Level

COUNT = 8

level = Level(
    id="6-4",
    title="Färglistan",
    order=0.2,
    description=(
        f"{COUNT} lådor åker förbi kameran. Spara varje lådas färg i en lista. När alla har passerat: "
        "stoppa bandet och visa antalet röda på red_display och antalet blå på blue_display.\n\n"
        "Extra: visa på same_display hur många gånger två lådor i rad hade samma färg."
    ),
)

conveyor = level.add(Conveyor("conveyor", 1, 4, length=13, speed=1.5))
feeder = level.add(BoxFeeder(conveyor, colors=["red", "blue"] * 4, intervals=1.2))
bin_ = level.add(Bin("bin", 14, 4))
conveyor.ends_in(bin_)
camera = level.add(ColorSensor("camera", conveyor, at=6))
red = level.add(Display("red_display", 2, 9, label="Röda", unit="st", decimals=0, width=3))
blue = level.add(Display("blue_display", 7, 9, label="Blå", unit="st", decimals=0, width=3))
same = level.add(Display("same_display", 12, 9, label="Samma i rad", unit="st", decimals=0, width=3))


def sequence(seed=None, colors=None):
    if colors is None:
        rnd = random.Random(seed)
        colors = [rnd.choice(["red", "blue", "brown"]) for _ in range(COUNT)]
    return lambda: feeder._set(colors=colors)


def pairs():
    c = feeder._colors
    return sum(1 for a, b in zip(c, c[1:]) if a == b)


level.scenario("Blandade lådor 1", sequence(seed=3))
level.scenario("Blandade lådor 2", sequence(seed=8))
level.scenario("Blandade lådor 3", sequence(seed=21))
level.scenario("Bara röda", sequence(colors=["red"] * COUNT), stars=2)

level.goal("Alla lådor har passerat kameran", lambda: camera._arrivals == COUNT)
level.goal("Bandet står still", lambda: not conveyor.is_running)
level.goal("red_display visar antalet röda", lambda: red.shows(feeder._colors.count("red"), 0))
level.goal("blue_display visar antalet blå", lambda: blue.shows(feeder._colors.count("blue"), 0))
level.goal("same_display visar antalet par i rad", lambda: same.shows(pairs(), 0), optional=True)

level.hint("Skapa en tom lista FÖRE loopen: colors = []")
level.hint("I loopen: vänta på nästa låda och lägg till färgen: colors.append(level.camera.color)")
level.hint("Räkna efter loopen, med en egen loop och if – eller med colors.count(\"red\").")
