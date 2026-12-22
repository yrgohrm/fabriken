"""Nivå 1-4: Blinka varningslampan. Begrepp: instruktioner i ordning (och varför loopar behövs!)."""
from fabriken.components import Cabinet, Lamp
from fabriken.level import Level

level = Level(
    id="1-4",
    title="Blinka varningslampan",
    description=(
        "Innan maskinen startar ska varningslampan blinka tre gånger.\n"
        "Tänd och släck lampan tre gånger och låt den vara släckt när du är klar.\n\n"
        "Tips: wait(0.5) väntar en halv sekund."
    ),
)

level.add(Cabinet(6, 5, 5, 5, label="Varningsljus"))
lamp = level.add(Lamp("warning_lamp", 8, 7, color="orange", label="Varning"))


def half_second_blinks():
    periods = lamp._periods
    return len(periods) == 3 and all(0.4 <= p <= 0.6 for p in periods)


level.goal("Lampan har blinkat exakt 3 gånger", lambda: lamp.blink_count() == 3)
level.goal("Lampan är släckt", lambda: not lamp.is_on)
level.goal("Lampan lyser en halv sekund varje gång", half_second_blinks, optional=True)

level.hint("En blinkning är fyra rader: tänd, vänta, släck, vänta.")
level.hint("Skriv en blinkning, kopiera den och klistra in den två gånger till.")
