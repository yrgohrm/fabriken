"""Nivå 0-4: Startsekvens. Begrepp: instruktioner i rätt ordning, vänta mellan stegen."""
from fabriken.components import Cabinet, Lamp, Stopwatch
from fabriken.level import Level

level = Level(
    id="0-4",
    title="Startsekvens",
    order=1.5,
    description=(
        "Maskinen startar i tre steg. Tänd lamporna i rätt ordning: först power_lamp, "
        "sedan heat_lamp och sist ready_lamp.\n"
        "Vänta 1 sekund mellan varje lampa. Alla tre ska lysa när du är klar."
    ),
)

level.add(Cabinet(3, 5, 11, 5, label="Maskin 2 – uppstart"))
power = level.add(Lamp("power_lamp", 4, 7, color="white", label="Ström"))
heat = level.add(Lamp("heat_lamp", 8, 7, color="orange", label="Värme"))
ready = level.add(Lamp("ready_lamp", 12, 7, color="green", label="Klar"))
lit = [level.add(Stopwatch(lambda lamp=lamp: lamp._on)) for lamp in (power, heat, ready)]


def in_order():
    return lit[0].time < lit[1].time < lit[2].time


def one_second_apart():
    return all(0.9 <= b.time - a.time <= 1.1 for a, b in zip(lit, lit[1:]))


level.goal("Alla tre lamporna lyser", lambda: power.is_on and heat.is_on and ready.is_on)
level.goal("Lamporna tändes i rätt ordning", in_order)
level.goal("Det gick 1 sekund mellan lamporna", one_second_apart)

level.hint("Programmet körs uppifrån och ner. Raden som står först händer först.")
level.hint("Skriv wait(1) mellan raderna som tänder lamporna.")
level.hint("Fem rader: tänd, vänta, tänd, vänta, tänd.")
