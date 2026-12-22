"""Nivå 7-1: Trafikljus. Begrepp: sekvens med stegvariabel och timer."""
from fabriken.components import Cabinet, Lamp, Switch, TrafficLight
from fabriken.level import Level
from fabriken.sequence import TestSequence

GREEN, YELLOW, RED, RED_YELLOW = 5, 2, 5, 1
CYCLE = GREEN + YELLOW + RED + RED_YELLOW

level = Level(
    id="7-1",
    title="Trafikljus",
    time_limit=40,
    description=(
        f"Trafikljuset ska gå runt hela tiden: grönt {GREEN} s → gult {YELLOW} s → rött {RED} s → "
        f"rött och gult {RED_YELLOW} s → grönt igen. Håll reda på vilket steg du är i med en variabel, step.\n\n"
        "Extra: när night_switch står på ska bara gult blinka. När den slås av börjar ljuset om från grönt."
    ),
)

housing = level.add(TrafficLight(3, 3, label="Trafikljus"))
red = level.add(Lamp("car_red", 3, 3, color="red"))
yellow = level.add(Lamp("car_yellow", 3, 4, color="yellow"))
green = level.add(Lamp("car_green", 3, 5, color="green"))
housing.mount(red, yellow, green)
level.add(Cabinet(7, 3, 3, 3, label="Styrskåp"))
night = level.add(Switch("night_switch", 8, 4, label="Natt"))
seq = level.add(TestSequence())


def aspect(r, y, g):
    return lambda: (red._on, yellow._on, green._on) == (r, y, g)


def never_green_with_others():
    return not (green._on and (red._on or yellow._on))


def cycles(n, start=0.0, optional=False):
    """Kontroller för n varv. Marginalerna tål att varje stegbyte sker upp till ett varv i loopen för sent."""
    for k in range(n):
        b = start + k * CYCLE
        seq.check_during(b + 0.5, b + GREEN - 0.3, "Grönt", aspect(False, False, True), optional)
        b += GREEN
        seq.check_during(b + 0.5, b + YELLOW - 0.3, "Gult", aspect(False, True, False), optional)
        b += YELLOW
        seq.check_during(b + 0.5, b + RED - 0.3, "Rött", aspect(True, False, False), optional)
        b += RED
        seq.check_during(b + 0.5, b + RED_YELLOW - 0.3, "Rött och gult", aspect(True, True, False), optional)


def two_cycles():
    seq.always("Grönt lyser aldrig samtidigt som rött eller gult", never_green_with_others)
    cycles(2)


def night_mode():
    seq.do(0.0, "Nattläget är på", lambda: night._set_on(True))
    seq.check_during(0.3, 6.0, "Rött och grönt är släckta", lambda: not red._on and not green._on, optional=True)
    seq.check(6.0, "Gult blinkar", lambda: yellow.blink_count(0.2) >= 3, optional=True)
    seq.do(6.5, "Nattläget slås av", lambda: night._set_on(False))
    cycles(1, start=6.5, optional=True)


level.scenario("Två varv", two_cycles)
level.scenario("Nattläge", night_mode)

level.hint("Låt step vara 0 för grönt, 1 för gult, 2 för rött och 3 för rött+gult. "
           "Sätt step = 0 före loopen.")
level.hint("I varje steg: tänd rätt lampor, och byt steg när tiden gått: "
           "om level.time - step_start >= 5, sätt step = 1 och step_start = level.time.")
level.hint("Bestäm alla tre lampor i varje steg (on() eller off()), så att ingen lyser kvar från förra steget.")
