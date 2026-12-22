"""Nivå 4-2: Räkna lådor. Begrepp: for-loop och räknare."""
from fabriken.components import Bin, BoxFeeder, Conveyor, Display, PhotoSensor
from fabriken.level import Level

level = Level(
    id="4-2",
    title="Räkna lådor",
    description=(
        "Starta bandet och stoppa det när exakt 5 lådor har passerat givaren.\n\n"
        "Extra: visa antalet lådor på counter_display medan de räknas."
    ),
)

conveyor = level.add(Conveyor("conveyor", 2, 6, length=12))
feeder = level.add(BoxFeeder(conveyor, count=10, intervals=1.6))
sensor = level.add(PhotoSensor("sensor", conveyor, at=9))
bin_ = level.add(Bin("bin", 14, 6))
conveyor.ends_in(bin_)
display = level.add(Display("counter_display", 6, 9, label="Antal", decimals=0, width=3))


def timing(intervals):
    return lambda: feeder._set(intervals=intervals)


level.scenario("Jämn takt", timing(1.6))
level.scenario("Ojämn takt", timing([1.2, 3.0, 1.0, 2.2, 1.4]))
level.scenario("Tätt mellan lådorna", timing(1.0), stars=2)

level.fail_if("Fler än 5 lådor passerade givaren!", lambda: sensor._arrivals > 5)
level.goal("Exakt 5 lådor har passerat givaren", lambda: sensor._arrivals == 5)
level.goal("Bandet står still", lambda: not conveyor.is_running)
level.goal("counter_display visar 5", lambda: display.shows(5, 0), optional=True)

level.hint("Använd en for-loop: for i in range(5):")
level.hint("Inuti loopen väntar du på nästa låda: level.sensor.wait_for_box()")
level.hint("Stoppa bandet EFTER loopen – raden ska inte ha något indrag.")
