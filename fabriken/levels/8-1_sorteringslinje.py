"""Nivå 8-1 (projekt): Sorteringslinje. Allt: självhållning, flanker, listor, scanläge."""
import random

from fabriken.components import Bin, BoxFeeder, Button, Cabinet, ColorSensor, Conveyor, Display, Lamp, PhotoSensor, Pusher
from fabriken.level import Level
from fabriken.sequence import TestSequence

COUNT = 12

level = Level(
    id="8-1",
    title="Sorteringslinje",
    mode="plc",
    time_limit=70,
    description=(
        "Projekt. start_button/stop_button startar och stoppar linjen (lamp_running lyser när den går). "
        "Kameran ser färgen (camera_color). Röda lådor ska knuffas ner i red_bin, blå i blue_bin och "
        "bruna åka vidare till other_bin. sensor_red och sensor_blue ser när en låda står framför kolven.\n\n"
        "Extra: sorted_display visar hur många lådor som passerat kameran."
    ),
)

conveyor = level.add(Conveyor("conveyor", 1, 5, length=9))
feeder = level.add(BoxFeeder(conveyor, colors=["red", "blue", "brown"] * 4, intervals=1.6))
other_bin = conveyor.ends_in(level.add(Bin("other_bin", 10, 5)))
red_bin = level.add(Bin("red_bin", 6, 7))
blue_bin = level.add(Bin("blue_bin", 9, 7))
camera = level.add(ColorSensor("camera", conveyor, at=3))
level.add(PhotoSensor("sensor_red", conveyor, at=5))
level.add(Pusher("pusher_red", conveyor, at=5, bin=red_bin, side=1))
level.add(PhotoSensor("sensor_blue", conveyor, at=8))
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


level.fail_if("En låda hamnade i fel behållare!", wrong_bin)
level.fail_if("En låda hamnade på golvet!", lambda: any(b.has_fallen for b in conveyor._boxes))


def run(seed, intervals=1.6, pause=False):
    def setup():
        rnd = random.Random(seed)
        feeder._set(colors=[rnd.choice(["red", "blue", "brown"]) for _ in range(COUNT)], intervals=intervals)
        seq.press(start, at=0.5)
        seq.check_within(0.5, 0.9, "Linjen startar och lamp_running lyser", lambda: conveyor._running and lamp._on)
        extra = 0.0
        if pause:
            seq.press(stop, at=9.0)
            seq.check(9.4, "Linjen stannar", lambda: not conveyor._running and not lamp._on)
            seq.press(start, at=12.0)
            extra = 3.0
        end = 0.5 + COUNT * max(intervals, 1.4) + 11 + extra
        seq.check_within(1.0, end, "Alla lådor är sorterade", all_sorted)
        seq.check(end + 0.2, f"sorted_display visar {COUNT}", lambda: display.shows(COUNT, 0), optional=True)
        seq.press(stop, at=end + 0.5)
        seq.check(end + 1.0, "Linjen stannar när stop_button trycks", lambda: not conveyor._running)
    return setup


level.scenario("Blandade lådor 1", run(3))
level.scenario("Blandade lådor 2", run(11))
level.scenario("Stopp mitt i", run(5, pause=True), stars=2)
level.scenario("Tätt mellan lådorna", run(8, intervals=1.0), stars=2)

level.hint("Dela upp problemet: 1) start/stopp (5-1), 2) kom ihåg färgerna (en lista), 3) knuffa vid rätt kolv.")
level.hint("När kameran ser en NY låda (flank): mem.queue.append(io.camera_color). "
           "Starta med mem.queue = [] första scanningen.")
level.hint("När sensor_red ser en ny låda: color = mem.queue.pop(0). Är den röd – knuffa. Annars ska den "
           "vidare till nästa kolv – lägg den i en andra lista.")
