"""MALL: en nivå i skriptläge (pass 1–4). Kopiera filen, byt namn och ändra.

Filnamnet ska vara <id>_<namn>.py och id:t samma som i Level(id=...).
Id som börjar med en siffra hamnar i det passet på nivåkartan (t.ex. "3-9" → pass 3).
Andra id (t.ex. "X-1") hamnar under "Övrigt".

Kontrollera nivån:   python -m fabriken.kontrollera mallar/X-1_min_skriptniva.py
…och med en lösning: python -m fabriken.kontrollera mallar/X-1_min_skriptniva.py min_losning.py
"""
from fabriken.components import Cabinet, Lamp, Tank
from fabriken.level import Level

level = Level(
    id="X-1",
    title="Min skriptnivå",
    description="Om tanken innehåller mer än 500 liter ska den röda lampan tändas, annars den gröna.",
)

# ---- Komponenter. Koordinater i rutor: golvet är 18 × 16 rutor, (0, 0) är övre vänstra hörnet.
tank = level.add(Tank("tank", 2, 4, capacity=1000, level=300, size=5))
level.add(Cabinet(10, 4, 5, 4, label="Status"))
red = level.add(Lamp("red_lamp", 11, 6, color="red", label="Över"))
green = level.add(Lamp("green_lamp", 13, 6, color="green", label="Under"))

# ---- Testfall. setup() körs innan testfallet startar. stars=2 betyder kantfall (krävs för ⭐⭐).
expect = {"red": False}


def tank_level(liters):
    def setup():
        tank._set_level(liters)
        expect["red"] = liters > 500
    return setup


level.scenario("300 liter", tank_level(300))
level.scenario("800 liter", tank_level(800))
level.scenario("Precis 500 liter", tank_level(500), stars=2)

# ---- Mål: alla (utom optional) måste vara uppfyllda i 1,5 s för att testfallet ska vara klart.
level.goal("Rätt lampa lyser – och bara den", lambda: red.is_on == expect["red"] and green.is_on != expect["red"])
# level.goal("Extra: …", lambda: ..., optional=True)      # ⭐⭐⭐
# level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)   # misslyckas direkt

# ---- Tips: visas ett i taget efter misslyckade försök.
level.hint("Använd if och else. Nivån finns i level.tank.level.")
level.hint("Mer än 500 betyder > 500. Vad händer när nivån är precis 500?")
