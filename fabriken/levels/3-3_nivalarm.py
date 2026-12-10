"""Nivå 3-3: Nivålarm. Begrepp: if/elif/else och gränsvärden."""
from fabriken.components import Cabinet, Lamp, Tank
from fabriken.level import Level

level = Level(
    id="3-3",
    title="Nivålarm",
    description=(
        "Tänd rätt lampa för tankens nivå:\n"
        "under 200 liter → low_lamp\n"
        "över 800 liter → high_lamp\n"
        "annars → ok_lamp\n"
        "Bara en lampa får lysa."
    ),
)

tank = level.add(Tank("tank", 2, 4, capacity=1000, level=100, size=5))
level.add(Cabinet(9, 3, 7, 5, label="Nivålarm"))
low = level.add(Lamp("low_lamp", 10, 5, color="yellow", label="Låg"))
ok = level.add(Lamp("ok_lamp", 12, 5, color="green", label="Normal"))
high = level.add(Lamp("high_lamp", 14, 5, color="red", label="Hög"))

expect = {"lamp": None}


def tank_level(liters):
    def setup():
        tank._set_level(liters)
        expect["lamp"] = low if liters < 200 else (high if liters > 800 else ok)
    return setup


level.scenario("100 liter", tank_level(100))
level.scenario("500 liter", tank_level(500))
level.scenario("900 liter", tank_level(900))
level.scenario("Precis 200 liter", tank_level(200), stars=2)
level.scenario("Precis 800 liter", tank_level(800), stars=2)

level.goal("Rätt lampa lyser – och bara den",
           lambda: all(lamp.is_on == (lamp is expect["lamp"]) for lamp in (low, ok, high)))

level.hint("Använd if … elif … else. Läs av nivån i en variabel först.")
level.hint("\"Under 200\" betyder < 200. Är 200 liter under 200?")
