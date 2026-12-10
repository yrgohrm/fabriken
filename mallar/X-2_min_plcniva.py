"""MALL: en nivå i scanläget (pass 5–8). Kopiera filen, byt namn och ändra.

I scanläget blir komponenternas namn signaler i io (I0.0, Q0.0 …) automatiskt.
Lämna rutorna x ≥ 12 tomma – där ritas PLC:n.

Rättningen görs med en testsekvens: en "operatör" som trycker på knappar vid bestämda
tider, och kontroller av vad som ska ha hänt. Se fabriken/sequence.py för alla kontroller.

Kontrollera nivån:   python -m fabriken.kontrollera mallar/X-2_min_plcniva.py
"""
from fabriken.components import Button, Cabinet, Lamp
from fabriken.level import Level
from fabriken.sequence import TestSequence

level = Level(
    id="X-2",
    title="Min PLC-nivå",
    mode="plc",
    description="Ett tryck på on_button tänder lampan, ett tryck på off_button släcker den.",
)

level.add(Cabinet(2, 3, 6, 4, label="Panel"))
lamp = level.add(Lamp("lamp", 4, 4, color="yellow", label="Lampa"))
on_b = level.add(Button("on_button", 3, 6, color="green", label="På"))
off_b = level.add(Button("off_button", 6, 6, color="red", label="Av"))
seq = level.add(TestSequence())

# Egna signaler (t.ex. en tanks nivå i liter) läggs till så här:
# level.io_input("tank_level", lambda: round(tank._level, 1), number=True)


def on_then_off():
    seq.press(on_b, at=1.0)                     # operatören trycker (och släpper efter 0,3 s)
    seq.check(1.5, "Lampan lyser", lambda: lamp._on)                    # vid en tidpunkt
    seq.check_during(1.5, 3.0, "Lampan lyser kvar", lambda: lamp._on)   # hela tiden mellan två tider
    seq.press(off_b, at=3.0)
    seq.check_within(3.0, 3.4, "Lampan släcks", lambda: not lamp._on)  # någon gång mellan två tider
    # seq.always("Text", villkor)                                       # hela testet
    # seq.check(4.0, "Extra: …", villkor, optional=True)                # ⭐⭐⭐


def both_pressed():
    seq.hold(off_b, 1.0, 2.0)                   # operatören håller in en knapp
    seq.press(on_b, at=1.3)
    seq.check_during(1.3, 2.0, "Av går före på", lambda: not lamp._on)


level.scenario("På och av", on_then_off)
level.scenario("Båda knapparna", both_pressed, stars=2)

level.hint("Självhållning: mem.lamp = (io.on_button or mem.lamp) and not io.off_button")
