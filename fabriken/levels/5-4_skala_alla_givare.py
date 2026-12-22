"""Nivå 5-4: Skala alla givare. Begrepp: funktion med flera parametrar, återanvändning."""
from fabriken.components import Display
from fabriken.level import Level

SENSORS = [  # (namn, text, enhet, min, max)
    ("level", "Nivå", "l", 0, 2000),
    ("pressure", "Tryck", "bar", 0, 10),
    ("temp", "Temperatur", "°C", -50, 150),
]

level = Level(
    id="5-4",
    title="Skala alla givare",
    order=0.4,
    description=(
        "Tre givare ger 4–20 mA men har olika mätområden:\n"
        "• level_ma: 0 till 2000 liter\n"
        "• pressure_ma: 0 till 10 bar\n"
        "• temp_ma: −50 till 150 °C\n"
        "Skriv en funktion scale(ma, low, high) som fungerar för alla, och visa värdena på "
        "level_display, pressure_display och temp_display."
    ),
)

inputs, outputs = [], []
for (name, label, unit, _, _), x in zip(SENSORS, (1, 7, 13)):
    inputs.append(level.add(Display(f"{name}_ma", x, 5, label=label, unit="mA", width=4)))
    outputs.append(level.add(Display(f"{name}_display", x, 9, label="Skalat", unit=unit, width=4)))
expect = {"ma": (4, 4, 4)}


def signals(*values):
    def setup():
        for display, ma in zip(inputs, values):
            display._value = ma
        expect["ma"] = values
    return setup


level.scenario("12, 8 och 16 mA", signals(12, 8, 16))
level.scenario("5,6, 18,4 och 9,2 mA", signals(5.6, 18.4, 9.2))
level.scenario("Alla på 4 mA", signals(4, 4, 4), stars=2)
level.scenario("Alla på 20 mA", signals(20, 20, 20), stars=2)

for i, (name, _, _, low, high) in enumerate(SENSORS):
    level.goal(f"{name}_display visar rätt värde",
               lambda i=i, low=low, high=high: outputs[i].shows(
                   low + (expect["ma"][i] - 4) / 16 * (high - low), (high - low) / 200))

level.hint("Börja med andelen, som i 2-2: (ma - 4) / 16 ger ett tal mellan 0 och 1.")
level.hint("Hur stort är mätområdet? high - low. Andelen gånger det, plus startvärdet low.")
level.hint("return low + (ma - 4) / 16 * (high - low)")
