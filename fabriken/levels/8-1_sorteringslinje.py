"""Nivå 8-1 (projekt): Sorteringslinje. Drifttillstånd, funktion med parametrar, räkning."""
import random

from fabriken.components import Bin, BoxFeeder, Button, Cabinet, ColorSensor, Conveyor, Display, Lamp, Pusher
from fabriken.level import Level
from fabriken.sequence import TestSequence

COUNT = 12

level = Level(
    id="8-1",
    title="Sorteringslinje",
    time_limit=70,
    description=(
        "Projekt. start_button/stop_button startar och stoppar linjen (lamp_running lyser när den går). "
        "Röda lådor ska knuffas ner i red_bin, blå i blue_bin och bruna åka vidare till other_bin. "
        "Vid varje kolv sitter en kamera (camera_red och camera_blue) som ser färgen på lådan framför kolven.\n\n"
        "Extra: sorted_display visar hur många lådor som ligger i behållarna sammanlagt."
    ),
)

conveyor = level.add(Conveyor("conveyor", 1, 5, length=9))
feeder = level.add(BoxFeeder(conveyor, colors=["red", "blue", "brown"] * 4, intervals=1.6))
other_bin = conveyor.ends_in(level.add(Bin("other_bin", 10, 5)))
other_bin._label_side = "right"
red_bin = level.add(Bin("red_bin", 6, 7))
blue_bin = level.add(Bin("blue_bin", 9, 7))
level.add(ColorSensor("camera_red", conveyor, at=5))
level.add(Pusher("pusher_red", conveyor, at=5, bin=red_bin, side=1))
level.add(ColorSensor("camera_blue", conveyor, at=8))
level.add(Pusher("pusher_blue", conveyor, at=8, bin=blue_bin, side=1))
level.add(Cabinet(1, 9, 6, 5, label="Manöverpanel"))
lamp = level.add(Lamp("lamp_running", 3, 10, color="green", label="Drift"))
start = level.add(Button("start_button", 2, 12, color="green", label="Start"))
stop = level.add(Button("stop_button", 5, 12, color="red", label="Stopp"))
display = level.add(Display("sorted_display", 8, 11, label="Lådor", decimals=0, width=3))
seq = level.add(TestSequence())


def wrong_bin():
    for b, color in ((red_bin, "red"), (blue_bin, "blue"), (other_bin, "brown")):
        if any(c != color for c in b.colors()):
            return True
    return False


def all_sorted():
    colors = feeder._colors[:COUNT]
    return (red_bin.colors().count("red") == colors.count("red")
            and blue_bin.colors().count("blue") == colors.count("blue")
            and other_bin.colors().count("brown") == colors.count("brown"))


# pusher.push() väntar tills kolven är tillbaka (0,6 s). Operatören håller därför in stoppknappen i
# HOLD sekunder, så att programmet hinner se trycket.
HOLD = 1.0

level.fail_if("En låda hamnade i fel behållare!", wrong_bin)
level.fail_if("En låda hamnade på golvet!", lambda: any(b.has_fallen for b in conveyor._boxes))


def run(seed, intervals=1.6, pause=False):
    def setup():
        rnd = random.Random(seed)
        feeder._set(colors=[rnd.choice(["red", "blue", "brown"]) for _ in range(COUNT)], intervals=intervals)
        seq.press(start, at=0.5)
        seq.check_within(0.5, 1.0, "Linjen startar och lamp_running lyser", lambda: conveyor._running and lamp._on)
        extra = 0.0
        if pause:
            seq.press(stop, at=9.0, hold=HOLD)
            seq.check(10.4, "Linjen stannar", lambda: not conveyor._running and not lamp._on)
            seq.press(start, at=12.0)
            extra = 3.0
        end = 0.5 + COUNT * max(intervals, 1.4) + 11 + extra
        seq.check_within(1.0, end, "Alla lådor är sorterade", all_sorted)
        seq.check(end + 0.2, f"sorted_display visar {COUNT}", lambda: display.shows(COUNT, 0), optional=True)
        seq.press(stop, at=end + 0.5, hold=HOLD)
        seq.check(end + 1.9, "Linjen stannar när stop_button trycks", lambda: not conveyor._running)
    return setup


level.scenario("Blandade lådor 1", run(3))
level.scenario("Blandade lådor 2", run(11))
level.scenario("Stopp mitt i", run(5, pause=True), stars=2)
level.scenario("Tätt mellan lådorna", run(8, intervals=1.0), stars=2)

level.hint("Dela upp problemet: 1) start/stopp med en variabel, running, 2) röda lådor, 3) blå lådor, 4) displayen.")
level.hint("Knapparna: om start_button är intryckt, sätt running = True. Om stop_button är intryckt, sätt "
           "running = False. Starta och stoppa bandet utifrån running.")
level.hint("Röda och blå lådor hanteras likadant. Skriv EN funktion med kameran, kolven och färgen som "
           "parametrar och anropa den två gånger i varje varv.")
level.hint("Räkna: red_bin.count + blue_bin.count + other_bin.count.")
