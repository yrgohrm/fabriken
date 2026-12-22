"""Nivå P-2: Räkna lådor med flank. Begrepp: positiv flank och räknare."""
from fabriken.components import Bin, BoxFeeder, Button, Conveyor, Display, PhotoSensor
from fabriken.level import Level
from fabriken.sequence import TestSequence

COUNT = 6

level = Level(
    id="P-2",
    title="Räkna lådor med flank",
    mode="plc",
    description=(
        "Bandet ska gå hela tiden. counter_display ska visa hur många lådor som har passerat givaren.\n\n"
        "Extra: reset_button nollställer räknaren."
    ),
)

conveyor = level.add(Conveyor("conveyor", 1, 6, length=9))
feeder = level.add(BoxFeeder(conveyor, count=COUNT, intervals=1.6))
conveyor.ends_in(level.add(Bin("bin", 10, 6)))
sensor = level.add(PhotoSensor("sensor", conveyor, at=6))
display = level.add(Display("counter_display", 2, 10, label="Antal", decimals=0, width=3))
reset = level.add(Button("reset_button", 8, 10, color="blue", label="Nollställ"))
seq = level.add(TestSequence())


def not_too_many():
    v = display._value
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v > sensor._arrivals:
        n = sensor._arrivals
        return (f"counter_display visar {v:g} men bara {n} {'låda' if n == 1 else 'lådor'} har passerat. "
                "Räknas samma låda i varje scan?")
    return True


def boxes(intervals):
    def setup():
        feeder._set(intervals=intervals)
        longest = max(intervals) if isinstance(intervals, list) else intervals
        done = 0.3 + (COUNT - 1) * longest + 8
        seq.always("counter_display visar aldrig fler lådor än som passerat givaren", not_too_many)
        seq.check(done, f"counter_display visar {COUNT}", lambda: display.shows(COUNT, 0))
        seq.press(reset, at=done + 0.5)
        seq.check(done + 1.2, "counter_display visar 0 efter tryck på reset_button",
                  lambda: display.shows(0, 0), optional=True)
    return setup


level.scenario("Jämn takt", boxes(1.6))
level.scenario("Ojämn takt", boxes([1.2, 3.0, 1.0, 2.2, 1.4]))
level.scenario("Tätt mellan lådorna", boxes(1.0), stars=2)

level.hint("Bandet måste gå: io.conveyor = True. Visa räknaren: io.counter_display = mem.count")
level.hint("io.sensor är True i många scanningar medan en låda passerar. Räkna bara när den GÅR FRÅN False TILL True.")
level.hint("Spara givarens värde från förra scanningen: mem.sensor_before = io.sensor (sist i scan). "
           "En ny låda: io.sensor and not mem.sensor_before")
