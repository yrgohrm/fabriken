"""Nivå 5-6: Två pressar. Begrepp: funktion som returnerar True/False, används i if."""
from fabriken.components import Button, Fence, Gate, Lamp, Press
from fabriken.level import Level

level = Level(
    id="5-6",
    title="Två pressar",
    order=0.3,
    description=(
        "Varje press har en egen knapp och en egen grind. En press får bara starta om dess knapp hålls in "
        "och dess grind är stängd. Annars ska pressens larmlampa tändas.\n\n"
        "Skriv en funktion is_safe(button, gate) som returnerar True eller False, och använd den för "
        "båda pressarna."
    ),
)

presses, gates, buttons, alarms = [], [], [], []
for i, x in enumerate((1, 10), start=1):
    level.add(Fence(x, 2, 7, 6))
    presses.append(level.add(Press(f"press_{i}", x + 2, 4)))
    gates.append(level.add(Gate(f"gate_{i}", x + 2, 8, w=2)))
    buttons.append(level.add(Button(f"button_{i}", x + 1, 11, color="green", label=f"Kör {i}")))
    alarms.append(level.add(Lamp(f"alarm_{i}", x + 4, 11, color="red", label=f"Larm {i}")))
expect = [True, True]


def update():
    for i in range(2):
        expect[i] = buttons[i]._pressed and gates[i]._closed


def situation(*pairs):
    """Ett par (knapp intryckt, grind stängd) för varje press."""
    def setup():
        for i, (pressed, closed) in enumerate(pairs):
            buttons[i]._set_pressed(pressed)
            gates[i]._set_closed(closed)
        update()
    return setup


level.rerun_on_click(update)


level.scenario("Båda får starta", situation((True, True), (True, True)))
level.scenario("Grind 2 är öppen", situation((True, True), (True, False)))
level.scenario("Ingen håller in knapp 1", situation((False, True), (True, True)))
level.scenario("Båda grindarna öppna", situation((True, False), (True, False)), stars=2)
level.scenario("Knapp 1 och grind 2 fel", situation((False, True), (False, False)), stars=2)

for i in range(2):
    level.fail_if(f"press_{i + 1} startade fast det inte var säkert!",
                  lambda i=i: presses[i]._strokes and not expect[i])
    level.goal(f"press_{i + 1} startar bara när det är säkert",
               lambda i=i: presses[i]._strokes == (1 if expect[i] else 0))
    level.goal(f"alarm_{i + 1} lyser bara när press_{i + 1} inte får starta",
               lambda i=i: alarms[i]._on == (not expect[i]))

level.hint("return button.is_pressed and gate.is_closed  – svaret är redan True eller False.")
level.hint("Använd funktionen i en if-sats: if is_safe(level.button_1, level.gate_1):")
level.hint("Du behöver två if/else, en för varje press. De ska vara oberoende av varandra.")
