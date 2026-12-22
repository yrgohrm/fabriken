"""Nivå 1-7: Öppna porten. Begrepp: en längre följd av instruktioner."""
from fabriken.components import Door, Stopwatch
from fabriken.level import Level

level = Level(
    id="1-7",
    title="Öppna porten",
    description=(
        "En truck ska köra igenom porten. Öppna porten helt, stoppa motorn och håll porten öppen "
        "i 3 sekunder. Stäng den sedan och stoppa motorn igen.\n\n"
        "Det tar 4 sekunder att öppna och 4 sekunder att stänga."
    ),
)

door = level.add(Door("door", 6, 6, w=5, open_time=4.0, label="Port"))
opened = level.add(Stopwatch(door._is_open))
closing = level.add(Stopwatch(lambda: opened.time is not None and not door._is_open()))

level.fail_if("Motorn kördes för länge mot ändläget. Stoppa den när porten är framme!",
              lambda: door._max_strain > 1.5)
level.goal("Porten har varit helt öppen", lambda: opened.time is not None)
level.goal("Porten var öppen i minst 3 sekunder", lambda: closing.time - opened.time >= 2.9)
level.goal("Porten är stängd", door._is_closed)
level.goal("Motorn är stoppad", lambda: not door._up and not door._down)

level.hint("Dela upp det i tre delar: öppna, hålla öppen, stänga.")
level.hint("Öppna: level.door.move_up(), wait(4), level.door.stop()")
level.hint("Stängningen ser likadan ut, men med level.door.move_down().")
