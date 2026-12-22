"""Nivå 3-8: Smart port. Begrepp: if/elif/else med flera rader i varje gren, and."""
from fabriken.components import Door, Lamp, ObstacleSensor
from fabriken.level import Level

level = Level(
    id="3-8",
    title="Smart port",
    description=(
        "Porten är antingen helt öppen eller helt stängd när programmet startar.\n"
        "• Är den stängd: öppna den.\n"
        "• Är den öppen och inget är i vägen: stäng den.\n"
        "• Är den öppen men något står i vägen: tänd blocked_lamp och låt porten vara.\n\n"
        "Det tar 4 sekunder att öppna eller stänga. Stoppa motorn efteråt."
    ),
)

door = level.add(Door("door", 5, 5, w=5, open_time=4.0, label="Port"))
obstacle = level.add(ObstacleSensor("obstacle", door))
lamp = level.add(Lamp("blocked_lamp", 13, 5, color="red", label="Hinder"))
expect = {"open": True, "lamp": False}


def update():
    is_open = door._is_open()  # läget när programmet startar
    expect["open"] = not is_open or obstacle._blocked
    expect["lamp"] = is_open and obstacle._blocked


def situation(is_open, blocked):
    def setup():
        door._pos = 1.0 if is_open else 0.0
        obstacle._set_blocked(blocked)
        update()
    return setup


level.rerun_on_click(update)


level.scenario("Porten är stängd", situation(False, False))
level.scenario("Porten är öppen, fri väg", situation(True, False))
level.scenario("Porten är öppen, något i vägen", situation(True, True))
level.scenario("Porten är stängd, något framför", situation(False, True), stars=2)

level.fail_if("Porten stängdes på något som stod i vägen!", lambda: door._crushed)
level.fail_if("Motorn kördes för länge mot ändläget!", lambda: door._max_strain > 1.5)
level.goal("Porten står i rätt läge", lambda: door._is_open() if expect["open"] else door._is_closed())
level.goal("Motorn är stoppad", lambda: not door._up and not door._down)
level.goal("blocked_lamp lyser bara när porten inte kan stängas", lambda: lamp.is_on == expect["lamp"])

level.hint("Rita ett flödesschema först. Den första frågan är: är porten stängd?")
level.hint("if level.door.is_closed:  … öppna …  elif level.obstacle.is_blocked:  … lampa …  else:  … stäng …")
level.hint("Öppna: level.door.move_up(), wait(4), level.door.stop() – alla tre raderna med samma indrag.")
