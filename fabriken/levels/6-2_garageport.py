"""Nivå 6-2: Garageport. Begrepp: tillståndsmaskin med ändlägesgivare och hinder."""
from fabriken.components import Button, Cabinet, Door, Lamp, ObstacleSensor
from fabriken.level import Level
from fabriken.sequence import TestSequence

level = Level(
    id="6-2",
    title="Garageport",
    mode="plc",
    description=(
        "open_button öppnar porten och close_button stänger den. Motorn ska stanna när porten når "
        "ändläget (door_is_open / door_is_closed). Står något i vägen (obstacle) när porten stänger "
        "ska den stanna och öppna igen.\n\nExtra: warning_lamp lyser när porten rör sig."
    ),
)

level.add(Cabinet(2, 1, 6, 3, label="Garage"))
door = level.add(Door("door", 3, 4, w=4, open_time=4.0))
obstacle = level.add(ObstacleSensor("obstacle", door))
level.add(Cabinet(2, 9, 7, 4, label="Manöverpanel"))
lamp = level.add(Lamp("warning_lamp", 5, 10, color="yellow", label="Varning"))
open_b = level.add(Button("open_button", 3, 11, color="green", label="Öppna"))
close_b = level.add(Button("close_button", 7, 11, color="blue", label="Stäng"))
seq = level.add(TestSequence())

level.fail_if("Motorn fick köra åt båda hållen samtidigt!", lambda: door._both)
level.fail_if("Motorn fortsatte köra mot ändläget. Stoppa motorn när ändlägesgivaren är True.",
              lambda: door._max_strain > 0.5)
level.fail_if("Porten stängde på hindret!", lambda: door._crushed)


def still():
    return not door._up and not door._down


def is_open():
    return door._is_open() and still()


def is_closed():
    return door._is_closed() and still()


def common(position=0.0):
    door._pos = position
    seq.always("warning_lamp lyser när porten rör sig", lambda: lamp._on == door._moving(), grace=0.15,
               optional=True)


def open_and_close():
    common(0.0)
    seq.press(open_b, at=1.0)
    seq.check_within(1.0, 1.3, "Motorn kör uppåt", lambda: door._up)
    seq.check(5.8, "Porten är öppen och motorn har stannat", is_open)
    seq.press(close_b, at=7.0)
    seq.check_within(7.0, 7.3, "Motorn kör nedåt", lambda: door._down)
    seq.check(11.8, "Porten är stängd och motorn har stannat", is_closed)
    seq.check_during(11.8, 13.0, "Porten står still", still)


def nobody():
    common(0.0)
    seq.check_during(0.5, 4.0, "Motorn står still när ingen trycker", still)


def close_from_open():
    common(1.0)
    seq.press(close_b, at=1.0)
    seq.check(5.8, "Porten är stängd och motorn har stannat", is_closed)


def from_halfway():
    common(0.5)
    seq.check_during(0.5, 1.0, "Porten står still i början", still)
    seq.press(open_b, at=1.0)
    seq.check(3.8, "Porten är öppen och motorn har stannat", is_open)


def obstacle_while_closing():
    common(1.0)
    seq.press(close_b, at=1.0)
    seq.do(2.5, "Någon går in under porten", lambda: obstacle._set_blocked(True))
    seq.check_within(2.5, 2.8, "Porten slutar stänga", lambda: not door._down)
    seq.check_within(2.5, 3.0, "Porten öppnar igen", lambda: door._up)
    seq.do(4.5, "Personen går bort", lambda: obstacle._set_blocked(False))
    seq.check(6.5, "Porten är helt öppen", is_open)
    seq.press(close_b, at=7.0)
    seq.check(11.8, "Porten går att stänga igen", is_closed)


def obstacle_before_closing():
    common(1.0)
    seq.do(0.5, "Något står i portöppningen", lambda: obstacle._set_blocked(True))
    seq.press(close_b, at=1.0)
    seq.check_during(1.2, 3.0, "Porten stänger inte när något står i vägen", lambda: not door._down)
    seq.do(3.0, "Hindret tas bort", lambda: obstacle._set_blocked(False))
    seq.press(close_b, at=4.0)
    seq.check(8.8, "Porten är stängd", is_closed)


level.scenario("Öppna och stäng", open_and_close)
level.scenario("Ingen trycker", nobody)
level.scenario("Stäng en öppen port", close_from_open)
level.scenario("Porten står halvvägs", from_halfway)
level.scenario("Hinder när porten stänger", obstacle_while_closing, stars=2)
level.scenario("Hinder innan porten stänger", obstacle_before_closing, stars=2)

level.hint("Rita ett tillståndsdiagram först: STÄNGD/STILLA, ÖPPNAR, ÖPPEN/STILLA, STÄNGER. Vad gör att man byter?")
level.hint("Låt mem.step säga vad porten gör: 0 = står still, 1 = öppnar, 2 = stänger. "
           "Sätt motorns utgångar utifrån mem.step i slutet av scan.")
level.hint("I steget STÄNGER: om io.obstacle är True – byt till ÖPPNAR.")
