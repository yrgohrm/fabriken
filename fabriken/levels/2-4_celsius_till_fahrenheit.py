"""Nivå 2-4: Celsius till Fahrenheit. Begrepp: variabler, en formel med rätt räkneordning."""
from fabriken.components import Cabinet, Display
from fabriken.level import Level

level = Level(
    id="2-4",
    title="Celsius till Fahrenheit",
    order=0,
    description=(
        "En amerikansk maskin vill ha temperaturen i Fahrenheit. Läs av temperaturen i Celsius "
        "(level.celsius_display.value), räkna om den och visa svaret på fahrenheit_display.\n\n"
        "Formel: Fahrenheit = Celsius · 1,8 + 32\n\n"
        "Ditt program testas med olika temperaturer."
    ),
)

level.add(Cabinet(3, 4, 12, 6, label="Ugn 1"))
celsius = level.add(Display("celsius_display", 4, 6, label="Mätt temperatur", unit="°C", width=4))
fahrenheit = level.add(Display("fahrenheit_display", 10, 6, label="Omräknad", unit="°F", width=4))
expect = {"c": 0}


def temperature(c):
    def setup():
        celsius._value = c
        expect["c"] = c
    return setup


level.scenario("20 °C", temperature(20))
level.scenario("75 °C", temperature(75))
level.scenario("182,5 °C", temperature(182.5))
level.scenario("0 °C", temperature(0), stars=2)
level.scenario("Minusgrader: −15 °C", temperature(-15), stars=2)

level.goal("fahrenheit_display visar rätt temperatur",
           lambda: fahrenheit.shows(expect["c"] * 1.8 + 32, 0.5))

level.hint("Spara temperaturen i en variabel först: celsius = level.celsius_display.value")
level.hint("I Python skrivs decimaltal med punkt: 1.8, inte 1,8. Gånger skrivs *.")
level.hint("fahrenheit = celsius * 1.8 + 32")
