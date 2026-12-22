"""Nivå 5-6: Pump med hysteres. Begrepp: egen funktion med parametrar och return, två gränsvärden."""
from fabriken.components import Cabinet, Lamp, Pump, Tank, Valve
from fabriken.level import Level
from fabriken.sequence import TestSequence

LOW, HIGH = 300, 700

level = Level(
    id="5-6",
    title="Pump med hysteres",
    description=(
        f"Vatten tappas hela tiden ur tanken. Starta pumpen när nivån är under {LOW} liter och "
        f"stoppa den när nivån är över {HIGH} liter. Däremellan ska pumpen fortsätta som den gör. "
        "Skriv en egen funktion som bestämmer om pumpen ska gå.\n\n"
        "Extra: alarm_lamp lyser när nivån är under 200 liter."
    ),
)

tank = level.add(Tank("tank", 4, 3, capacity=1000, level=450, size=5))
pump = level.add(Pump("pump", 1, 5, tank, flow=3000))
outlet = level.add(Valve("outlet", 6, 10, tank, flow=1200))
outlet.listed = False  # uttaget styrs av fabriken, inte av eleven
outlet._open = True
level.add(Cabinet(1, 11, 4, 3, label="Larm"))
alarm = level.add(Lamp("alarm_lamp", 2, 12, color="red", label="Låg nivå"))
seq = level.add(TestSequence())
model = {"on": False, "changed": 0.0}
REACTION = 0.35  # sekunder programmet får på sig att reagera (några varv i loopen)


def follows_rules():
    lvl = tank._level
    want = True if lvl < LOW else False if lvl > HIGH else model["on"]
    if want != model["on"]:
        model["on"] = want
        model["changed"] = tank._now()
    if pump._running == model["on"] or tank._now() - model["changed"] < REACTION:
        return True
    if pump._running:
        if lvl > HIGH:
            return f"Pumpen går fast nivån är över {HIGH} liter."
        return f"Pumpen startade vid {lvl:.0f} liter – den ska vänta tills nivån är under {LOW} liter."
    if lvl < LOW:
        return f"Pumpen står still fast nivån är under {LOW} liter."
    return f"Pumpen stannade vid {lvl:.0f} liter – den ska gå tills nivån är över {HIGH} liter."


def situation(start_level, outflow=1200):
    def setup():
        tank._set_level(start_level)
        outlet._flow = outflow
        model["on"] = False
        model["changed"] = 0.0
        seq.always(f"Pumpen startar under {LOW} l och stoppar över {HIGH} l", follows_rules)
        seq.always("alarm_lamp lyser när nivån är under 200 liter",
                   lambda: alarm._on == (tank._level < 200), grace=REACTION, optional=True)
        seq.end_at(45)
    return setup


level.fail_if("Tanken svämmade över!", lambda: tank.has_overflowed)
level.scenario("Start vid 450 liter", situation(450))
level.scenario("Start vid 150 liter", situation(150))
level.scenario("Start vid 850 liter", situation(850), stars=2)
level.scenario("Stort uttag", situation(450, outflow=1800), stars=2)

level.hint(f"Funktionen behöver två if-satser: under {LOW} ska den returnera True, över {HIGH} False.")
level.hint("Mellan gränserna ska pumpen fortsätta som den gör. Skicka därför med level.pump.is_running som "
           "parameter, och returnera samma värde när nivån är mellan gränserna.")
level.hint("Funktionen räknar bara ut svaret. I loopen: anropa den, och kör level.pump.start() eller "
           "level.pump.stop() beroende på vad den returnerar.")
