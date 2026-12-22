"""Nivå 5-2: Blinka med en funktion. Begrepp: def, anrop, parametrar."""
from fabriken.components import Cabinet, Lamp
from fabriken.level import Level

level = Level(
    id="5-2",
    title="Blinka med en funktion",
    order=0.1,
    description=(
        "Tre lampor ska blinka i tur och ordning: green_lamp 2 gånger, yellow_lamp 3 gånger och "
        "red_lamp 5 gånger.\n\n"
        "Skriv EN funktion som blinkar en lampa, och anropa den tre gånger med olika värden."
    ),
)

level.add(Cabinet(3, 5, 11, 5, label="Lampor"))
lamps = [level.add(Lamp("green_lamp", 4, 7, color="green", label="2 gånger")),
         level.add(Lamp("yellow_lamp", 8, 7, color="yellow", label="3 gånger")),
         level.add(Lamp("red_lamp", 12, 7, color="red", label="5 gånger"))]
COUNTS = (2, 3, 5)

level.fail_if("En lampa blinkade för många gånger!",
              lambda: any(lamp.blink_count() > n for lamp, n in zip(lamps, COUNTS)))
level.fail_if("Två lampor lyste samtidigt!", lambda: sum(lamp._on for lamp in lamps) > 1)
for lamp, n in zip(lamps, COUNTS):
    level.goal(f"{lamp.name} har blinkat {n} gånger",
               lambda lamp=lamp, n=n: lamp.blink_count() == n and not lamp._on)

level.hint("Funktionen gör ingenting förrän den anropas. Skriv anropen längst ner, utan indrag.")
level.hint("Inuti funktionen: en for-loop med range(times), och lamp.on() / lamp.off() – inte level.green_lamp.")
level.hint("Ett anrop ser ut så här: blink(level.green_lamp, 2)")
