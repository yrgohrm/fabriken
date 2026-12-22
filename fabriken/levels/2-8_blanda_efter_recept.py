"""Nivå 2-8: Blanda efter recept. Begrepp: andelar, flera beräkningar som bygger på varandra."""
from fabriken.components import Display, Pump, Tank
from fabriken.level import Level

level = Level(
    id="2-8",
    title="Blanda efter recept",
    description=(
        "Blanda saft i tanken. order_display visar hur många liter kunden vill ha (.value). "
        "Receptet är 80 % vatten och 20 % koncentrat.\n\n"
        "Räkna ut hur länge water_pump och juice_pump ska gå. De har olika flöde (.flow, liter per "
        "minut). Tanken är tom från början."
    ),
)

tank = level.add(Tank("tank", 7, 5, capacity=1200, level=0, size=5))
water = level.add(Pump("water_pump", 3, 5, tank, flow=4800))
juice = level.add(Pump("juice_pump", 3, 9, tank, flow=1500))
order = level.add(Display("order_display", 13, 3, label="Beställning", unit="l", decimals=0, width=4))
expect = {"liters": 0}


def order_of(liters):
    def setup():
        order._value = liters
        expect["liters"] = liters
    return setup


level.scenario("Beställning: 500 liter", order_of(500))
level.scenario("Beställning: 750 liter", order_of(750))
level.scenario("Beställning: 320 liter", order_of(320))
level.scenario("Liten beställning: 50 liter", order_of(50), stars=2)
level.scenario("Stor beställning: 1100 liter", order_of(1100), stars=2)

level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)
level.goal("Rätt mängd vatten (80 %)", lambda: abs(water._pumped - 0.8 * expect["liters"]) <= 5)
level.goal("Rätt mängd koncentrat (20 %)", lambda: abs(juice._pumped - 0.2 * expect["liters"]) <= 3)
level.goal("Båda pumparna står still", lambda: not water.is_running and not juice.is_running)

level.hint("Börja med mängderna: vatten = bestallning * 0.8 och koncentrat = bestallning * 0.2")
level.hint("Räkna sedan ut en tid för varje pump, precis som i 2-5: liter / (flöde / 60)")
level.hint("Kör pumparna en i taget: starta, vänta, stoppa. Sedan nästa pump.")
