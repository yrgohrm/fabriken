"""Nivå 7-2: Tre tankar med funktioner. Begrepp: funktioner med return, listor, felsökning."""
from fabriken.components import Display, Pump, Tank, Valve
from fabriken.level import Level
from fabriken.sequence import TestSequence

LOW, HIGH = 300, 700

level = Level(
    id="7-2",
    title="Tre tankar med funktioner",
    mode="plc",
    description=(
        f"Tre tankar ska regleras på samma sätt som i 5-4 (start under {LOW}, stopp över {HIGH}). "
        "Skriv EN funktion som gör regleringen och anropa den för varje tank.\n\n"
        "Extra: average_display visar medelnivån i de tre tankarna."
    ),
)

tanks, pumps, outlets = [], [], []
for i, x in enumerate((0.6, 4.3, 8.0), start=1):
    t = level.add(Tank(f"tank_{i}", x, 2, capacity=1000, level=450, size=3))
    p = level.add(Pump(f"pump_{i}", x + 1, 7, t, flow=2400))
    o = level.add(Valve(f"outlet_{i}", x + 1, 0.6, t, flow=1200))
    o.listed = False
    o._open = True
    level.io_input(f"level_{i}", lambda t=t: round(t._level, 1), number=True)
    tanks.append(t)
    pumps.append(p)
    outlets.append(o)
display = level.add(Display("average_display", 4, 10, label="Medelnivå", unit="l", decimals=0, width=4))
seq = level.add(TestSequence())
models = [{"on": False, "changed": 0.0} for _ in tanks]

level.fail_if("En tank svämmade över!", lambda: any(t.has_overflowed for t in tanks))


def rule_for(i):
    t, p, m = tanks[i], pumps[i], models[i]

    def rule():
        lvl = t._level
        want = True if lvl < LOW else False if lvl > HIGH else m["on"]
        if want != m["on"]:
            m["on"] = want
            m["changed"] = t._now()
        if p._running == m["on"] or t._now() - m["changed"] < 0.15:
            return True
        what = "går" if p._running else "står still"
        return f"pump_{i + 1} {what} vid {lvl:.0f} liter i tank_{i + 1}."
    return rule


def average_ok():
    mean = sum(t._level for t in tanks) / len(tanks)
    return display.shows(mean, 5)


def situation(levels, flows):
    def setup():
        for t, o, m, lvl, flow in zip(tanks, outlets, models, levels, flows):
            t._set_level(lvl)
            o._flow = flow
            m["on"] = False
            m["changed"] = 0.0
        for i in range(len(tanks)):
            seq.always(f"tank_{i + 1} hålls mellan {LOW} och {HIGH} liter", rule_for(i))
        seq.always("average_display visar medelnivån", average_ok, start=0.3, grace=0.15, optional=True)
        seq.end_at(35)
    return setup


level.scenario("Olika nivåer", situation((450, 250, 650), (1200, 900, 1500)))
level.scenario("Olika uttag", situation((500, 500, 500), (600, 1200, 1800)))
level.scenario("Nästan tom och nästan full", situation((150, 850, 320), (1200, 1200, 1200)), stars=2)

level.hint("Startfilen innehåller tre fel. Kör den, läs vad snabbtestet säger, och rätta ett fel i taget.")
level.hint("Titta noga på varje rad i scan: skickar du rätt tanks nivå och rätt pump till funktionen?")
level.hint("I Python betyder = 'tilldela' och == 'jämför'. Vilken behövs i funktionen?")
