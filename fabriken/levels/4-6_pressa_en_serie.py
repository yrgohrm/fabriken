"""Nivå 4-6: Pressa en serie. Begrepp: for-loop med variabelt antal, while som väntar, räknare."""
from fabriken.components import Cabinet, Display, Press
from fabriken.level import Level

level = Level(
    id="4-6",
    title="Pressa en serie",
    order=1.7,
    description=(
        "order_display visar hur många detaljer som ska pressas (.value). Kör pressen så många gånger.\n\n"
        "Pressen måste bli klar innan nästa pressning kan starta: level.press.is_running är True "
        "medan den arbetar.\n\n"
        "Extra: visa på counter_display hur många detaljer som är klara."
    ),
)

press = level.add(Press("press", 4, 6))
level.add(Cabinet(9, 3, 7, 8, label="Order"))
order = level.add(Display("order_display", 10, 5, label="Beställt", unit="st", decimals=0, width=4))
counter = level.add(Display("counter_display", 10, 8, label="Klara", unit="st", decimals=0, width=4))
expect = {"count": 0}


def order_of(count):
    def setup():
        order._value = count
        expect["count"] = count
    return setup


level.scenario("Order: 5 st", order_of(5))
level.scenario("Order: 3 st", order_of(3))
level.scenario("Order: 8 st", order_of(8))
level.scenario("Order: 1 st", order_of(1), stars=2)

level.fail_if("Pressen gick för många gånger!", lambda: press._strokes > expect["count"])
level.goal("Pressen har gått rätt antal gånger", lambda: press._strokes == expect["count"])
level.goal("Pressen är klar", lambda: not press.is_running)
level.goal("counter_display visar antalet klara detaljer", lambda: counter.shows(expect["count"], 0),
           optional=True)

level.hint("Läs av ordern i en variabel: antal = level.order_display.value – och loopa: for i in range(antal):")
level.hint("Går pressen bara en gång? Då startar du den innan den är klar. Vänta inuti loopen.")
level.hint("while level.press.is_running:  och på nästa rad, med ett indrag till:  wait(0.05)")
