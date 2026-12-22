"""Nivå 6-5: Orimliga mätvärden. Begrepp: filtrera en lista med loop och if."""
from fabriken.components import Display
from fabriken.level import Level

LOW, HIGH = 0, 150

level = Level(
    id="6-5",
    title="Orimliga mätvärden",
    order=0.4,
    description=(
        "Fem givare mäter temperaturen i samma ugn, men trasiga givare visar orimliga värden. "
        f"Rimliga värden är från {LOW} till och med {HIGH} °C.\n\n"
        "Räkna medelvärdet av BARA de rimliga värdena och visa det på average_display.\n\n"
        "Extra: visa antalet trasiga givare på fault_display."
    ),
)

sensors = [level.add(Display(f"sensor_{i}", x, 4, label=f"Givare {i}", unit="°C", width=3))
           for i, x in enumerate((1, 4.3, 7.6, 10.9, 14.2), start=1)]
average = level.add(Display("average_display", 4, 9, label="Medel", unit="°C", width=4))
faults = level.add(Display("fault_display", 11, 9, label="Trasiga", unit="st", decimals=0, width=3))
expect = {"values": [0]}


def readings(*values):
    def setup():
        for s, v in zip(sensors, values):
            s._value = v
        expect["values"] = values
    return setup


def valid():
    return [v for v in expect["values"] if LOW <= v <= HIGH]


level.scenario("En givare visar 999", readings(82, 85, 999, 81, 84))
level.scenario("En givare visar −273", readings(-273, 120, 118, 121, 125))
level.scenario("Två trasiga givare", readings(64, 850, 66, -40, 62))
level.scenario("Alla fungerar", readings(90, 92, 91, 95, 93), stars=2)
level.scenario("Precis på gränserna: 0 och 150", readings(0, 150, 151, -1, 60), stars=2)

level.goal("average_display visar medelvärdet av de rimliga värdena",
           lambda: average.shows(sum(valid()) / len(valid()), 0.2))
level.goal("fault_display visar antalet trasiga givare",
           lambda: faults.shows(len(sensors) - len(valid()), 0), optional=True)

level.hint("Gör två listor: en med alla värden, och en tom lista för de rimliga.")
level.hint("Loopa över alla värden. Är värdet rimligt? Lägg till det i den andra listan med append().")
level.hint("Dela med antalet rimliga värden, len(good) – inte med 5.")
