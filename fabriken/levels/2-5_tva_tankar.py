"""Nivå 2-5: Två tankar. Begrepp: flera variabler, summa, medelvärde, parenteser."""
from fabriken.components import Display, Tank
from fabriken.level import Level

level = Level(
    id="2-5",
    title="Två tankar",
    order=1.5,
    description=(
        "Läs av nivån i tank_1 och tank_2. Visa hur mycket det finns tillsammans på total_display "
        "och medelvärdet på average_display.\n\n"
        "Extra: visa på free_display hur många liter till som får plats. Varje tank rymmer 1000 liter."
    ),
)

tank_1 = level.add(Tank("tank_1", 1, 3, capacity=1000, level=300, size=4))
tank_2 = level.add(Tank("tank_2", 6, 3, capacity=1000, level=500, size=4))
total = level.add(Display("total_display", 12, 3, label="Totalt", unit="l", decimals=0, width=4))
average = level.add(Display("average_display", 12, 6, label="Medel", unit="l", decimals=0, width=4))
free = level.add(Display("free_display", 12, 9, label="Ledigt", unit="l", decimals=0, width=4))


def levels(a, b):
    def setup():
        tank_1._set_level(a)
        tank_2._set_level(b)
    return setup


level.scenario("300 och 500 liter", levels(300, 500))
level.scenario("820 och 140 liter", levels(820, 140))
level.scenario("455 och 610 liter", levels(455, 610))
level.scenario("En tom tank", levels(0, 700), stars=2)
level.scenario("Båda fulla", levels(1000, 1000), stars=2)

level.goal("total_display visar summan", lambda: total.shows(tank_1._level + tank_2._level, 1))
level.goal("average_display visar medelvärdet", lambda: average.shows((tank_1._level + tank_2._level) / 2, 1))
level.goal("free_display visar ledig plats", lambda: free.shows(2000 - tank_1._level - tank_2._level, 1),
           optional=True)

level.hint("Spara nivåerna i varsin variabel, och summan i en tredje: total = liter_1 + liter_2")
level.hint("Medelvärdet är summan delat med 2. Räknar du allt på en rad behövs parenteser: (a + b) / 2")
