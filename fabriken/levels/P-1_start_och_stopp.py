"""Nivå P-1 (frivillig PLC-extra): Start och stopp. Begrepp: scancykel och självhållning."""
from fabriken.components import Bin, BoxFeeder, Button, Cabinet, Conveyor, Lamp
from fabriken.level import Level
from fabriken.sequence import TestSequence

level = Level(
    id="P-1",
    title="Start och stopp",
    mode="plc",
    description=(
        "Ett tryck på start_button ska starta bandet, och det ska fortsätta gå när knappen släpps. "
        "Ett tryck på stop_button ska stoppa det. lamp_running lyser när bandet går.\n\n"
        "Klicka på knapparna i fönstret för att prova själv."
    ),
)

level.add(Cabinet(1, 1, 6, 5, label="Manöverpanel"))
lamp = level.add(Lamp("lamp_running", 3, 2, color="green", label="Drift"))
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


def start_and_stop():
    seq.press(start, at=1.0)
    seq.check(1.4, "Bandet går och lamp_running lyser", lambda: running() and lamp._on)
    seq.check_during(1.4, 3.0, "Bandet fortsätter gå när start_button släpps", running)
    seq.press(stop, at=3.0)
    seq.check(3.4, "Bandet står still och lamp_running är släckt", lambda: stopped() and not lamp._on)
    seq.check_during(3.4, 5.0, "Bandet startar inte igen av sig självt", stopped)


def nobody():
    seq.check_during(0.5, 3.0, "Bandet står still när ingen trycker på något", lambda: stopped() and not lamp._on)


def start_again():
    seq.press(start, at=1.0)
    seq.press(stop, at=2.5)
    seq.check(3.0, "Bandet står still", stopped)
    seq.press(start, at=4.0)
    seq.check_during(4.4, 6.0, "Bandet går igen efter ett nytt tryck på start_button", running)


def stop_held():
    seq.hold(stop, 1.0, 3.0)
    seq.press(start, at=1.5)
    seq.check_during(1.5, 3.0, "Bandet startar inte medan stop_button hålls in", stopped)
    seq.check(3.5, "Bandet står fortfarande still", stopped)


def stop_while_running():
    seq.press(start, at=1.0)
    seq.hold(stop, 2.0, 3.5)
    seq.press(start, at=2.5)
    seq.check_during(2.2, 3.5, "Stopp går före start: bandet står still när båda trycks", stopped)


level.scenario("Start och stopp", start_and_stop)
level.scenario("Ingen trycker", nobody)
level.scenario("Starta igen efter stopp", start_again)
level.scenario("Start medan stopp hålls in", stop_held, stars=2)
level.scenario("Båda knapparna samtidigt", stop_while_running, stars=2)

level.hint("Spara bandets läge i minnet, t.ex. mem.motor. Då kommer PLC:n ihåg det till nästa scan.")
level.hint("Bandet ska gå om (start_button trycks ELLER det redan går) OCH stop_button inte trycks.")
level.hint("mem.motor = (io.start_button or mem.motor) and not io.stop_button  – och skriv sedan till utgångarna.")
