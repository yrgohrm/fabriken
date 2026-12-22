"""Nivå 3-6: Vilken färg? Begrepp: if/elif/else, jämföra text med ==."""
from fabriken.components import Box, Cabinet, ColorSensor, Conveyor, Lamp
from fabriken.level import Level

level = Level(
    id="3-6",
    title="Vilken färg?",
    description=(
        "En låda står framför kameran. Tänd rätt lampa:\n"
        "röd låda (\"red\") → red_lamp\n"
        "blå låda (\"blue\") → blue_lamp\n"
        "någon annan färg → unknown_lamp\n"
        "Bara en lampa får lysa."
    ),
)

conveyor = level.add(Conveyor("conveyor", 2, 5, length=13))
conveyor.listed = False
box = level.add(Box(conveyor, at=6.5, color="red"))
level.add(ColorSensor("camera", conveyor, at=6))
level.add(Cabinet(4, 9, 10, 5, label="Sorterare"))
red = level.add(Lamp("red_lamp", 5, 11, color="red", label="Röd"))
blue = level.add(Lamp("blue_lamp", 8, 11, color="blue", label="Blå"))
unknown = level.add(Lamp("unknown_lamp", 12, 11, color="yellow", label="Okänd"))


def color(name):
    def setup():
        box.color = name
    return setup


def right_lamp():
    want = {"red": red, "blue": blue}.get(box.color, unknown)
    return all(lamp.is_on == (lamp is want) for lamp in (red, blue, unknown))


level.scenario("Röd låda", color("red"))
level.scenario("Blå låda", color("blue"))
level.scenario("Brun låda", color("brown"))

level.goal("Rätt lampa lyser – och bara den", right_lamp)

level.hint("Spara färgen i en variabel: farg = level.camera.color")
level.hint("Text jämförs med == och ska stå inom citattecken: if farg == \"red\":")
level.hint("Använd if … elif … else. Den sista grenen (else) tar hand om alla andra färger.")
