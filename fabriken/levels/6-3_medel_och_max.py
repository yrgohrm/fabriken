"""Nivå 6-3: Medel och max. Begrepp: lista, summa, medelvärde, största och minsta värde."""
from fabriken.components import Display, Tank
from fabriken.level import Level

level = Level(
    id="6-3",
    title="Medel och max",
    order=0.1,
    description=(
        "Lägg nivåerna i de fyra tankarna i en lista. Visa medelvärdet på average_display och den högsta "
        "nivån på max_display.\n\n"
        "Extra: visa skillnaden mellan högsta och lägsta nivån på diff_display."
    ),
)

tanks = [level.add(Tank(f"tank_{i}", x, 3, capacity=1000, level=400, size=3))
         for i, x in enumerate((1, 5, 9, 13), start=1)]
average = level.add(Display("average_display", 1, 10, label="Medel", unit="l", decimals=0, width=4))
highest = level.add(Display("max_display", 7, 10, label="Högst", unit="l", decimals=0, width=4))
diff = level.add(Display("diff_display", 13, 10, label="Skillnad", unit="l", decimals=0, width=4))


def levels(*liters):
    def setup():
        for t, lvl in zip(tanks, liters):
            t._set_level(lvl)
    return setup


def values():
    return [t._level for t in tanks]


level.scenario("400, 650, 220 och 510 liter", levels(400, 650, 220, 510))
level.scenario("910, 305, 480 och 75 liter", levels(910, 305, 480, 75))
level.scenario("130, 260, 390 och 840 liter", levels(130, 260, 390, 840))
level.scenario("Alla tomma", levels(0, 0, 0, 0), stars=2)

level.goal("average_display visar medelvärdet", lambda: average.shows(sum(values()) / 4, 1))
level.goal("max_display visar den högsta nivån", lambda: highest.shows(max(values()), 1))
level.goal("diff_display visar skillnaden", lambda: diff.shows(max(values()) - min(values()), 1), optional=True)

level.hint("levels = [level.tank_1.level, level.tank_2.level, …]")
level.hint("Medelvärde = summan delat med antalet: sum(levels) / len(levels)")
level.hint("Högsta värdet: max(levels). Prova gärna att skriva det med en egen for-loop också.")
