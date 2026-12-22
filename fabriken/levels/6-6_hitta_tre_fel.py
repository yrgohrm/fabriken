"""Nivå 6-6: Hitta tre fel. Begrepp: felsökning (syntaxfel, körfel, logikfel), index i listor."""
from fabriken.components import Lamp, Tank
from fabriken.level import Level

LOW = 200

level = Level(
    id="6-6",
    title="Hitta tre fel",
    order=0.3,
    description=(
        f"Lampan under en tank ska lysa om tanken innehåller mindre än {LOW} liter.\n\n"
        "Startfilen innehåller tre fel: ett som gör att programmet inte startar alls, ett som gör att det "
        "kraschar och ett som gör att det gör fel sak. Hitta och rätta dem, ett i taget!"
    ),
)

tanks, lamps = [], []
for i, x in enumerate((1, 5, 9, 13), start=1):
    tanks.append(level.add(Tank(f"tank_{i}", x, 4, capacity=1000, level=500, size=3)))
    lamps.append(level.add(Lamp(f"lamp_{i}", x + 1, 9, color="red", label=f"Låg {i}")))


def levels(*liters):
    def setup():
        for t, lvl in zip(tanks, liters):
            t._set_level(lvl)
    return setup


level.scenario("tank_1 och tank_3 är låga", levels(120, 700, 90, 450))
level.scenario("tank_4 är låg", levels(350, 640, 900, 60))
level.scenario("Alla är låga", levels(150, 20, 199, 0))
level.scenario("Precis 200 liter i tank_2", levels(100, 200, 201, 500), stars=2)

level.goal("Rätt lampor lyser", lambda: all(la._on == (t._level < LOW) for t, la in zip(tanks, lamps)))

level.hint("Fel 1: läs felmeddelandet. Python pekar ut raden – titta på slutet av den.")
level.hint("Fel 2: en lista med 4 saker har index 0, 1, 2 och 3. Vilka värden får i? Skriv ut det med print(i).")
level.hint("Fel 3: läs villkoret högt och jämför med uppgiften. Vilka tankar ska ge ljus?")
