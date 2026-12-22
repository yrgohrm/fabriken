"""Nivå 3-2: Tvåhandsmanöver. Begrepp: if med and (seriekopplade kontakter i ladder)."""
from fabriken.components import Button, Cabinet, Fence, Gate, Lamp, Press
from fabriken.level import Level

level = Level(
    id="3-2",
    title="Tvåhandsmanöver",
    description=(
        "Pressen får bara starta (level.press.start()) om BÅDA knapparna hålls in "
        "OCH grinden är stängd. Annars ska larmlampan tändas."
    ),
)

level.add(Fence(2, 2, 6, 7))
press = level.add(Press("press", 4, 4))
gate = level.add(Gate("gate", 4, 9, w=2))
level.add(Cabinet(9, 3, 7, 6, label="Manöverpanel"))
alarm = level.add(Lamp("alarm_lamp", 12, 4, color="red", label="Larm"))
left = level.add(Button("left_hand", 10, 6, color="yellow", label="Vänster"))
right = level.add(Button("right_hand", 14, 6, color="yellow", label="Höger"))

expect = {"run": True}


def update():
    expect["run"] = left._pressed and right._pressed and gate._closed


def situation(left_held, right_held, closed):
    def setup():
        left._set_pressed(left_held)
        right._set_pressed(right_held)
        gate._set_closed(closed)
        update()
    return setup


level.rerun_on_click(update)


level.scenario("Båda händerna, grinden stängd", situation(True, True, True))
level.scenario("Bara vänster hand", situation(True, False, True))
level.scenario("Bara höger hand", situation(False, True, True))
level.scenario("Båda händerna, grinden öppen", situation(True, True, False))
level.scenario("Inga händer", situation(False, False, True), stars=2)
level.scenario("Vänster hand, grinden öppen", situation(True, False, False), stars=2)

level.goal("Pressen startar bara när den får", lambda: press._strokes == (1 if expect["run"] else 0))
level.goal("Larmlampan lyser när pressen inte får starta", lambda: alarm.is_on == (not expect["run"]))

level.hint("Alla tre villkoren måste vara sanna samtidigt. Vilket ord binder ihop dem?")
level.hint("if level.left_hand.is_pressed and level.right_hand.is_pressed and ... :")
level.hint("I else-delen tänder du larmlampan: level.alarm_lamp.on()")
