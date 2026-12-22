"""Nivå P-3: Fördröjd start med varningslampa. Begrepp: timer med io.time."""
from fabriken.components import Bin, BoxFeeder, Button, Cabinet, Conveyor, Lamp
from fabriken.level import Level
from fabriken.sequence import TestSequence

level = Level(
    id="P-3",
    title="Fördröjd start",
    mode="plc",
    description=(
        "När start_button trycks ska warning_lamp lysa i 3 sekunder. Sedan startar bandet och "
        "lampan släcks. stop_button stoppar allt – även under varningen.\n\n"
        "io.time = sekunder sedan start.  Extra: lampan blinkar under varningen."
    ),
)

level.add(Cabinet(1, 1, 6, 5, label="Manöverpanel"))
lamp = level.add(Lamp("warning_lamp", 3, 2, color="yellow", label="Varning"))
start = level.add(Button("start_button", 2, 4, color="green", label="Start"))
stop = level.add(Button("stop_button", 5, 4, color="red", label="Stopp"))
conveyor = level.add(Conveyor("conveyor", 1, 9, length=9))
level.add(BoxFeeder(conveyor, intervals=2.0))
conveyor.ends_in(level.add(Bin("bin", 10, 9)))
seq = level.add(TestSequence())


def running():
    return conveyor._running


def stopped():
    return not conveyor._running


def warning_then_start(press):
    press()
    seq.check_within(1.0, 1.3, "warning_lamp tänds när start_button trycks", lambda: lamp._on)
    seq.check_during(1.3, 3.9, "Bandet står still under varningen", stopped)
    seq.check_within(3.9, 4.3, "Bandet startar 3 sekunder efter trycket", running)
    seq.check(4.6, "warning_lamp är släckt när bandet går", lambda: not lamp._on)
    seq.check(4.6, "Lampan blinkade under varningen", lambda: lamp.blink_count(0.2) >= 2, optional=True)


def normal():
    warning_then_start(lambda: seq.press(start, at=1.0))
    seq.check_during(4.6, 6.0, "Bandet fortsätter gå", running)
    seq.press(stop, at=6.0)
    seq.check(6.4, "Bandet står still efter tryck på stop_button", stopped)


def nobody():
    seq.check_during(0.5, 5.0, "Ingenting händer när ingen trycker", lambda: stopped() and not lamp._on)


def stop_during_warning():
    seq.press(start, at=1.0)
    seq.press(stop, at=2.5)
    seq.check(2.9, "warning_lamp släcks när stop_button trycks", lambda: not lamp._on)
    seq.check_during(2.9, 6.0, "Bandet startar inte när varningen avbrutits", stopped)


def long_press():
    warning_then_start(lambda: seq.hold(start, 1.0, 3.5))


level.scenario("Start, sedan stopp", normal)
level.scenario("Ingen trycker", nobody)
level.scenario("Stopp under varningen", stop_during_warning, stars=2)
level.scenario("Startknappen hålls in länge", long_press, stars=2)

level.hint("Du behöver komma ihåg två saker i mem: att varningen pågår, och NÄR den började (mem.t0 = io.time).")
level.hint("Varningen är klar när io.time - mem.t0 >= 3. Då ska bandet starta och varningen sluta.")
level.hint("Spara starttiden bara när varningen BÖRJAR – inte i varje scan medan knappen hålls in.")
