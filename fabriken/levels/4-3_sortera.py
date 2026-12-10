"""Nivå 4-3: Sortera lådor. Begrepp: loop med if inuti."""
import random

from fabriken.components import Bin, BoxFeeder, ColorSensor, Conveyor, Pusher
from fabriken.level import Level

COUNT = 8

level = Level(
    id="4-3",
    title="Sortera lådor",
    description=(
        f"{COUNT} lådor kommer. Blå lådor (med ring) ska knuffas ner i blue_bin med kolven. "
        "Röda lådor (med kryss) ska åka vidare till red_bin. Kameran ser vilken färg "
        "lådan framför den har: level.camera.color\n\n"
        "Extra: sortera utan att någonsin stoppa bandet."
    ),
)

conveyor = level.add(Conveyor("conveyor", 1, 6, length=13))
feeder = level.add(BoxFeeder(conveyor, colors=["red", "blue"] * 4, intervals=2.0))
red_bin = level.add(Bin("red_bin", 14, 6))
conveyor.ends_in(red_bin)
blue_bin = level.add(Bin("blue_bin", 7, 8))
level.add(ColorSensor("camera", conveyor, at=6))
level.add(Pusher("pusher", conveyor, at=6, bin=blue_bin, side=1))


def sequence(seed=None, colors=None, intervals=2.0):
    if colors is None:
        rnd = random.Random(seed)
        colors = [rnd.choice(["red", "blue"]) for _ in range(COUNT)]
    return lambda: feeder._set(colors=colors, intervals=intervals)


level.scenario("Blandade lådor 1", sequence(seed=1))
level.scenario("Blandade lådor 2", sequence(seed=7))
level.scenario("Blandade lådor 3", sequence(seed=12))
level.scenario("Bara blå lådor", sequence(colors=["blue"] * COUNT), stars=2)
level.scenario("Blå lådor i rad, tätt", sequence(colors=["blue", "blue", "blue", "red"] * 2, intervals=1.3),
               stars=2)


def all_sorted(bin_, color):
    total = sum(1 for c in feeder._colors[:COUNT] if c == color)
    return bin_.colors() == [color] * total


level.fail_if("En blå låda hamnade i red_bin!", lambda: "blue" in red_bin.colors())
level.fail_if("En röd låda hamnade i blue_bin!", lambda: "red" in blue_bin.colors())
level.fail_if("En låda hamnade på golvet!", lambda: any(b.has_fallen for b in conveyor._boxes))
level.goal("Alla röda lådor ligger i red_bin", lambda: all_sorted(red_bin, "red"))
level.goal("Alla blå lådor ligger i blue_bin", lambda: all_sorted(blue_bin, "blue"))
level.goal("Bandet stoppades aldrig", lambda: len(conveyor._runs) == 1, optional=True)

level.hint(f"Använd en loop som går {COUNT} varv. I varje varv: vänta på nästa låda vid kameran.")
level.hint('if level.camera.color == "blue":  – då ska kolven knuffa: level.pusher.push()')
level.hint("Om lådan hinner åka förbi kolven: stoppa bandet innan push() och starta det igen efteråt.")
