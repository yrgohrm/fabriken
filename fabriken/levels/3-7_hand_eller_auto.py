"""Nivå 3-7: Hand eller auto. Begrepp: and och or tillsammans, parenteser."""
from fabriken.components import Button, Cabinet, Pump, Switch, Tank
from fabriken.level import Level

level = Level(
    id="3-7",
    title="Hand eller auto",
    description=(
        "Pumpen kan styras på två sätt. Starta pumpen om:\n"
        "• auto_switch är på OCH nivån är under 300 liter\n"
        "ELLER\n"
        "• auto_switch är av OCH manual_button hålls in\n"
        "Annars ska pumpen stå still."
    ),
)

tank = level.add(Tank("tank", 6, 3, capacity=1000, level=200, size=5))
pump = level.add(Pump("pump", 2, 5, tank, flow=300))
level.add(Cabinet(12, 3, 5, 7, label="Styrning"))
auto = level.add(Switch("auto_switch", 14, 4, label="Auto"))
manual = level.add(Button("manual_button", 14, 7, color="green", label="Hand"))
expect = {"run": True}


def update():
    expect["run"] = tank._level < 300 if auto._on else manual._pressed


def situation(is_auto, pressed, liters):
    def setup():
        auto._set_on(is_auto)
        manual._set_pressed(pressed)
        tank._set_level(liters)
        update()
    return setup


level.rerun_on_click(update)


level.scenario("Auto, låg nivå", situation(True, False, 200))
level.scenario("Auto, hög nivå", situation(True, False, 600))
level.scenario("Hand, knappen intryckt", situation(False, True, 600))
level.scenario("Hand, ingen knapp, låg nivå", situation(False, False, 200))
level.scenario("Auto, hög nivå, knappen intryckt", situation(True, True, 600), stars=2)
level.scenario("Auto, precis 300 liter", situation(True, False, 300), stars=2)

level.fail_if("Pumpen startade fast den inte skulle!", lambda: pump._running and not expect["run"])
level.goal("Pumpen går bara när den ska", lambda: pump.is_running == expect["run"])

level.hint("Skriv de två fallen var för sig först. Varje fall är två villkor med and emellan.")
level.hint("\"auto_switch är av\" skrivs not level.auto_switch.is_on")
level.hint("Sätt ihop dem med or: if (fall 1) or (fall 2):  – eller använd if och elif.")
