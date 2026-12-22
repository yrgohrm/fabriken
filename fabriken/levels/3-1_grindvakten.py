"""Nivå 3-1: Grindvakten. Begrepp: if/else."""
from fabriken.components import Cabinet, Fence, Gate, Lamp
from fabriken.level import Level

level = Level(
    id="3-1",
    title="Grindvakten",
    description=(
        "Robotcellen har en skyddsgrind. Om grinden är stängd ska den gröna lampan lysa. "
        "Annars ska den röda lampan lysa. Bara en lampa får lysa."
    ),
)

level.add(Fence(2, 3, 7, 7))
level.add(Cabinet(4, 5, 3, 3, label="Robot"))
gate = level.add(Gate("gate", 4, 10, w=2))
level.add(Cabinet(10, 4, 6, 5, label="Cellens status"))
green = level.add(Lamp("green_lamp", 11, 6, color="green", label="Stängd"))
red = level.add(Lamp("red_lamp", 14, 6, color="red", label="Öppen"))

expect = {"closed": True}


def update():
    expect["closed"] = gate._closed


def gate_state(closed):
    def setup():
        gate._set_closed(closed)
        update()
    return setup


level.rerun_on_click(update)


level.scenario("Grinden stängd", gate_state(True))
level.scenario("Grinden öppen", gate_state(False))

level.goal("Rätt lampa lyser – och bara den",
           lambda: green.is_on == expect["closed"] and red.is_on == (not expect["closed"]))

level.hint("Använd if level.gate.is_closed: och else:")
level.hint("Efter if-raden och else: kommer ett kolon (:), och raderna under ska ha indrag (4 mellanslag).")
