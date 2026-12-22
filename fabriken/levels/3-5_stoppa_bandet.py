"""Nivå 3-5: Får bandet starta? Begrepp: or och not (parallellkopplade kontakter i ladder)."""
from fabriken.components import Button, Cabinet, Conveyor, Gate, Lamp
from fabriken.level import Level

level = Level(
    id="3-5",
    title="Får bandet starta?",
    order=2.5,
    description=(
        "Om nödstoppet är intryckt ELLER grinden är öppen ska warning_lamp tändas och bandet stå still. "
        "Annars ska bandet starta."
    ),
)

conveyor = level.add(Conveyor("conveyor", 2, 4, length=13))
gate = level.add(Gate("gate", 4, 8, w=3))
level.add(Cabinet(9, 8, 7, 5, label="Manöverpanel"))
stop = level.add(Button("emergency_stop", 10, 10, color="red", label="Nödstopp"))
lamp = level.add(Lamp("warning_lamp", 14, 10, color="orange", label="Varning"))
expect = {"run": True}


def update():
    expect["run"] = gate._closed and not stop._pressed


def situation(pressed, closed):
    def setup():
        stop._set_pressed(pressed)
        gate._set_closed(closed)
        update()
    return setup


level.rerun_on_click(update)


level.scenario("Allt klart", situation(False, True))
level.scenario("Nödstoppet intryckt", situation(True, True))
level.scenario("Grinden öppen", situation(False, False))
level.scenario("Nödstoppet intryckt och grinden öppen", situation(True, False), stars=2)

level.fail_if("Bandet startade fast det inte är säkert!", lambda: conveyor._running and not expect["run"])
level.goal("Bandet går bara när det är säkert", lambda: conveyor.is_running == expect["run"])
level.goal("warning_lamp lyser bara när bandet inte får gå", lambda: lamp.is_on == (not expect["run"]))

level.hint("Det räcker att ETT av villkoren är sant för att det ska vara farligt. Vilket ord behövs?")
level.hint("Grinden är öppen när den INTE är stängd: not level.gate.is_closed")
level.hint("if level.emergency_stop.is_pressed or not level.gate.is_closed:")
