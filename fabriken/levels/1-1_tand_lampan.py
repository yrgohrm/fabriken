"""Nivå 1-1: Tänd lampan. Begrepp: instruktioner som körs i ordning."""
from fabriken.components import Cabinet, Lamp
from fabriken.level import Level

level = Level(
    id="1-1",
    title="Tänd lampan",
    description=(
        "Maskinen står i felläge och den röda lampan lyser.\n"
        "Släck den röda lampan och tänd den gröna.\n\n"
        "Tips: level.green_lamp.on() tänder den gröna lampan."
    ),
)

level.add(Cabinet(5, 5, 8, 5, label="Maskin 1 – manöverpanel"))
red = level.add(Lamp("red_lamp", 7, 7, color="red", label="Fel", on=True))
green = level.add(Lamp("green_lamp", 10, 7, color="green", label="Drift"))

level.goal("Den röda lampan är släckt", lambda: not red.is_on)
level.goal("Den gröna lampan lyser", lambda: green.is_on)

level.hint("Börja med att släcka den röda lampan: level.red_lamp.off()")
level.hint("Du behöver två rader: en som släcker den röda och en som tänder den gröna.")
