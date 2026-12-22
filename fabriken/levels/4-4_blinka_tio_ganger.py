"""Nivå 4-4: Blinka tio gånger. Begrepp: den första for-loopen (jämför med 0-3)."""
from fabriken.components import Cabinet, Lamp
from fabriken.level import Level

level = Level(
    id="4-4",
    title="Blinka tio gånger",
    order=0,
    description=(
        "I 0-3 blinkade du lampan tre gånger genom att kopiera rader. Nu ska den blinka 10 gånger – "
        "med en for-loop räcker det att skriva blinkningen en gång.\n\n"
        "Lampan ska vara släckt när du är klar.\n\n"
        "Extra: tänd done_lamp när alla blinkningar är klara, inte tidigare."
    ),
)

level.add(Cabinet(5, 5, 8, 5, label="Varningsljus"))
lamp = level.add(Lamp("warning_lamp", 7, 7, color="orange", label="Varning"))
done = level.add(Lamp("done_lamp", 10, 7, color="green", label="Klar"))

level.fail_if("Lampan blinkade fler än 10 gånger!", lambda: lamp.blink_count() > 10)
level.goal("Lampan har blinkat exakt 10 gånger", lambda: lamp.blink_count() == 10)
level.goal("Lampan är släckt", lambda: not lamp.is_on)
level.goal("done_lamp tändes efter sista blinkningen",
           lambda: done._on and done._on_since >= 10 * 0.4 and not done._periods and lamp.blink_count() == 10,
           optional=True)

level.hint("for i in range(10):  – raderna med indrag under den körs 10 gånger.")
level.hint("En blinkning är fyra rader: tänd, vänta, släck, vänta. Alla fyra ska ha indrag.")
level.hint("Det som ska hända EFTER loopen skrivs utan indrag.")
