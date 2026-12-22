"""Nivå 5-3: Tre ugnar. Begrepp: funktion med return, använda svaret."""
from fabriken.components import Display
from fabriken.level import Level

level = Level(
    id="5-3",
    title="Tre ugnar",
    order=0.2,
    description=(
        "Tre ugnar mäter temperaturen i Celsius (celsius_1, celsius_2, celsius_3). Visa samma temperaturer "
        "i Fahrenheit på fahrenheit_1, fahrenheit_2 och fahrenheit_3.\n\n"
        "Skriv en funktion som räknar om och RETURNERAR svaret. Formeln: C · 1,8 + 32"
    ),
)

inputs, outputs = [], []
for i, x in enumerate((1, 7, 13), start=1):
    inputs.append(level.add(Display(f"celsius_{i}", x, 5, label=f"Ugn {i}", unit="°C", width=4)))
    outputs.append(level.add(Display(f"fahrenheit_{i}", x, 9, label="Omräknad", unit="°F", width=4)))
expect = {"c": (0, 0, 0)}


def temperatures(*values):
    def setup():
        for display, v in zip(inputs, values):
            display._value = v
        expect["c"] = values
    return setup


level.scenario("180, 220 och 95 °C", temperatures(180, 220, 95))
level.scenario("61,5, 140 och 200 °C", temperatures(61.5, 140, 200))
level.scenario("Kalla ugnar: 20, 0 och −5 °C", temperatures(20, 0, -5), stars=2)

for i, out in enumerate(outputs):
    level.goal(f"fahrenheit_{i + 1} visar rätt temperatur",
               lambda i=i, out=out: out.shows(expect["c"][i] * 1.8 + 32, 0.5))

level.hint("return skickar tillbaka svaret till den som anropade: return celsius * 1.8 + 32")
level.hint("Visar displayen \"None\"? Då saknas return i funktionen (print är inte samma sak).")
level.hint("level.fahrenheit_1.show(to_fahrenheit(level.celsius_1.value))")
